"""Playwright queue executor with adapter-based validation, filling, and guarded submit."""
import asyncio
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import get_settings
from core.exceptions import ValidationException
from core.logging import get_logger
from models.application import Application, ApplicationStatus
from models.auto_apply import AutoApplyHistory, AutoApplyQueue, AutoApplyQueueStatus
from models.job import Job
from models.resume import Resume
from models.user import User
from services.playwright.adapters import adapter_for_url
from services.playwright.form_filler import ApplicantProfile, UniversalFormFiller
from services.playwright.safe_submit import SafeSubmitter
from services.ai_service import AIService

settings = get_settings()
logger = get_logger(__name__)


class PlaywrightAutoApplyExecutor:
    """Claims pending items atomically, then records navigation-only outcomes."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def execute_pending(self, user_id: uuid.UUID, limit: int = 10) -> dict[str, int]:
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise ValidationException("Playwright is not installed. Install backend requirements and Chromium before running the executor.") from exc
        rows = (await self.db.execute(
            select(AutoApplyQueue, Job).join(Job, Job.id == AutoApplyQueue.job_id)
            .where(AutoApplyQueue.user_id == user_id, AutoApplyQueue.status == AutoApplyQueueStatus.PENDING)
            .order_by(AutoApplyQueue.queued_at).limit(limit)
        )).all()
        outcome = {"processed": 0, "completed": 0, "failed": 0, "manual_review": 0}
        try:
            playwright_context = async_playwright()
            playwright = await playwright_context.start()
            browser = await playwright.chromium.launch(headless=settings.PLAYWRIGHT_HEADLESS)
        except Exception as exc:
            raise ValidationException("Playwright Chromium is unavailable. Run `playwright install chromium` in the backend environment.") from exc
        try:
            try:
                for queue, job in rows:
                    if not await self._claim(queue.id):
                        continue
                    outcome["processed"] += 1
                    outcome[await self._validate(browser, queue, job)] += 1
            finally:
                await browser.close()
        finally:
            await playwright.stop()
        return outcome

    async def _claim(self, queue_id: uuid.UUID) -> bool:
        result = await self.db.execute(update(AutoApplyQueue).where(
            AutoApplyQueue.id == queue_id, AutoApplyQueue.status == AutoApplyQueueStatus.PENDING
        ).values(status=AutoApplyQueueStatus.PROCESSING))
        if not result.rowcount:
            await self.db.rollback()
            return False
        await self.db.commit()
        logger.info("Auto Apply queue item %s claimed", queue_id)
        return True

    async def _validate(self, browser, queue: AutoApplyQueue, job: Job) -> str:
        url = job.source_url or ""
        if urlparse(url).scheme not in {"http", "https"}:
            await self._finish(queue, AutoApplyQueueStatus.FAILED, "The source URL is missing or is not an HTTP(S) URL.")
            return "failed"
        adapter = adapter_for_url(url)
        logger.info("Queue item %s opening %s with %s adapter", queue.id, url, adapter.name)
        context = await browser.new_context()
        page = await context.new_page()
        try:
            response = await self._navigate_with_retry(page, url, queue.id)
            if response is None or response.status >= 400:
                screenshot = await self._failure_screenshot(page, queue.id, "navigation_http_failed")
                await self._finish(queue, AutoApplyQueueStatus.FAILED, f"Source page returned HTTP {response.status if response else 'no response'}.", adapter.name, submission_metadata={"screenshot_path": screenshot})
                return "failed"
            validation = await adapter.validate(page)
            title = await page.title()
            if validation.success:
                profile, resume_path = await self._applicant_context(queue)
                cover_letter = await self._cover_letter(queue, job)
                report = await adapter.fill(page, UniversalFormFiller(), profile, resume_path, cover_letter)
                if report.missing_required_fields:
                    await self._finish(queue, AutoApplyQueueStatus.MANUAL_REVIEW, "Required fields need manual review. No form was submitted.", adapter.name, page.url, title, report.as_dict(), event="submission_blocked")
                    return "manual_review"
                submission = await adapter.submit(
                    page,
                    SafeSubmitter(),
                    report.as_dict(),
                    Path("uploads/auto_apply_failures") / str(queue.id),
                )
                status = {
                    "completed": AutoApplyQueueStatus.COMPLETED,
                    "failed": AutoApplyQueueStatus.FAILED,
                    "manual_review": AutoApplyQueueStatus.MANUAL_REVIEW,
                }[submission.outcome]
                await self._finish(
                    queue,
                    status,
                    submission.reason,
                    adapter.name,
                    page.url,
                    await page.title(),
                    report.as_dict(),
                    event=f"submission_{submission.outcome}",
                    submission_metadata={"screenshot_path": submission.screenshot_path},
                )
                return submission.outcome
            if validation.manual_review:
                await self._finish(queue, AutoApplyQueueStatus.MANUAL_REVIEW, validation.reason or "Page requires manual review.", adapter.name, page.url, title)
                return "manual_review"
            await self._finish(queue, AutoApplyQueueStatus.FAILED, validation.reason or "Page validation failed.", adapter.name, page.url, title)
            return "failed"
        except Exception as exc:
            logger.exception("Queue item %s navigation failed", queue.id)
            screenshot = await self._failure_screenshot(page, queue.id, "navigation_failed")
            await self._finish(queue, AutoApplyQueueStatus.FAILED, f"Navigation failed: {type(exc).__name__}.", adapter.name, submission_metadata={"screenshot_path": screenshot})
            return "failed"
        finally:
            await context.close()

    async def _navigate_with_retry(self, page, url: str, queue_id: uuid.UUID):
        last_error = None
        for attempt in range(3):
            try:
                response = await page.goto(url, wait_until="domcontentloaded", timeout=30_000)
                logger.info("Queue item %s opened source URL on attempt %s", queue_id, attempt + 1)
                return response
            except Exception as exc:
                last_error = exc
                logger.warning("Queue item %s navigation attempt %s/3 failed: %s", queue_id, attempt + 1, type(exc).__name__)
                if attempt < 2:
                    await asyncio.sleep(2**attempt)
        raise last_error

    async def _failure_screenshot(self, page, queue_id: uuid.UUID, suffix: str) -> str | None:
        try:
            directory = Path("uploads/auto_apply_failures") / str(queue_id)
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / f"{suffix}.png"
            await page.screenshot(path=str(path), full_page=True)
            logger.warning("Saved executor failure screenshot to %s", path)
            return str(path)
        except Exception:
            logger.exception("Could not save executor failure screenshot for %s", queue_id)
            return None

    async def _applicant_context(self, queue: AutoApplyQueue) -> tuple[ApplicantProfile, str | None]:
        user = await self.db.get(User, queue.user_id)
        resume = await self.db.get(Resume, queue.resume_id)
        location = user.current_location if user else None
        parts = [part.strip() for part in (location or "").split(",") if part.strip()]
        resume_path = resume.file_url if resume and resume.file_url and Path(resume.file_url).is_file() else None
        if resume and not resume_path:
            logger.warning("Resume file for queue item %s was not found at the stored path", queue.id)
        return ApplicantProfile(
            full_name=user.full_name if user else "",
            email=user.email if user else "",
            phone=user.phone if user else None,
            linkedin=user.linkedin_url if user else None,
            portfolio=user.portfolio_url if user else None,
            current_company=user.current_company if user else None,
            current_location=location,
            city=parts[0] if parts else location,
            country=parts[-1] if len(parts) > 1 else None,
        ), resume_path

    async def _cover_letter(self, queue: AutoApplyQueue, job: Job) -> str | None:
        existing = (await self.db.execute(select(Application.cover_letter).where(
            Application.user_id == queue.user_id,
            Application.job_id == queue.job_id,
            Application.cover_letter.is_not(None),
        ))).scalars().first()
        if existing:
            logger.info("Using saved cover letter for queue item %s", queue.id)
            return existing
        try:
            generated = await AIService(self.db).generate_cover_letter(queue.resume_id, job.id, "professional", None)
            logger.info("Generated cover letter for queue item %s", queue.id)
            return generated.cover_letter
        except Exception:
            logger.warning("Cover letter generation failed for queue item %s", queue.id, exc_info=True)
            return None

    async def _finish(self, queue: AutoApplyQueue, status: AutoApplyQueueStatus, reason: str, adapter: str | None = None, final_url: str | None = None, title: str | None = None, fill_report: dict | None = None, event: str = "page_validated", submission_metadata: dict | None = None) -> None:
        now = datetime.now(timezone.utc)
        queue.status, queue.processed_at = status, now
        metadata = {
            "adapter": adapter,
            "final_url": final_url,
            "page_title": title,
            "validated_at": now.isoformat(),
            "submitted": status == AutoApplyQueueStatus.COMPLETED and event.startswith("submission_"),
        }
        if fill_report:
            metadata["fill_report"] = fill_report
            metadata.update(fill_report)
        if submission_metadata:
            metadata["submission"] = submission_metadata
        queue.executor_metadata = metadata
        if status == AutoApplyQueueStatus.COMPLETED and event == "submission_completed":
            existing_application = (await self.db.execute(select(Application.id).where(
                Application.user_id == queue.user_id,
                Application.job_id == queue.job_id,
            ))).scalar_one_or_none()
            if existing_application is None:
                self.db.add(Application(
                    user_id=queue.user_id,
                    job_id=queue.job_id,
                    resume_id=queue.resume_id,
                    status=ApplicationStatus.APPLIED,
                    match_score=queue.match_score,
                    ats_score=queue.ats_score,
                    applied_at=now,
                    notes="Submitted by the guarded Auto Apply executor.",
                ))
        self.db.add(AutoApplyHistory(user_id=queue.user_id, queue_id=queue.id, job_id=queue.job_id, event=event, status=status, reason=reason, match_score=queue.match_score, ats_score=queue.ats_score))
        await self.db.commit()
        logger.info("Queue item %s finished as %s: %s", queue.id, status.value, reason)
