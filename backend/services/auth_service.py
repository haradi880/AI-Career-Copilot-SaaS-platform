import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.config import settings
from core.security import create_token, hash_password, verify_password
from models.domain import Membership, Organization, PasswordResetToken, RefreshToken, Role, User
from schemas.auth import RegisterRequest, TokenResponse
from utils.slug import slugify


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, payload: RegisterRequest) -> tuple[User, Membership, TokenResponse]:
        existing = self.db.scalar(select(User).where(User.email == payload.email.lower()))
        if existing:
            raise ValueError("Email is already registered")
        org = Organization(name=payload.organization_name, slug=self._unique_org_slug(payload.organization_name))
        user = User(
            email=payload.email.lower(),
            full_name=payload.full_name,
            password_hash=hash_password(payload.password),
        )
        self.db.add_all([org, user])
        self.db.flush()
        membership = Membership(user_id=user.id, organization_id=org.id, role=Role.owner)
        self.db.add(membership)
        tokens = self.issue_tokens(user, membership)
        self.db.commit()
        return user, membership, tokens

    def _unique_org_slug(self, name: str) -> str:
        base = slugify(name)
        candidate = base
        counter = 2
        while self.db.scalar(select(Organization).where(Organization.slug == candidate)):
            candidate = f"{base}-{counter}"
            counter += 1
        return candidate

    def login(self, email: str, password: str) -> tuple[User, Membership, TokenResponse]:
        user = self.db.scalar(select(User).where(User.email == email.lower(), User.deleted_at.is_(None)))
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("Invalid email or password")
        membership = self.db.scalar(select(Membership).where(Membership.user_id == user.id))
        if not membership:
            raise ValueError("User has no organization membership")
        tokens = self.issue_tokens(user, membership)
        self.db.commit()
        return user, membership, tokens

    def issue_tokens(self, user: User, membership: Membership) -> TokenResponse:
        access = create_token(
            user.id,
            settings.access_token_minutes,
            {"org": membership.organization_id, "role": membership.role.value},
        )
        refresh = secrets.token_urlsafe(48)
        token = RefreshToken(
            user_id=user.id,
            token_hash=hash_password(refresh),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_days),
        )
        self.db.add(token)
        return TokenResponse(access_token=access, refresh_token=refresh)

    def create_password_reset(self, email: str) -> None:
        user = self.db.scalar(select(User).where(User.email == email.lower()))
        if user:
            raw = secrets.token_urlsafe(32)
            self.db.add(
                PasswordResetToken(
                    user_id=user.id,
                    token_hash=hash_password(raw),
                    expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
                )
            )
            self.db.commit()
