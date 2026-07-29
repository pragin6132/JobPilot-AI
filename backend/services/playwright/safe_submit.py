"""Guarded application submission. Never attempts to bypass human-verification controls."""
import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from core.logging import get_logger

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any

logger = get_logger(__name__)


@dataclass(frozen=True)
class SubmissionResult:
    outcome: str  # completed | failed | manual_review
    reason: str
    screenshot_path: str | None = None


class SafeSubmitter:
    """Submits once only after strict preflight checks pass."""

    _CHALLENGES = (
        ("reCAPTCHA", "iframe[src*='recaptcha'], .g-recaptcha, [data-sitekey]"),
        ("hCaptcha", "iframe[src*='hcaptcha'], .h-captcha, [data-hcaptcha-response]"),
        ("Cloudflare challenge", "#challenge-form, [id*='cf-chl'], iframe[src*='challenges.cloudflare.com']"),
        ("CAPTCHA", "input[name*='captcha' i], [class*='captcha' i]"),
        ("OTP/MFA", "input[autocomplete='one-time-code'], input[name*='otp' i], input[name*='mfa' i], input[name*='verification_code' i]"),
    )
    _SUCCESS_TEXT = ("application submitted", "application received", "thank you for applying", "thanks for applying", "application complete")
    _SUBMIT_SELECTOR = "button[type='submit'], input[type='submit'], button:has-text('Submit'), button:has-text('Apply'), button:has-text('Send application')"

    async def submit(self, page: Page, fill_report: dict, screenshot_directory: Path, detect_success=None, detect_failure=None) -> SubmissionResult:
        blocked = await self._preflight(page, fill_report, detect_failure)
        if blocked:
            logger.warning("Submission blocked: %s", blocked)
            return SubmissionResult("manual_review", blocked)

        button = await self._find_submit_button_with_retry(page)
        if button is None:
            return SubmissionResult("manual_review", "No visible Apply or Submit control was found.")

        # Deliberately click once. Retrying a click after an unknown network outcome
        # could create duplicate applications, so post-click retries only observe state.
        try:
            await button.click(timeout=10_000)
            logger.info("Submission control clicked once; waiting for a confirmed outcome")
            try:
                await page.wait_for_load_state("domcontentloaded", timeout=5_000)
            except Exception:
                # Single-page ATS forms commonly do not navigate; success text is
                # still checked below without issuing another submission click.
                pass
        except Exception as exc:
            path = await self._screenshot(page, screenshot_directory, "click_failed")
            return SubmissionResult("failed", f"Submit control could not be clicked: {type(exc).__name__}.", path)

        for _ in range(3):
            challenge = await self._challenge_reason(page)
            if challenge:
                return SubmissionResult("manual_review", f"{challenge} appeared after submission was initiated.")
            if (detect_success and await detect_success(page)) or await self._has_success(page):
                return SubmissionResult("completed", "Application submission was confirmed.")
            adapter_failure = await detect_failure(page) if detect_failure else None
            if adapter_failure or await self._has_validation_error(page):
                path = await self._screenshot(page, screenshot_directory, "validation_failed")
                return SubmissionResult("failed", adapter_failure or "The application page reported validation errors after submission.", path)
            await asyncio.sleep(2)
        return SubmissionResult("manual_review", "Submission outcome could not be confirmed; no retry was attempted to avoid duplicates.")

    async def _preflight(self, page: Page, fill_report: dict, detect_failure=None) -> str | None:
        if fill_report.get("missing_required_fields"):
            return "Required fields remain unfilled."
        required_upload = any(field.get("type") == "file" and field.get("required") for field in fill_report.get("fields_detected", []))
        if required_upload and not fill_report.get("resume_uploaded"):
            return "A required resume upload did not succeed."
        challenge = await self._challenge_reason(page)
        if challenge:
            return f"{challenge} detected."
        if await self._has_validation_error(page):
            return "The application page has validation errors."
        adapter_failure = await detect_failure(page) if detect_failure else None
        if adapter_failure:
            return adapter_failure
        return None

    async def _challenge_reason(self, page: Page) -> str | None:
        for name, selector in self._CHALLENGES:
            if await page.locator(selector).count():
                return name
        text = (await page.locator("body").inner_text(timeout=5_000)).lower()
        if "verify you are human" in text or "unusual traffic" in text:
            return "human-verification challenge"
        return None

    async def _has_validation_error(self, page: Page) -> bool:
        return bool(await page.locator("[aria-invalid='true'], .error:visible, .field-error:visible, [role='alert']:visible").count())

    async def _find_submit_button_with_retry(self, page: Page):
        for attempt in range(3):
            controls = page.locator(self._SUBMIT_SELECTOR)
            for index in range(await controls.count()):
                control = controls.nth(index)
                if await control.is_visible() and await control.is_enabled():
                    return control
            logger.info("Submit control not ready (attempt %s/3)", attempt + 1)
            await asyncio.sleep(1)
        return None

    async def _has_success(self, page: Page) -> bool:
        if await page.locator("[role='status']:visible, .application-success:visible, .thank-you:visible").count():
            return True
        text = (await page.locator("body").inner_text(timeout=5_000)).lower()
        return any(message in text for message in self._SUCCESS_TEXT)

    async def _screenshot(self, page: Page, directory: Path, suffix: str) -> str | None:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / f"{suffix}.png"
            await page.screenshot(path=str(path), full_page=True)
            logger.warning("Saved submission failure screenshot to %s", path)
            return str(path)
        except Exception:
            logger.exception("Could not save submission failure screenshot")
            return None
