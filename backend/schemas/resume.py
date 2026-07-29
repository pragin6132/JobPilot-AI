import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResumeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    file_name: str
    file_url: str
    parsed_data: dict | None
    is_primary: bool
    created_at: datetime


class ResumeParseResult(BaseModel):
    skills: list[str] = []
    experience_years: float | None = None
    education: list[str] = []
    summary: str | None = None
