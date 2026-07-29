import uuid

from pydantic import BaseModel


class MatchScoreRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID
    provider: str | None = None  # override DEFAULT_AI_PROVIDER for this call


class MatchScoreResponse(BaseModel):
    score: float
    strengths: list[str]
    gaps: list[str]
    provider: str


class CoverLetterRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID
    tone: str = "professional"  # professional | enthusiastic | concise
    provider: str | None = None


class CoverLetterResponse(BaseModel):
    cover_letter: str
    provider: str


class ATSScoreRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID | None = None


class ATSScoreResponse(BaseModel):
    score: float
    issues: list[str]
    suggestions: list[str]
