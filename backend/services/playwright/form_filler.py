"""Provider-neutral, non-submitting application form filler."""
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from core.logging import get_logger

if TYPE_CHECKING:
    from playwright.async_api import Page
else:
    Page = Any

logger = get_logger(__name__)


@dataclass(frozen=True)
class ApplicantProfile:
    full_name: str
    email: str
    phone: str | None = None
    linkedin: str | None = None
    portfolio: str | None = None
    current_company: str | None = None
    current_location: str | None = None
    city: str | None = None
    country: str | None = None

    @property
    def first_name(self) -> str:
        return self.full_name.split(maxsplit=1)[0] if self.full_name else ""

    @property
    def last_name(self) -> str:
        parts = self.full_name.split(maxsplit=1)
        return parts[1] if len(parts) > 1 else ""


@dataclass
class FillReport:
    fields_detected: list[dict[str, str | bool | None]] = field(default_factory=list)
    fields_filled: list[str] = field(default_factory=list)
    missing_required_fields: list[str] = field(default_factory=list)
    resume_uploaded: bool = False
    cover_letter_added: bool = False

    def as_dict(self) -> dict:
        return asdict(self)


class UniversalFormFiller:
    """Discovers accessible field metadata, fills safe values, and never submits."""

    _ALIASES = {
        "full_name": ("full name", "name", "candidate name", "applicant name"),
        "first_name": ("first name", "given name", "firstname", "first_name"),
        "last_name": ("last name", "family name", "surname", "lastname", "last_name"),
        "email": ("email", "e-mail", "email address"),
        "phone": ("phone", "mobile", "telephone", "phone number"),
        "linkedin": ("linkedin", "linked in", "linkedin url", "linkedin profile"),
        "portfolio": ("portfolio", "personal website", "website", "github", "portfolio url"),
        "current_company": ("current company", "current employer", "employer", "company"),
        "city": ("city", "current city", "location city"),
        "country": ("country", "current country", "location country"),
        "cover_letter": ("cover letter", "coverletter", "message to hiring manager"),
    }

    async def fill(self, page: Page, profile: ApplicantProfile, resume_path: str | None, cover_letter: str | None) -> FillReport:
        report = FillReport()
        elements = page.locator("input, textarea, select")
        count = await elements.count()
        for index in range(count):
            element = elements.nth(index)
            try:
                metadata = await self._metadata(page, element)
            except Exception:
                logger.warning("Could not inspect form field %s", index, exc_info=True)
                continue
            if metadata["type"] in {"hidden", "submit", "button", "reset", "checkbox", "radio"}:
                continue
            key = self._match(metadata["descriptor"])
            report.fields_detected.append({"descriptor": metadata["descriptor"], "type": metadata["type"], "required": metadata["required"], "mapped_to": key})
            filled = False
            try:
                if metadata["type"] == "file":
                    if resume_path and not report.resume_uploaded:
                        await element.set_input_files(resume_path)
                        report.resume_uploaded, filled = True, True
                        key = "resume"
                elif key == "cover_letter" and cover_letter:
                    filled = await self._fill_value(element, cover_letter)
                    report.cover_letter_added = filled
                elif key:
                    value = self._value_for(key, profile)
                    if value:
                        filled = await self._fill_value(element, value)
                if filled:
                    report.fields_filled.append(key or "resume")
                    logger.info("Filled %s field", key or "resume")
            except Exception:
                logger.warning("Could not fill %s field", key or metadata["descriptor"], exc_info=True)
            if metadata["required"] and not filled:
                await self._mark_required(element)
                report.missing_required_fields.append(metadata["descriptor"] or "unnamed required field")
                logger.warning("Required field needs manual review: %s", metadata["descriptor"])
        return report

    async def _metadata(self, page: Page, element) -> dict[str, str | bool]:
        values = await element.evaluate("""el => {
            const label = el.id ? document.querySelector(`label[for="${CSS.escape(el.id)}"]`)?.innerText : '';
            const parentLabel = el.closest('label')?.innerText || '';
            return { name: el.getAttribute('name') || '', id: el.id || '', placeholder: el.getAttribute('placeholder') || '', aria: el.getAttribute('aria-label') || '', label: label || parentLabel || '', type: (el.getAttribute('type') || el.tagName).toLowerCase(), required: el.required || el.getAttribute('aria-required') === 'true' };
        }""")
        descriptor = " ".join(str(values[key]) for key in ("name", "id", "placeholder", "aria", "label") if values[key]).strip().lower()
        return {"descriptor": descriptor, "type": str(values["type"]), "required": bool(values["required"])}

    def _match(self, descriptor: str) -> str | None:
        descriptor = descriptor.lower()
        for key, aliases in self._ALIASES.items():
            if any(alias in descriptor for alias in aliases):
                # Generic "name" must not override an explicit first/last name field.
                if key == "full_name" and any(token in descriptor for token in ("first", "last", "company", "user")):
                    continue
                return key
        return None

    @staticmethod
    async def _fill_value(element, value: str) -> bool:
        tag = await element.evaluate("el => el.tagName.toLowerCase()")
        if tag == "select":
            options = await element.locator("option").all_text_contents()
            match = next((option for option in options if option.strip().lower() == value.lower()), None)
            if match:
                await element.select_option(label=match.strip())
                return True
            return False
        await element.fill(value)
        return True

    @staticmethod
    async def _mark_required(element) -> None:
        await element.evaluate("el => { el.style.outline = '2px solid #dc2626'; el.setAttribute('data-jobpilot-missing-required', 'true'); }")

    @staticmethod
    def _value_for(key: str, profile: ApplicantProfile) -> str | None:
        return getattr(profile, key, None)
