# AnimeTracker · 番组手账

<p align="center">
  <strong>基于 LangGraph Agent + Spring Boot + React 的面向真实业务数据的智能动漫追番平台</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Spring%20Boot-3.2.0-brightgreen.svg" alt="Spring Boot" />
  <img src="https://img.shields.io/badge/Java-21-blue.svg" alt="Java 21" />
  <img src="https://img.shields.io/badge/FastAPI-Agent-009688.svg" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-Python-purple.svg" alt="LangGraph" />
  <img src="https://img.shields.io/badge/React-18-61DAFB.svg" alt="React 18" />
  <img src="https://img.shields.io/badge/Vite-5-646CFF.svg" alt="Vite 5" />
  <img src="https://img.shields.io/badge/MySQL-8.4-4479A1.svg" alt="MySQL 8.4" />
  <img src="https://img.shields.io/badge/Redis-8-DC382D.svg" alt="Redis 8" />
</p>

---

## 📖 项目简介

**AnimeTracker（番组手账）** 是一个以 **AI Agent** 为核心的下一代动漫发现与追番全栈系统。用户可以通过自然语言直接与智能体对话，表达看番偏好、探索季度新番或检索特定题材，由智能体实时调用业务系统工具进行精准数据召回，并给出推荐理由与执行过程。

> **一句话定位（核心定位）**：AnimeTracker 不是简单的聊天包装，而是将大模型深度接入真实业务数据与状态的全栈工程范例——前端提供响应式交互与流式对话，Spring Boot 负责数据治理与企业级鉴权，Python Agent 负责多节点协同推理与工具调用，写操作一律遵循「预览 → 用户确认 → 执行」的安全闭环。

---

## 🎯 适用场景

- **个人追番管理**：按关键词、季度、标签浏览番剧，维护「在看 / 想看 / 看过」与剧集进度，查看放送日历。
- **AI 辅助发现**：用自然语言描述偏好，获得搜索、发现或个性化推荐结果，并可在对话中确认后批量加入想看、更新追番进度。
- **数据自建与检索增强**：从 Bangumi 采集番剧、人物、角色与关系数据，构建 MySQL 词法 + Redis 向量双投影索引，支持带证据的检索问答。
- **管理端运营**：仪表盘统计、番剧 / 用户 / 导入任务 / 操作审计日志管理，以及提示词与模型配置热更新。
- **全栈工程参考**：覆盖前后端分离、多模块后端、端口与适配器分层、SSE 流式、跨层契约校验、结构化日志、发布门禁与 CI 的完整链路。

**不适合的场景**：仓库不提供托管部署编排与在线演示，也不含容器镜像；服务器部署所需的 nginx / systemd / 部署方案属本机私有文件（`docs/deploy/`，不随仓库分发），仍需自行准备 MySQL、Redis、MinIO 与 LLM API Key 后逐模块启动。

---

## 🌟 核心特性与设计亮点

- 🤖 **真实数据驱动的多 Agent 协同**：
  - 基于 **LangGraph** 状态图编排，按角色与意图自动路由至 **Search（精准搜索）**、**Discover（新番与多维发现）**、**Recommend（个性化推荐）** 或 **Admin（管理端运维）** 节点。
  - 各节点采用最小权限原则暴露专属业务工具，支持回查实时番剧、标签、放送时间表及用户收藏。
- 🛡️ **确定性安全写机制（Human-in-the-Loop）**：
  - 涉及追番状态（想看/在看/看过）与剧集进度的写操作，模型**不可**直接构造参数写入数据库。
  - 采用 **「查询比对 → 生成预览 → Redis 暂存待确认动作 → 前端用户明确确认 → 系统受控执行」** 机制，杜绝模型幻觉导致的误写或覆写。
- ⚡ **全链路 SSE 实时流式交互**：
  - 前后端全流程打通 `Server-Sent Events`，增量推送思考过程、工具调用状态、结构化卡片与回答内容，前端平滑渲染。
