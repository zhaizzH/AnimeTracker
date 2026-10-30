# 技术设计：新机部署形态

## 拓扑

```
公网 :80 ──► nginx ──┬── /            → /opt/animetracker/web/client  (SPA, try_files)
                     ├── /assets/     → 同上，1y immutable
                     ├── /media/      → 127.0.0.1:9000/animetracker-cover/
                     └── /api/        → 127.0.0.1:8080 (business, SSE 不缓冲)

business 127.0.0.1:8080 ──HTTP──► agent 127.0.0.1:8090
scheduler（systemd，常驻 60s 轮询）── subprocess ──► importer / indexer / backfill

MySQL 127.0.0.1:3306 ┐
Redis 127.0.0.1:6379 ├─ Docker（compose 已在 /opt/animetracker/deploy）
MinIO 0.0.0.0:9000   ┘   ← 只有 9000 对外（浏览器取封面），9001 回环
```

管理端 `admin` 也构建产出到 `web/admin`，但**不配 server 块**、不开端口；需要时
`ssh -L 8081:127.0.0.1:8081` 隧道访问（本任务内可选：只部署静态文件，不配 nginx）。

## 关键契约

| 契约 | 值 | 违反后果 |
|---|---|---|
| `frontend/packages/shared/src/api/http.ts:7` | `baseURL: '/api'` | 改跨域地址 → Cookie 与 CORS 全崩，故只能同源反代 |
| business ↔ agent JWT | `AT_JWT_SECRET` == `JWT_SECRET`，逐字节 | 所有 AI 对话 401 |
| agent 解码算法 | 需含 HS512（64 字节密钥触发） | 已修（`algorithms=["HS256","HS384","HS512"]`） |
| SSE 反代三行 | `proxy_buffering off` / `proxy_cache off` / `proxy_read_timeout 3600s` | 前端不出字，或 60s 掐断 |
| Redis DB 号 | business `1`，agent `.env` 里 `REDIS_URL` 的库号需一致 | 白名单/暂存态对不上，token 一律 401 |
| MySQL 认证 | `caching_sha2_password` → JDBC 需 `allowPublicKeyRetrieval=true` | `Public Key Retrieval is not allowed` |

## 口令轮换设计

现状：三个服务共用一个口令，且明文写在 `deploy/README.md`。目标：三个独立随机口令。

- 生成：`openssl rand -base64 24 | tr -d '/+=' | head -c 24`（避免 JDBC URL 与 Redis URL 里的保留字符）
- 落点：`deploy/.env`（600）、`business/business.env`（600）、`agent.env`（600）
- `deploy/README.md` 中的明文口令表删除，改为「见 `.env`」
- MySQL 里已有 `animetracker` 账号，轮换后需 `ALTER USER ... IDENTIFIED BY`（volume 已有数据，改 `.env` 不会自动生效）
- MinIO root 口令改动需要重建容器（`MINIO_ROOT_USER/PASSWORD` 仅首启用），volume 不要删

## systemd 路径适配（旧机 → 新机）

| 项 | 旧机 104.208.115.195 | 新机 20.205.98.229 |
|---|---|---|
| java | `/home/zhaizz/.local/opt/jdk21/bin/java` | `/usr/bin/java` |
| uv | `/home/zhaizz/.local/bin/uv` | `/usr/local/bin/uv` |
| mvn | `~/.local/opt/maven/bin/mvn` | `/usr/local/bin/mvn` |
| 仓库 | `/opt/animetracker/src/AnimeTracker` | 同（保持一致） |
| 磁盘 | 数据盘 sdb `/opt/animetracker` | 单盘 `/dev/sda1`，`/opt` 在根分区 |

`MemoryMax`：business 448M / agent 320M / scheduler 512M 沿用。新机物理内存 853MB，
与旧机同档，沿用即可；但要先确认宿主机其它服务（qinglong / rewards）占用后再定。

## 构建内存策略

853MB 物理下唯一可行序列（实测自旧机，同档内存）：

1. 先起 compose（MySQL/Redis/MinIO 合计约 300–400MB），等 health
2. 构建期**不起** business/agent（省 ~280MB）
3. Maven：`MAVEN_OPTS="-Xmx400m -XX:MaxMetaspaceSize=128m"`（约 50s）
4. 前端：`npm ci` → `build -w client`（约 1m20s）→ 单独再跑 `build -w admin`（约 40s），
   `NODE_OPTIONS=--max-old-space-size=768`；合并 `npm run build` 会 SIGABRT(134)
5. 构建完成后再 `enable --now` 三个 unit

## 回滚

- 中间件：`sudo docker compose down` 只删容器，`data/` 绑定挂载保留；`.env` 口令改动前先备份 `.env.bak`
- 应用：systemd 三 unit 独立，`systemctl stop` 即回退到「只有静态站 + 中间件」
- 前端：`web/client` 先 `cp -r` 到 `web/client.prev`，异常时回切
- 全量回滚到旧机：DNS/IP 未变，旧机 `104.208.115.195` 部署未动，可用作对照

## 待定（执行中确认）

- `AT_RESEND_*`：不配则注册走邮箱验证码会 500，需确认是否接受「仅手工建账号」
- 是否存在 DNS 记录可指向新 IP（影响 Cookie Secure 与 CORS origin 写法）
