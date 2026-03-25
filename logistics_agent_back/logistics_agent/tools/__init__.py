"""Tool utilities — shared helpers for all tool modules.

Provides auth injection, error wrapping, and mock/real API switching.
"""

from __future__ import annotations

import json
from typing import Any, Callable, Dict

from logistics_agent.config import settings
from logistics_agent.mock import mock_client


def _wrap_result(api_response: dict) -> dict:
    """Convert a T6 API-style response into a standardised tool result dict."""
    code = str(api_response.get("code", "-1"))
    if code == "0":
        return {
            "success": True,
            "message": api_response.get("msg", "success"),
            "data": api_response.get("data"),
        }
    return {
        "success": False,
        "message": api_response.get("msg", "Unknown error"),
        "error_code": code,
        "data": api_response.get("data"),
    }


def call_mock(fn: Callable[..., dict], *args: Any, **kwargs: Any) -> dict:
    """Call a mock_client function and wrap the result."""
    try:
        raw = fn(*args, **kwargs)
        return _wrap_result(raw)
    except Exception as exc:
        return {"success": False, "message": f"Mock call failed: {exc}", "error_code": "MOCK_ERROR"}


def get_auth_payload() -> Dict[str, str]:
    """Return the auth dict to inject into real API request bodies."""
    return {"code": settings.t6.code, "token": settings.t6.token}
