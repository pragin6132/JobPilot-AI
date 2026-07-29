from fastapi import APIRouter

from api.v1.endpoints import (
    ai_assistant,
    analytics,
    auto_apply,
    applications,
    auth,
    jobs,
    resumes,
    n8n,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(jobs.router)
api_router.include_router(applications.router)
api_router.include_router(resumes.router)
api_router.include_router(ai_assistant.router)
api_router.include_router(analytics.router)
api_router.include_router(auto_apply.router)
api_router.include_router(n8n.router)
