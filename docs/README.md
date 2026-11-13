# AnimeTracker 文档目录

> **一句话定位**：本目录存放项目级文档——数据库建表脚本、OpenAPI 接口规范，以及复盘记录。后端编码规范与 AI 面向的可执行契约已统一收敛到 `.trellis/spec/`，本目录不再单独维护。

> 返回项目总览：[`../README.md`](../README.md)

## 适用场景

- **新环境搭建**：用 `database/db-schema.sql` 初始化 MySQL 库表。
- **存量库结构变更**：仓库不提供前向迁移脚本，需按评审结论手工执行 `ALTER` 或走重建流程（见下文「数据库」）。
- **接口对接**：用 `spec/openapi.yaml` 查看 business 对外 REST 接口的请求与响应结构。
- **后端开发**：用 [`../.trellis/spec/backend/`](../.trellis/spec/backend/index.md)（错误拦截、统一响应、注释规范等编码规范已统一收敛至此）。
- **了解项目演进**：用 `retrospective/` 回溯设计决策；长期架构决策见 [`../.trellis/spec/adr/`](../.trellis/spec/adr/README.md)。
- **实施已定方案**：用 `design/` 看单个特性的前后端设计（决策、降级路径、验收口径）；任务级规划仍走 `.trellis/tasks/`。

---

## 子目录

| 目录 | 说明 | 是否纳入版本控制 |
|------|------|-----------------|
| [`database/`](database/) | 数据库脚本：`db-schema.sql`（完整建表）；**不提供版本化前向迁移** | 是 |
| [`spec/`](spec/) | API 规范：[`openapi.yaml`](spec/openapi.yaml)（OpenAPI 3.0 接口定义，共 69 个路径） | 是 |
| [`design/`](design/) | 单特性设计文档（如 [`view-transition-morph.md`](design/view-transition-morph.md)）：范围、选型、降级路径、验收口径、实施后的偏差 | 是 |
| [`retrospective/`](retrospective/) | 项目复盘：[`项目复盘.md`](retrospective/项目复盘.md) | 是 |
| `deploy/` | 部署套件：nginx 反代、systemd 单元、`部署方案.md`、env 生成与导入后处理脚本 | **否**（已被 `.gitignore` 忽略，本机保留） |
| `superpowers/` | 规划文档：`handoff/`（交接说明）、`plans/`（实施计划）、`specs/`（设计文档），按日期命名 | **否**（已被 `.gitignore` 忽略） |
| `api/` | 第三方 Bangumi API 文档（独立 Git 仓库，非本项目源码） | **否**（已被 `.gitignore` 忽略） |

> 纳入版本控制的是 `database/`、`spec/`、`design/`、`retrospective/` 四项；`api/`、`superpowers/`、`deploy/` 为本地未入库产物。历史上提到的 `conventions/`、`architecture/`（模块边界与 ADR）、`test/` 目录在当前代码树中不存在，相关链接已移除：后端编码规范并入 `../.trellis/spec/backend/`，架构决策并入 [`../.trellis/spec/adr/`](../.trellis/spec/adr/README.md)。模块边界约束现已由 `backend/business/app/src/test/java/top/zhaizz/app/architecture/ArchitectureBoundaryTest.java` 以 ArchUnit 落地强制。

---

## 前置依赖

查阅与执行本文档所需的工具：

| 用途 | 工具 |
|------|------|
| 执行建表脚本 | MySQL **8.4** 客户端（`mysql`）；`db-schema.sql` 使用 `ngram` FULLTEXT 等 8.4 特性 |
| 查看接口规范 | 任意 OpenAPI 3.0 查看器（Swagger UI、VS Code 插件或在线编辑器） |
| 其余文档 | 任意 Markdown 阅读器 |

---

## 数据库

数据库名统一为 `anime_tracker`。business 与 agent 均不使用 Flyway / Liquibase（`spring.sql.init.mode: never`）。

