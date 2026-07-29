import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class JobBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    company: str = Field(min_length=1, max_length=255)
    location: str | None = None
    is_remote: bool = False
    description: str
    requirements: list[str] | None = None
    skills: list[str] | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    currency: str = "USD"
    source: str | None = None
    source_url: str | None = None


class JobCreate(JobBase):
    pass


class JobRead(JobBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    employment_type: str | None = None
    posted_at: datetime | None = None
    created_at: datetime


class JobSearchParams(BaseModel):
    query: str | None = None
    location: str | None = None
    is_remote: bool | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
    sort_by: Literal["created_at", "posted_at", "title", "salary"] = "created_at"
    sort_order: Literal["asc", "desc"] = "desc"
