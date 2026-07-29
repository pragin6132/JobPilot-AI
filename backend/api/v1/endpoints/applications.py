import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from core.exceptions import ForbiddenException, NotFoundException
from models.application import Application
from models.user import User
from repositories.application_repository import ApplicationRepository
from schemas.application import ApplicationCreate, ApplicationRead, ApplicationUpdate

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.get("", response_model=list[ApplicationRead])
async def list_applications(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await ApplicationRepository(db).list_for_user(current_user.id, offset, limit)


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = Application(user_id=current_user.id, **payload.model_dump())
    return await ApplicationRepository(db).create(application)


@router.patch("/{application_id}", response_model=ApplicationRead)
async def update_application(
    application_id: uuid.UUID,
    payload: ApplicationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    repo = ApplicationRepository(db)
    application = await repo.get_by_id(application_id)
    if application is None:
        raise NotFoundException("Application not found.")
    if application.user_id != current_user.id:
        raise ForbiddenException("You do not own this application.")

    updates = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    return await repo.update(application, updates)


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_application(
    application_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    repo = ApplicationRepository(db)
    application = await repo.get_by_id(application_id)
    if application is None:
        raise NotFoundException("Application not found.")
    if application.user_id != current_user.id:
        raise ForbiddenException("You do not own this application.")
    await repo.delete(application)
