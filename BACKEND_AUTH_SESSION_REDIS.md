# 后端 1/2/3 阶段改造说明

## 1. JWT 身份与权限

FastAPI 从 `Authorization: Bearer <JWT>` 解析当前用户，不再使用固定 `default_user`。JWT 的 `sub` 是用户 ID，建议额外携带 `tenant_id`、`roles` 和 `permissions`。

生产环境设置 `AUTH_ENABLED=true`，优先使用 `RS256` 公钥验签，并配置 issuer 和 audience。为了不要求本次同步改前端，本地默认关闭鉴权；关闭时仅注入配置中的开发用户。

权限包括 `chat:use`、`order:read`、`tracking:read`、`order:create`、`order:delete`。`*` 仅用于本地开发账户。

## 2. ADK 会话持久化与历史管理

`SESSION_BACKEND=database` 时使用 ADK 的 `DatabaseSessionService`，默认 SQLite，生产环境应换 PostgreSQL。ADK 会在 session 中保存事件历史和 state；服务端在 state 中注入可信的用户、租户、会话和权限信息，工具不能采用模型自己生成的身份。

会话接口：

- `POST /api/sessions`：创建会话
- `GET /api/sessions`：当前用户的会话列表
- `GET /api/sessions/{id}`：会话及文本历史
- `DELETE /api/sessions/{id}`：删除当前用户会话
- `POST /api/sessions/{id}/messages`：在指定会话继续对话
- `POST /api/chat`：保留旧接口兼容性

所有查询都同时传递 ADK 的 `app_name + user_id + session_id`，不同用户不能仅凭 session ID 读取彼此历史。

## 3. Redis 待确认任务

写操作先生成结构化任务并写入 Redis，任务记录绑定 `user_id + tenant_id + session_id`。待确认任务默认 15 分钟失效，结果默认保留 24 小时。

确认接口 `POST /api/tasks/{task_id}/confirm` 和取消接口 `POST /api/tasks/{task_id}/cancel` 的请求体均为 `{\"session_id\": \"...\"}`。确认使用 Redis Lua 脚本原子地把状态从 `pending_confirmation` 改成 `executing`，因此并发确认只有一个请求能获得执行权。

Redis 不可用时，写任务采用 fail-closed：不会绕过确认直接调用业务后端。`TASK_REPOSITORY=memory` 仅适合本地单进程调试。

## 启动前

复制 `.env.example` 为 `.env`，安装 `requirements.txt`，启动 Redis。生产环境还需要配置 JWT 公钥、PostgreSQL 和真实 Java 业务 API 地址。不要把真实 token 写进示例文件或提交到 Git。