| 脚本 | 用途 | 幂等性 |
|------|------|--------|
| [`db-schema.sql`](database/db-schema.sql) | **全新空库**的完整结构事实来源，共 20 张表（`docs/database/` 下唯一脚本） | 否，必须空库执行 |

> 仓库不提供前向迁移脚本（历史 `migration-002` / `migration-003` 已移除）。存量库的结构变更需经评审后手工执行 `ALTER` / 数据回填；涉及删表合并时走重建流程：备份用户表 → 全量执行 `db-schema.sql` → 恢复用户表 → full import 重灌派生数据。

核心表共 20 张，按用途分为三组：

### 番剧与用户基础表（10）

| 表 | 说明 | 主要写入方 |
|----|------|-----------|
| `user` | 用户信息、认证、角色、启用状态与邮箱验证状态 | business |
| `subject` | 番剧条目（Bangumi ID、标题、封面、季度、评分等） | importer |
| `episode` | 番剧剧集（集数、类型、播出状态、时长） | importer |
| `subject_tag` | 番剧—标签关联（自由标签） | importer |
| `subject_meta_tag` | 番剧—官方元标签关联 | importer |
| `subject_alias` | 番剧别名 | importer |
| `subject_relation` | 番剧间关联关系（仅保留动画关系） | importer |
| `user_collection` | 用户收藏与观看进度 | business |
| `import_record` | 数据导入批次记录（模式、数量、状态、断点） | importer |
| `operation_log` | 操作审计日志（登录、条目删除、角色变更、导入等） | business |

### 实体与关系表（7）

| 表 | 说明 | 主要写入方 |
|----|------|-----------|
| `person` | Bangumi 人物 / 公司 / 组合摘要与详情状态 | importer / backfill |
| `character` | Bangumi 角色与作品内组织摘要与详情状态 | importer / backfill |
| `person_alias` | 人物别名及来源有效状态 | importer / backfill |
| `character_alias` | 角色别名及来源有效状态 | importer / backfill |
| `subject_person_credit` | 作品—人物主创职责关系（`person_id` 未解析时为 `NULL` + `name` 占位） | importer |
| `subject_character` | 作品—角色关系 | importer |
| `character_actor` | 作品限定的角色—声优/演员关系 | importer |

### 任务与检索投影表（3）

| 表 | 说明 | 主要写入方 |
|----|------|-----------|
| `job` | 统一任务队列，`type` 区分 `ENTITY_DETAIL` / `SEARCH_INDEX` / `RAG_INDEX`；差异元数据存 `payload_json` | importer / backfill / indexer |
| `search_document` | MySQL `ngram` FULLTEXT 词法投影（按实体类型与版本分行） | indexer |
| `search_index_release` | 索引激活版本指针（**唯一权威**，替代已废弃的 Redis alias） | indexer |

> entity 的 Javadoc 注释需按本脚本描述撰写，详见 [`../.trellis/spec/backend/quality-guidelines.md`](../.trellis/spec/backend/quality-guidelines.md)。

---

## 快速开始

### 初始化数据库（全新空库）

```bash
mysql -u root -p
CREATE DATABASE anime_tracker DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
mysql -u root -p anime_tracker < docs/database/db-schema.sql
```

> 脚本不含幂等 DDL，请勿对非空库执行。

### 存量库结构变更

仓库不提供前向迁移脚本，`docs/database/` 下只有 `db-schema.sql` 一份事实来源。存量库改结构时：

1. 先做可恢复备份（用户数据表 `user` / `user_collection` / `operation_log` 必须单独导出）并确认备份可还原
2. 结构变更经评审后手工执行 `ALTER`
3. 若变更涉及删除/合并派生表（`subject`、`person`、`job` 等可重建数据），推荐直接走重建流程：
   ```bash
   # 备份用户三表 → 全量执行 db-schema.sql（会 DROP 重建全部表）→ 恢复用户三表 → full import 重灌
   cd backend/agent && uv run python -m jobs.importer.main --mode full
   ```
   注意 `db-schema.sql` 是全量脚本，**含 `DROP TABLE IF EXISTS user / user_collection / operation_log`**，整份执行会清空用户数据。

