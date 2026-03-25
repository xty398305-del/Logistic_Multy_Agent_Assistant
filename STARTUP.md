# 🚀 Logistics AI Agent — 启动指南

## 环境要求

| 依赖 | 最低版本 |
|------|---------|
| Python | 3.10+ |
| Node.js | 18+ |

---

## 项目结构

```
LogisticsAgent/
├── logistics_agent_back/     # 后端（Python + FastAPI + Google ADK）
│   ├── logistics_agent/      # 智能体核心包
│   ├── server.py             # FastAPI 入口
│   ├── requirements.txt      # Python 依赖
│   ├── .env                  # 环境变量配置
│   └── .env.example          # 配置模板
├── logistics_agent_web/      # 前端（React + TypeScript + Tailwind）
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── README.md
└── STARTUP.md                # 本文件
```

---

## 步骤一：配置环境变量

```bash
cd D:/pycode/LogisticsAgent/logistics_agent_back
cp .env.example .env
```

编辑 `.env`，填入 LLM API Key（当前使用 DeepSeek）。

## 步骤二：安装后端依赖

```bash
cd D:/pycode/LogisticsAgent/logistics_agent_back
pip install -r requirements.txt
```

## 步骤三：启动后端服务

```bash
cd D:/pycode/LogisticsAgent/logistics_agent_back
python server.py
```

看到以下输出即为成功：
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## 步骤四：安装前端依赖（新开一个终端，仅首次）

```bash
cd D:/pycode/LogisticsAgent/logistics_agent_web
npm install
```

## 步骤五：启动前端服务

```bash
cd D:/pycode/LogisticsAgent/logistics_agent_web
npm run dev
```

看到以下输出即为成功：
```
Local: http://localhost:5173/
```

---

## 访问地址

| 服务 | 地址 |
|------|------|
| **前端页面** | http://localhost:5173 |
| **后端API** | http://localhost:8000 |
| **健康检查** | http://localhost:8000/health |

---

## 停止服务

在对应终端按 `Ctrl + C`
