"""add job search indexes

Revision ID: add_job_search_indexes
Revises: ec09b6b5bd51
Create Date: 2026-07-27 22:30:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "add_job_search_indexes"
down_revision: Union[str, None] = "ec09b6b5bd51"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _index_exists(connection, table_name: str, index_name: str) -> bool:
    query = sa.text("""
        SELECT COUNT(1)
        FROM INFORMATION_SCHEMA.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = :table
          AND INDEX_NAME = :index
    """)
    result = connection.execute(
        query,
        {"table": table_name, "index": index_name},
    ).scalar()

    return bool(result)


def _create_index_if_missing(name, table, columns):
    conn = op.get_bind()

    if not _index_exists(conn, table, name):
        op.create_index(name, table, columns, unique=False)


def upgrade():

    _create_index_if_missing("ix_jobs_location", "jobs", ["location"])
    _create_index_if_missing("ix_jobs_is_remote", "jobs", ["is_remote"])
    _create_index_if_missing("ix_jobs_salary_min", "jobs", ["salary_min"])
    _create_index_if_missing("ix_jobs_salary_max", "jobs", ["salary_max"])
    _create_index_if_missing("ix_jobs_created_at", "jobs", ["created_at"])
    _create_index_if_missing("ix_jobs_posted_at", "jobs", ["posted_at"])

    conn = op.get_bind()

    if not _index_exists(conn, "jobs", "ix_jobs_duplicate_check"):
        op.execute("""
        CREATE INDEX ix_jobs_duplicate_check
        ON jobs (
            title(100),
            company(100),
            location(100),
            source_url(100)
        )
        """)
def downgrade() -> None:
    conn = op.get_bind()

    indexes = [
        "ix_jobs_duplicate_check",
        "ix_jobs_posted_at",
        "ix_jobs_created_at",
        "ix_jobs_salary_max",
        "ix_jobs_salary_min",
        "ix_jobs_is_remote",
        "ix_jobs_location",
    ]

    for index in indexes:
        if _index_exists(conn, "jobs", index):
            op.drop_index(index, table_name="jobs")