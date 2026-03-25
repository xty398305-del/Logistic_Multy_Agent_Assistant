# 📦 Logistics AI Agent

An AI-powered cross-border logistics management system built with **Google ADK** (Agent Development Kit). Users interact with logistics APIs through natural language — the agent system handles routing, API calls, and response formatting automatically.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     React Web UI                            │
│  ┌──────────────┐  ┌──────────────────────────────────┐     │
│  │  ChatPage    │  │  DashboardPage                   │     │
│  │  (AI 对话)   │  │  (运单看板 + 轨迹追踪)           │     │
│  └──────┬───────┘  └──────────────┬───────────────────┘     │
└─────────┼──────────────────────────┼────────────────────────┘
          │  POST /api/chat          │  GET /api/orders
          ▼                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  FastAPI Server (server.py)                  │
│              Session Management + CORS + REST API            │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Root Agent (Orchestrator)                       │
│         "Logistics AI Assistant" — gemini-2.0-flash          │
│                                                             │
│  Routes user intent to the right sub-agent:                 │
│  ┌─────────────┐ ┌─────────────┐ ┌──────────┐ ┌─────────┐ │
│  │   Order      │ │  Tracking   │ │ Pricing  │ │Reference│ │
│  │  Agent       │ │   Agent     │ │  Agent   │ │  Agent  │ │
│  │ (7 tools)    │ │ (4 tools)   │ │(4 tools) │ │(9 tools)│ │
│  └──────┬───────┘ └──────┬──────┘ └────┬─────┘ └────┬────┘ │
└─────────┼────────────────┼─────────────┼────────────┼───────┘
          │                │             │            │
          ▼                ▼             ▼            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Tool Functions Layer                       │
│   24 tool functions wrapping T6 logistics APIs              │
│   Auth injection · Pydantic validation · Error handling      │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               Mock API Client                               │
│   Simulates T6 API responses with realistic data            │
│   6 orders · 5 channels · 16 countries · Full tracking      │
│   Switchable to real API via USE_MOCK_API=false              │
└─────────────────────────────────────────────────────────────┘
```

## Design Decisions

1. **Multi-Agent over Single Agent**: 24 tools split across 4 sub-agents reduces LLM tool-selection noise and allows focused instruction prompts per domain.

2. **Mock-in-Code over Mock Server**: API simulation lives inside the tool layer — no extra server process, easy to debug, one config flag to switch to real APIs.

3. **Pydantic Models**: Request/response schemas mirror the T6 API spec exactly, enabling future real-API integration with minimal changes.

4. **FastAPI Bridge**: Instead of using ADK's built-in web server, a custom FastAPI layer gives us full control over CORS, session management, and additional REST endpoints (dashboard data).

5. **React + Tailwind**: Lightweight modern stack — two focused pages (Chat + Dashboard) demonstrate the full agent capability without over-engineering.

## Project Structure

```
LogisticsAgent/
├── logistics_agent_back/          # Python backend
│   ├── server.py                  # FastAPI entry point
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example               # Environment variable template
│   └── logistics_agent/           # Agent core package
│       ├── agent.py               # Root orchestrator agent
│       ├── config.py              # Environment-based configuration
│       ├── sub_agents/            # 4 specialist sub-agents
│       ├── tools/                 # 24 tool functions (API wrappers)
│       ├── mock/                  # Mock data + simulated API client
│       └── schemas/               # Pydantic data models
├── logistics_agent_web/           # React frontend
│   └── src/
│       ├── pages/                 # ChatPage, DashboardPage
│       ├── components/            # ChatMessage, OrderCard, TrackingTimeline
│       ├── services/api.ts        # HTTP client
│       └── types/index.ts         # TypeScript interfaces
├── README.md
├── STARTUP.md                     # 启动指南
└── CODE_REVIEW_SUMMARY.md        # 代码审查总结
```

## Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- A Google AI API key ([Get one here](https://aistudio.google.com/apikey))

### Backend

```bash
# 1. Clone the repository
git clone https://github.com/your-username/LogisticsAgent.git
cd LogisticsAgent

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate

# 3. Install dependencies
cd logistics_agent_back
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and set your LLM API Key

# 5. Start the server
python server.py
# Server runs at http://localhost:8000
```

### Frontend

```bash
# In a new terminal
cd logistics_agent_web
npm install
npm run dev
# Frontend runs at http://localhost:5173
```

### Quick Test (CLI)

```bash
# You can also test the agent directly with ADK CLI
cd logistics_agent_back
adk run logistics_agent
```

## Example Interactions

| User Input | Routed To | What Happens |
|---|---|---|
| "查询订单 T620200611-1001 的运输状态" | Tracking Agent | Calls `get_tracking` → returns 7-step delivery timeline |
| "创建从深圳到洛杉矶的新货运单" | Order Agent | Gathers details → calls `create_order` → returns order numbers |
| "发5kg包裹到美国要多少钱" | Pricing Agent | Calls `search_channel_price` → compares HK_TNT, SZ_DHL, GZ_FEDEX |
| "有哪些可用的物流渠道" | Reference Agent | Calls `get_channels` → lists 5 channels with supported countries |
| "Delete order T620200715-2002" | Order Agent | Calls `delete_waybill` → confirms deletion |

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/chat` | Send message to AI agent |
| GET | `/api/orders` | List orders (for dashboard) |
| GET | `/api/orders/{id}/tracking` | Get tracking events |
| GET | `/health` | Health check |

## Tech Stack

- **Agent Framework**: Google ADK (Agent Development Kit)
- **LLM**: Gemini 2.0 Flash
- **Backend**: FastAPI + Uvicorn
- **Frontend**: React + TypeScript + Vite + Tailwind CSS
- **Data Validation**: Pydantic v2
- **API Simulation**: Custom mock layer (no external dependencies)

## License

MIT
