## Why

跨境物流业务涉及大量的API交互操作（下单、查询轨迹、运费试算、获取标签等），操作人员需要记忆复杂的API参数和调用流程。通过构建一个基于Google ADK的AI智能体系统，用户可以使用自然语言直接完成物流工作流程（如"创建从深圳到洛杉矶的新货运单"），大幅降低操作门槛并提升效率。

## What Changes

- **新建AI智能体系统**：基于Google ADK构建多智能体架构，包含一个编排主智能体（Orchestrator）和多个专业子智能体
- **封装物流API工具层**：将跨境伙伴T6软件的25+个API接口封装为智能体可调用的工具函数
- **模拟API响应层**：由于无真实API凭证，构建Mock层模拟所有API的请求/响应行为
- **自然语言交互界面**：支持用户通过自然语言描述物流需求，智能体自动分解任务并调用正确的API组合
- **React Web UI前端**：构建包含对话交互页和运单状态看板页的现代化Web界面，通过FastAPI桥接后端智能体
- **完善的错误处理**：参数验证、API调用重试、优雅降级等生产级错误处理机制

## Capabilities

### New Capabilities
- `agent-orchestration`: 主编排智能体，负责理解用户意图、任务分解、子智能体路由和结果聚合
- `order-management-agent`: 订单管理子智能体，处理创建订单（普通/FBA）、删除运单、获取单号、分页查询运单等操作
- `shipment-tracking-agent`: 物流追踪子智能体，处理轨迹查询、运单状态查看、运单附件和提货信息获取
- `pricing-calculation-agent`: 运费计算子智能体，处理运费试算、报价查询、运单费用查询、运单预扣金额查询
- `reference-data-agent`: 基础数据子智能体，处理渠道查询、目的地查询、币别/报关类型/清关方式/物品类别等参考数据查询
- `logistics-api-tools`: 物流API工具层，将所有T6 API封装为类型安全的工具函数，统一鉴权、请求格式和错误处理
- `mock-api-service`: API模拟服务层，为每个API端点提供逼真的模拟响应数据，支持不同场景（成功/失败/边缘情况）
- `web-ui`: React Web UI前端，包含对话交互页（ChatPage）和运单状态看板页（DashboardPage），以及FastAPI后端服务层

### Modified Capabilities
（无已有能力需要修改，这是全新项目）

## Impact

- **代码结构**：创建全新的项目目录结构，包含智能体定义、工具层、模拟层、配置等模块
- **依赖项**：后端需要 `google-adk`、`pydantic`、`fastapi`、`uvicorn`、`python-dotenv` 等Python包；前端需要 `react`、`react-router-dom`、`tailwindcss`、`typescript` 等npm包
- **API集成**：封装跨境伙伴T6软件的全部25个API接口（http://47.115.60.18/api/doc）
- **GitHub仓库**：需要创建新的GitHub代码库，包含README、.gitignore、requirements.txt等标准文件
