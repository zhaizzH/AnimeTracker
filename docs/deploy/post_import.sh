#!/usr/bin/env bash
# 全量导入结束后的一次性收尾。幂等，可重复执行。
# 用法：bash /opt/animetracker/post_import.sh
set -euo pipefail

: "${MYSQL_ROOT_PASSWORD:?先 export MYSQL_ROOT_PASSWORD（见 /opt/animetracker/.secrets）}"
MYSQL="sudo docker exec -i animetracker-mysql mysql -uroot -p${MYSQL_ROOT_PASSWORD} anime_tracker"
LOG=/opt/animetracker/logs/full.log

echo "=== 1. 导入是否仍在跑 ==="
if systemctl is-active --quiet at-import-full; then
  echo "at-import-full 仍 active，先等它结束再跑本脚本"
  tail -1 "$LOG"
  exit 1
fi
echo "已结束，ExecMainStatus=$(systemctl show at-import-full -p ExecMainStatus --value)"
tail -3 "$LOG"

echo "=== 2. 补修导入期间新写入的内网 URL（旧代码在内存中，改不掉） ==="
$MYSQL 2>/dev/null <<'SQL'
SELECT COUNT(*) AS legacy_before FROM subject WHERE image LIKE "http://127.0.0.1:9000/anime-tracker/%";
UPDATE subject
SET image = CONCAT("/media/", SUBSTRING(image, LENGTH("http://127.0.0.1:9000/anime-tracker/") + 1))
WHERE image LIKE "http://127.0.0.1:9000/anime-tracker/%";
SELECT ROW_COUNT() AS updated;
SELECT COUNT(*) AS legacy_after FROM subject WHERE image LIKE "http://127.0.0.1:9000%";
SQL

echo "=== 3. 封面统计 ==="
$MYSQL 2>/dev/null -e "SELECT COUNT(*) total, SUM(image LIKE '/media/covers/%') relative_ok, SUM(image_storage_status='STORED') stored, SUM(image_storage_status='MISSING') missing FROM subject;"

echo "=== 4. 抽查反代 ==="

: "${PUBLIC_URL:?先 export PUBLIC_URL（如 https://anime.zhaizz.top）}"
curl -s -o /dev/null -w "  /media -> %{http_code} %{size_download}B\n" "$PUBLIC_URL/media/covers/244.jpg"

echo "=== 5. 磁盘 / 内存 ==="
df -h / /opt/animetracker | grep -v Filesystem
free -m | head -3

echo "=== 6. 数据质量报告（需 RAG 可用；嵌入额度耗尽可跳过） ==="
echo "  手动跑：cd /opt/animetracker/src/AnimeTracker/backend/agent && uv run python -m jobs.importer.quality"

echo "=== 7. 待办（代码已更新，但服务器产物未重建） ==="
cat <<'TODO'
  [ ] Java 重建并重启 business —— 上传头像/封面仍会用旧 endpoint 拼 URL
      cd /opt/animetracker/src/AnimeTracker/backend/business
      MAVEN_OPTS="-Xmx400m -XX:MaxMetaspaceSize=128m" ~/.local/opt/maven/bin/mvn -q -B -DskipTests package
      cp app/target/app.jar /opt/animetracker/business/app.jar
      sudo systemctl restart animetracker-business
  [ ] agent 重启使 MINIO_PUBLIC_BASE_URL 生效（.env 已追加）
      sudo systemctl restart animetracker-agent
  [ ] Azure NSG 放行 8081
  [ ] 建超管：UPDATE user SET role='ADMIN', email_verified=1 WHERE id=1;
  [ ] 轮换泄漏密钥（DeepSeek / DashScope / DB / MinIO / Redis / Bangumi token）
  [ ] Resend 换生产 key；百炼充值或 RAG_ENABLED=false
TODO
