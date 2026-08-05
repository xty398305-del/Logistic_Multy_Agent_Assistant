"""Create the configured ADK SessionService implementation."""

from google.adk.sessions import DatabaseSessionService, InMemorySessionService

from logistics_agent.config import settings


def create_session_service():
    backend = settings.sessions.backend.lower()
    if backend == "memory":
        return InMemorySessionService()
    if backend == "database":
        return DatabaseSessionService(db_url=settings.sessions.database_url)
    raise ValueError(f"Unsupported SESSION_BACKEND: {settings.sessions.backend}")
