from abc import ABC, abstractmethod
from dataclasses import dataclass
import logging

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any


@dataclass(frozen=True)
class PageValidation:
    success: bool
    manual_review: bool = False
    reason: str | None = None


class ApplicationAdapter(ABC):
    name: str

    @property
    def logger(self) -> logging.Logger:
        return logging.getLogger(f"{__name__}.{self.name}")

    @abstractmethod
    def matches(self, url: str) -> bool: ...

    @abstractmethod
    async def validate(self, page: Page) -> PageValidation: ...

    async def has_manual_intervention(self, page: Page) -> bool:
        text = (await page.locator("body").inner_text(timeout=5_000)).lower()
        return any(phrase in text for phrase in ("captcha", "verify you are human", "sign in to continue"))

    async def fill(self, page: Page, filler, profile, resume_path: str | None, cover_letter: str | None):
        """Override in an ATS adapter when it needs provider-specific mapping."""
        return await filler.fill(page, profile, resume_path, cover_letter)

    async def submit(self, page: Page, submitter, fill_report: dict, screenshot_directory):
        """Override in an ATS adapter for a provider-specific, guarded submit selector."""
        return await submitter.submit(page, fill_report, screenshot_directory, self.detect_success, self.detect_failure)

    async def detect_success(self, page: Page) -> bool:
        return False

    async def detect_failure(self, page: Page) -> str | None:
        return None

    async def upload_resume(self, page: Page, report, resume_path: str | None, selector: str) -> None:
        """Use only for ATS-specific upload controls missed by the universal filler."""
        if report.resume_uploaded or not resume_path:
            return
        controls = page.locator(selector)
        for index in range(await controls.count()):
            try:
                await controls.nth(index).set_input_files(resume_path)
                report.resume_uploaded = True
                report.fields_filled.append("resume")
                self.logger.info("Uploaded resume through platform-specific control")
                return
            except Exception:
                self.logger.debug("Upload control %s was not usable", index, exc_info=True)
