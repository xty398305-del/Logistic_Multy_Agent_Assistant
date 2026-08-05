"""JWT signature and claim verification."""

from __future__ import annotations

import jwt
from jwt import InvalidTokenError

from logistics_agent.auth.models import CurrentUser
from logistics_agent.config import settings


class AuthenticationError(Exception):
    """Raised when an access token cannot establish a trusted identity."""


def decode_access_token(token: str) -> CurrentUser:
    cfg = settings.auth
    key = cfg.secret if cfg.algorithm.startswith("HS") else cfg.public_key
    if not key:
        raise AuthenticationError("JWT verification key is not configured")

    try:
        payload = jwt.decode(
            token,
            key=key,
            algorithms=[cfg.algorithm],
            issuer=cfg.issuer,
            audience=cfg.audience,
            options={"require": ["sub", "exp", "iss", "aud"]},
        )
    except InvalidTokenError as exc:
        raise AuthenticationError("Invalid or expired access token") from exc

    tenant_id = payload.get("tenant_id")
    if not tenant_id:
        raise AuthenticationError("Token is missing tenant_id")

    return CurrentUser(
        user_id=str(payload["sub"]),
        tenant_id=str(tenant_id),
        roles=[str(value) for value in payload.get("roles", [])],
        permissions=[str(value) for value in payload.get("permissions", [])],
    )
