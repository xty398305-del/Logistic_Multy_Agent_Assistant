"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class T6ApiConfig:
    base_url: str = field(default_factory=lambda: os.getenv("T6_API_BASE_URL", "http://47.115.60.18"))
    code: str = field(default_factory=lambda: os.getenv("T6_API_CODE", ""))
    token: str = field(default_factory=lambda: os.getenv("T6_API_TOKEN", ""))


@dataclass(frozen=True)
class LLMConfig:
    provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "gemini"))
    api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", ""))
    base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", ""))
    model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "gemini-2.0-flash-lite"))
    temperature: float = field(default_factory=lambda: float(os.getenv("LLM_TEMPERATURE", "0.7")))
    max_tokens: int = field(default_factory=lambda: int(os.getenv("LLM_MAX_TOKENS", "4096")))
    timeout: int = field(default_factory=lambda: int(os.getenv("LLM_TIMEOUT", "60")))

    @property
    def adk_model_name(self) -> str:
        return self.model if self.provider == "gemini" else f"openai/{self.model}"


@dataclass(frozen=True)
class AuthConfig:
    """JWT verification configuration. Authentication is opt-in for local compatibility."""

    enabled: bool = field(default_factory=lambda: _env_bool("AUTH_ENABLED", False))
    algorithm: str = field(default_factory=lambda: os.getenv("JWT_ALGORITHM", "RS256"))
    issuer: str = field(default_factory=lambda: os.getenv("JWT_ISSUER", "logistics-auth-service"))
    audience: str = field(default_factory=lambda: os.getenv("JWT_AUDIENCE", "logistics-agent-api"))
    public_key: str = field(
        default_factory=lambda: os.getenv("JWT_PUBLIC_KEY", "").replace("\\n", "\n")
    )
    secret: str = field(default_factory=lambda: os.getenv("JWT_SECRET", ""))
    dev_user_id: str = field(default_factory=lambda: os.getenv("DEV_USER_ID", "dev-user"))
    dev_tenant_id: str = field(default_factory=lambda: os.getenv("DEV_TENANT_ID", "dev-tenant"))


@dataclass(frozen=True)
class SessionConfig:
    backend: str = field(default_factory=lambda: os.getenv("SESSION_BACKEND", "database"))
    database_url: str = field(
        default_factory=lambda: os.getenv(
            "SESSION_DATABASE_URL", "sqlite+aiosqlite:///./agent_sessions.db"
        )
    )


@dataclass(frozen=True)
class TaskStoreConfig:
    backend: str = field(default_factory=lambda: os.getenv("TASK_REPOSITORY", "redis"))
    redis_url: str = field(default_factory=lambda: os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    key_prefix: str = field(default_factory=lambda: os.getenv("TASK_KEY_PREFIX", "logistics:task"))
    pending_ttl_seconds: int = field(
        default_factory=lambda: int(os.getenv("TASK_PENDING_TTL_SECONDS", "900"))
    )
    result_ttl_seconds: int = field(
        default_factory=lambda: int(os.getenv("TASK_RESULT_TTL_SECONDS", "86400"))
    )


@dataclass(frozen=True)
class AppConfig:
    use_mock_api: bool = field(default_factory=lambda: _env_bool("USE_MOCK_API", True))
    google_api_key: str = field(default_factory=lambda: os.getenv("GOOGLE_API_KEY", ""))
    server_host: str = field(default_factory=lambda: os.getenv("SERVER_HOST", "0.0.0.0"))
    server_port: int = field(default_factory=lambda: int(os.getenv("SERVER_PORT", "8000")))
    t6: T6ApiConfig = field(default_factory=T6ApiConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    auth: AuthConfig = field(default_factory=AuthConfig)
    sessions: SessionConfig = field(default_factory=SessionConfig)
    tasks: TaskStoreConfig = field(default_factory=TaskStoreConfig)


settings = AppConfig()


def setup_llm_env() -> None:
    """Set environment variables required by LiteLLM for non-Gemini providers."""
    cfg = settings.llm
    if cfg.provider != "gemini" and cfg.api_key:
        os.environ["OPENAI_API_KEY"] = cfg.api_key
        if cfg.base_url:
            base = cfg.base_url.rstrip("/")
            if not base.endswith("/v1"):
                base += "/v1"
            os.environ["OPENAI_API_BASE"] = base
