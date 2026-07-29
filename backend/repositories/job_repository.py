from sqlalchemy import and_, case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.job import Job
from repositories.base_repository import BaseRepository


class JobRepository(BaseRepository[Job]):
    def __init__(self, db: AsyncSession):
        super().__init__(Job, db)

    async def search(
        self,
        query: str | None = None,
        location: str | None = None,
        is_remote: bool | None = None,
        salary_min: float | None = None,
        salary_max: float | None = None,
        offset: int = 0,
        limit: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ):
        """Search jobs with advanced filtering and sorting."""

        stmt = select(Job)

        # DEBUG
        print("=" * 60)
        print("QUERY    =", repr(query))
        print("LOCATION =", repr(location))
        print("=" * 60)

        # Text Search
        if query:
            query = query.strip()
            like = f"%{query}%"

            stmt = stmt.where(
                or_(
                    Job.title.ilike(like),
                    Job.company.ilike(like),
                    Job.description.ilike(like),
                )
            )

        # Location Filter
        if location:
            location = location.strip()
            stmt = stmt.where(
                Job.location.ilike(f"%{location}%")
            )

        # Remote Filter
        if is_remote is not None:
            stmt = stmt.where(Job.is_remote == is_remote)

        # Salary Filter
        if salary_min is not None:
            stmt = stmt.where(Job.salary_min >= salary_min)

        if salary_max is not None:
            stmt = stmt.where(Job.salary_max <= salary_max)

        # Sorting
        sort_column = getattr(Job, sort_by, Job.created_at)

        if sort_by == "salary":
            sort_column = case(
                (Job.salary_min.is_(None), 0),
                else_=Job.salary_min,
            )

        if sort_order.lower() == "desc":
            stmt = stmt.order_by(sort_column.desc())
        else:
            stmt = stmt.order_by(sort_column.asc())

        stmt = stmt.offset(offset).limit(limit)

        print(stmt)

        result = await self.db.execute(stmt)
        jobs = result.scalars().all()

        print(f"FOUND {len(jobs)} JOBS")

        for job in jobs:
            print(job.title, "|", job.location)

        return jobs

    async def find_duplicate(
        self,
        title: str,
        company: str,
        location: str | None,
        source_url: str | None,
    ) -> Job | None:
        stmt = select(Job).where(
            and_(
                Job.title == title,
                Job.company == company,
                Job.location == location,
                Job.source_url == source_url,
            )
        )

        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def bulk_create(self, jobs: list[Job]) -> list[Job]:
        self.db.add_all(jobs)
        await self.db.commit()

        for job in jobs:
            await self.db.refresh(job)

        return jobs