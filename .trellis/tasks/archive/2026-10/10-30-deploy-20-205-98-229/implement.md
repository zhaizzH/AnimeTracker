# 执行计划

SSH 别名（本机）：
```
SSH="ssh -i C:/Users/zzz/Documents/AzureServer.pem zhaizz@20.205.98.229"
```

每步都要有可观测判据；判据不过就停下报错，不往后滚。

## 0. 前置检查（1 分钟）

- [ ] `sudo docker ps -a` 确认无 `animetracker-*` 残留（有的是旧 volume 数据，保留）
- [ ] `free -m` 记下 available；小于 200MB 则先查谁在吃内存
- [ ] `sudo -n true` 通过

## 1. 口令轮换（10 分钟）

- [ ] 备份 `cp /opt/animetracker/deploy/.env{,.bak}`
- [ ] 生成三个 24 字符口令（MySQL / Redis / MinIO），避免 `/ + =` 保留字符
- [ ] 改 `deploy/.env`，`chmod 600`
- [ ] `sudo docker compose up -d` → 三个容器 `healthy`
- [ ] MySQL 已有账号改密：`ALTER USER 'animetracker'@'%' IDENTIFIED BY '<new>'`；root 同
- [ ] Redis 新口令 `PING` → `PONG`
- [ ] 清掉 `deploy/README.md` 明文口令表
- 判据：`sudo docker compose ps` 三行 `healthy`；`docker exec animetracker-redis redis-cli -a <new> ping` → `PONG`

## 2. 代码与建表（5 分钟）

- [ ] `git clone --depth 1 https://github.com/zhaizzH/AnimeTracker.git /opt/animetracker/src/AnimeTracker`
- [ ] `sudo docker exec -i animetracker-mysql mysql -uroot -p'<new>' anime_tracker < docs/database/db-schema.sql`
- 判据：`SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='anime_tracker'` → 20

## 3. 两份 env（10 分钟）

- [ ] 建 `/opt/animetracker/{business,web/client,web/admin,logs}`
- [ ] 写 `business/business.env`（600）：datasource/redis/minio 指向新口令，
      `AT_JWT_SECRET=$(openssl rand -base64 48)`，`AT_CORS_ORIGINS=http://20.205.98.229`，
      `AT_AUTH_COOKIE_SECURE=false`，`SERVER_ADDRESS=127.0.0.1`
- [ ] 写 `/opt/animetracker/agent.env`（600）：由 `deploy/gen_agent_env.py` 生成，
      覆写 `JWT_SECRET`（同 business）、`DEEPSEEK_API_KEY` 等三 key、`RAG_ENABLED=false`、
      `CORS_ORIGINS=["http://20.205.98.229"]`，`BACKEND_BASE_URL=http://127.0.0.1:8080`
- [ ] `cp agent.env backend/agent/.env`
- 判据：`grep -c JWT_SECRET` 两处；`diff` 两个 secret 值一致（用 `awk` 取值比对，不打印）

## 4. 限内存构建（20 分钟）

- [ ] 后端：`MAVEN_OPTS="-Xmx400m -XX:MaxMetaspaceSize=128m" mvn -B -DskipTests package` → `app/target/app.jar`
- [ ] `cp app/target/app.jar /opt/animetracker/business/app.jar`
- [ ] 前端 `npm ci`（`NODE_OPTIONS=--max-old-space-size=768`）
- [ ] `npm run build -w client` → `client/dist`
- [ ] `npm run build -w admin`（单独一次）
- [ ] `cp -r client/dist/* web/client/`，`admin/dist` 同
- [ ] `uv sync`（`UV_CACHE_DIR=/opt/animetracker/.uv-cache`）
- 判据：`ls -l business/app.jar` 约 60MB+；`web/client/index.html` 存在

## 5. systemd（10 分钟）

- [ ] 从 `docs/deploy/systemd/` 拷三份 unit，改 exec 路径为新机绝对路径
- [ ] `sudo systemctl daemon-reload && sudo systemctl enable --now animetracker-{business,agent,scheduler}`
- 判据：`systemctl is-active` 全 `active`；`journalctl -u animetracker-business | grep "Tomcat started on port 8080"`；
      `journalctl -u animetracker-agent | grep "Application startup complete"`

## 6. nginx（10 分钟）

