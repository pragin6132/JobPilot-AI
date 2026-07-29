from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any

from services.playwright.adapters.base import ApplicationAdapter, PageValidation


class LeverAdapter(ApplicationAdapter):
    name = "lever"

    def matches(self, url: str) -> bool:
        return "lever.co" in url.lower()

    async def validate(self, page: Page) -> PageValidation:
        if await self.has_manual_intervention(page):
            return PageValidation(False, True, "The Lever page requires human verification or sign-in.")
        if await page.locator("form.application-form, #application-form, [data-qa='application-form'], .application-page form").count():
            self.logger.info("Validated Lever application form")
            return PageValidation(True)
        return PageValidation(False, True, "A recognizable Lever application form was not found.")

    async def fill(self, page: Page, filler, profile, resume_path: str | None, cover_letter: str | None):
        # Lever's dynamic additional-question sections are standard controls once
        # expanded by the page, so the universal filler remains the source of truth.
        report = await super().fill(page, filler, profile, resume_path, cover_letter)
        await self.upload_resume(page, report, resume_path, "input[type='file'][name*='resume' i], input[data-qa*='resume' i]")
        self.logger.info("Lever fill completed: %s fields, resume=%s", len(report.fields_filled), report.resume_uploaded)
        return report

    async def detect_success(self, page: Page) -> bool:
        return bool(await page.locator(".application-confirmation:visible, [data-qa='application-success']:visible, .postings-btn-wrapper + .thanks:visible").count())

    async def detect_failure(self, page: Page) -> str | None:
        if await page.locator(".application-form .error:visible, .application-form .field-error:visible, [data-qa='error-message']:visible").count():
            return "Lever reported a form validation error."
        return None