- 📦 **完备的 Bangumi 数据同步管线**：
  - 内置数据导入器（`jobs/importer`），支持按季度（season）、全量（full）、增量（recent/since）与小样本（sample）从 Bangumi API 同步数据，支持断点续传与 MySQL 进程锁。
  - 新增人物/角色实体渐进回填任务（`jobs/backfill`），补齐摘要与详情字段。
- 🔍 **证据可追溯的混合检索（RAG）**：
  - **MySQL 8.4 `ngram` FULLTEXT** 负责词法召回，**Redis 8 Vector Set** 负责语义召回，经 **Python RRF** 融合。
  - 检索结果必须经 Business 权威回查后才对模型可见，并补充结构化 Evidence（简介、匹配标签/主创/角色/关系、评分、播出状态、来源链接），提示词约束模型只能依据证据陈述事实。
  - 索引切换由 **fail-closed 发布门禁** 控制：只有 `quality` / `capacity` / `eval` / `latency` / `human` 五份报告全部通过才允许激活新版本。
- 🔐 **严谨的双 Token 认证体系**：
  - 内存短期 Access Token（30分钟）+ `HttpOnly / SameSite=Lax` Cookie 轮换 Refresh Token（空闲7天/上限30天）。
  - 支持改密、注销、角色变更等多端会话秒级失效与 CORS 严格同源防御。
- 📊 **现代企业级双端架构**：
  - **用户端**：番剧索引、多条件筛选、放送日历、个性化收藏管理、流式 AI 助手。
  - **管理端**：Recharts 数据可视化看板、番剧/用户/操作审计日志管理、Redis 动态 Prompt 提示词/模型配置热更新、管理员专属数据抓取 Agent。

---

## 📐 系统架构与交互设计

### 端到端调用时序

```mermaid
sequenceDiagram
    actor User as 用户
    participant UI as React 用户端 (:5173)
    participant API as Spring Boot Business (:8080)
    participant Agent as FastAPI LangGraph (:8090)
    participant DB as 业务数据库 (MySQL/Redis)

    User->>UI: 1. 输入自然语言偏好/查番需求
    UI->>API: 2. 发起 SSE 流式对话请求 (/api/client/agent/stream)
    API->>Agent: 3. 校验 JWT 并转发身份与会话上下文
    Agent->>Agent: 4. 意图识别与节点路由 (Search/Discover/Recommend)
    Agent->>API: 5. 触发受控 Tool 调用查询真实番剧/标签/收藏
    API->>DB: 6. 执行 SQL / Redis 缓存检索
    DB-->>API: 返回实时数据
    API-->>Agent: 返回结构化工具结果
    Agent-->>UI: 7. SSE 实时推流：思考中、工具调用事件、推荐理由
    User->>UI: 8. 点击「确认加入想看」或「更新追番进度」
    UI->>API: 9. 提交确认请求 (携带确认 token)
    API->>DB: 10. 取出 Redis 暂存参数并安全落库
    API-->>UI: 11. 返回执行完成状态，前端局部刷新
```

### 系统组件拓扑图

```mermaid
flowchart LR
    Client["用户端 React Web<br/>Vite :5173"]
    Admin["管理端 React Web<br/>Vite :5174"]
    Business["Spring Boot 业务核心<br/>Java 21 / :8080"]
    Agent["FastAPI + LangGraph 推理微服务<br/>Python 3.10+ / :8090"]
    MySQL[("MySQL 8.4<br/>业务主库 + ngram 词法投影")]
    Redis[("Redis 8<br/>会话 / 缓存 / 暂存态 / Vector Set")]
    MinIO[("MinIO<br/>封面 / 原始快照")]
    Bangumi["Bangumi API<br/>外部数据源"]
    Importer["数据导入<br/>jobs/importer"]
    Backfill["实体回填<br/>jobs/backfill"]
    Indexer["索引构建与门禁<br/>jobs/indexer"]

    Client -->|/api/client/*| Business
    Admin -->|/api/admin/*| Business
    Business -->|HTTP 代理转发| Agent
    Agent -->|业务工具回查| Business
    Business --> MySQL
    Business --> Redis
    Business --> MinIO
    Agent --> Redis
    Agent -->|词法召回 lexical-search| Business
    Bangumi --> Importer
    Importer --> MySQL
    Importer --> MinIO
    Importer --> Redis
    Backfill --> MySQL
    Indexer --> MySQL
    Indexer --> Redis
```

