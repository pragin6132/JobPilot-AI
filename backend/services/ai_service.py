"""
AI assistant service. Orchestrates prompts against whichever AIProvider is
configured (see services/ai_providers/factory.py) and parses the structured
result into typed responses. Business logic (prompt design, score parsing)
lives here — the provider layer only knows how to talk to an LLM.
"""
import json
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import NotFoundException
from models.job import Job
from models.resume import Resume
from repositories.base_repository import BaseRepository
from schemas.ai import CoverLetterResponse, MatchScoreResponse
from services.ai_providers.factory import get_ai_provider


class AIService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.jobs = BaseRepository(Job, db)
        self.resumes = BaseRepository(Resume, db)

    async def _load_pair(self, resume_id: uuid.UUID, job_id: uuid.UUID, user_id: uuid.UUID | None = None) -> tuple[Resume, Job]:
        resume = await self.resumes.get_by_id(resume_id)
        job = await self.jobs.get_by_id(job_id)
        if resume is None:
            raise NotFoundException("Resume not found.")
        if user_id is not None and resume.user_id != user_id:
            raise NotFoundException("Resume not found.")
        if job is None:
            raise NotFoundException("Job not found.")
        return resume, job

    async def compute_match_score(self, resume_id: uuid.UUID, job_id: uuid.UUID, provider_name: str | None, user_id: uuid.UUID | None = None) -> MatchScoreResponse:
        resume, job = await self._load_pair(resume_id, job_id, user_id)
        provider = get_ai_provider(provider_name)

        system_prompt = (
            "You are an expert technical recruiter. Compare a candidate resume against a job "
            "description and return ONLY valid JSON with keys: score (0-100 integer), "
            "strengths (array of short strings), gaps (array of short strings)."
        )
        prompt = (
            f"JOB TITLE: {job.title}\nCOMPANY: {job.company}\n"
            f"JOB DESCRIPTION:\n{job.description}\n\n"
            f"CANDIDATE RESUME TEXT:\n{resume.raw_text or ''}\n"
        )

        response = await provider.generate(prompt, system_prompt=system_prompt, temperature=0.3, json_mode=True)
        data = json.loads(response.text)

        return MatchScoreResponse(
            score=float(data.get("score", 0)),
            strengths=data.get("strengths", []),
            gaps=data.get("gaps", []),
            provider=provider.name,
        )

    async def generate_cover_letter(self, resume_id: uuid.UUID, job_id: uuid.UUID, tone: str, provider_name: str | None, user_id: uuid.UUID | None = None) -> CoverLetterResponse:
        resume, job = await self._load_pair(resume_id, job_id, user_id)
        provider = get_ai_provider(provider_name)

        system_prompt = (
            f"You are an expert career coach. Write a {tone} cover letter (max 350 words) tailored "
            "to the job description, grounded only in facts present in the resume. Return plain text only."
        )
        prompt = (
            f"JOB TITLE: {job.title}\nCOMPANY: {job.company}\n"
            f"JOB DESCRIPTION:\n{job.description}\n\n"
            f"CANDIDATE RESUME TEXT:\n{resume.raw_text or ''}\n"
        )

        response = await provider.generate(prompt, system_prompt=system_prompt, temperature=0.6, max_tokens=800)
        return CoverLetterResponse(cover_letter=response.text.strip(), provider=provider.name)
