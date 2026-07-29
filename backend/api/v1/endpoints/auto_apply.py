from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from models.user import User
from repositories.auto_apply_repository import AutoApplyRepository
from schemas.auto_apply import AutoApplyEvaluationResult, AutoApplyExecutionResult, AutoApplyHistoryRead, AutoApplyQueueRead, AutoApplySettingsRead, AutoApplySettingsUpdate
from services.auto_apply_service import AutoApplyService
from services.playwright.executor import PlaywrightAutoApplyExecutor

router = APIRouter(prefix="/auto-apply", tags=["Auto Apply"])


@router.get("/settings", response_model=AutoApplySettingsRead)
async def get_settings(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await AutoApplyService(db).get_or_create_settings(user.id)


@router.put("/settings", response_model=AutoApplySettingsRead)
async def update_settings(payload: AutoApplySettingsUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await AutoApplyService(db).update_settings(user.id, payload)


@router.post("/enable", response_model=AutoApplySettingsRead)
async def enable(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await AutoApplyService(db).set_enabled(user.id, True)


@router.post("/disable", response_model=AutoApplySettingsRead)
async def disable(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await AutoApplyService(db).set_enabled(user.id, False)


@router.post("/evaluate", response_model=AutoApplyEvaluationResult)
async def evaluate(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await AutoApplyService(db).evaluate(user.id)


@router.post("/execute", response_model=AutoApplyExecutionResult)
async def execute(
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Validate pending source pages only; this endpoint never submits an application."""
    return await PlaywrightAutoApplyExecutor(db).execute_pending(user.id, limit)


@router.get("/queue", response_model=list[AutoApplyQueueRead])
async def queue(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    rows = await AutoApplyRepository(db).list_queue(user.id)
    return [AutoApplyQueueRead(id=item.id, job_id=job.id, job_title=job.title, company=job.company, source_url=job.source_url, status=item.status, match_score=item.match_score, ats_score=item.ats_score, skip_reason=item.skip_reason, queued_at=item.queued_at, processed_at=item.processed_at) for item, job in rows]


@router.get("/history", response_model=list[AutoApplyHistoryRead])
async def history(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    rows = await AutoApplyRepository(db).list_history(user.id)
    return [AutoApplyHistoryRead(id=item.id, job_id=job.id, job_title=job.title, company=job.company, event=item.event, status=item.status, reason=item.reason, match_score=item.match_score, ats_score=item.ats_score, created_at=item.created_at) for item, job in rows]
