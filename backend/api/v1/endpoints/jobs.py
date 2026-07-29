import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from core.exceptions import NotFoundException
from core.logging import get_logger
from models.user import User
from repositories.job_repository import JobRepository
from schemas.job import JobCreate, JobRead

from services.jsearch_service import JSearchService

router = APIRouter(prefix="/jobs", tags=["Jobs"])
logger = get_logger(__name__)


# ==========================================
# Search Jobs (Database)
# ==========================================
@router.get("", response_model=list[JobRead])
async def search_jobs(
    query: str | None = Query(default=None),
    location: str | None = Query(default=None),
    is_remote: bool | None = Query(default=None),
    salary_min: float | None = Query(default=None),
    salary_max: float | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await JobRepository(db).search(
        query=query,
        location=location,
        is_remote=is_remote,
        salary_min=salary_min,
        salary_max=salary_max,
        offset=offset,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
    )


# ==========================================
# JSearch API Sync
# ==========================================
@router.post("/sync")
async def sync_jobs(
    query: str = "Python Developer in Chennai",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Sync jobs from JSearch API to database, preventing duplicates."""
    from models.job import Job

    logger.info(f"Job sync started with query: {query}")

    try:
        # Fetch jobs from JSearch API
        response = await JSearchService.fetch_jobs(query=query)
        jobs_data = response.get("data", [])
        
        fetched_count = len(jobs_data)
        inserted_count = 0
        skipped_count = 0
        jobs_to_insert = []

        job_repo = JobRepository(db)

        for job_data in jobs_data:
            # Parse job data into Job model format
            parsed_job = JSearchService.parse_job_data(job_data)
            
            # Check for duplicates
            existing = await job_repo.find_duplicate(
                title=parsed_job["title"],
                company=parsed_job["company"],
                location=parsed_job["location"],
                source_url=parsed_job["source_url"],
            )
            
            if existing:
                skipped_count += 1
                logger.debug(f"Skipping duplicate job: {parsed_job['title']} at {parsed_job['company']}")
            else:
                # Create Job instance for bulk insert
                job = Job(**parsed_job)
                jobs_to_insert.append(job)
                inserted_count += 1

        # Bulk insert new jobs
        if jobs_to_insert:
            await job_repo.bulk_create(jobs_to_insert)
            logger.info(f"Inserted {inserted_count} new jobs")

        return {
            "success": True,
            "fetched": fetched_count,
            "inserted": inserted_count,
            "skipped": skipped_count,
            "message": f"Synced {inserted_count} new jobs, skipped {skipped_count} duplicates.",
        }

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return {
            "success": False,
            "error": str(e),
        }
    except Exception as e:
        logger.error(f"Job sync failed: {e}")
        return {
            "success": False,
            "error": str(e),
        }


# ==========================================
# Create Job
# ==========================================
@router.post("", response_model=JobRead, status_code=status.HTTP_201_CREATED)
async def create_job(
    payload: JobCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    from models.job import Job

    job = Job(**payload.model_dump())
    return await JobRepository(db).create(job)


# ==========================================
# Get Job by ID
# IMPORTANT: Keep this LAST
# ==========================================
@router.get("/{job_id}", response_model=JobRead)
async def get_job(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    job = await JobRepository(db).get_by_id(job_id)
    if job is None:
        raise NotFoundException("Job not found.")
    return job