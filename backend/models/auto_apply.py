import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base
from core.db_types import GUID


class AutoApplyQueueStatus(str, enum.Enum):
    PENDING = "pending"
    SKIPPED = "skipped"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    MANUAL_REVIEW = "manual_review"


class AutoApplySettings(Base):
    __tablename__ = "auto_apply_settings"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    resume_id: Mapped[uuid.UUID | None] = mapped_column(GUID(), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    minimum_match_score: Mapped[float] = mapped_column(Float, default=70.0, nullable=False)
    minimum_ats_score: Mapped[float] = mapped_column(Float, default=60.0, nullable=False)
    preferred_titles: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    preferred_locations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    remote_only: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    daily_application_limit: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AutoApplyQueue(Base):
    __tablename__ = "auto_apply_queue"
    __table_args__ = (UniqueConstraint("user_id", "job_id", name="uq_auto_apply_queue_user_job"),)

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("jobs.id", ondelete="CASCADE"), index=True)
    resume_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("resumes.id", ondelete="RESTRICT"))
    status: Mapped[AutoApplyQueueStatus] = mapped_column(Enum(AutoApplyQueueStatus), default=AutoApplyQueueStatus.PENDING, index=True)
    match_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ats_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    skip_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    executor_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    queued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AutoApplyHistory(Base):
    __tablename__ = "auto_apply_history"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    queue_id: Mapped[uuid.UUID | None] = mapped_column(GUID(), ForeignKey("auto_apply_queue.id", ondelete="SET NULL"), nullable=True, index=True)
    job_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("jobs.id", ondelete="CASCADE"), index=True)
    event: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[AutoApplyQueueStatus] = mapped_column(Enum(AutoApplyQueueStatus), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    match_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ats_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
