import json
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import NotFoundException
from core.logging import get_logger
from models.job import Job
from models.resume import Resume
from repositories.base_repository import BaseRepository
from schemas.ai import ATSScoreResponse
from services.ai_providers.factory import get_ai_provider


class ResumeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.resumes = BaseRepository(Resume, db)
        self.jobs = BaseRepository(Job, db)
        self.logger = get_logger(__name__)

    async def parse_resume_text(
        self,
        resume_id: uuid.UUID,
        provider_name: str | None = None,
        user_id: uuid.UUID | None = None,
    ) -> dict:
        resume = await self.resumes.get_by_id(resume_id)
        if resume is None:
            raise NotFoundException("Resume not found.")
        if user_id is not None and resume.user_id != user_id:
            raise NotFoundException("Resume not found.")

        provider = get_ai_provider(provider_name)

        system_prompt = (
            "Extract structured data from this resume. "
            "Return ONLY valid JSON with keys: "
            "skills (array of strings), "
            "experience_years (number), "
            "education (array of strings), "
            "summary (one sentence)."
        )

        # Limit resume size
        resume_text = (resume.raw_text or "")[:6000]

        response = await provider.generate(
            resume_text,
            system_prompt=system_prompt,
            temperature=0.1,
            json_mode=True,
        )

        self.logger.debug(f"AI response for resume {resume_id}: {response.text[:200]}...")

        text = response.text.strip()

        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        try:
            parsed = json.loads(text)
        except Exception as e:
            self.logger.error(f"Failed to parse AI response for resume {resume_id}: {e}")
            self.logger.debug(f"Response text: {text}")
            raise

        await self.resumes.update(
            resume,
            {
                "parsed_data": parsed,
            },
        )

        return parsed

    async def compute_ats_score(
        self,
        resume_id: uuid.UUID,
        job_id: uuid.UUID | None,
        provider_name: str | None = None,
        user_id: uuid.UUID | None = None,
    ) -> ATSScoreResponse:

        resume = await self.resumes.get_by_id(resume_id)
        if resume is None:
            raise NotFoundException("Resume not found.")
        if user_id is not None and resume.user_id != user_id:
            raise NotFoundException("Resume not found.")


        job_context = ""

        if job_id is not None:
            job = await self.jobs.get_by_id(job_id)
            if job is not None:
                job_context = f"Target job description:\n{job.description}\n\n"

        provider = get_ai_provider(provider_name)


        system_prompt = (
            "You are an ATS (Applicant Tracking System) simulator. "
            "Score how well this resume would pass automated screening "
            "for formatting, keyword density and structure.\n\n"
            "Return ONLY valid JSON like this:\n"
            "{"
            "\"score\":85,"
            "\"issues\":[\"Issue 1\"],"
            "\"suggestions\":[\"Suggestion 1\"]"
            "}"
        )

        # Limit resume size
        resume_text = (resume.raw_text or "")[:6000]

        prompt = f"{job_context}RESUME TEXT:\n{resume_text}"


        response = await provider.generate(
            prompt,
            system_prompt=system_prompt,
            temperature=0.2,
            json_mode=True,
        )

        self.logger.debug(f"ATS AI response for resume {resume_id}: {response.text[:200]}...")

        text = response.text.strip()

        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        try:
            data = json.loads(text)
        except Exception as e:
            self.logger.error(f"Failed to parse ATS AI response for resume {resume_id}: {e}")
            self.logger.debug(f"Response text: {text}")
            raise RuntimeError(f"Invalid JSON returned by AI provider: {e}")


        return ATSScoreResponse(
            score=float(data.get("score", 0)),
            issues=data.get("issues", []),
            suggestions=data.get("suggestions", []),
        )
