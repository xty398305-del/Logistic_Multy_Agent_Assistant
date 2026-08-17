# Logistics AI Agent

一个面向跨境物流场景的多 Agent 应用。用户可以通过自然语言完成订单查询、物流追踪、运费估算和基础资料查询；涉及创建订单、删除运单等写操作时，系统会先生成结构化任务，并在用户明确确认后执行。

> 当前版本以 Mock 物流数据为主，适合架构演示、本地开发和 Agent 工作流验证。真实 T6 物流 API 的 HTTP Client 尚未接入，请勿直接用于生产业务。

## 功能特性

- 自然语言物流助手，支持中文和英文交互
- Root Agent 根据意图将请求分发给 4 个领域 Agent
- 订单管理：创建订单、创建 FBA 订单、删除运单、查询订单、获取面单等
- 物流追踪：查询轨迹、提货信息、附件和体积信息
- 运费计算：渠道报价、费用和预扣金额查询
- 基础资料：渠道、国家、币种、产品类型、贸易条款等
- 写操作确认机制：校验、待确认、执行、取消及幂等控制
- JWT 身份认证和权限校验（本地开发可关闭）
- 会话持久化，可选 SQLite/其他 SQL 数据库或内存模式
- 任务存储可选 Redis 或内存模式
- React Dashboard，展示订单列表和物流轨迹
- 统一错误响应和 `X-Request-ID` 请求追踪

## 系统架构

```mermaid
flowchart TD
    UI["React Web UI"] --> API["FastAPI API"]
    API --> ROOT["Root Agent / 意图路由"]
    ROOT --> ORDER["订单 Agent"]
    ROOT --> TRACK["追踪 Agent"]
    ROOT --> PRICE["计价 Agent"]
    ROOT --> REF["基础资料 Agent"]
    ORDER --> TASK["结构化任务执行器"]
    TRACK --> TOOLS["物流工具层"]
    PRICE --> TOOLS
    REF --> TOOLS
    TASK --> MOCK["Mock 物流客户端"]
    TOOLS --> MOCK
    API --> SESSION["会话存储"]
    TASK --> STORE["Redis / 内存任务仓库"]
```

Root Agent 只负责理解意图和任务分发，不直接调用业务工具。各领域 Agent 使用受限工具集，以减少工具选择干扰。订单创建和删除等写操作通过确定性的结构化任务执行器完成，避免模型直接触发不可逆操作。

## 技术栈

| 层级 | 技术 |
| --- | --- |
| Agent | Google ADK、Google GenAI、LiteLLM |
| 后端 | Python、FastAPI、Pydantic v2、Uvicorn |
| 身份与状态 | JWT、SQLAlchemy、SQLite/PostgreSQL、Redis |
| 前端 | React 19、TypeScript、Vite、Tailwind CSS、Axios |
| 测试 | Python `unittest` |

## 项目结构

```text
LogisticsAgent/
├── logistics_agent_back/
│   ├── server.py                     # FastAPI 入口
│   ├── requirements.txt
│   ├── .env.example
│   ├── logistics_agent/
│   │   ├── agent.py                  # Root Agent
│   │   ├── config.py                 # 环境配置
│   │   ├── auth/                     # JWT 与权限校验
│   │   ├── sessions/                 # ADK 会话存储
│   │   ├── sub_agents/               # 4 个领域 Agent
│   │   ├── tools/                    # Agent 工具与订单动作
│   │   ├── tasking/                  # 结构化任务与任务仓库
│   │   ├── schemas/                  # Pydantic 数据模型
│   │   └── mock/                     # Mock 数据及客户端
│   └── tests/
├── logistics_agent_web/
│   ├── src/
│   │   ├── pages/                    # Chat 与 Dashboard 页面
│   │   ├── components/
│   │   ├── services/                 # 后端 API 封装
│   │   └── types/
│   └── vite.config.ts
├── openspec/                         # 项目规格与变更记录
└── api_doc_snapshot.txt              # 物流 API 文档快照
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- 一个可用的大模型 API Key
- Redis（仅当 `TASK_REPOSITORY=redis` 时需要）

### 1. 启动后端

```bash
cd logistics_agent_back
python -m venv .venv
```

激活虚拟环境：

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

安装依赖并创建配置：

```bash
pip install -r requirements.txt

# Windows PowerShell
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

编辑 `.env`。不希望额外启动 Redis 时，可使用下面的最小本地配置：

```dotenv
USE_MOCK_API=true
AUTH_ENABLED=false
SESSION_BACKEND=database
SESSION_DATABASE_URL=sqlite+aiosqlite:///./agent_sessions.db
TASK_REPOSITORY=memory

# OpenAI 兼容模型示例（如通义千问）
LLM_PROVIDER=qwen
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode
LLM_MODEL=qwen-plus
```

