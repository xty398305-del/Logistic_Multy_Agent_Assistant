"""Thread-safe task repository for local development."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from logistics_agent.tasking.models import StructuredTask, TaskResult, TaskStatus
from logistics_agent.tasking.repositories.base import ClaimResult, TaskRepository


@dataclass
class StoredTask:
    task: StructuredTask
    expires_at: float
    status: TaskStatus = TaskStatus.PENDING_CONFIRMATION
    result: TaskResult | None = None


class MemoryTaskRepository(TaskRepository):
    def __init__(self):
        self._items: dict[str, StoredTask] = {}
        self._lock = threading.RLock()

    def save_pending(self, task: StructuredTask, ttl_seconds: int) -> None:
        with self._lock:
            self._items[task.task_id] = StoredTask(
                task=task,
                expires_at=time.time() + ttl_seconds,
            )

    def claim(self, task_id: str, user_id: str, session_id: str) -> ClaimResult:
        with self._lock:
            stored = self._items.get(task_id)
            if stored is None:
                return ClaimResult("not_found")
            if stored.task.user_id != user_id or stored.task.session_id != session_id:
                return ClaimResult("forbidden")
            if stored.expires_at < time.time() and stored.status == TaskStatus.PENDING_CONFIRMATION:
                stored.status = TaskStatus.EXPIRED
                return ClaimResult("expired", task=stored.task)
            if stored.result is not None:
                return ClaimResult("terminal", task=stored.task, result=stored.result)
            if stored.status == TaskStatus.EXECUTING:
                return ClaimResult("executing", task=stored.task)
            if stored.status != TaskStatus.PENDING_CONFIRMATION:
                return ClaimResult(stored.status.value, task=stored.task)
            stored.status = TaskStatus.EXECUTING
            return ClaimResult("claimed", task=stored.task)

    def cancel(self, task_id: str, user_id: str, session_id: str) -> ClaimResult:
        with self._lock:
            stored = self._items.get(task_id)
            if stored is None:
                return ClaimResult("not_found")
            if stored.task.user_id != user_id or stored.task.session_id != session_id:
                return ClaimResult("forbidden")
            if stored.result is not None:
                return ClaimResult("terminal", task=stored.task, result=stored.result)
            if stored.status != TaskStatus.PENDING_CONFIRMATION:
                return ClaimResult(stored.status.value, task=stored.task)
            stored.status = TaskStatus.CANCELLED
            return ClaimResult("cancelled", task=stored.task)

    def save_result(self, result: TaskResult, ttl_seconds: int) -> None:
        with self._lock:
            stored = self._items.get(result.task_id)
            if stored is None:
                return
            stored.result = result
            stored.status = result.status
            stored.expires_at = time.time() + ttl_seconds
