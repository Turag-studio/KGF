from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, unauthorized
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
    refresh_token_expiry,
    verify_password,
)
from app.db.session import get_db
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    RefreshRequest,
    RefreshResponse,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _issue_refresh_token(db: Session, user_id: str) -> str:
    token = generate_refresh_token()
    record = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(token),
        expires_at=refresh_token_expiry(),
    )
    db.add(record)
    db.commit()
    return token


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"success": False, "message": "Invalid email or password", "code": "INVALID_CREDENTIALS"},
        )

    access_token = create_access_token(user_id=user.id, business_id=user.business_id, role=user.role.value)
    refresh_token = _issue_refresh_token(db, user.id)
    return LoginResponse(access_token=access_token, refresh_token=refresh_token, user=UserOut.model_validate(user))


@router.post("/refresh", response_model=RefreshResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> RefreshResponse:
    token_hash = hash_refresh_token(payload.refresh_token)
    record = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    if record is None or record.revoked or record.expires_at < datetime.utcnow():
        raise unauthorized("Refresh token invalid or expired", "INVALID_REFRESH_TOKEN")

    user = db.get(User, record.user_id)
    if user is None or not user.is_active:
        raise unauthorized("User not found or inactive", "INVALID_REFRESH_TOKEN")

    access_token = create_access_token(user_id=user.id, business_id=user.business_id, role=user.role.value)
    return RefreshResponse(access_token=access_token)


@router.post("/logout")
def logout(payload: LogoutRequest, db: Session = Depends(get_db)) -> dict:
    token_hash = hash_refresh_token(payload.refresh_token)
    record = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    if record is not None:
        record.revoked = True
        db.commit()
    return {"success": True}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(user)