### 浏览接口规范

```bash
# 方式一：直接用编辑器查看
code docs/spec/openapi.yaml

# 方式二：起一个本地 Swagger UI（需 Docker）
docker run -p 8081:8080 -e SWAGGER_JSON=/spec/openapi.yaml \
  -v "$PWD/docs/spec:/spec" swaggerapi/swagger-ui
```

---

## 核心用法示例

### 按领域检索 OpenAPI 路径

`spec/openapi.yaml` 共 69 个路径（`grep -cE '^  /' docs/spec/openapi.yaml` → 69，2026-10-22），按前缀分布：

| 前缀 | 数量 | 说明 |
|------|-------|------|
| `/api/client/auth/*` | 8 | 注册、登录、邮箱验证、刷新、登出、找回与重置密码 |
| `/api/client/subjects/*` | 9 | 列表、搜索、**词法检索**、季度、放送表、批量、详情、年份、剧集 |
| `/api/client/collections/*` | 10 | 收藏 CRUD、计数、追番日程、剧集状态、进度预览与执行 |
| `/api/client/me/*` | 5 | 个人信息、改密、邮箱验证码 |
| `/api/client/tags/*` | 2 | 标签相关 |
| `/api/client/evidence/*` | 2 | `batch`（批量取证据）、`resolve`（解析指定实体证据） |
| `/api/client/files/*` | 1 | 文件上传 |
| `/api/client/agent/*` | 5 | 流式对话与会话管理（由 business 代理到 Agent） |
| `/api/admin/*`（dashboard/subjects/users/import/logs/files 合计） | 16 | 仪表盘、条目、用户、导入、日志、文件 |
| `/api/admin/agent/*` | 10 | 提示词、模型配置、管理员会话 |
| `/actuator/health/liveness` | 1 | Spring Boot 存活探针（运维接口，非业务 API；供 Agent 启动期健康检查） |

> 上表各前缀之和 = 69；改动接口后请重跑上面的 `grep` 命令并同步更新本表与总数。

### 校验建库结果

```sql
-- 确认 20 张表均已存在
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = DATABASE() ORDER BY TABLE_NAME;

-- 确认词法投影的 FULLTEXT 索引已建立
SHOW INDEX FROM search_document;

-- 确认当前激活的索引版本
SELECT * FROM search_index_release;
```

### 对照规范写后端代码

新增 Controller / Service 前先读 [`../.trellis/spec/backend/error-handling.md`](../.trellis/spec/backend/error-handling.md) 与 [`../.trellis/spec/backend/quality-guidelines.md`](../.trellis/spec/backend/quality-guidelines.md)，其中约定了：

- 错误码一律等于 HTTP 状态码，经 `ErrorType` 枚举 + `BizException` 抛出；
- 安全层 401/403 与业务异常的响应路径区别；
- 禁止向客户端透传 SQL、堆栈、resourcePath 等内部细节；
- 中文 Javadoc 注释规范（pojo 模块所有字段必须加注释）。

---

## 常见问题

**Q：初始化脚本和迁移脚本怎么选？**
A：只有初始化脚本。全新空库执行 `database/db-schema.sql`。该脚本是全量 DDL（每条 `CREATE TABLE` 前都有 `DROP TABLE IF EXISTS`），**不要对非空库执行**——它会连同 `user` / `user_collection` / `operation_log` 一起重建。

**Q：已有数据的库怎么改结构？**
A：手工执行 `ALTER`。若变更涉及删除或合并可重建的派生表，走重建流程：备份用户三表 → 全量执行 `db-schema.sql` → 恢复用户三表 → `jobs.importer --mode full` 重灌派生数据。执行前必须确认备份可还原。

**Q：`superpowers/` 目录里的计划文档为什么别人看不到？**
A：该目录已被根 `.gitignore` 忽略，属于本地工作产物，不进入版本控制。`api/`（第三方 Bangumi 文档）同理。

