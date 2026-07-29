from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any

from services.playwright.adapters.base import ApplicationAdapter, PageValidation


class GenericAdapter(ApplicationAdapter):
    name = "generic"

    def matches(self, url: str) -> bool:
        return True

    async def validate(self, page: Page) -> PageValidation:
        if await self.has_manual_intervention(page):
            return PageValidation(False, True, "The page requires human verification or sign-in.")
        form_count = await page.locator("form, input:not([type='hidden']), textarea, select").count()
        title = await page.title()
        if title and form_count:
            self.logger.info("Validated generic application page with %s form controls", form_count)
            return PageValidation(True, reason="Page opened and validated by the generic adapter.")
        if title:
            return PageValidation(False, True, "The page opened but no application form controls were detected.")
        return PageValidation(False, True, "The page did not provide a usable title for validation.")

    async def fill(self, page: Page, filler, profile, resume_path: str | None, cover_letter: str | None):
        report = await super().fill(page, filler, profile, resume_path, cover_letter)
        # Generic systems frequently use non-semantic file input names. Try known
        # resume patterns and then a final standard file-input fallback.
        await self.upload_resume(page, report, resume_path, "input[type='file'][name*='resume' i], input[type='file'][accept*='pdf' i]")
        await self.upload_resume(page, report, resume_path, "input[type='file']")
        self.logger.info("Generic fill completed: %s fields, resume=%s", len(report.fields_filled), report.resume_uploaded)
        return report

    async def detect_success(self, page: Page) -> bool:
        return bool(await page.locator(".thank-you:visible, .application-success:visible, [data-testid*='success']:visible, [data-status='success']:visible").count())

    async def detect_failure(self, page: Page) -> str | None:
        if await page.locator(".error:visible, .field-error:visible, [role='alert']:visible, [aria-invalid='true']").count():
            return "The application page reported a validation error."
        return None