> 检索链路：Agent 先经 Business 的 `/api/client/subjects/lexical-search` 拿到同版本候选，再对同版本 Redis Vector Set 执行 `VSIM`，RRF 融合后回查 Business 权威数据与 Evidence。

---

## 🛠️ 技术栈一览

| 领域 | 选型与版本 | 用途与说明 |
|:---|:---|:---|
| **用户端 / 管理端** | React 18, TypeScript 5, Vite 5, shadcn/ui + Tailwind CSS v4, TanStack Query 5, Zustand 4, React Router 7 | 响应式单页应用，通过 npm Workspaces 共享 `@animetracker/shared` 逻辑包 |
| **数据可视化** | Recharts 3（经 shadcn `chart` 原语） | 管理端数据看板图表与统计分析（原 ECharts 规划已废弃，以 `frontend/admin/package.json` 为准） |
| **业务后端** | Java 21, Spring Boot 3.2.0, MyBatis-Plus 3.5.5, JJWT 0.12.3 | 核心 REST API、端口适配器分层架构、JWT 鉴权、Agent 请求代理 |
| **AI 智能体** | Python 3.10+, FastAPI, LangGraph, LangChain, SSE | 状态图路由、工具编排、上下文与多轮对话管理、流式事件派发 |
| **LLM 接入** | DeepSeek 直连 或 阿里云百炼 DashScope | 通过 `LLM_PROVIDER` 显式切换模型底座与推理服务 |
| **检索与嵌入** | MySQL 8.4 `ngram` FULLTEXT, Redis 8 Vector Set, DashScope `text-embedding-v4`（1024 维）, Python RRF | 词法 + 语义双路召回与融合排序 |
| **数据与存储** | MySQL 8.4, Redis 8, MinIO | 关系型持久化存储、分布式会话/限流/暂存态/向量集、对象存储 |
| **离线与数据工程** | Python, SQLAlchemy, `requests` | 数据采集、增量同步与断点续传、实体回填、索引构建与发布门禁 |
| **工程交付与构建** | uv (Python 包管理), Maven 3.9+, npm workspaces, GitHub Actions | 现代化依赖管理、多模块构建与 CI 门禁检查 |

---

## 📂 项目目录结构

```text
AnimeTracker/
├── frontend/                     # 前端根目录 (npm workspaces: client, admin, packages/shared)
│   ├── client/                   # 用户端 React 单页应用 (Vite :5173)
│   ├── admin/                    # 管理端 React 单页应用 (Vite :5174)
│   ├── packages/
│   │   └── shared/               # 共享包 @animetracker/shared (API / 鉴权 / SSE / 类型 / 公共组件)
│   └── package.json
├── backend/
│   ├── business/                 # Spring Boot 多模块业务工程 (Java 21, 端口 :8080)
│   │   ├── common/               # 统一结果与错误基础 (Result、ErrorType、BizException)
│   │   ├── pojo/                 # Entity 实体类、DTO 数据传输对象、VO 视图对象
│   │   ├── infrastructure/       # 共享平台实现 (MinIO 存储、Resend 邮件、Redis、限流)
│   │   ├── auth/                 # 认证会话 (JWT 签发/验签、刷新会话 store)
│   │   ├── log/                  # 操作审计 (@OperationLog 注解、AOP、清理任务)
│   │   ├── client/               # 用户端核心业务 API (番剧检索、收藏、进度、Evidence、个人中心)
│   │   ├── admin/                # 管理端业务 API (仪表盘、条目管理、用户管理、审计日志)
│   │   ├── agent/                # Agent 代理转发模块 (对前端封装 Agent 调用接口)
│   │   └── app/                  # Spring Boot 启动模块、配置类、Security 与过滤器
│   └── agent/                    # AI Agent 智能体微服务 (FastAPI + LangGraph, 端口 :8090)
│       ├── main.py               # FastAPI 服务入口
│       ├── pyproject.toml / uv.lock # Python 依赖定义
│       ├── app/                  # 应用层：agent 编排、entities 实体、chat 协议、rag 检索、adapters 适配器
│       ├── jobs/                 # 离线任务 (importer 导入、backfill 回填、indexer 索引、scheduler 调度)
│       ├── resources/            # 预置本地提示词 Markdown (支持 Redis 托管热更新)
│       └── tests/                # pytest 测试与确定性评测框架
├── docs/                         # 项目全量文档中心
│   ├── database/                 # 数据库建表脚本 (db-schema.sql，唯一结构事实来源，无版本化迁移)
│   ├── spec/                     # OpenAPI 3.0 接口规范定义 (openapi.yaml)
│   ├── retrospective/            # 阶段性设计复盘
│   ├── deploy/                   # 部署套件：nginx / systemd / 部署方案.md（本机保留，不入版本控制）
│   └── superpowers/              # 规划、设计与交接文档（本地产物，不入版本控制）
├── .trellis/                     # Trellis 任务与工作区管理（开发流程工具链）
└── .github/workflows/            # GitHub Actions 持续集成工作流
```

