"""Data contracts for the deterministic task execution layer."""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Lifecycle states exposed to agents and API callers."""

    PENDING_CONFIRMATION = "pending_confirmation"
    EXECUTING = "executing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class StructuredTask(BaseModel):
    """A validated business command created before any side effect occurs."""

    task_id: str
    domain: str
    action: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    requires_confirmation: bool = False
    idempotency_key: Optional[str] = None


class TaskResult(BaseModel):
    """Stable result contract returned by the task gateway."""

    task_id: str
    domain: str
    action: str
    status: TaskStatus
    success: bool
    message: str
    data: Optional[Any] = None
    error_code: Optional[str] = None
    confirmation_required: bool = False
    confirmation_summary: Optional[str] = None

    def to_tool_result(self) -> dict:
        """Return a JSON-compatible dictionary that is easy for an LLM to read."""
        return self.model_dump(mode="json", exclude_none=True)
