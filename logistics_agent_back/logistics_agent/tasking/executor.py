"""Whitelist-based deterministic executor using a pluggable task repository."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any, Callable, Dict, Mapping, Optional

from logistics_agent.config import settings
from logistics_agent.tasking.models import StructuredTask, TaskResult, TaskStatus
from logistics_agent.tasking.repositories import create_task_repository
from logistics_agent.tasking.repositories.base import ClaimResult, TaskRepositoryError

TaskHandler = Callable[[StructuredTask], dict]
TaskValidator = Callable[[Mapping[str, Any]], Dict[str, Any]]
TaskSummarizer = Callable[[Mapping[str, Any]], str]


@dataclass(frozen=True)
class TaskDefinition:
    handler: TaskHandler
    validator: TaskValidator
    requires_confirmation: bool = False
    summarizer: Optional[TaskSummarizer] = None


class DeterministicTaskExecutor:
    """Validate, authorize by whitelist, confirm, and execute business tasks."""

    def __init__(self, repository=None):
        self.repository = repository or create_task_repository()
        self._definitions: Dict[tuple[str, str], TaskDefinition] = {}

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
        key = (domain, action)
        definition = TaskDefinition(handler, validator, requires_confirmation, summarizer)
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
        user_id: str = "standalone-user",
        tenant_id: str = "standalone-tenant",
        session_id: str = "standalone-session",
        idempotency_key: Optional[str] = None,
    ) -> dict:
        definition = self._definitions.get((domain, action))
        task_id = str(uuid.uuid4())
        if definition is None:
            return self._error(task_id, domain, action, "Unsupported task action", "TASK_NOT_ALLOWED")
        try:
            validated = definition.validator(parameters)
        except Exception as exc:
            return self._error(
                task_id, domain, action,
                f"Task validation failed: {exc}", "TASK_VALIDATION_ERROR",
            )

        task = StructuredTask(
            task_id=task_id,
            domain=domain,
            action=action,
            parameters=validated,
            user_id=user_id,
            tenant_id=tenant_id,
            session_id=session_id,
            requires_confirmation=definition.requires_confirmation,
            idempotency_key=idempotency_key,
        )
        if not definition.requires_confirmation:
            return self._execute(task, definition).to_tool_result()

        summary = (
            definition.summarizer(validated)
            if definition.summarizer
            else f"Execute {domain}.{action}"
        )
        try:
            self.repository.save_pending(task, settings.tasks.pending_ttl_seconds)
        except TaskRepositoryError as exc:
            return self._error(task_id, domain, action, str(exc), "TASK_STORE_UNAVAILABLE")
        return TaskResult(
            task_id=task_id,
            domain=domain,
            action=action,
            status=TaskStatus.PENDING_CONFIRMATION,
            success=True,
            message="Task validated. Explicit user confirmation is required before execution.",
            confirmation_required=True,
            confirmation_summary=summary,
            data={"validated_parameters": validated},
        ).to_tool_result()

    def confirm(
        self,
        task_id: str,
        user_id: str = "standalone-user",
        session_id: str = "standalone-session",
    ) -> dict:
        try:
            claim = self.repository.claim(task_id, user_id, session_id)
        except TaskRepositoryError as exc:
            return self._error(task_id, "unknown", "unknown", str(exc), "TASK_STORE_UNAVAILABLE")
        early = self._claim_response(claim, task_id)
        if early is not None:
            return early
        task = claim.task
        assert task is not None
        definition = self._definitions.get((task.domain, task.action))
        if definition is None:
            return self._error(
                task_id, task.domain, task.action,
                "Task action is no longer registered", "TASK_NOT_ALLOWED",
            )
        result = self._execute(task, definition)
        try:
            self.repository.save_result(result, settings.tasks.result_ttl_seconds)
        except TaskRepositoryError:
            # The handler has already run. Retrying here could duplicate a side effect.
            result.message += " (warning: result persistence failed)"
        return result.to_tool_result()

    def cancel(
        self,
        task_id: str,
        user_id: str = "standalone-user",
        session_id: str = "standalone-session",
    ) -> dict:
        try:
            claim = self.repository.cancel(task_id, user_id, session_id)
        except TaskRepositoryError as exc:
            return self._error(task_id, "unknown", "unknown", str(exc), "TASK_STORE_UNAVAILABLE")
        if claim.result is not None:
            return claim.result.to_tool_result()
        if claim.code != "cancelled" or claim.task is None:
            return self._claim_response(claim, task_id) or self._error(
                task_id, "unknown", "unknown",
                f"Cannot cancel task in state {claim.code}", "TASK_CONFLICT",
            )
        task = claim.task
        result = TaskResult(
            task_id=task_id,
            domain=task.domain,
            action=task.action,
            status=TaskStatus.CANCELLED,
            success=True,
            message="Task cancelled. No business operation was executed.",
        )
        try:
            self.repository.save_result(result, settings.tasks.result_ttl_seconds)
        except TaskRepositoryError:
            result.message += " (warning: result persistence failed)"
        return result.to_tool_result()

    def _claim_response(self, claim: ClaimResult, task_id: str) -> Optional[dict]:
        if claim.code == "claimed":
            return None
        if claim.result is not None:
            return claim.result.to_tool_result()
        domain = claim.task.domain if claim.task else "unknown"
        action = claim.task.action if claim.task else "unknown"
        messages = {
            "forbidden": ("Task does not belong to this user/session", "TASK_FORBIDDEN"),
            "not_found": ("Task was not found or has expired", "TASK_NOT_FOUND"),
            "expired": ("Task has expired", "TASK_EXPIRED"),
        }
        if claim.code in messages:
            message, code = messages[claim.code]
            return self._error(task_id, domain, action, message, code)
        if claim.code == "executing":
            return TaskResult(
                task_id=task_id,
                domain=domain,
                action=action,
                status=TaskStatus.EXECUTING,
                success=True,
                message="Task is already executing.",
            ).to_tool_result()
        return self._error(
            task_id, domain, action, f"Task is in state {claim.code}", "TASK_CONFLICT"
        )

    @staticmethod
    def _execute(task: StructuredTask, definition: TaskDefinition) -> TaskResult:
        try:
            # The handler receives the full task so identity, tenant, session and
            # idempotency metadata remain available at the business-client boundary.
            raw = definition.handler(task)
            success = bool(raw.get("success"))
            return TaskResult(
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
            return TaskResult(
                task_id=task.task_id,
                domain=task.domain,
                action=task.action,
                status=TaskStatus.FAILED,
                success=False,
                message=f"Task execution failed: {exc}",
                error_code="TASK_EXECUTION_ERROR",
            )

    @staticmethod
    def _error(task_id: str, domain: str, action: str, message: str, code: str) -> dict:
        return TaskResult(
            task_id=task_id,
            domain=domain,
            action=action,
            status=TaskStatus.FAILED,
            success=False,
            message=message,
            error_code=code,
        ).to_tool_result()


task_executor = DeterministicTaskExecutor()
