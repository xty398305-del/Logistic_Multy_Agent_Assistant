"""FastAPI server — bridges the React frontend with the ADK agent system."""

from __future__ import annotations

import logging
import uuid
from typing import Dict, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# IMPORTANT: config must be imported FIRST to set up LLM env vars
# before any ADK/google.genai module is loaded
from logistics_agent.config import settings, setup_llm_env
setup_llm_env()

from google.adk.runners import Runner  # noqa: E402
from google.adk.sessions import InMemorySessionService  # noqa: E402
from google.genai import types as genai_types  # noqa: E402

from logistics_agent.agent import root_agent  # noqa: E402
from logistics_agent.mock import mock_client  # noqa: E402

# ── Logging ──────────────────────────────────────────────────────────────

logger = logging.getLogger("logistics_agent")

# ── App setup ────────────────────────────────────────────────────────────

app = FastAPI(
    title="Logistics Agent API",
    version="0.1.0",
    description="AI-powered logistics agent backend powered by Google ADK",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Unified error response model ────────────────────────────────────────

class ErrorResponse(BaseModel):
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="User-facing error message")
    detail: Optional[str] = Field(None, description="Technical detail (debug)")
    request_id: Optional[str] = Field(None, description="Request trace ID")


@app.middleware("http")
async def inject_request_id(request: Request, call_next):
    """Inject a unique request_id into every request for traceability."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Return standardised error JSON for all HTTPExceptions."""
    request_id = getattr(request.state, "request_id", None)
    logger.warning("HTTPException [%s] %s – %s", exc.status_code, exc.detail, request_id)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            code=str(exc.status_code),
            message=exc.detail if isinstance(exc.detail, str) else "请求处理失败",
            request_id=request_id,
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Catch-all for unhandled exceptions — never leak stack traces."""
    request_id = getattr(request.state, "request_id", None)
    logger.exception("Unhandled exception – request_id=%s", request_id)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            code="INTERNAL_ERROR",
            message="服务器内部错误，请稍后重试",
            detail=str(exc) if settings.use_mock_api else None,  # only in dev/mock mode
            request_id=request_id,
        ).model_dump(),
    )

# ── ADK Session Management ───────────────────────────────────────────────

APP_NAME = "logistics_agent"
USER_ID = "default_user"

session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)

# Track active session IDs
_active_sessions: Dict[str, str] = {}  # frontend_session_id -> adk_session_id


async def _get_or_create_session(session_id: Optional[str] = None) -> str:
    """Get an existing ADK session or create a new one."""
    if session_id and session_id in _active_sessions:
        return _active_sessions[session_id]

    frontend_id = session_id or str(uuid.uuid4())
    session = await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID
    )
    _active_sessions[frontend_id] = session.id
    return frontend_id


# ── Request / Response Models ────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")


class ChatResponse(BaseModel):
    response: str
    session_id: str


# ── Endpoints ────────────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    """Simple health-check endpoint."""
    return {"status": "ok", "mock_mode": settings.use_mock_api}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, raw_request: Request):
    """Send a message to the logistics AI agent and get a response.

    The agent orchestrator will route the message to the appropriate
    sub-agent (order, tracking, pricing, or reference).
    """
    request_id = getattr(raw_request.state, "request_id", "unknown")
    logger.info("Chat request [%s]: %s", request_id, request.message[:120])

    frontend_id = request.session_id or str(uuid.uuid4())

    # Get or create ADK session
    if frontend_id not in _active_sessions:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID
        )
        _active_sessions[frontend_id] = session.id

    adk_session_id = _active_sessions[frontend_id]

    # Build user message content
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part(text=request.message)],
    )

    # Run the agent
    final_response = ""
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=adk_session_id,
        new_message=user_content,
    ):
        if event.is_final_response():
            for part in event.content.parts:
                if part.text:
                    final_response += part.text

    if not final_response:
        final_response = "抱歉，我暂时无法处理您的请求。请稍后再试。/ Sorry, I could not process your request. Please try again."

    return ChatResponse(response=final_response, session_id=frontend_id)


@app.get("/api/orders")
async def list_orders(
    page: int = 1,
    page_size: int = 20,
    status: str = "",
):
    """Get paginated list of orders for the dashboard."""
    result = mock_client.query_orders(page=page, page_size=page_size, status=status)
    if result["code"] != "0":
        raise HTTPException(status_code=500, detail=result["msg"])
    return result["data"]


@app.get("/api/orders/{order_id}/tracking")
async def get_order_tracking(order_id: str):
    """Get tracking events for a specific order."""
    result = mock_client.get_tracking(order_id)
    if result["code"] != "0":
        raise HTTPException(status_code=404, detail=result["msg"])
    return result["data"]


# ── Run ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=True,
    )