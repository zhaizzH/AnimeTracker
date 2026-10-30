-- 修复存量封面 URL：SDK 内网端点 → 反向代理前缀。
--
-- 背景：导入器把 MINIO_ENDPOINT（127.0.0.1:9000）直接拼进 subject.image，
-- 浏览器无法访问用户本机 9000 端口，所有封面 404。
-- 代码侧已改为写根相对路径 /media/<object>（见 importer/storage.py 的 MINIO_PUBLIC_BASE_URL），
-- 本脚本负责把升级前导入的存量行改写为同一形态。
--
-- 为何用相对路径：主机/IP/域名变更时无需再动数据，:80 与 :8081 同源可用。
-- 幂等：WHERE 只匹配旧前缀，重复执行为 0 行。
-- 顺序：先执行本脚本，再跑 quality.py；否则 quality 会把旧 URL 判为未识别封面。

-- 1) 备份待改行数，便于回滚核对
SELECT COUNT(*) AS legacy_cover_rows
FROM subject
WHERE image LIKE 'http://127.0.0.1:9000/anime-tracker/%';

-- 2) 改写为反代前缀（前缀已映射到桶根，故去掉桶名段）
UPDATE subject
SET image = CONCAT('/media/', SUBSTRING(image, LENGTH('http://127.0.0.1:9000/anime-tracker/') + 1))
WHERE image LIKE 'http://127.0.0.1:9000/anime-tracker/%';

-- 3) 校验：应无残留
SELECT COUNT(*) AS remaining_legacy
FROM subject
WHERE image LIKE 'http://127.0.0.1:9000%';

-- 4) 抽查
SELECT id, name, image, image_storage_status
FROM subject
WHERE image LIKE '/media/covers/%'
LIMIT 5;

-- 回滚（如已改为相对路径且需要退回绝对端点）：
-- UPDATE subject
-- SET image = CONCAT('http://127.0.0.1:9000/anime-tracker/', SUBSTRING(image, LENGTH('/media/') + 1))
-- WHERE image LIKE '/media/covers/%';
