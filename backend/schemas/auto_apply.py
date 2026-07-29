import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from models.auto_apply import AutoApplyQueueStatus


class AutoApplySettingsUpdate(BaseModel):
    resume_id: uuid.UUID | None = None
    minimum_match_score: float = Field(default=70, ge=0, le=100)
    minimum_ats_score: float = Field(default=60, ge=0, le=100)
    preferred_titles: list[str] = Field(default_factory=list)
    preferred_locations: list[str] = Field(default_factory=list)
    remote_only: bool = False
    daily_application_limit: int = Field(default=10, ge=1, le=100)


class AutoApplySettingsRead(AutoApplySettingsUpdate):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    user_id: uuid.UUID
    enabled: bool
    created_at: datetime
    updated_at: datetime


class AutoApplyQueueRead(BaseModel):
    id: uuid.UUID
    job_id: uuid.UUID
    job_title: str
    company: str
    source_url: str | None
    status: AutoApplyQueueStatus
    match_score: float | None
    ats_score: float | None
    skip_reason: str | None
    queued_at: datetime
    processed_at: datetime | None


class AutoApplyHistoryRead(BaseModel):
    id: uuid.UUID
    job_id: uuid.UUID
    job_title: str
    company: str
    event: str
    status: AutoApplyQueueStatus
    reason: str | None
    match_score: float | None
    ats_score: float | None
    created_at: datetime


class AutoApplyEvaluationResult(BaseModel):
    evaluated: int
    queued: int
    skipped: int


class AutoApplyExecutionResult(BaseModel):
    processed: int
    completed: int
    failed: int
    manual_review: int
