import httpx
from datetime import datetime
from typing import Dict, Any

from config.settings import get_settings
from core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)

RAPIDAPI_KEY = settings.RAPIDAPI_KEY
RAPIDAPI_HOST = settings.RAPIDAPI_HOST


class JSearchService:
    BASE_URL = f"https://{RAPIDAPI_HOST}"

    @staticmethod
    async def fetch_jobs(
        query: str = "Python Developer in Chennai",
        page: int = 1,
        num_pages: int = 1,
    ) -> Dict[str, Any]:
        """Fetch jobs from RapidAPI JSearch service."""
        if not RAPIDAPI_KEY or not RAPIDAPI_HOST:
            logger.error("RAPIDAPI_KEY or RAPIDAPI_HOST not configured")
            raise ValueError("RapidAPI credentials not configured")

        url = f"{JSearchService.BASE_URL}/search"

        headers = {
            "x-rapidapi-key": RAPIDAPI_KEY,
            "x-rapidapi-host": RAPIDAPI_HOST,
        }

        params = {
            "query": query,
            "page": page,
            "num_pages": num_pages,
            "country": "india",
            "date_posted": "all",
            "language": "en",
        }

        logger.info(f"Fetching jobs from JSearch with query: {query}")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers=headers,
                params=params,
            )

            response.raise_for_status()
            return response.json()

    @staticmethod
    def parse_job_data(job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse JSearch API response into Job model format."""

        posted_at = None
        posted_at_str = job_data.get("job_posted_at_datetime_utc")

        if posted_at_str:
            try:
                posted_at = datetime.fromisoformat(
                    posted_at_str.replace("Z", "+00:00")
                )
            except Exception:
                posted_at = None

        required_skills = job_data.get("job_required_skills")

        if isinstance(required_skills, str):
            required_skills = [s.strip() for s in required_skills.split(",") if s.strip()]
        elif not required_skills:
            required_skills = None

        return {
            "title": job_data.get("job_title", ""),
            "company": job_data.get("employer_name", ""),
            "location": job_data.get("job_city", "") or job_data.get("job_country", ""),
            "is_remote": job_data.get("job_is_remote", False),
            "description": job_data.get("job_description", ""),
            "requirements": required_skills,
            "skills": required_skills,
            "salary_min": job_data.get("job_min_salary"),
            "salary_max": job_data.get("job_max_salary"),
            "currency": job_data.get("job_salary_currency", "USD"),
            "source": "jsearch",
            "source_url": job_data.get("job_apply_link"),
            "raw_metadata": {
                "job_id": job_data.get("job_id"),
                "job_employment_type": job_data.get("job_employment_type"),
                "job_posted_at_datetime_utc": posted_at_str,
            },
            "posted_at": posted_at,
        }