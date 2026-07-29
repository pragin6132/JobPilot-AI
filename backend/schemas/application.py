import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from models.application import ApplicationStatus


class ApplicationCreate(BaseModel):
    job_id: uuid.UUID
    resume_id: uuid.UUID | None = None
    status: ApplicationStatus = ApplicationStatus.SAVED
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    status: ApplicationStatus | None = None
    resume_id: uuid.UUID | None = None
    cover_letter: str | None = None
    notes: str | None = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    job_id: uuid.UUID
    resume_id: uuid.UUID | None
    status: ApplicationStatus
    match_score: float | None
    ats_score: float | None
    cover_letter: str | None
    notes: str | None
    applied_at: datetime | None
    created_at: datetime
    updated_at: datetime
