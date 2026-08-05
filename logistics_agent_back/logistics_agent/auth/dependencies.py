"""FastAPI dependencies that establish identity before Agent execution."""

from __future__ import annotations

from typing import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from logistics_agent.auth.jwt_service import AuthenticationError, decode_access_token
from logistics_agent.auth.models import CurrentUser
from logistics_agent.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> CurrentUser:
    if not settings.auth.enabled:
        return CurrentUser(
            user_id=settings.auth.dev_user_id,
            tenant_id=settings.auth.dev_tenant_id,
            roles=["developer"],
            permissions=["*"],
        )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer access token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return decode_access_token(credentials.credentials)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def require_permissions(*permissions: str) -> Callable:
    required = set(permissions)

    async def dependency(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not user.has_permissions(required):
            raise HTTPException(status_code=403, detail="Insufficient permission")
        return user

    return dependency
