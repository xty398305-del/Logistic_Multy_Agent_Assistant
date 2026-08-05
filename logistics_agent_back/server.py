"""FastAPI bridge for authenticated, persistent ADK conversations."""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# LLM environment variables must be configured before importing ADK/agent modules.
from logistics_agent.config import settings, setup_llm_env

setup_llm_env()

from google.adk.runners import Runner  # noqa: E402
from google.genai import types as genai_types  # noqa: E402

from logistics_agent.agent import root_agent  # noqa: E402
from logistics_agent.auth import CurrentUser, require_permissions  # noqa: E402
from logistics_agent.mock import mock_client  # noqa: E402
from logistics_agent.sessions import create_session_service  # noqa: E402
from logistics_agent.tasking.executor import task_executor  # noqa: E402

logger = logging.getLogger("logistics_agent")
APP_NAME = "logistics_agent"

app = FastAPI(
    title="Logistics Agent API",
    version="0.2.0",
    description="Authenticated logistics multi-agent backend powered by Google ADK",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_service = create_session_service()
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)


class ErrorResponse(BaseModel):
    code: str
    message: str
    detail: Optional[str] = None
    request_id: Optional[str] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


class CreateSessionRequest(BaseModel):
    title: str = Field(default="新对话", min_length=1, max_length=100)


class SessionMessageRequest(BaseModel):
    message: str = Field(..., min_length=1)


class TaskCommandRequest(BaseModel):
    session_id: str = Field(..., min_length=1)


@app.middleware("http")
async def inject_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    request_id = getattr(request.state, "request_id", None)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            code=str(exc.status_code),
            message=exc.detail if isinstance(exc.detail, str) else "请求处理失败",
            request_id=request_id,
        ).model_dump(),
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", None)
    logger.exception("Unhandled exception request_id=%s", request_id)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            code="INTERNAL_ERROR",
            message="服务器内部错误，请稍后重试",
            detail=str(exc) if settings.use_mock_api else None,
            request_id=request_id,
        ).model_dump(),
    )


def _session_state(user: CurrentUser, session_id: str, title: str = "新对话") -> dict[str, Any]:
    """Trusted identity is injected server-side and made available to ADK tools."""
    return {
        "title": title,
        "auth_user_id": user.user_id,
        "auth_tenant_id": user.tenant_id,
        "auth_session_id": session_id,
        "auth_roles": user.roles,
        "auth_permissions": user.permissions,
    }


async def _get_session(user: CurrentUser, session_id: str):
    return await session_service.get_session(
        app_name=APP_NAME, user_id=user.user_id, session_id=session_id
    )


async def _create_session(user: CurrentUser, session_id: str, title: str = "新对话"):
    return await session_service.create_session(
        app_name=APP_NAME,
        user_id=user.user_id,
        session_id=session_id,
        state=_session_state(user, session_id, title),
    )


async def _run_message(user: CurrentUser, session_id: str, message: str) -> str:
    content = genai_types.Content(role="user", parts=[genai_types.Part(text=message)])
    chunks: list[str] = []
    async for event in runner.run_async(
        user_id=user.user_id, session_id=session_id, new_message=content
    ):
        if event.is_final_response() and event.content:
            for part in event.content.parts or []:
                if getattr(part, "text", None):
                    chunks.append(part.text)
    return "".join(chunks) or "抱歉，我暂时无法处理您的请求，请稍后再试。"


def _session_summary(session) -> dict[str, Any]:
    state = session.state or {}
    return {
        "session_id": session.id,
        "title": state.get("title", "新对话"),
        "last_update_time": getattr(session, "last_update_time", None),
    }


def _history(session) -> list[dict[str, Any]]:
    messages: list[dict[str, Any]] = []
    for event in session.events or []:
        parts = getattr(getattr(event, "content", None), "parts", None) or []
        text = "".join(part.text for part in parts if getattr(part, "text", None))
        if not text:
            continue
        messages.append(
            {
                "role": "user" if getattr(event, "author", "") == "user" else "assistant",
                "author": getattr(event, "author", None),
                "content": text,
                "timestamp": getattr(event, "timestamp", None),
            }
        )
    return messages


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "mock_mode": settings.use_mock_api,
        "auth_enabled": settings.auth.enabled,
        "session_backend": settings.sessions.backend,
        "task_backend": settings.tasks.backend,
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    session_id = request.session_id or str(uuid.uuid4())
    session = await _get_session(user, session_id)
    if session is None:
        await _create_session(user, session_id)
    response = await _run_message(user, session_id, request.message)
    return ChatResponse(response=response, session_id=session_id)


@app.post("/api/sessions", status_code=201)
async def create_session(
    request: CreateSessionRequest,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    session_id = str(uuid.uuid4())
    session = await _create_session(user, session_id, request.title)
    return _session_summary(session)


@app.get("/api/sessions")
async def list_sessions(user: CurrentUser = Depends(require_permissions("chat:use"))):
    response = await session_service.list_sessions(app_name=APP_NAME, user_id=user.user_id)
    sessions = getattr(response, "sessions", response)
    return {"items": [_session_summary(session) for session in sessions]}


@app.get("/api/sessions/{session_id}")
async def get_session(
    session_id: str,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    session = await _get_session(user, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {**_session_summary(session), "messages": _history(session)}


@app.delete("/api/sessions/{session_id}", status_code=204)
async def delete_session(
    session_id: str,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    if await _get_session(user, session_id) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    await session_service.delete_session(
        app_name=APP_NAME, user_id=user.user_id, session_id=session_id
    )


@app.post("/api/sessions/{session_id}/messages", response_model=ChatResponse)
async def send_session_message(
    session_id: str,
    request: SessionMessageRequest,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    if await _get_session(user, session_id) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    response = await _run_message(user, session_id, request.message)
    return ChatResponse(response=response, session_id=session_id)


@app.post("/api/tasks/{task_id}/confirm")
async def confirm_task(
    task_id: str,
    request: TaskCommandRequest,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    if await _get_session(user, request.session_id) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return await run_in_threadpool(task_executor.confirm, task_id, user.user_id, request.session_id)


@app.post("/api/tasks/{task_id}/cancel")
async def cancel_task(
    task_id: str,
    request: TaskCommandRequest,
    user: CurrentUser = Depends(require_permissions("chat:use")),
):
    if await _get_session(user, request.session_id) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return await run_in_threadpool(task_executor.cancel, task_id, user.user_id, request.session_id)


@app.get("/api/orders")
async def list_orders(
    page: int = 1,
    page_size: int = 20,
    status: str = "",
    _user: CurrentUser = Depends(require_permissions("order:read")),
):
    result = mock_client.query_orders(page=page, page_size=page_size, status=status)
    if result["code"] != "0":
        raise HTTPException(status_code=500, detail=result["msg"])
    return result["data"]


@app.get("/api/orders/{order_id}/tracking")
async def get_order_tracking(
    order_id: str,
    _user: CurrentUser = Depends(require_permissions("tracking:read")),
):
    result = mock_client.get_tracking(order_id)
    if result["code"] != "0":
        raise HTTPException(status_code=404, detail=result["msg"])
    return result["data"]


if __name__ == "__main__":
    uvicorn.run("server:app", host=settings.server_host, port=settings.server_port, reload=True)
