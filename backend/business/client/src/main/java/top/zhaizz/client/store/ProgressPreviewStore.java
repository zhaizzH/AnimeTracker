package top.zhaizz.client.store;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import top.zhaizz.client.model.ProgressPreviewSnapshot;
import top.zhaizz.client.model.ProgressPreviewStatus;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.client.constant.CollectionRedisKeys;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.infrastructure.redis.RedisUtil;

import java.time.Duration;
import java.time.OffsetDateTime;
import java.util.Optional;
import java.util.concurrent.TimeUnit;

@Component
public class ProgressPreviewStore {

    private static final Logger log = LoggerFactory.getLogger(ProgressPreviewStore.class);

    private static final Duration PREVIEW_TTL = Duration.ofMinutes(10);

    private static final long EXECUTE_LOCK_TTL_SECONDS = 30L;

    private final RedisUtil redisUtil;

    private final ObjectMapper objectMapper;

    public ProgressPreviewStore(RedisUtil redisUtil, ObjectMapper objectMapper) {
        this.redisUtil = redisUtil;
        this.objectMapper = objectMapper;
    }

    public void save(ProgressPreviewSnapshot snapshot, Duration ttl) {
        redisUtil.set(previewKey(snapshot.getUserId(), snapshot.getPreviewId()),
                toJson(snapshot), ttl.toMinutes(), TimeUnit.MINUTES);
    }

    public void saveCompleted(ProgressPreviewSnapshot snapshot) {
        redisUtil.set(previewKey(snapshot.getUserId(), snapshot.getPreviewId()),
                toJson(snapshot), PREVIEW_TTL.toMinutes(), TimeUnit.MINUTES);
    }

    public Optional<ProgressPreviewSnapshot> find(Long userId, String previewId) {
        String json = redisUtil.get(previewKey(userId, previewId));
        if (json == null) return Optional.empty();
        try {
            return Optional.ofNullable(objectMapper.readValue(json, ProgressPreviewSnapshot.class));
        } catch (JsonProcessingException e) {
            log.error("收藏进度预览反序列化失败: userId={}, previewId={}", userId, previewId, e);
            throw new BizException(ErrorType.INTERNAL_ERROR, "预览状态读取失败");
        }
    }

    public void invalidate(Long userId, String previewId) {
        find(userId, previewId).ifPresent(s -> {
            s.setStatus(ProgressPreviewStatus.INVALIDATED);
            long ttlSeconds = s.getExpiresAt() == null ? PREVIEW_TTL.toSeconds()
                    : Math.max(0, Duration.between(OffsetDateTime.now(), s.getExpiresAt()).getSeconds());
            redisUtil.set(previewKey(userId, previewId), toJson(s), ttlSeconds, TimeUnit.SECONDS);
        });
    }

    public boolean tryLock(Long userId, String previewId) {
        return redisUtil.setIfAbsent(lockKey(userId, previewId), "1", EXECUTE_LOCK_TTL_SECONDS, TimeUnit.SECONDS);
    }

    public void unlock(Long userId, String previewId) {
        redisUtil.del(lockKey(userId, previewId));
    }

    private String previewKey(Long userId, String previewId) {
        return CollectionRedisKeys.PROGRESS_PREVIEW + userId + ":" + previewId;
    }

    private String lockKey(Long userId, String previewId) {
        return CollectionRedisKeys.PROGRESS_LOCK + userId + ":" + previewId;
    }

    private String toJson(ProgressPreviewSnapshot snapshot) {
        try {
            return objectMapper.writeValueAsString(snapshot);
        } catch (JsonProcessingException e) {
            throw new BizException(ErrorType.INTERNAL_ERROR, "预览状态序列化失败");
        }
    }
}
