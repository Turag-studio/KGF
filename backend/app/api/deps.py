from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User, UserRole

bearer_scheme = HTTPBearer(auto_error=False)


def unauthorized(message: str = "Not authenticated", code: str = "UNAUTHENTICATED") -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail={"success": False, "message": message, "code": code})


def forbidden(message: str = "Not permitted for this role", code: str = "FORBIDDEN") -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail={"success": False, "message": message, "code": code})


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise unauthorized()
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise unauthorized("Invalid or expired token", "INVALID_TOKEN") from exc

    user = db.get(User, payload.get("sub"))
    if user is None or not user.is_active:
        raise unauthorized("User not found or inactive", "INVALID_TOKEN")
    return user


def require_roles(*roles: UserRole):
    def _guard(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise forbidden()
        return user

    return _guard


require_owner = require_roles(UserRole.owner)
require_owner_or_inventory = require_roles(UserRole.owner, UserRole.inventory_manager)
require_owner_or_packing = require_roles(UserRole.owner, UserRole.packing_team)
