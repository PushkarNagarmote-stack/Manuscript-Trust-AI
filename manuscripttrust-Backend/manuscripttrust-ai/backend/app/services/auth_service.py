"""Authentication & user service (TICKET-001/002).

Implements user registration, login, refresh token rotation, logout,
email verification placeholder, and token issuance.
"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_expiry_from_payload,
)
from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    TokenExpiredError,
    TokenInvalidError,
)
from app.core.security import (
    blacklist_token,
    hash_password,
    verify_password,
)
from app.models.enums import AuditAction, AuditStatus, TokenType, UserRole, UserStatus
from app.models.token import RefreshToken
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginResponse, TokenPair
from app.schemas.user import UserCreate, UserRead
from app.utils.logging import get_logger

logger = get_logger(__name__)


class AuthService:
    """Business logic for authentication and user management."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize the service with repositories."""
        self.db = db
        self.users = UserRepository(db)
        self.tokens = TokenRepository(db)
        self.audit = AuditRepository(db)

    # ------------------------------------------------------------------
    # Registration (TICKET-001)
    # ------------------------------------------------------------------

    async def register(
        self,
        data: UserCreate,
        *,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, bool]:
        """Register a new user.

        Args:
            data: The registration payload.
            ip_address: Client IP for audit.
            user_agent: Client user agent for audit.

        Returns:
            A tuple of (created_user, email_verification_required).

        Raises:
            ConflictError: If the email is already registered.
        """
        email = data.email.lower().strip()
        if await self.users.email_exists(email):
            await self.audit.record(
                action=AuditAction.REGISTRATION_FAILED,
                status=AuditStatus.FAILURE,
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"email": email, "reason": "duplicate_email"},
            )
            await self.db.commit()
            raise ConflictError(
                "A user with this email already exists",
                error_code="EMAIL_ALREADY_REGISTERED",
                details={"email": email},
            )

        password_hash = hash_password(data.password)

        # Email verification placeholder
        verification_token: Optional[str] = None
        verification_expiry: Optional[datetime] = None
        if settings.EMAIL_VERIFICATION_REQUIRED:
            verification_token = uuid.uuid4().hex
            verification_expiry = datetime.now(timezone.utc) + timedelta(
                hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS
            )

        user = await self.users.create(
            {
                "email": email,
                "password_hash": password_hash,
                "full_name": data.full_name.strip(),
                "role": UserRole.VIEWER,
                "status": UserStatus.ACTIVE,
                "is_active": True,
                "is_email_verified": not settings.EMAIL_VERIFICATION_REQUIRED,
                "email_verification_token": verification_token,
                "email_verification_expires_at": verification_expiry,
            }
        )
        await self.db.commit()
        await self.db.refresh(user)

        await self.audit.record(
            action=AuditAction.REGISTRATION,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="user",
            resource_id=str(user.id),
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await self.db.commit()

        logger.info("New user registered: {}", user.email)
        return user, settings.EMAIL_VERIFICATION_REQUIRED

    # ------------------------------------------------------------------
    # Authentication (TICKET-002)
    # ------------------------------------------------------------------

    async def authenticate(
        self,
        username: str,
        password: str,
        *,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> TokenPair:
        """Authenticate a user via OAuth2 password flow.

        Args:
            username: Email or username.
            password: The plaintext password.
            ip_address: Client IP for audit.
            user_agent: Client user agent.

        Returns:
            A TokenPair with access and refresh tokens.

        Raises:
            AuthenticationError: If credentials are invalid or user is inactive.
        """
        email = username.lower().strip()
        user = await self.users.get_by_email(email)

        if user is None or not verify_password(password, user.password_hash):
            await self.audit.record(
                action=AuditAction.LOGIN_FAILED,
                status=AuditStatus.FAILURE,
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"email": email, "reason": "invalid_credentials"},
            )
            await self.db.commit()
            raise AuthenticationError(
                "Incorrect email or password",
                error_code="INVALID_CREDENTIALS",
            )

        if user.status != UserStatus.ACTIVE or not user.is_active:
            await self.audit.record(
                action=AuditAction.LOGIN_FAILED,
                status=AuditStatus.FAILURE,
                user_id=user.id,
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"reason": f"user_status={user.status.value}"},
            )
            await self.db.commit()
            raise AuthenticationError(
                "This account is not active",
                error_code="ACCOUNT_INACTIVE",
            )

        if settings.EMAIL_VERIFICATION_REQUIRED and not user.is_email_verified:
            raise AuthenticationError(
                "Please verify your email before signing in",
                error_code="EMAIL_NOT_VERIFIED",
            )

        # Update last login
        await self.users.update_last_login(user.id)
        await self.db.commit()

        # Issue token pair
        pair = await self._issue_token_pair(
            user,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        await self.audit.record(
            action=AuditAction.LOGIN,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            resource_type="user",
            resource_id=str(user.id),
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await self.db.commit()

        logger.info("User logged in: {}", user.email)
        return pair

    async def _issue_token_pair(
        self,
        user: User,
        *,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> TokenPair:
        """Issue a new access + refresh token pair and persist the refresh token.

        Args:
            user: The authenticated user.
            ip_address: Client IP.
            user_agent: Client user agent.

        Returns:
            A TokenPair.
        """
        access_token, _, access_expires = create_access_token(user)
        refresh_token, refresh_jti, refresh_expires = create_refresh_token(user)

        # Hash the refresh token for storage
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()

        await self.tokens.create(
            {
                "user_id": user.id,
                "token_hash": token_hash,
                "jti": refresh_jti,
                "token_type": TokenType.REFRESH,
                "is_revoked": False,
                "is_used": False,
                "expires_at": refresh_expires,
                "ip_address": ip_address,
                "user_agent": user_agent,
            }
        )
        await self.db.commit()

        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            expires_at=refresh_expires,
        )

    async def refresh(
        self,
        refresh_token: str,
        *,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> TokenPair:
        """Rotate a refresh token and issue a new token pair.

        Args:
            refresh_token: The current refresh token.
            ip_address: Client IP.
            user_agent: Client user agent.

        Returns:
            A new TokenPair with rotated refresh token.

        Raises:
            TokenInvalidError: If the refresh token is invalid/revoked/used.
            TokenExpiredError: If the refresh token has expired.
        """
        # Decode & validate
        payload = decode_token(refresh_token, TokenType.REFRESH)
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        stored = await self.tokens.get_by_token_hash(token_hash)

        if stored is None:
            raise TokenInvalidError("Refresh token not found", error_code="TOKEN_NOT_FOUND")

        if stored.is_revoked or stored.is_used:
            raise TokenInvalidError(
                "Refresh token has been revoked or used",
                error_code="TOKEN_REVOKED",
            )

        expiry = get_expiry_from_payload(payload)
        if datetime.now(timezone.utc) > expiry:
            raise TokenExpiredError("Refresh token has expired")

        user = await self.users.get(stored.user_id)
        if user is None or user.status != UserStatus.ACTIVE:
            raise AuthenticationError("User account is not active")

        # Issue new pair
        new_pair = await self._issue_token_pair(
            user,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        # Rotate: mark old as used/revoked and link replacement
        new_refresh_hash = hashlib.sha256(
            new_pair.refresh_token.encode()
        ).hexdigest()
        new_stored = await self.tokens.get_by_token_hash(new_refresh_hash)
        if new_stored is not None:
            await self.tokens.rotate(stored, new_stored)
            await self.db.commit()

        return new_pair

    async def logout(
        self,
        user: User,
        refresh_token: Optional[str],
        *,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> None:
        """Log out a user by revoking the refresh token and blacklisting it.

        Args:
            user: The authenticated user.
            refresh_token: The refresh token to revoke.
            ip_address: Client IP.
            user_agent: Client user agent.
        """
        if refresh_token:
            token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
            stored = await self.tokens.get_by_token_hash(token_hash)
            if stored is not None:
                await self.tokens.revoke(stored.id)
                # Blacklist for its remaining lifetime
                blacklist_token(stored.jti, stored.expires_at)

        await self.audit.record(
            action=AuditAction.LOGOUT,
            status=AuditStatus.SUCCESS,
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await self.db.commit()

    async def logout_all(self, user: User) -> int:
        """Revoke all active refresh tokens for a user.

        Args:
            user: The user.

        Returns:
            The number of revoked tokens.
        """
        active = await self.tokens.list_active_for_user(user.id)
        for token in active:
            blacklist_token(token.jti, token.expires_at)
        revoked = await self.tokens.revoke_for_user(user.id)
        await self.db.commit()
        return revoked

    # ------------------------------------------------------------------
    # Verification (placeholder)
    # ------------------------------------------------------------------

    async def verify_email(self, token: str) -> User:
        """Verify a user's email using a token (placeholder).

        Args:
            token: The verification token.

        Returns:
            The verified user.

        Raises:
            NotFoundError: If the token is invalid.
            TokenExpiredError: If the token has expired.
        """
        user = await self.users.get_by_email_verification_token(token)
        if user is None:
            raise NotFoundError("Invalid verification token", error_code="INVALID_TOKEN")

        if user.email_verification_expires_at and datetime.now(
            timezone.utc
        ) > user.email_verification_expires_at:
            raise TokenExpiredError("Verification token has expired")

        await self.users.update(
            user.id,
            {
                "is_email_verified": True,
                "email_verification_token": None,
                "email_verification_expires_at": None,
            },
        )
        await self.db.commit()
        return user

    # ------------------------------------------------------------------
    # Password management
    # ------------------------------------------------------------------

    async def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        """Change a user's password.

        Args:
            user: The user.
            current_password: The current password.
            new_password: The new password.

        Raises:
            AuthenticationError: If the current password is incorrect.
        """
        if not verify_password(current_password, user.password_hash):
            raise AuthenticationError(
                "Current password is incorrect", error_code="INVALID_CURRENT_PASSWORD"
            )
        new_hash = hash_password(new_password)
        await self.users.update(user.id, {"password_hash": new_hash})
        await self.tokens.revoke_for_user(user.id)
        await self.db.commit()

    # ------------------------------------------------------------------
    # User queries
    # ------------------------------------------------------------------

    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        """Fetch a user by ID.

        Args:
            user_id: The user UUID.

        Returns:
            The user.

        Raises:
            NotFoundError: If the user does not exist.
        """
        user = await self.users.get(user_id)
        if user is None:
            raise NotFoundError("User not found", error_code="USER_NOT_FOUND")
        return user

    async def update_profile(
        self,
        user: User,
        *,
        full_name: Optional[str] = None,
    ) -> User:
        """Update a user's profile.

        Args:
            user: The user.
            full_name: Optional new full name.

        Returns:
            The updated user.
        """
        updates: dict = {}
        if full_name is not None:
            updates["full_name"] = full_name.strip()
        if updates:
            await self.users.update(user.id, updates)
            await self.db.commit()
            await self.db.refresh(user)
        return user
