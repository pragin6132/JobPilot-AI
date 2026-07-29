from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from models.application import Application, ApplicationStatus
from models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/funnel")
async def application_funnel(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    stmt = (
        select(Application.status, func.count(Application.id))
        .where(Application.user_id == current_user.id)
        .group_by(Application.status)
    )
    result = await db.execute(stmt)
    counts = {status.value: 0 for status in ApplicationStatus}
    for status_value, count in result.all():
        counts[status_value.value] = count
    return {"funnel": counts, "total": sum(counts.values())}
