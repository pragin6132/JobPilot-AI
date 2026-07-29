from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import AlreadyExistsException, UnauthorizedException
from core.security import create_token_pair, decode_token, hash_password, verify_password
from models.user import User
from repositories.user_repository import UserRepository
from schemas.user import TokenPair, UserLogin, UserRegister


class AuthService:
    """Encapsulates auth business rules. Endpoints call this, never the repo directly."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)

    async def register(self, payload: UserRegister) -> User:
        if await self.users.email_exists(payload.email):
            raise AlreadyExistsException("An account with this email already exists.")

        user = User(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            auth_provider="email",
        )
        return await self.users.create(user)

    async def login(self, payload: UserLogin) -> tuple[User, TokenPair]:
        user = await self.users.get_by_email(payload.email)
        if user is None or user.hashed_password is None:
            raise UnauthorizedException("Invalid email or password.")
        if not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password.")

        tokens = create_token_pair(str(user.id))
        return user, TokenPair(**tokens)

    async def refresh(self, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token)
        if payload is None or payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid or expired refresh token.")

        user = await self.users.get_by_id(payload["sub"])
        if user is None or not user.is_active:
            raise UnauthorizedException("Invalid or expired refresh token.")

        return TokenPair(**create_token_pair(str(user.id)))

    async def login_or_register_google(self, email: str, full_name: str, avatar_url: str | None) -> tuple[User, TokenPair]:
        """
        Google OAuth callback path: verifying the Google id_token itself happens
        in the endpoint/middleware layer (via google-auth) before this is called —
        this method only handles the resulting find-or-create + token issuance.
        """
        user = await self.users.get_by_email(email)
        if user is None:
            user = await self.users.create(
                User(email=email, full_name=full_name, avatar_url=avatar_url, auth_provider="google", is_verified=True)
            )
        tokens = create_token_pair(str(user.id))
        return user, TokenPair(**tokens)
