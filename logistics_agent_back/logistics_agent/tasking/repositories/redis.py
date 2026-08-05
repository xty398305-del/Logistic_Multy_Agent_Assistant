"""Redis-backed task repository with atomic ownership and status checks."""

from __future__ import annotations

import json

from redis import Redis
from redis.exceptions import RedisError

from logistics_agent.tasking.models import StructuredTask, TaskResult
from logistics_agent.tasking.repositories.base import (
    ClaimResult,
    TaskRepository,
    TaskRepositoryError,
)

CLAIM_SCRIPT = """
if redis.call('EXISTS', KEYS[1]) == 0 then return {'not_found', ''} end
if redis.call('HGET', KEYS[1], 'user_id') ~= ARGV[1] then return {'forbidden', ''} end
if redis.call('HGET', KEYS[1], 'session_id') ~= ARGV[2] then return {'forbidden', ''} end
local status = redis.call('HGET', KEYS[1], 'status')
if status == 'pending_confirmation' then
  redis.call('HSET', KEYS[1], 'status', 'executing')
  return {'claimed', redis.call('HGET', KEYS[1], 'task')}
end
local result = redis.call('HGET', KEYS[1], 'result') or ''
if result ~= '' then return {'terminal', result} end
return {status, redis.call('HGET', KEYS[1], 'task') or ''}
"""

CANCEL_SCRIPT = """
if redis.call('EXISTS', KEYS[1]) == 0 then return {'not_found', ''} end
if redis.call('HGET', KEYS[1], 'user_id') ~= ARGV[1] then return {'forbidden', ''} end
if redis.call('HGET', KEYS[1], 'session_id') ~= ARGV[2] then return {'forbidden', ''} end
local result = redis.call('HGET', KEYS[1], 'result') or ''
if result ~= '' then return {'terminal', result} end
local status = redis.call('HGET', KEYS[1], 'status')
if status ~= 'pending_confirmation' then
  return {status, redis.call('HGET', KEYS[1], 'task') or ''}
end
redis.call('HSET', KEYS[1], 'status', 'cancelled')
return {'cancelled', redis.call('HGET', KEYS[1], 'task')}
"""


class RedisTaskRepository(TaskRepository):
    def __init__(self, redis_url: str, key_prefix: str):
        self.client = Redis.from_url(redis_url, decode_responses=True)
        self.key_prefix = key_prefix.rstrip(":")

    def _key(self, task_id: str) -> str:
        return f"{self.key_prefix}:{task_id}"

    def save_pending(self, task: StructuredTask, ttl_seconds: int) -> None:
        key = self._key(task.task_id)
        try:
            with self.client.pipeline(transaction=True) as pipe:
                pipe.hset(key, mapping={
                    "user_id": task.user_id,
                    "tenant_id": task.tenant_id,
                    "session_id": task.session_id,
                    "status": "pending_confirmation",
                    "task": task.model_dump_json(),
                    "result": "",
                })
                pipe.expire(key, ttl_seconds)
                pipe.execute()
        except RedisError as exc:
            raise TaskRepositoryError("Redis task store is unavailable") from exc

    def claim(self, task_id: str, user_id: str, session_id: str) -> ClaimResult:
        return self._transition(CLAIM_SCRIPT, task_id, user_id, session_id)

    def cancel(self, task_id: str, user_id: str, session_id: str) -> ClaimResult:
        return self._transition(CANCEL_SCRIPT, task_id, user_id, session_id)

    def save_result(self, result: TaskResult, ttl_seconds: int) -> None:
        key = self._key(result.task_id)
        try:
            with self.client.pipeline(transaction=True) as pipe:
                pipe.hset(key, mapping={
                    "status": result.status.value,
                    "result": result.model_dump_json(),
                })
                pipe.expire(key, ttl_seconds)
                pipe.execute()
        except RedisError as exc:
            raise TaskRepositoryError("Could not persist task result") from exc

    def _transition(self, script: str, task_id: str, user_id: str, session_id: str) -> ClaimResult:
        try:
            raw = self.client.eval(script, 1, self._key(task_id), user_id, session_id)
        except RedisError as exc:
            raise TaskRepositoryError("Redis task store is unavailable") from exc
        code, payload = str(raw[0]), str(raw[1]) if len(raw) > 1 else ""
        if code == "terminal" and payload:
            return ClaimResult(code, result=TaskResult.model_validate_json(payload))
        if payload:
            return ClaimResult(code, task=StructuredTask.model_validate_json(payload))
        return ClaimResult(code)
