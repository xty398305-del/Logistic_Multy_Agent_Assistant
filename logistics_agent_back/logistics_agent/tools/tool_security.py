"""Shared identity and permission helpers for ADK tools."""

from __future__ import annotations

from dataclasses import dataclass

from google.adk.tools import ToolContext


@dataclass(frozen=True)
class ToolIdentity:
    user_id: str
    tenant_id: str
    session_id: str
    permissions: frozenset[str]


class ToolAuthorizationError(Exception):
    """Raised when an ADK tool lacks a trusted identity or permission."""


def get_tool_identity(tool_context: ToolContext) -> ToolIdentity:
    """Read server-injected identity from the current ADK session state."""
    state = tool_context.state
    identity = ToolIdentity(
        user_id=str(state.get("auth_user_id", "")),
        tenant_id=str(state.get("auth_tenant_id", "")),
        session_id=str(state.get("auth_session_id", "")),
        permissions=frozenset(str(value) for value in state.get("auth_permissions", [])),
    )
    if not identity.user_id or not identity.tenant_id or not identity.session_id:
        raise ToolAuthorizationError("Authenticated user, tenant, and session are required")
    return identity


def require_tool_permission(identity: ToolIdentity, permission: str) -> None:
    if "*" not in identity.permissions and permission not in identity.permissions:
        raise ToolAuthorizationError(f"Permission required: {permission}")


def authorization_error_result(exc: ToolAuthorizationError) -> dict:
    return {
        "status": "failed",
        "success": False,
        "message": str(exc),
        "error_code": "TASK_FORBIDDEN",
    }
