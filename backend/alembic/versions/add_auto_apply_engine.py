"""add auto apply engine

Revision ID: add_auto_apply_engine
Revises: add_job_search_indexes
Create Date: 2026-07-28 12:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from core.db_types import GUID


revision: str = "add_auto_apply_engine"
down_revision: Union[str, None] = "add_job_search_indexes"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


queue_status = sa.Enum("QUEUED", "SKIPPED", "PROCESSING", "APPLIED", "FAILED", name="autoapplyqueuestatus")


def upgrade() -> None:
    op.create_table(
        "auto_apply_settings",
        sa.Column("id", GUID(), nullable=False),
        sa.Column("user_id", GUID(), nullable=False),
        sa.Column("resume_id", GUID(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("minimum_match_score", sa.Float(), nullable=False, server_default="70"),
        sa.Column("minimum_ats_score", sa.Float(), nullable=False, server_default="60"),
        sa.Column("preferred_titles", sa.JSON(), nullable=False),
        sa.Column("preferred_locations", sa.JSON(), nullable=False),
        sa.Column("remote_only", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("daily_application_limit", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["resume_id"], ["resumes.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_auto_apply_settings_user_id", "auto_apply_settings", ["user_id"])
    op.create_table(
        "auto_apply_queue",
        sa.Column("id", GUID(), nullable=False),
        sa.Column("user_id", GUID(), nullable=False),
        sa.Column("job_id", GUID(), nullable=False),
        sa.Column("resume_id", GUID(), nullable=False),
        sa.Column("status", queue_status, nullable=False),
        sa.Column("match_score", sa.Float(), nullable=True),
        sa.Column("ats_score", sa.Float(), nullable=True),
        sa.Column("skip_reason", sa.Text(), nullable=True),
        sa.Column("executor_metadata", sa.JSON(), nullable=True),
        sa.Column("queued_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["resume_id"], ["resumes.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "job_id", name="uq_auto_apply_queue_user_job"),
    )
    op.create_index("ix_auto_apply_queue_user_id", "auto_apply_queue", ["user_id"])
    op.create_index("ix_auto_apply_queue_job_id", "auto_apply_queue", ["job_id"])
    op.create_index("ix_auto_apply_queue_status", "auto_apply_queue", ["status"])
    op.create_table(
        "auto_apply_history",
        sa.Column("id", GUID(), nullable=False),
        sa.Column("user_id", GUID(), nullable=False),
        sa.Column("queue_id", GUID(), nullable=True),
        sa.Column("job_id", GUID(), nullable=False),
        sa.Column("event", sa.String(length=50), nullable=False),
        sa.Column("status", queue_status, nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("match_score", sa.Float(), nullable=True),
        sa.Column("ats_score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["queue_id"], ["auto_apply_queue.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_auto_apply_history_user_id", "auto_apply_history", ["user_id"])
    op.create_index("ix_auto_apply_history_job_id", "auto_apply_history", ["job_id"])
    op.create_index("ix_auto_apply_history_queue_id", "auto_apply_history", ["queue_id"])
    op.create_index("ix_auto_apply_history_created_at", "auto_apply_history", ["created_at"])


def downgrade() -> None:
    op.drop_table("auto_apply_history")
    op.drop_table("auto_apply_queue")
    op.drop_table("auto_apply_settings")
    queue_status.drop(op.get_bind(), checkfirst=True)
