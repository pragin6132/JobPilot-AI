from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from core.google_auth import verify_google_id_token
from models.user import User
from schemas.user import (
    GoogleLoginRequest,
    RefreshTokenRequest,
    TokenPair,
    UserLogin,
    UserProfileUpdate,
    UserRead,
    UserRegister,
)
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserRegister, db: AsyncSession = Depends(get_db)):
    user = await AuthService(db).register(payload)
    return user


@router.post("/login", response_model=TokenPair)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    _, tokens = await AuthService(db).login(payload)
    return tokens


@router.post("/token", response_model=TokenPair, include_in_schema=False)
async def oauth2_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """OAuth2 password-flow adapter used by Swagger's Authorize dialog."""
    _, tokens = await AuthService(db).login(
        UserLogin(email=form_data.username, password=form_data.password)
    )
    return tokens


@router.post("/refresh", response_model=TokenPair)
async def refresh(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    return await AuthService(db).refresh(payload.refresh_token)


@router.get("/me", response_model=UserRead)
async def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserRead)
async def update_me(
    payload: UserProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.post("/google", response_model=TokenPair)
async def google_login(payload: GoogleLoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Google Identity Services sign-in. The frontend obtains `id_token` client-side;
    we verify it against Google's public keys (see core/google_auth.py) before
    trusting any claim in it, then find-or-create the user and issue our own
    JWT pair exactly like the email/password flow.
    """
    claims = verify_google_id_token(payload.id_token)
    _, tokens = await AuthService(db).login_or_register_google(
        email=claims["email"],
        full_name=claims.get("name", claims["email"]),
        avatar_url=claims.get("picture"),
    )
    return tokens
