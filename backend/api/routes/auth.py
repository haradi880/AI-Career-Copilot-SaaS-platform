from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from database.session import get_db
from schemas.auth import LoginRequest, PasswordResetRequest, RegisterRequest, TokenResponse, UserResponse
from schemas.common import Message
from services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        _, _, tokens = AuthService(db).register(payload)
        return tokens
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        _, _, tokens = AuthService(db).login(payload.email, payload.password)
        return tokens
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc


@router.get("/me", response_model=UserResponse)
def me(ctx: AuthContext = Depends(get_current_context)) -> UserResponse:
    return UserResponse(
        id=ctx.user.id,
        email=ctx.user.email,
        full_name=ctx.user.full_name,
        organization_id=ctx.organization_id,
        role=ctx.role,
    )


@router.post("/password-reset", response_model=Message)
def password_reset(payload: PasswordResetRequest, db: Session = Depends(get_db)) -> Message:
    AuthService(db).create_password_reset(payload.email)
    return Message(message="If an account exists, a reset email will be sent.")

