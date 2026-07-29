"""add executor queue statuses

Revision ID: update_auto_apply_executor_statuses
Revises: add_auto_apply_engine
Create Date: 2026-07-28 13:00:00.000000
"""
from typing import Sequence, Union

from alembic import op

revision: str = "update_auto_apply_executor_statuses"
down_revision: Union[str, None] = "add_auto_apply_engine"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE auto_apply_queue MODIFY status ENUM('QUEUED','SKIPPED','PROCESSING','APPLIED','FAILED','PENDING','COMPLETED','MANUAL_REVIEW') NOT NULL")
    op.execute("UPDATE auto_apply_queue SET status = 'PENDING' WHERE status = 'QUEUED'")
    op.execute("UPDATE auto_apply_queue SET status = 'COMPLETED' WHERE status = 'APPLIED'")
    op.execute("ALTER TABLE auto_apply_queue MODIFY status ENUM('PENDING','SKIPPED','PROCESSING','COMPLETED','FAILED','MANUAL_REVIEW') NOT NULL")
    op.execute("ALTER TABLE auto_apply_history MODIFY status ENUM('QUEUED','SKIPPED','PROCESSING','APPLIED','FAILED','PENDING','COMPLETED','MANUAL_REVIEW') NOT NULL")
    op.execute("UPDATE auto_apply_history SET status = 'PENDING' WHERE status = 'QUEUED'")
    op.execute("UPDATE auto_apply_history SET status = 'COMPLETED' WHERE status = 'APPLIED'")
    op.execute("ALTER TABLE auto_apply_history MODIFY status ENUM('PENDING','SKIPPED','PROCESSING','COMPLETED','FAILED','MANUAL_REVIEW') NOT NULL")


def downgrade() -> None:
    op.execute("ALTER TABLE auto_apply_queue MODIFY status ENUM('QUEUED','SKIPPED','PROCESSING','APPLIED','FAILED') NOT NULL")
    op.execute("ALTER TABLE auto_apply_history MODIFY status ENUM('QUEUED','SKIPPED','PROCESSING','APPLIED','FAILED') NOT NULL")