---

## ⚡ 前置依赖要求

请在本地启动前确保安装并配置好以下基础环境：

| 环境组件 | 最低版本要求 | 检查命令 / 说明 |
|:---|:---|:---|
| **Node.js & npm** | Node 22 (推荐 LTS) / npm 10+ | `node -v` / `npm -v` |
| **JDK** | 21 及以上 | `java -version`（Maven Enforcer 插件强制约束 `[21,)`） |
| **Maven** | 3.9 及以上 | `mvn -v`（强制约束 `[3.9,)`） |
| **Python** | 3.10 及以上 | `python --version` |
| **uv** | 最新版 | `uv --version`（极速 Python 包与虚拟环境管理工具） |
| **MySQL** | 8.0+；启用检索需 **8.4** | 默认库名 `anime_tracker`，字符集 `utf8mb4`；词法投影使用 `ngram` FULLTEXT |
| **Redis** | 5.0+；启用检索需 **8** | 缓存、会话管理、Prompt 托管与暂存态存储；RAG 语义召回依赖 Redis 8 **Vector Set**（`VADD` / `VSIM` / `VREM` / `VEMB`） |
| **MinIO** | 任意版本 | 对象存储（公开封面桶与私有快照桶） |
| **LLM Key** | — | `DEEPSEEK_API_KEY` 或 `DASHSCOPE_API_KEY`（二选一）；启用检索还需 `DASHSCOPE_API_KEY` 用于嵌入 |

---

## 🚀 快速开始（本地启动指南）

建议按照 **「初始化数据库 → 启动业务后端 → 启动 AI Agent → 启动前端应用」** 的顺序执行。

### 1. 初始化数据库

```bash
# 登录 MySQL 并创建数据库
mysql -u root -p -e "CREATE DATABASE anime_tracker DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 执行建表与初始数据脚本 (唯一事实来源)
mysql -u root -p anime_tracker < docs/database/db-schema.sql
```

> 若是**已有数据的存量库**，不要执行上面的初始化脚本——它是全量 DDL，会连同 `user` / `user_collection` / `operation_log` 一起 `DROP` 重建。存量库的结构变更需评审后手工 `ALTER`；涉及删表合并时走重建流程（备份用户表 → 全量建库 → 恢复用户表 → full import 重灌），详见 [`docs/README.md`](docs/README.md)。执行前请完成可恢复备份。

### 2. 启动 Spring Boot 业务后端 (:8080)

```bash
cd backend/business

# 编译并安装公共依赖
mvn clean install -DskipTests

# 本地 Profile 启动 (可在 app/src/main/resources/application-local.yml 配置数据库与 Redis 连接)
mvn -pl app spring-boot:run -Dspring-boot.run.arguments=--spring.profiles.active=local
```

