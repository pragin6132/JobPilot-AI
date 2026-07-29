import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.auto_apply import AutoApplyHistory, AutoApplyQueue, AutoApplySettings
from models.job import Job


class AutoApplyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_settings(self, user_id: uuid.UUID) -> AutoApplySettings | None:
        return (await self.db.execute(select(AutoApplySettings).where(AutoApplySettings.user_id == user_id))).scalar_one_or_none()

    async def list_queue(self, user_id: uuid.UUID):
        result = await self.db.execute(select(AutoApplyQueue, Job).join(Job, Job.id == AutoApplyQueue.job_id).where(AutoApplyQueue.user_id == user_id).order_by(AutoApplyQueue.queued_at.desc()))
        return result.all()

    async def list_history(self, user_id: uuid.UUID):
        result = await self.db.execute(select(AutoApplyHistory, Job).join(Job, Job.id == AutoApplyHistory.job_id).where(AutoApplyHistory.user_id == user_id).order_by(AutoApplyHistory.created_at.desc()))
        return result.all()

    async def get_queue_item(self, user_id: uuid.UUID, job_id: uuid.UUID) -> AutoApplyQueue | None:
        return (await self.db.execute(select(AutoApplyQueue).where(AutoApplyQueue.user_id == user_id, AutoApplyQueue.job_id == job_id))).scalar_one_or_none()
