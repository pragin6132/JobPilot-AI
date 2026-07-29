"""add applicant profile fields

Revision ID: add_applicant_profile_fields
Revises: update_auto_apply_executor_statuses
Create Date: 2026-07-28 14:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "add_applicant_profile_fields"
down_revision: Union[str, None] = "update_auto_apply_executor_statuses"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("phone", sa.String(length=50), nullable=True))
    op.add_column("users", sa.Column("linkedin_url", sa.String(length=500), nullable=True))
    op.add_column("users", sa.Column("portfolio_url", sa.String(length=500), nullable=True))
    op.add_column("users", sa.Column("current_company", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("current_location", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "current_location")
    op.drop_column("users", "current_company")
    op.drop_column("users", "portfolio_url")
    op.drop_column("users", "linkedin_url")
    op.drop_column("users", "phone")
