"""Storage contract for pending and completed structured tasks."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from logistics_agent.tasking.models import StructuredTask, TaskResult


class TaskRepositoryError(Exception):
    """Raised when task state cannot be safely read or updated."""


@dataclass
class ClaimResult:
    code: str
    task: Optional[StructuredTask] = None
    result: Optional[TaskResult] = None


class TaskRepository(ABC):
    @abstractmethod
    def save_pending(self, task: StructuredTask, ttl_seconds: int) -> None: ...

    @abstractmethod
    def claim(self, task_id: str, user_id: str, session_id: str) -> ClaimResult: ...

    @abstractmethod
    def cancel(self, task_id: str, user_id: str, session_id: str) -> ClaimResult: ...

    @abstractmethod
    def save_result(self, result: TaskResult, ttl_seconds: int) -> None: ...