如果使用 Gemini：

```dotenv
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.0-flash-lite
GOOGLE_API_KEY=your-google-api-key
```

启动服务：

```bash
python server.py
```

后端默认运行于 <http://localhost:8000>，可访问：

- 健康检查：<http://localhost:8000/health>
- Swagger 文档：<http://localhost:8000/docs>

### 2. 启动前端

打开另一个终端：

```bash
cd logistics_agent_web
npm install
npm run dev
```

访问 <http://localhost:5173>。Vite 会将 `/api` 和 `/health` 请求代理到 `http://localhost:8000`。

## 配置说明

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `USE_MOCK_API` | `true` | 标识 Mock 模式；当前业务工具实际使用 Mock Client |
| `LLM_PROVIDER` | `gemini` | 模型提供方；非 Gemini 模型通过 LiteLLM 调用 |
| `LLM_API_KEY` | 空 | OpenAI 兼容模型 API Key |
| `LLM_BASE_URL` | 空 | OpenAI 兼容接口地址 |
| `LLM_MODEL` | `gemini-2.0-flash-lite` | 模型名称 |
| `GOOGLE_API_KEY` | 空 | Gemini API Key |
| `AUTH_ENABLED` | `false` | 是否启用 JWT 认证 |
| `SESSION_BACKEND` | `database` | `database` 或 `memory` |
| `SESSION_DATABASE_URL` | SQLite 地址 | SQLAlchemy 异步数据库连接串 |
| `TASK_REPOSITORY` | `redis` | `redis` 或 `memory` |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 地址 |
| `TASK_PENDING_TTL_SECONDS` | `900` | 待确认任务有效期 |
| `TASK_RESULT_TTL_SECONDS` | `86400` | 任务结果保留时间 |

完整配置参见 [`logistics_agent_back/.env.example`](logistics_agent_back/.env.example)。

## API 概览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| `GET` | `/health` | 服务及后端配置状态 |
| `POST` | `/api/chat` | 发送消息，可自动创建会话 |
| `POST` | `/api/sessions` | 创建会话 |
| `GET` | `/api/sessions` | 获取当前用户的会话列表 |
| `GET` | `/api/sessions/{session_id}` | 获取会话及消息历史 |
| `DELETE` | `/api/sessions/{session_id}` | 删除会话 |
| `POST` | `/api/sessions/{session_id}/messages` | 在指定会话中发送消息 |
| `POST` | `/api/tasks/{task_id}/confirm` | 确认并执行待处理任务 |
| `POST` | `/api/tasks/{task_id}/cancel` | 取消待处理任务 |
| `GET` | `/api/orders` | 获取订单列表 |
| `GET` | `/api/orders/{order_id}/tracking` | 获取物流轨迹 |

启用认证后，请发送请求头：

```http
Authorization: Bearer <access-token>
```

JWT 至少需要包含 `sub`、`exp`、`iss`、`aud` 和 `tenant_id`，权限信息由 `permissions` 字段提供。

## 写操作安全机制

创建订单、创建 FBA 订单和删除运单不会在模型首次调用时立即执行：

1. Agent 收集并提交参数。
2. Pydantic 校验参数，执行器生成待确认任务。
3. 系统返回 `task_id` 和操作摘要。
4. 用户明确确认或取消。
5. 执行器校验任务所属用户与会话，并保证同一任务最多执行一次。

使用 Redis 任务仓库时，可以在多进程或多实例环境中共享任务状态；本地内存仓库只适用于单进程开发和测试。

## 测试与质量检查

后端测试：

```bash
cd logistics_agent_back
python -m unittest discover -s tests -v
```

前端检查：

```bash
cd logistics_agent_web
npm run lint
npm run build
```

当前自动化测试主要覆盖结构化任务的参数校验、写操作确认、取消和幂等执行，尚未覆盖模型路由质量及完整的浏览器端到端流程。

## 示例对话

```text
查询订单 T620200611-1001 的运输状态
发 5 kg 包裹到美国有哪些渠道，价格分别是多少？
有哪些可用的物流渠道？
创建一票从深圳发往洛杉矶的订单
删除运单 T620200715-2002
```

## 当前限制与后续计划

- 业务工具及 Dashboard 当前读取 Mock 数据，尚未实现真实 T6 API 请求。
- 前端尚未提供结构化的任务确认/取消卡片；目前可以通过对话让 Agent 调用确认工具，后端也提供独立确认接口。
- 尚缺少 Agent 路由、参数抽取、多轮补参和端到端回归评测。
- 生产部署前应启用 JWT、Redis、持久化数据库，并限制 CORS 来源。
- 需要为真实 API 增加超时、重试、限流、错误映射和审计策略。