### 3. 启动 FastAPI + LangGraph Agent (:8090)

```bash
cd backend/agent

# 配置环境变量 (填写 LLM_PROVIDER、API_KEY 与 REDIS_URL)
cp .env.example .env

# 使用 uv 同步虚拟环境依赖（生成 backend/agent/.venv）
uv sync --dev

# 启动 Agent API 服务（uv run 自动使用 .venv，无需手动激活）
uv run uvicorn main:app --reload --port 8090

# 如需手动激活虚拟环境（可选）：
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows cmd/Git Bash: source .venv/Scripts/activate
# Linux/macOS: source .venv/bin/activate
```

> ✅ `.env.example` 已与 `app/config.py` 对齐（已移除的 `RAG_INDEX_ALIAS` 不再出现，并补齐了 route 模型键与 jobs 透传键）。**照抄模板即可启动成功**，无需手动删行。

### 4. 启动前端双应用 (:5173 / :5174)

```bash
cd frontend

# 安装 npm workspaces 依赖
npm install

# 终端 1：启动用户端 (http://localhost:5173)
npm run dev:client

# 终端 2：启动管理端 (http://localhost:5174)
npm run dev:admin
```

> **说明**：前端 Vite 开发服务器已内置代理配置，`/api/*` 请求会自动转发至业务后端 `http://localhost:8080`，无需额外配置 CORS。

### 5. 导入首批番剧数据

在 `backend/agent` 目录下执行导入命令：

```bash
cd backend/agent

# 示例：导入 2026 年夏季番剧数据 (5 线程并发)
uv run python -m jobs.importer.main --mode season --key 2026-summer --workers 5

# 示例：快速小样本试水导入 (导入 50 部)
uv run python -m jobs.importer.main --mode sample --limit 50
```

### 6. 构建检索索引（可选）

RAG 默认关闭（`RAG_ENABLED=false`）。启用前需先构建索引并通过发布门禁：

```bash
cd backend/agent

# 生成待索引任务并构建 v1 版本索引（MySQL 词法投影 + Redis Vector Set）
uv run python -m jobs.indexer.main --index-version v1 --queue both --limit 10

# 门禁校验：五份报告全部通过后才允许激活
uv run python -m jobs.indexer.gate --index-version v1 --report-dir ./reports --activate
```

激活成功后把 `.env` 的 `RAG_ENABLED` 改为 `true` 并重启 Agent。

---

## 🔍 核心用法示例（服务自检与 API 验证）

启动完成后，可通过以下命令进行服务连通性与健康状态验证：

```bash
# 1. 业务后端健康检查 (要求 MySQL 与 Redis 正常连接)
curl http://localhost:8080/actuator/health

# 2. Agent 服务健康检查
curl http://localhost:8090/api/client/agent/health

# 3. 体验 Agent 对话流式接口 (通过 business 代理层调用)
curl -N -X POST http://localhost:8080/api/client/agent/stream \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"sessionId": null, "message": "推荐几部近期高评分的热血动作番"}'

# 4. 词法检索契约（Agent 检索链路的第一跳）
curl -X POST http://localhost:8080/api/client/subjects/lexical-search \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"q":"治愈 日常","limit":15}'
```

---

## ❓ 常见问题与排障指南 (FAQ)

<details>
<summary><strong>Q: Agent 启动报错 <code>LLM API Key 未配置</code> 或模型无法调用？</strong></summary>

**A**: 请检查 `backend/agent/.env` 文件。
1. 确保设置了 `LLM_PROVIDER=deepseek` 或 `LLM_PROVIDER=dashscope`。
2. 确保配置了对应有效的 `DEEPSEEK_API_KEY` 或 `DASHSCOPE_API_KEY`。若未配置任何有效 Key，服务会在启动阶段主动拦截并报错退出。
</details>

<details>
<summary><strong>Q: Agent 启动报错 <code>Extra inputs are not permitted</code>？</strong></summary>

