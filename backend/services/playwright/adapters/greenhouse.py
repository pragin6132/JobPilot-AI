from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any

from services.playwright.adapters.base import ApplicationAdapter, PageValidation


class GreenhouseAdapter(ApplicationAdapter):
    name = "greenhouse"

    def matches(self, url: str) -> bool:
        return "greenhouse.io" in url.lower()

    async def validate(self, page: Page) -> PageValidation:
        if await self.has_manual_intervention(page):
            return PageValidation(False, True, "The Greenhouse page requires human verification or sign-in.")
        if await page.locator("#application_form, form#application, form[action*='greenhouse'], [data-mapped='job-application']").count():
            self.logger.info("Validated Greenhouse application form")
            return PageValidation(True)
        return PageValidation(False, True, "A recognizable Greenhouse application form was not found.")

    async def fill(self, page: Page, filler, profile, resume_path: str | None, cover_letter: str | None):
        report = await super().fill(page, filler, profile, resume_path, cover_letter)
        # Greenhouse can hide its resume input behind a styled control.
        await self.upload_resume(page, report, resume_path, "#resume, input[name*='resume' i], input[data-qa*='resume' i]")
        self.logger.info("Greenhouse fill completed: %s fields, resume=%s", len(report.fields_filled), report.resume_uploaded)
        return report

    async def detect_success(self, page: Page) -> bool:
        return bool(await page.locator("#application_confirmation, .application-confirmation, [data-qa='application-confirmation']").count())

    async def detect_failure(self, page: Page) -> str | None:
        if await page.locator("#application_form .error:visible, #application_form .field-error:visible, .flash-error:visible").count():
            return "Greenhouse reported a form validation error."
        return None
