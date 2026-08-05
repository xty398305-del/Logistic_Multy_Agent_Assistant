"""Data contracts for the deterministic task execution layer."""

from __future__ import annotations

import time
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING_CONFIRMATION = "pending_confirmation"
    EXECUTING = "executing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class StructuredTask(BaseModel):
    task_id: str
    domain: str
    action: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    user_id: str
    tenant_id: str
    session_id: str
    requires_confirmation: bool = False
    idempotency_key: Optional[str] = None
    created_at: float = Field(default_factory=time.time)


class TaskResult(BaseModel):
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
        return self.model_dump(mode="json", exclude_none=True)
