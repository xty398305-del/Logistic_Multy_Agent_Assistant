"""Whitelist-based deterministic executor for structured business tasks."""

from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass
from typing import Any, Callable, Dict, Mapping, Optional

from logistics_agent.tasking.models import StructuredTask, TaskResult, TaskStatus

TaskHandler = Callable[[Mapping[str, Any]], dict]
TaskValidator = Callable[[Mapping[str, Any]], Dict[str, Any]]
TaskSummarizer = Callable[[Mapping[str, Any]], str]


@dataclass(frozen=True)
class TaskDefinition:
    """Server-owned execution policy for one allowed business action."""

    handler: TaskHandler
    validator: TaskValidator
    requires_confirmation: bool = False
    summarizer: Optional[TaskSummarizer] = None


@dataclass
class PendingTask:
    """A task waiting for explicit user confirmation."""

    task: StructuredTask
    created_at: float


class DeterministicTaskExecutor:
    """Validate, authorize by whitelist, confirm, and execute business tasks."""

    def __init__(self, pending_ttl_seconds: int = 900):
        self.pending_ttl_seconds = pending_ttl_seconds
        self._definitions: Dict[tuple[str, str], TaskDefinition] = {}
        self._pending: Dict[str, PendingTask] = {}
        self._completed: Dict[str, TaskResult] = {}
        self._lock = threading.RLock()

    def register(
        self,
        *,
        domain: str,
        action: str,
        handler: TaskHandler,
        validator: TaskValidator,
        requires_confirmation: bool = False,
        summarizer: Optional[TaskSummarizer] = None,
    ) -> None:
        """Register one action in the server-owned execution whitelist."""
        key = (domain, action)
        definition = TaskDefinition(
            handler=handler,
            validator=validator,
            requires_confirmation=requires_confirmation,
            summarizer=summarizer,
        )
        with self._lock:
            existing = self._definitions.get(key)
            if existing and existing != definition:
                raise ValueError(f"Task action already registered: {domain}.{action}")
            self._definitions[key] = definition

    def submit(
        self,
        *,
        domain: str,
        action: str,
        parameters: Mapping[str, Any],
        idempotency_key: Optional[str] = None,
    ) -> dict:
        """Validate a task, then execute it or hold it for confirmation."""
        definition = self._definitions.get((domain, action))
        if definition is None:
            return self._error(
                task_id=str(uuid.uuid4()),
                domain=domain,
                action=action,
                message=f"Unsupported task action: {domain}.{action}",
                error_code="TASK_NOT_ALLOWED",
            ).to_tool_result()

        try:
            validated = definition.validator(parameters)
        except Exception as exc:
            return self._error(
                task_id=str(uuid.uuid4()),
                domain=domain,
                action=action,
                message=f"Task validation failed: {exc}",
                error_code="TASK_VALIDATION_ERROR",
            ).to_tool_result()

        task = StructuredTask(
            task_id=str(uuid.uuid4()),
            domain=domain,
            action=action,
            parameters=validated,
            requires_confirmation=definition.requires_confirmation,
            idempotency_key=idempotency_key,
        )

        if definition.requires_confirmation:
            summary = (
                definition.summarizer(validated)
                if definition.summarizer
                else f"Execute {domain}.{action}"
            )
            with self._lock:
                self._pending[task.task_id] = PendingTask(task=task, created_at=time.time())
            return TaskResult(
                task_id=task.task_id,
                domain=domain,
                action=action,
                status=TaskStatus.PENDING_CONFIRMATION,
                success=True,
                message="Task validated. Explicit user confirmation is required before execution.",
                confirmation_required=True,
                confirmation_summary=summary,
                data={"validated_parameters": validated},
            ).to_tool_result()

        return self._execute(task, definition).to_tool_result()

    def confirm(self, task_id: str) -> dict:
        """Execute a pending task exactly once after explicit confirmation."""
        with self._lock:
            completed = self._completed.get(task_id)
            if completed is not None:
                return completed.to_tool_result()

            pending = self._pending.pop(task_id, None)

        if pending is None:
            return self._error(
                task_id=task_id,
                domain="unknown",
                action="unknown",
                message="Pending task was not found.",
                error_code="TASK_NOT_FOUND",
            ).to_tool_result()

        if time.time() - pending.created_at > self.pending_ttl_seconds:
            result = TaskResult(
                task_id=task_id,
                domain=pending.task.domain,
                action=pending.task.action,
                status=TaskStatus.EXPIRED,
                success=False,
                message="The pending task has expired. Please submit it again.",
                error_code="TASK_EXPIRED",
            )
            with self._lock:
                self._completed[task_id] = result
            return result.to_tool_result()

        definition = self._definitions[(pending.task.domain, pending.task.action)]
        result = self._execute(pending.task, definition)
        return result.to_tool_result()

    def cancel(self, task_id: str) -> dict:
        """Cancel a pending task without executing its handler."""
        with self._lock:
            pending = self._pending.pop(task_id, None)
        if pending is None:
            return self._error(
                task_id=task_id,
                domain="unknown",
                action="unknown",
                message="Pending task was not found.",
                error_code="TASK_NOT_FOUND",
            ).to_tool_result()

        result = TaskResult(
            task_id=task_id,
            domain=pending.task.domain,
            action=pending.task.action,
            status=TaskStatus.CANCELLED,
            success=True,
            message="Task cancelled. No business operation was executed.",
        )
        with self._lock:
            self._completed[task_id] = result
        return result.to_tool_result()

    def _execute(self, task: StructuredTask, definition: TaskDefinition) -> TaskResult:
        """Execute one already validated and authorized task definition."""
        try:
            raw = definition.handler(task.parameters)
            success = bool(raw.get("success"))
            result = TaskResult(
                task_id=task.task_id,
                domain=task.domain,
                action=task.action,
                status=TaskStatus.SUCCEEDED if success else TaskStatus.FAILED,
                success=success,
                message=raw.get("message", "success" if success else "Task failed"),
                data=raw.get("data"),
                error_code=raw.get("error_code"),
            )
        except Exception as exc:
            result = self._error(
                task_id=task.task_id,
                domain=task.domain,
                action=task.action,
                message=f"Task execution failed: {exc}",
                error_code="TASK_EXECUTION_ERROR",
            )

        with self._lock:
            self._completed[task.task_id] = result
        return result

    @staticmethod
    def _error(
        *,
        task_id: str,
        domain: str,
        action: str,
        message: str,
        error_code: str,
    ) -> TaskResult:
        return TaskResult(
            task_id=task_id,
            domain=domain,
            action=action,
            status=TaskStatus.FAILED,
            success=False,
            message=message,
            error_code=error_code,
        )


task_executor = DeterministicTaskExecutor()
