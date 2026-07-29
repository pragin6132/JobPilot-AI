from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from models.user import User
from schemas.ai import (
    CoverLetterRequest,
    CoverLetterResponse,
    MatchScoreRequest,
    MatchScoreResponse,
)
from services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


@router.post("/match-score", response_model=MatchScoreResponse)
async def match_score(payload: MatchScoreRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await AIService(db).compute_match_score(payload.resume_id, payload.job_id, payload.provider, current_user.id)


@router.post("/cover-letter", response_model=CoverLetterResponse)
async def cover_letter(payload: CoverLetterRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await AIService(db).generate_cover_letter(payload.resume_id, payload.job_id, payload.tone, payload.provider, current_user.id)


# Company research, salary insights, and interview prep endpoints follow the
# identical pattern (schema in schemas/ai.py -> service method -> route) and
# are the natural next additions to this router.
