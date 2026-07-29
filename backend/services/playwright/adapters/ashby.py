from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any

from services.playwright.adapters.base import ApplicationAdapter, PageValidation


class AshbyAdapter(ApplicationAdapter):
    name = "ashby"

    def matches(self, url: str) -> bool:
        return "ashbyhq.com" in url.lower()

    async def validate(self, page: Page) -> PageValidation:
        if await self.has_manual_intervention(page):
            return PageValidation(False, True, "The Ashby page requires human verification or sign-in.")
        if await page.locator("[data-testid='application-form'], form[action*='ashby'], form").count():
            self.logger.info("Validated Ashby application form")
            return PageValidation(True)
        return PageValidation(False, True, "A recognizable Ashby application form was not found.")

    async def fill(self, page: Page, filler, profile, resume_path: str | None, cover_letter: str | None):
        # Ashby renders conditional questions dynamically; running after DOM-ready
        # lets the universal filler inspect the currently visible controls.
        report = await super().fill(page, filler, profile, resume_path, cover_letter)
        await self.upload_resume(page, report, resume_path, "input[type='file'], [data-testid*='resume'] input[type='file']")
        self.logger.info("Ashby fill completed: %s fields, resume=%s", len(report.fields_filled), report.resume_uploaded)
        return report

    async def detect_success(self, page: Page) -> bool:
        return bool(await page.locator("[data-testid='application-success']:visible, [data-testid='confirmation-page']:visible").count())

    async def detect_failure(self, page: Page) -> str | None:
        if await page.locator("[data-testid*='error']:visible, [aria-describedby*='error']:visible").count():
            return "Ashby reported a form validation error."
        return None
