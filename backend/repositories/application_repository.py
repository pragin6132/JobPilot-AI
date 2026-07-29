import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.application import Application
from repositories.base_repository import BaseRepository


class ApplicationRepository(BaseRepository[Application]):
    def __init__(self, db: AsyncSession):
        super().__init__(Application, db)

    async def list_for_user(self, user_id: uuid.UUID, offset: int = 0, limit: int = 50):
        stmt = (
            select(Application)
            .where(Application.user_id == user_id)
            .offset(offset)
            .limit(limit)
            .order_by(Application.updated_at.desc())
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()
