from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import get_settings
from core.database import get_db
from core.logging import get_logger
from core.security import decode_token
from repositories.job_repository import JobRepository
from services.jsearch_service import JSearchService

settings = get_settings()
logger = get_logger(__name__)

router = APIRouter(prefix="/n8n", tags=["n8n"])


async def verify_n8n_api_key(x_n8n_api_key: str = Header(...)) -> None:
    """Verify n8n API key for webhook authentication."""
    if not settings.N8N_API_KEY:
        logger.warning("N8N_API_KEY not configured, rejecting webhook")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="n8n integration not configured"
        )
    if x_n8n_api_key != settings.N8N_API_KEY:
        logger.warning("Invalid n8n API key provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )


@router.get("/ping")
async def ping():
    """Health check endpoint for n8n connectivity."""
    return {
        "status": "success",
        "message": "JobPilot AI ↔ n8n connected successfully!"
    }


@router.post("/sync-jobs")
async def trigger_job_sync(
    query: str = "Python Developer",
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_n8n_api_key),
):
    """
    n8n webhook endpoint to trigger job synchronization.
    Called by n8n workflows on hourly schedule.
    """
    logger.info(f"n8n webhook triggered job sync with query: {query}")
    
    try:
        from models.job import Job
        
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
            logger.info(f"Inserted {inserted_count} new jobs via n8n webhook")

        return {
            "success": True,
            "fetched": fetched_count,
            "inserted": inserted_count,
            "skipped": skipped_count,
            "message": f"n8n sync completed: {inserted_count} new jobs, {skipped_count} duplicates skipped.",
        }

    except ValueError as e:
        logger.error(f"Configuration error in n8n sync: {e}")
        return {
            "success": False,
            "error": str(e),
        }
    except Exception as e:
        logger.error(f"n8n job sync failed: {e}")
        return {
            "success": False,
            "error": str(e),
        }