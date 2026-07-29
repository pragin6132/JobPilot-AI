"""Eligibility engine that produces queue items for the guarded executor."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import ValidationException
from core.logging import get_logger
from models.application import Application, ApplicationStatus
from models.auto_apply import AutoApplyHistory, AutoApplyQueue, AutoApplyQueueStatus, AutoApplySettings
from models.job import Job
from models.resume import Resume
from repositories.auto_apply_repository import AutoApplyRepository
from schemas.auto_apply import AutoApplyEvaluationResult, AutoApplySettingsUpdate
from services.ai_service import AIService
from services.resume_service import ResumeService


class AutoApplyService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = AutoApplyRepository(db)
        self.logger = get_logger(__name__)

    async def get_or_create_settings(self, user_id: uuid.UUID) -> AutoApplySettings:
        settings = await self.repo.get_settings(user_id)
        if settings is None:
            settings = AutoApplySettings(user_id=user_id)
            self.db.add(settings)
            await self.db.commit()
            await self.db.refresh(settings)
        return settings

    async def update_settings(
    self,
    user_id: uuid.UUID,
    payload: AutoApplySettingsUpdate,
) -> AutoApplySettings:

    print("================================")
    print("PAYLOAD:", payload.model_dump())
    print("================================")

    settings = await self.get_or_create_settings(user_id)

    if payload.resume_id:
        resume = await self.db.get(Resume, payload.resume_id)
        if resume is None or resume.user_id != user_id:
            raise ValidationException("Select one of your own resumes.")

    for field, value in payload.model_dump().items():
        print(f"{field} -> {value}")
        setattr(settings, field, value)

    await self.db.commit()
    await self.db.refresh(settings)

    print("Saved resume_id:", settings.resume_id)

    return settings

    async def set_enabled(self, user_id: uuid.UUID, enabled: bool) -> AutoApplySettings:
        settings = await self.get_or_create_settings(user_id)
        settings.enabled = enabled
        await self.db.commit()
        await self.db.refresh(settings)
        return settings

    async def evaluate(self, user_id: uuid.UUID) -> AutoApplyEvaluationResult:
        settings = await self.get_or_create_settings(user_id)
        if not settings.enabled:
            raise ValidationException("Enable Auto Apply before evaluating jobs.")
        resume_id = settings.resume_id
        if resume_id is None:
            primary = (await self.db.execute(select(Resume).where(Resume.user_id == user_id, Resume.is_primary.is_(True)))).scalar_one_or_none()
            resume_id = primary.id if primary else None
        if resume_id is None:
            raise ValidationException("Select a resume before enabling Auto Apply.")

        jobs = (await self.db.execute(select(Job))).scalars().all()
        applied_job_ids = set((await self.db.execute(
            select(Application.job_id).where(
                Application.user_id == user_id,
                Application.status == ApplicationStatus.APPLIED,
            )
        )).scalars().all())
        start_of_day = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        queued_today = (await self.db.execute(
            select(func.count(AutoApplyQueue.id)).where(
                AutoApplyQueue.user_id == user_id,
                AutoApplyQueue.status == AutoApplyQueueStatus.PENDING,
                AutoApplyQueue.queued_at >= start_of_day,
            )
        )).scalar_one()
        result = AutoApplyEvaluationResult(evaluated=0, queued=0, skipped=0)
        for job in jobs:
            if await self.repo.get_queue_item(user_id, job.id):
                continue
            result.evaluated += 1
            reason = "You have already recorded an application for this job." if job.id in applied_job_ids else self._precheck_reason(job, settings)
            if reason is None and queued_today >= settings.daily_application_limit:
                reason = f"Daily Auto Apply queue limit of {settings.daily_application_limit} has been reached."
            match_score = ats_score = None
            if reason is None:
                try:
                    match = await AIService(self.db).compute_match_score(resume_id, job.id, None)
                    ats = await ResumeService(self.db).compute_ats_score(resume_id, job.id)
                    match_score, ats_score = match.score, ats.score
                    if match_score < settings.minimum_match_score:
                        reason = f"AI match score {match_score:.0f} is below the minimum {settings.minimum_match_score:.0f}."
                    elif ats_score < settings.minimum_ats_score:
                        reason = f"ATS score {ats_score:.0f} is below the minimum {settings.minimum_ats_score:.0f}."
                except Exception:
                    self.logger.exception("Auto Apply scoring failed for job %s", job.id)
                    reason = "AI/ATS scoring was unavailable for this job."
            status = AutoApplyQueueStatus.SKIPPED if reason else AutoApplyQueueStatus.PENDING
            try:
                async with self.db.begin_nested():
                    queue = AutoApplyQueue(user_id=user_id, job_id=job.id, resume_id=resume_id, status=status, match_score=match_score, ats_score=ats_score, skip_reason=reason)
                    self.db.add(queue)
                    await self.db.flush()
                    self.db.add(AutoApplyHistory(user_id=user_id, queue_id=queue.id, job_id=job.id, event="evaluated", status=status, reason=reason, match_score=match_score, ats_score=ats_score))
            except IntegrityError:
                # Another scan claimed this user/job pair between the lookup and
                # insert. The unique key is the final concurrency guard.
                self.logger.info("Job %s was already evaluated by a concurrent scan", job.id)
                continue
            if reason:
                result.skipped += 1
            else:
                result.queued += 1
                queued_today += 1
        await self.db.commit()
        return result

    @staticmethod
    def _precheck_reason(job: Job, settings: AutoApplySettings) -> str | None:
        title = job.title.lower()
        location = (job.location or "").lower()
        if settings.remote_only and not job.is_remote:
            return "Job is not remote."
        if settings.preferred_titles and not any(value.lower() in title for value in settings.preferred_titles):
            return "Job title does not match your preferred roles."
        if settings.preferred_locations and not job.is_remote and not any(value.lower() in location for value in settings.preferred_locations):
            return "Job location does not match your preferences."
        if not job.source_url:
            return "Job has no application URL."
        return None
