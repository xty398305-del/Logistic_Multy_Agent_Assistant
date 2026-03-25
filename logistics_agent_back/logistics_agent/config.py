"""Application configuration loaded from environment variables.

Supports multiple LLM providers: Gemini, DeepSeek, Qwen, OpenAI, etc.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class T6ApiConfig:
    """Configuration for the T6 logistics API."""

    base_url: str = field(default_factory=lambda: os.getenv("T6_API_BASE_URL", "http://47.115.60.18"))
    code: str = field(default_factory=lambda: os.getenv("T6_API_CODE", "KJHB"))
    token: str = field(default_factory=lambda: os.getenv("T6_API_TOKEN", "c60bf762-01f7-470e-8c8f-acde06c81fed"))


@dataclass(frozen=True)
class LLMConfig:
    """LLM provider configuration.

    Supported providers:
      - gemini    → uses GOOGLE_API_KEY, model e.g. "gemini-2.0-flash-lite"
      - deepseek  → uses LLM_API_KEY + LLM_BASE_URL, model via LiteLLM "openai/<model>"
      - qwen      → uses LLM_API_KEY + LLM_BASE_URL, model via LiteLLM "openai/<model>"
      - openai    → uses LLM_API_KEY + LLM_BASE_URL, model via LiteLLM "openai/<model>"
    """

    provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "gemini"))
    api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", ""))
    base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", ""))
    model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "gemini-2.0-flash-lite"))
    temperature: float = field(default_factory=lambda: float(os.getenv("LLM_TEMPERATURE", "0.7")))
    max_tokens: int = field(default_factory=lambda: int(os.getenv("LLM_MAX_TOKENS", "4096")))
    timeout: int = field(default_factory=lambda: int(os.getenv("LLM_TIMEOUT", "60")))

    @property
    def adk_model_name(self) -> str:
        """Return the model string that Google ADK expects.

        - For Gemini: return model name directly (e.g. "gemini-2.0-flash-lite")
        - For others: return "openai/<model>" so ADK routes through LiteLLM
        """
        if self.provider == "gemini":
            return self.model
        return f"openai/{self.model}"


@dataclass(frozen=True)
class AppConfig:
    """Top-level application configuration."""

    use_mock_api: bool = field(
        default_factory=lambda: os.getenv("USE_MOCK_API", "true").lower() == "true"
    )
    google_api_key: str = field(default_factory=lambda: os.getenv("GOOGLE_API_KEY", ""))
    server_host: str = field(default_factory=lambda: os.getenv("SERVER_HOST", "0.0.0.0"))
    server_port: int = field(default_factory=lambda: int(os.getenv("SERVER_PORT", "8000")))
    t6: T6ApiConfig = field(default_factory=T6ApiConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)


# Singleton instance
settings = AppConfig()


def setup_llm_env() -> None:
    """Set environment variables required by LiteLLM for non-Gemini providers.

    Must be called before any ADK agent is instantiated.
    """
    cfg = settings.llm
    if cfg.provider != "gemini" and cfg.api_key:
        os.environ["OPENAI_API_KEY"] = cfg.api_key
        if cfg.base_url:
            # Ensure base_url ends with /v1 for OpenAI-compatible endpoints
            base = cfg.base_url.rstrip("/")
            if not base.endswith("/v1"):
                base = base + "/v1"
            os.environ["OPENAI_API_BASE"] = base


# Auto-setup on import
setup_llm_env()