**A**: `Settings` 配置模型开启了严格校验（`extra="forbid"`）。请勿在 `.env` 中加入未在 `backend/agent/app/config.py` 中声明的多余环境变量（多为变量名拼写错误）。`backend/agent/.env.example` 现已与 `Settings` 字段集对齐，照抄不会再触发；若此前照抄过旧模板，删除已废弃的 `RAG_INDEX_ALIAS` 行即可。
</details>

<details>
<summary><strong>Q: 登录或刷新 Token 后前端立即掉线 / Cookie 无法写入？</strong></summary>

**A**: 本地通过 HTTP 协议开发时，请设置环境变量 `AT_AUTH_COOKIE_SECURE=false`（对应 `application.yml` 中的 `at.auth.refresh-cookie.secure`），否则浏览器会拒绝接收非 HTTPS 环境下的 `at_refresh` Cookie。
</details>

<details>
<summary><strong>Q: 对话时报错 401 Unauthorized？</strong></summary>

**A**: 业务后端与 Agent 采用共享密钥机制在本地对 JWT 进行独立验签。请确保 `backend/business` 中的 `jwt.secret` 配置与 `backend/agent/.env` 中的 `JWT_SECRET` **完全一致**。
</details>

<details>
<summary><strong>Q: 数据导入任务提示锁冲突或无法重复启动？</strong></summary>

**A**: 导入器通过 Redis 锁 `animetracker:import:lock`（`SET NX EX`，TTL 1 小时，持有者每 600 秒续期）保证全局单实例执行，并在 `jobs/importer/importer.pid` 写入进程标识。若由于异常终止导致锁未释放，TTL 到期后会自动释放（最迟 1 小时），也可在确认进程退出后手工 `DEL` 该键；pid 文件残留可清理或调用 Agent 的清理接口。注意导入器现在**依赖 Redis**，Redis 不可达会直接失败。
</details>

<details>
<summary><strong>Q: 开启了 <code>RAG_ENABLED=true</code>，但检索始终走不到向量召回？</strong></summary>

**A**: Agent 启动时会探测 Redis 是否支持 Vector Set 命令（`VADD` / `VSIM` / `VREM`）。若 Redis 版本低于 8 或未启用该能力，会记录「Redis 未启用 Vector Set」并**保持检索关闭**（fail-closed），自动降级为 Business 普通搜索。请升级到 Redis 8 并确认索引已按门禁激活。
</details>

<details>
<summary><strong>Q: 索引构建完成，但 <code>gate</code> 一直返回 FAIL？</strong></summary>

**A**: 发布门禁采用 fail-closed 策略，要求 `--report-dir` 下同时存在 `quality` / `capacity` / `eval` / `latency` / `human` 五份报告，且契约（版本、嵌入参数、内容哈希）一致。任一报告缺失或版本不匹配都会拒绝激活，不会退回「默认通过」。
</details>

<details>
<summary><strong>Q: 存量库升级时应该执行哪个 SQL？</strong></summary>

**A**: 现在只有一份脚本：全新空库执行 `docs/database/db-schema.sql`（含 20 张表的完整结构）。仓库已不再提供前向迁移脚本（历史 `migration-002` / `migration-003` 已移除）。存量库改结构需评审后手工 `ALTER`；若涉及删除/合并可重建的派生表，走重建流程：备份 `user` / `user_collection` / `operation_log` → 全量执行 `db-schema.sql` → 恢复这三张表 → `jobs.importer --mode full` 重灌派生数据。注意 `db-schema.sql` 是全量 DDL，对非空库直接执行会清空用户数据。
</details>

---

## 📝 提交规范与协作

本项目遵循统一的 Git Commit 提交信息模板（中文简述，50字以内）：

```text
<type>(<scope>): <subject>

<body>
```

**Type 类型定义**：
- `feat`: 新增功能特性
- `fix`: 缺陷修复
- `docs`: 文档变更
- `style`: 样式或格式调整（不影响业务逻辑）
- `refactor`: 代码重构（无新增功能亦无修复缺陷）
- `perf`: 性能优化
- `test`: 补全或重构测试用例
- `chore`: 构建配置、依赖更新或辅助工具变动
- `ci`: CI 流水线相关变更