**Q：改了库表后 entity 注释对不上怎么办？**
A：`backend-business` 的 entity Javadoc 要求按 `db-schema.sql` 描述撰写，改表时应同步更新 `pojo/entity/` 下对应类的字段注释。当前 `pojo/entity/` 已有 17 个实体（`job` 表 business 侧不直接读写，故无对应实体）。

**Q：OpenAPI 文件会自动更新吗？**
A：不会。business 未集成 springdoc / Knife4j，`spec/openapi.yaml` 需手工维护，新增或修改接口后请同步更新。

**Q：`job` 表里 `RAG_INDEX` 和 `SEARCH_INDEX` 有什么区别？**
A：两者现在同属 `job` 一张表、靠 `type` 区分。`type='RAG_INDEX'` 是旧版 Subject 索引任务队列；`type='SEARCH_INDEX'` 是通用索引任务队列，支持 SUBJECT / EPISODE / PERSON / CHARACTER 四类实体。`jobs/indexer` 的 `--queue` 参数可选 `legacy` / `search` / `both`（默认 `both`）来分别消费，`search_document` 与 `search_index_release` 只由新链路写入。第三类 `type='ENTITY_DETAIL'` 由 `jobs/backfill` 消费。

**Q：怎么判断检索索引是否处于可用状态？**
A：查 `search_index_release` 中的激活版本，并确认 `search_document` 有对应版本的行。Agent 侧还会探测 Redis 8 的 Vector Set 能力，任一不满足即保持检索关闭（fail-closed）。

---

## 与相邻模块的关联

| 文档 | 关联对象 |
|------|---------|
| [`database/db-schema.sql`](database/db-schema.sql) | `backend/business`（读写业务表）、`backend/agent/jobs/*`（写入导入、回填、索引表） |
| [`spec/openapi.yaml`](spec/openapi.yaml) | `backend/business` 的 Controller 层 |
| [`../.trellis/spec/backend/`](../.trellis/spec/backend/index.md) | `backend/business` 与 `backend/agent` 的编码规范 |
| [`retrospective/`](retrospective/) | 项目级复盘，供全团队参考 |
| `deploy/` | 部署套件（nginx / systemd / 部署方案 / env 生成），本机保留、不随仓库分发 |

其他入口：

- 项目总览：[`../README.md`](../README.md)
- 后端总览：[`../backend/README.md`](../backend/README.md)
- 业务后端：[`../backend/business/README.md`](../backend/business/README.md)
- AI Agent：[`../backend/agent/README.md`](../backend/agent/README.md)
- 数据导入器：[`../backend/agent/jobs/importer/README.md`](../backend/agent/jobs/importer/README.md)

---

## 待补充

1. **缺少前向迁移机制**：`database/` 下只有全量 `db-schema.sql`，历史 `migration-002` / `migration-003` 已移除。当前存量库改结构依赖人工 `ALTER` 或整库重建，没有版本化迁移工具，变更记录也无固定归档位置。
2. **重建流程未脚本化**：备份用户三表 → 全量建库 → 恢复 → full import 这一流程目前只有文档描述，没有可复用的脚本，每次执行靠手工步骤，易漏项。
3. **接口规范的完整性**：`spec/openapi.yaml` 为手工维护，与 `backend/business` 现有 Controller 的一致性未经自动校验，可能存在遗漏或过期定义。
4. **部署尚未脚本化**：`deploy/`（nginx、systemd、`部署方案.md`）为本机保留文件，步骤仍是文档里的手工序列，没有一键脚本；构建位置（本地构建 + scp）依赖操作者纪律，未写成 CI 作业。
4. **旧索引链路的退役计划**：`job` 表中 `type='RAG_INDEX'` 的旧 Subject 兼容队列与 `type='SEARCH_INDEX'` 新链路并存，`--queue` 默认 `both`；旧链路何时下线、`RAG_INDEX` 任务何时停止登记未在代码或文档中标注。
