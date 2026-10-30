# 部署到新服务器 20.205.98.229：中间件口令轮换 + 全栈上线

## Goal

把 AnimeTracker 全栈（business + agent + scheduler + client SPA）部署到新 Azure 虚拟机
`20.205.98.229`，公网只开放 `:80` 用户端；管理端只走 SSH 隧道。

**为什么换机**：旧机 `104.208.115.195` 的部署套件（nginx conf / systemd unit / env 母本）
写死了旧机路径与 IP，且服务器本地不随仓库分发。本任务把它重做成对新机可复现的形态，
并把 `docs/deploy/` 纳入版本控制。

## Background（2026-10-30 实测事实）

新机状态（已 SSH 探测，TrustedHost 以 `AzureServer.pem` 登录 `zhaizz`，`sudo` 免密）：

| 项 | 事实 |
|---|---|
| 系统 | Debian 12，2 核，853MB 物理 + 5GB swap（`vm.swappiness=60`），`/` 63G 用 19% |
| 已装 | `java` 21 (Temurin, `/usr/bin/java`)、Maven 3.9.16、Node 22.23.3、npm 10.9.9、uv 0.13.0、Python 3.11.2、git、docker |
| 缺 | nginx（`apt` 候选 1.22.1-9+deb12u10）、仓库未 clone、无 `animetracker-*` systemd unit |
| 已有 | `/opt/animetracker/deploy/`：`compose.yml`（MySQL 8.4 / Redis 8 / MinIO bitnamilegacy）、`.env`、`mysql/init/00-init.sql`、`data/mysql` 已初始化 106M |
| 容器 | **未运行**，`docker ps -a` 只有 `qinglong` 与 `microsoft-rewards-script` |
| docker 权限 | `zhaizz` **不在** `docker` 组 → 一律 `sudo docker` |
| 端口 | 80 / 8080 / 8090 / 8081 全空；已占用 5700、5244、1080、1081、36495（与本项目无关） |
| 现存口令 | MySQL/Redis/MinIO **共用**一个弱口令，且在 `deploy/README.md` 里明文写着 |

仓库侧可复用资产：`docs/deploy/{nginx,systemd,gen_agent_env.py,post_import.sh,部署方案.md}`，
`docs/database/db-schema.sql`（20 张表，含 `ngram` FULLTEXT），本机 `backend/agent/.env` 里已有
`DEEPSEEK_API_KEY` / `DASHSCOPE_API_KEY` / `BANGUMI_ACCESS_TOKEN` 三个可用 key。

## Requirements

1. 中间件：用已有 compose 起三个容器，**口令轮换为三个独立随机强口令**，`.env` 权限 600，
   并清掉 `deploy/README.md` 中的明文口令。
2. 应用：clone `github.com/zhaizzH/AnimeTracker` 到 `/opt/animetracker/src/AnimeTracker`，
   灌 `db-schema.sql` 建 20 张表。
3. 构建：服务器内构建，**必须限内存**（853MB 机不限必 OOM）：Maven `-Xmx400m`；
   前端 `NODE_OPTIONS=--max-old-space-size=768` 且 client / admin **分两次**跑。
4. 配置：`/opt/animetracker/business/business.env` 与 `/opt/animetracker/agent.env`，
   `AT_JWT_SECRET` 与 `JWT_SECRET` 逐字节一致。
5. 常驻：三份 systemd unit（business / agent / scheduler），路径按新机改正
   （`/usr/bin/java`、`/usr/local/bin/uv`），带 `MemoryMax` 与 `Restart=always`。
6. 入口：nginx 装好，`:80` 服务 client SPA + `/api/` 反代 business + `/media/` 反代 MinIO；
   `server_name` 用 `20.205.98.229`。**不开放 8081**。
7. `docs/deploy/` 去旧机化：IP 与 exec 路径参数化，纳入 git。

## Acceptance Criteria

- [ ] `sudo docker compose ps` 三个容器 `healthy`，MySQL `ngram_token_size=2`，Redis `PING` → `PONG`
- [ ] `mysql -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='anime_tracker'"` → 20
- [ ] 三个口令互不相同，且不在任何 tracked 文件里出现明文
- [ ] `curl -s -o /dev/null -w '%{http_code}' http://20.205.98.229/` → 200，SPA 返回 `index.html`
- [ ] `curl http://20.205.98.229/api/client/agent/health` 不再返回连接错误（401 未认证即通）
- [ ] `http://20.205.98.229/api/*` 的 SSE 逐 token 到达（`curl -N` 观测到多条 `data:`，非一次性整包）
- [ ] `systemctl is-active animetracker-{business,agent,scheduler}` 全 `active`
- [ ] `ss -tlnp` 显示 8080 / 8090 只绑 `127.0.0.1`，对外仅 80；8081 不可达
- [ ] 登录 → 建会话 → 发一条对话 → 拿到 `answer` 事件（端到端通）
- [ ] `docs/deploy/` 下不再出现 `104.208.115.195` 作为唯一事实，新机可照文档重跑

## Out of Scope

- HTTPS / 域名：本次仅 HTTP（`AT_AUTH_COOKIE_SECURE=false`），上线 HTTPS 作为后续任务
- 管理端公网暴露：本次只开 SSH 隧道
- Bangumi 全量导入：先 `--mode sample` 验连通即可，全量走 scheduler 每日任务
- RAG 索引激活：DashScope 额度问题未解，`RAG_ENABLED=false`
- 备份/监控/日志采集

## 风险

- 853MB 内存下构建 + 三容器 + 本项目三服务同时在线余量很小，构建期若已占满需先停 agent
- 该机另有 `qinglong`、`microsoft-rewards-script`、`openlist`、`hermes` 类服务，OOM killer 可能波及本项目容器