- [ ] `sudo apt-get install -y nginx`
- [ ] `docs/deploy/nginx/animetracker.conf` 只保留 `:80` server 块，`server_name 20.205.98.229`
- [ ] `sudo nginx -t && sudo systemctl reload nginx`
- 判据：`curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1/` → 200；
      `curl -s -o /dev/null -w '%{http_code}' http://20.205.98.229/api/client/agent/health` → 401（链路通）

## 7. 验收（10 分钟）

- [ ] 登录拿 token（`POST /api/client/auth/login`，先手工建/改一个已验证用户）
- [ ] `POST /api/client/agent/sessions` → 200
- [ ] `POST /api/client/agent/stream` `curl -N` 观测到多条 `data:` 事件且含 `answer`
- [ ] `ss -tlnp`：8080/8090 绑 127.0.0.1；对外只有 80；8081 无监听
- [ ] sample 导入连通：`uv run python -m jobs.importer.main --mode sample`
- [ ] 记录内存占用 `systemctl show ... -p MemoryCurrent`

## 8. 文档去旧机化（10 分钟）

- [ ] `docs/deploy/` 纳入 git（从 `.gitignore` 移除），IP 与路径参数化
- [ ] `部署方案.md` 增加「新机差异」小节
- [ ] 更新 spec 或 `docs/agents/local-env.md` 里与新机相关的事实

## 回滚点

- 步骤 1 后：`mv /opt/animetracker/deploy/.env.bak /opt/animetracker/deploy/.env && sudo docker compose up -d`
- 步骤 6 后：`sudo rm /etc/nginx/conf.d/animetracker.conf && sudo systemctl reload nginx`
- 任意时刻：`sudo systemctl stop animetracker-{business,agent,scheduler}`

---

## 结果（2026-10-30 完成）

全部 0–8 步已执行，判据逐条观测（详见 `docs/deploy/部署方案.md` §0.4/§0.6）。

| 判据 | 实测 |
|---|---|
| 三容器 | mysql / redis / minio 全 `healthy`；口令轮换为四套独立（旧口令 MySQL `Access denied`、Redis `WRONGPASS`） |
| 建表 | 20 张；`ft_search_document_text` FULLTEXT 就位 |
| 公网 | `https://anime.zhaizz.top/` 200（CF → `:80`）；`/api/client/agent/health` 401 |
| 登录 | 200，`at_refresh` 带 `Secure; HttpOnly; SameSite=Lax` |
| SSE | 197 帧（thinking 54 / function_call 6 / answer 137），`is_end=true`，TTFB 5.6s / 全程 11.3s |
| 端口 | 对外仅 80；8080/8090/3306/6379/9000/9001 绑回环；8081 无监听 |
| 常驻内存 | business 147MB / agent 136MB / scheduler 1.2MB |
| 导入 | `--mode recent`：111 条 / 1398 集；封面 `/media/covers/390200.jpg` 公网 200 |

### 偏差与教训

1. **构建移到本地**：服务器仅剩 ~180MB 可用（其它容器在跑），服务器内构建会 OOM 掉别人，改为本地 Maven/Vite + scp。
2. **`--mode sample` 不可用作连通性验证**：先浏览全量 29716 条（298 页 × 4.4s ≈ 22 分钟），
   一次 502 就整批失败（实测 25 分钟失败）。改用 `--mode recent`（3.5 分钟）。
3. **`docker exec -i` 会吞掉调用方的 stdin**：脚本里连续 `docker exec -i ... mysql` 时，
   后续命令被 mysql 当成 SQL 读走 → 脚本静默截断。要么去掉 `-i`，要么显式 `< /dev/null`。
4. **`umask 077` 建的目录**导致 nginx `stat() ... Permission denied` → 500；静态站点目录需显式 755/644。
5. **入口不是裸 IP 而是 Cloudflare 域名**：`AT_CORS_ORIGINS` 不含域名会让 `CookieOriginFilter`
   在 refresh/logout 上 403；`AT_AUTH_COOKIE_SECURE` 应为 `true`（边缘是 HTTPS）。
6. **注册仍被 Resend 挡**：`AT_RESEND_API_KEY` 为空 → 注册 500（用户行已落库，需手工 `UPDATE user SET email_verified=1`）。
