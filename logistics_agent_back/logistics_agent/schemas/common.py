"""Common / shared Pydantic models for the T6 logistics API."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# API Authentication
# ---------------------------------------------------------------------------

class AuthPayload(BaseModel):
    """Authentication fields present in every T6 API request body."""

    code: str = Field(..., description="Customer code, e.g. 'KJHB'")
    token: str = Field(..., description="API access token (UUID)")


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------

class PaginationParams(BaseModel):
    """Pagination parameters for list endpoints."""

    page: int = Field(1, ge=1, description="Page number (1-based)")
    page_size: int = Field(20, ge=1, le=200, description="Items per page")


# ---------------------------------------------------------------------------
# Generic API Response
# ---------------------------------------------------------------------------

class ApiResponse(BaseModel):
    """Envelope returned by every T6 API endpoint.

    * code == "0" means success; anything else is an error.
    """

    code: str = Field(..., description="'0' for success, other values indicate failure")
    msg: str = Field("", description="Human-readable message")
    data: Optional[Any] = Field(None, description="Response payload (varies by endpoint)")


class ToolResult(BaseModel):
    """Standardised result returned by every tool function to the agent."""

    success: bool
    message: str = ""
    data: Optional[Any] = None
    error_code: Optional[str] = None
