"""Build the configured structured-task repository."""

from logistics_agent.config import settings
from logistics_agent.tasking.repositories.memory import MemoryTaskRepository


def create_task_repository():
    backend = settings.tasks.backend.lower()
    if backend == "memory":
        return MemoryTaskRepository()
    if backend == "redis":
        from logistics_agent.tasking.repositories.redis import RedisTaskRepository

        return RedisTaskRepository(settings.tasks.redis_url, settings.tasks.key_prefix)
    raise ValueError(f"Unsupported TASK_REPOSITORY: {settings.tasks.backend}")
