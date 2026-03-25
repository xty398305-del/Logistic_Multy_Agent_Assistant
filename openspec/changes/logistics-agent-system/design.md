## Context

本项目是一个全新的跨境物流AI智能体系统。目标平台为"跨境伙伴T6软件"，提供25+个REST API接口，涵盖订单管理、轨迹查询、运费计算、基础数据查询等完整物流业务链。

当前状态：无已有代码基础，需从零构建。用户没有真实API凭证，因此所有API交互均通过Mock层模拟。

技术约束：
- 必须使用 Google ADK（Agent Development Kit）构建智能体
- Python 3.10+ 运行时
- 前端使用 React 构建Web UI
- API文档来源：http://47.115.60.18/api/doc（跨境伙伴T6软件API接口文档）

## Goals / Non-Goals

**Goals:**
- 构建可扩展的多智能体架构，将复杂物流业务逻辑分解到专业子智能体中
- 用户可以通过自然语言完成常见物流工作流（下单、查询轨迹、运费试算等）
- 构建React Web UI前端，包含1-2个核心页面（对话交互页、运单状态看板页），提供美观现代的用户体验
- 提供生产级代码质量：类型安全、完善的错误处理、清晰的项目结构
- 通过Mock层完整模拟T6 API的请求/响应，支持后续无缝切换到真实API
- 包含完整的README文档，说明架构设计思路和设置步骤

**Non-Goals:**
- 不实现真实的API认证/调用（无凭证）
- 不实现数据持久化/数据库存储
- 不实现用户认证和多租户支持
- 不实现"上传收货图片"和"数据推送"等需要文件IO或Webhook的API

## Decisions

### Decision 1: Multi-Agent 架构（而非 Single Agent）

**选择**: 采用 Google ADK 的多智能体架构，由一个根智能体（Root Agent）编排4个专业子智能体。

**理由**: T6 API接口有25+个，单一智能体的上下文窗口会过于膨胀，且不同业务域（订单vs定价vs追踪）的Prompt工程需求差异大。多智能体架构提供：
- 更好的关注点分离（每个子智能体专注一个业务域）
- 更精准的工具路由（减少LLM选择工具时的干扰）
- 更易维护和扩展

**备选方案**: 单一智能体 + 所有工具平铺 → 工具数量过多（25+），LLM选择准确率下降。

### Decision 2: 项目目录结构

**选择**: 按关注点分层组织，前后端分离
```
项目根目录/
├── logistics_agent/              # 后端 — Python ADK 智能体
│   ├── __init__.py
│   ├── agent.py                  # 根智能体定义（ADK入口）
│   ├── sub_agents/               # 子智能体
│   │   ├── __init__.py
│   │   ├── order_agent.py        # 订单管理
│   │   ├── tracking_agent.py     # 物流追踪
│   │   ├── pricing_agent.py      # 运费计算
│   │   └── reference_agent.py    # 基础数据
│   ├── tools/                    # 工具函数（API封装）
│   │   ├── __init__.py
│   │   ├── order_tools.py
│   │   ├── tracking_tools.py
│   │   ├── pricing_tools.py
│   │   ├── reference_tools.py
│   │   └── label_tools.py
│   ├── mock/                     # Mock API响应
│   │   ├── __init__.py
│   │   ├── mock_data.py          # 模拟数据集
│   │   └── mock_client.py        # 模拟HTTP客户端
│   ├── schemas/                  # Pydantic数据模型
│   │   ├── __init__.py
│   │   ├── order.py
│   │   ├── tracking.py
│   │   └── common.py
│   └── config.py                 # 配置管理
├── web/                          # 前端 — React Web UI
│   ├── package.json
│   ├── src/
│   │   ├── App.tsx               # 路由 & 布局
│   │   ├── pages/
│   │   │   ├── ChatPage.tsx      # 对话交互页（核心页面）
│   │   │   └── DashboardPage.tsx # 运单状态看板页
│   │   ├── components/           # 可复用UI组件
│   │   │   ├── ChatMessage.tsx
│   │   │   ├── OrderCard.tsx
│   │   │   └── TrackingTimeline.tsx
│   │   ├── services/
│   │   │   └── api.ts            # 与后端API通信
│   │   └── types/
│   │       └── index.ts          # TypeScript类型定义
│   └── public/
└── server.py                     # FastAPI 服务入口（暴露HTTP API给前端调用）
```