---

## 🔗 与相邻模块的关联

| 本模块 / 文档 | 关联对象 | 关系说明 |
|:---|:---|:---|
| 根 README（本文档） | 所有子模块 README | 项目总入口，子模块文档均回链至此 |
| `frontend/` | `backend/business` | 仅通过 Vite 代理访问 `/api/**`，不直连 Agent |
| `backend/business/` | `backend/agent` | 代理转发 `/api/*/agent/**`；共享 `JWT_SECRET` 与 MySQL 库 |
| `backend/agent/` | `backend/business` | 双向：作为被代理方接收请求，作为调用方回查业务 API 与 Evidence |
| `backend/agent/jobs/importer/` | `jobs/indexer`、`jobs/backfill` | 导入写入事实表并登记索引任务；回填补齐人物/角色详情 |
| `docs/database/` | business + agent/jobs | 库表结构的唯一事实来源 |
| `docs/spec/openapi.yaml` | `backend/business` | 手工维护的接口契约，用于跨层校验 |
| `.github/workflows/ci.yml` | 前端 / business / agent | 五个并行作业：frontend（lint + typecheck + test + build）、doc-facts（文档事实检查）、backend-java（`mvn -B test`）、backend-python（ruff + contracts + pytest）、e2e-browser（nav-smoke + auth-smoke 真浏览器冒烟） |

---

## 📚 子模块与扩展文档导航

- 📘 [后端开发与架构规范](.trellis/spec/backend/index.md)
- 🎨 [前端开发规范](.trellis/spec/frontend/index.md)
- 🧭 [跨层开发指南与领域术语表](.trellis/spec/guides/index.md)
- 🗄️ [数据库建表脚本 (db-schema.sql)](docs/database/db-schema.sql)
- 📑 [OpenAPI 3.0 接口规范定义 (openapi.yaml)](docs/spec/openapi.yaml)
- 🖥️ [前端总览](frontend/README.md)
- 🖥️ [Spring Boot 业务服务详细文档](backend/business/README.md)
- 🤖 [FastAPI + LangGraph Agent 架构文档](backend/agent/README.md)
- 📥 [Bangumi 数据导入器设计说明](backend/agent/jobs/importer/README.md)
- 📑 [文档索引与归档总览](docs/README.md)
- 🧩 [后端总览](backend/README.md)

---

## ⚠️ 待补充

以下事项在 2026-11-12 文档核对时逐条复核，仍无法仅从代码确定，需维护者确认后补齐：

1. **`jobs/indexer` 门禁阈值是否合适**：阈值已固化为 `jobs/indexer/gate.py` 的常量（覆盖率 99.5%、MRR@10 0.90、Recall@20 0.85、nDCG@10 0.75、Redis P95 < 250 ms、补齐后 P95 < 500 ms、内存 ≤ 60%），并已列入 [`backend/agent/README.md`](backend/agent/README.md)。开放的是「这些值是否适配当前数据规模」，不是「阈值是多少」。
2. **旧索引链路退役计划**：`job` 表中 `type='RAG_INDEX'` 旧队列与 `type='SEARCH_INDEX'` 新链路并存，`--queue` 默认 `both`。退役开关已就位（`RAG_LEGACY_QUEUE_ENABLED=false`），四步收口顺序见 [`backend/agent/README.md`](backend/agent/README.md)。
3. **测试基线未复核**：本仓库文档中的 Java/Python 测试通过数为带日期的**历史基线**（详见 [`.trellis/spec/backend/index.md`](.trellis/spec/backend/index.md)），本次未重跑测试套件；引用前需按其中命令重新实测。

> 已解决并移出本清单：前端三份子包 README 已补建；`importer.pid` / `indexer-remaining.json` 已由 `.gitignore` 覆盖；`docs/deploy/` 部署套件改为本机保留（不再入库），`application-prod.yml` 确认为故意不建（部署方案 §5.1）。

---

<p align="center">
  Crafted with ❤️ for Anime & Agent Enthusiasts.
</p>
