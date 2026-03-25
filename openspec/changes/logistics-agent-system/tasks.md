## 1. Project Scaffolding & Configuration

- [x] 1.1 Create project root files: `requirements.txt`, `.env.example`, `.gitignore`, `README.md`
- [x] 1.2 Create `logistics_agent/` package directory with `__init__.py` and `config.py` (env-based config for API base URL, code, token, USE_MOCK_API flag)
- [x] 1.3 Create `server.py` (FastAPI entry point with CORS middleware, placeholder endpoints)

## 2. Pydantic Schemas & Data Models

- [x] 2.1 Create `logistics_agent/schemas/common.py` — shared models: `ApiResponse`, `AuthConfig`, `PaginationParams`
- [x] 2.2 Create `logistics_agent/schemas/order.py` — order models: `OrderRequest`, `ConsigneeInfo`, `VolumeInfo`, `ItemInfo`, `OrderResponse`, `FBAOrderRequest`
- [x] 2.3 Create `logistics_agent/schemas/tracking.py` — tracking models: `TrackingEvent`, `TrackingResponse`, `AnnexInfo`, `PickupInfo`, `VolumeDetail`

## 3. Mock API Service Layer

- [x] 3.1 Create `logistics_agent/mock/__init__.py` and `logistics_agent/mock/mock_data.py` — comprehensive mock data covering 5+ countries, 3+ channels, full tracking timelines, pricing data, and reference data
- [x] 3.2 Create `logistics_agent/mock/mock_client.py` — `MockApiClient` class with methods for each T6 API endpoint, returning deterministic responses based on input parameters

## 4. Tool Functions (API Wrappers)

- [x] 4.1 Create `logistics_agent/tools/__init__.py` with shared helper functions (auth injection, error wrapping, mock/real switch)
- [x] 4.2 Create `logistics_agent/tools/order_tools.py` — tools: `create_order`, `create_fba_order`, `delete_waybill`, `get_waybill_number`, `query_orders`, `get_label`, `get_express_info`
- [x] 4.3 Create `logistics_agent/tools/tracking_tools.py` — tools: `get_tracking`, `get_order_annexes`, `get_pickup_info`, `get_order_volumes`
- [x] 4.4 Create `logistics_agent/tools/pricing_tools.py` — tools: `search_channel_price`, `calculate_price`, `get_order_fees`, `get_order_amount`
- [x] 4.5 Create `logistics_agent/tools/reference_tools.py` — tools: `get_channels`, `get_destinations`, `get_currencies`, `get_product_types`, `get_declaration_types`, `get_customs_types`, `get_insurance_options`, `get_terms_of_sale`, `get_export_reasons`

## 5. Sub-Agent Definitions

- [x] 5.1 Create `logistics_agent/sub_agents/__init__.py`
- [x] 5.2 Create `logistics_agent/sub_agents/order_agent.py` — OrderManagementAgent with instruction prompt and bound order tools
- [x] 5.3 Create `logistics_agent/sub_agents/tracking_agent.py` — ShipmentTrackingAgent with instruction prompt and bound tracking tools
- [x] 5.4 Create `logistics_agent/sub_agents/pricing_agent.py` — PricingCalculationAgent with instruction prompt and bound pricing tools
- [x] 5.5 Create `logistics_agent/sub_agents/reference_agent.py` — ReferenceDataAgent with instruction prompt and bound reference tools

## 6. Root Agent (Orchestrator)

- [x] 6.1 Create `logistics_agent/agent.py` — root Agent definition with `sub_agents` list, orchestration instruction prompt defining routing rules, Chinese/English support, and ambiguity handling

## 7. FastAPI Backend Service

- [x] 7.1 Implement `POST /api/chat` endpoint in `server.py` — accepts `{message, session_id}`, invokes ADK Runner, returns `{response, session_id}`
- [x] 7.2 Implement `GET /api/orders` endpoint in `server.py` — returns mock order list for dashboard
- [x] 7.3 Implement `GET /api/orders/{order_id}/tracking` endpoint — returns tracking data for a specific order
- [x] 7.4 Add session management for ADK Runner (in-memory session store per session_id)

## 8. React Web UI — Project Setup

- [x] 8.1 Initialize React project with Vite + TypeScript in `web/` directory, install dependencies (react-router-dom, tailwindcss, axios)
- [x] 8.2 Configure Tailwind CSS, create `web/src/types/index.ts` with TypeScript interfaces matching backend responses
- [x] 8.3 Create `web/src/services/api.ts` — API client functions for `/api/chat`, `/api/orders`

## 9. React Web UI — Pages & Components

- [x] 9.1 Create `web/src/App.tsx` — SPA layout with sidebar navigation (Chat link, Dashboard link) and React Router routes
- [x] 9.2 Create `web/src/components/ChatMessage.tsx` — chat bubble component with user/agent distinction, timestamps
- [x] 9.3 Create `web/src/pages/ChatPage.tsx` — chat interface with message input, send button, scrollable history, loading indicator, error handling
- [x] 9.4 Create `web/src/components/OrderCard.tsx` — order card with status badge (color-coded), key details
- [x] 9.5 Create `web/src/components/TrackingTimeline.tsx` — vertical timeline component for tracking events
- [x] 9.6 Create `web/src/pages/DashboardPage.tsx` — summary metric cards (total/in-transit/delivered/pending) + order table with status badges

## 10. Integration & Documentation

- [x] 10.1 Write comprehensive `README.md` with: project overview, architecture diagram (text-based), setup instructions (backend + frontend), design decisions, and example usage
- [ ] 10.2 End-to-end verification: start FastAPI server, start React dev server, test chat workflow and dashboard rendering
- [x] 10.3 Create `.env.example` with all required environment variables documented