**理由**: 遵循 Google ADK 的约定（`agent.py` 在包根目录），同时按业务域组织工具和子智能体，便于维护。前端采用React + TypeScript，通过FastAPI服务层桥接ADK智能体与Web UI。

### Decision 3: Mock 策略 — 内嵌Mock数据（而非Mock Server）

**选择**: 在工具函数内部通过 `mock_client.py` 返回预定义的模拟数据，而非启动独立的Mock HTTP Server。

**理由**: 
- 降低运行复杂度（无需额外启动Mock服务）
- 代码更易理解和调试
- 通过配置开关可轻松切换到真实API调用

**备选方案**: 使用 `responses` 或 `httpretty` 库Mock HTTP → 增加了额外依赖和复杂度，对评审者不友好。

### Decision 4: 子智能体与API的映射关系

| 子智能体 | 负责的T6 API |
|---------|-------------|
| OrderAgent | Create Order, Create FBA Order, Delete, Waybillnumber, pageOrders, Label, Express |
| TrackingAgent | Track, orderAnnexs, orderPickup, orderVolume |
| PricingAgent | searchChannelPrice, Price, orderRecSheets, orderAmt |
| ReferenceAgent | Channel, Insurance, Product Type, Declare Type, Customs Type, Destination, Currency, Terms of Sale, Export Reason |

### Decision 5: Google ADK Agent 定义方式

**选择**: 使用 `google.adk.agents.Agent` 类的声明式方式定义智能体，每个子智能体通过 `tools` 参数绑定工具函数，根智能体通过 `sub_agents` 参数注册子智能体。

**理由**: 这是 Google ADK 推荐的标准方式，根智能体会根据用户意图自动路由到合适的子智能体。

### Decision 6: Web UI 前端架构

**选择**: 使用 React + TypeScript + Tailwind CSS 构建前端，包含两个核心页面：

1. **对话交互页 (ChatPage)** — 用户通过聊天界面向智能体发送自然语言指令，展示对话历史和智能体执行结果
2. **运单状态看板页 (DashboardPage)** — 展示运单列表、运输状态概览、关键指标卡片

**理由**:
- React 生态成熟，组件化开发效率高
- TypeScript 提供类型安全，与后端Pydantic模型形成端到端类型保障
- Tailwind CSS 快速实现现代美观的UI，无需额外设计系统
- 两个页面覆盖了核心交互场景：自然语言对话 + 数据可视化

**后端桥接**: 通过 FastAPI 提供 REST API（`/api/chat`、`/api/orders` 等），内部调用 ADK Runner 执行智能体，将结果返回给前端。

**备选方案**: 使用 Google ADK 内置的 `adk web` 开发服务器 → 功能过于简单，无法自定义UI和展示运单看板。

## Risks / Trade-offs

- **[Risk] LLM路由准确率** → 通过精心编写每个子智能体的 `description` 和 `instruction` 来引导路由决策；在根智能体的Prompt中明确列出各子智能体的职责边界
- **[Risk] Mock数据与真实API的差异** → 严格按照T6 API文档的响应格式构建Mock数据，包括错误码和边缘情况
- **[Risk] Google ADK版本兼容性** → 使用稳定版本的 google-adk，在 requirements.txt 中锁定版本
- **[Trade-off] 未覆盖所有25个API** → 优先实现高频核心API（下单、查询轨迹、运费试算），"设备收货"、"上传图片"等低频/特殊API暂不实现，保持系统简洁
- **[Risk] 前后端集成复杂度** → FastAPI作为中间层提供简洁的REST接口，前端仅需关注UI渲染；通过CORS配置解决跨域问题
- **[Trade-off] 前端页面数量精简** → 仅实现2个核心页面（对话页+看板页），不做完整的管理后台，保持演示聚焦
