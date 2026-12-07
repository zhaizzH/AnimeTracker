package top.zhaizz.auth.security;

import top.zhaizz.pojo.dto.auth.ConsumedRefreshSession;
import org.apache.commons.codec.digest.DigestUtils;
import org.springframework.stereotype.Component;
import top.zhaizz.auth.constant.AuthRedisKeys;
import top.zhaizz.infrastructure.redis.RedisUtil;

import java.time.Duration;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.TimeUnit;

@Component
public class AuthSessionStore {

    private static final long REFRESH_INDEX_TTL_DAYS = Duration.ofDays(30).toDays();

    private final RedisUtil redis;

    public AuthSessionStore(final RedisUtil redis) {
        this.redis = redis;
    }

    public void saveRefresh(String rawToken, Long userId, long startedAtEpochMs, long ttlMs) {
        String hash = hash(rawToken);
        redis.set(AuthRedisKeys.REFRESH + hash, userId + ":" + startedAtEpochMs, ttlMs, TimeUnit.MILLISECONDS);
        String indexKey = AuthRedisKeys.ACTIVE_REFRESH_TOKENS + userId;
        redis.sadd(indexKey, hash);

        redis.expire(indexKey, REFRESH_INDEX_TTL_DAYS, TimeUnit.DAYS);
    }

    public Optional<ConsumedRefreshSession> consumeRefresh(String rawToken) {
        String hash = hash(rawToken);
        String value = redis.getAndDelete(AuthRedisKeys.REFRESH + hash);
        if (value == null) return Optional.empty();
        String[] fields = value.split(":", 2);
        if (fields.length != 2) return Optional.empty();
        try {
            Long userId = Long.valueOf(fields[0]);
            long startedAt = Long.parseLong(fields[1]);
            redis.srem(AuthRedisKeys.ACTIVE_REFRESH_TOKENS + userId, hash);
            return Optional.of(new ConsumedRefreshSession(userId, startedAt));
        } catch (NumberFormatException e) {
            return Optional.empty();
        }
    }

    public void revokeRefresh(String rawToken) {
        String hash = hash(rawToken);
        String value = redis.getAndDelete(AuthRedisKeys.REFRESH + hash);
        if (value == null) return;
        String[] fields = value.split(":", 2);
        if (fields.length == 2) redis.srem(AuthRedisKeys.ACTIVE_REFRESH_TOKENS + fields[0], hash);
    }

    public void revokeAccess(String rawToken) {
        String hash = hash(rawToken);
        String userId = redis.get(AuthRedisKeys.TOKEN + hash);
        redis.del(AuthRedisKeys.TOKEN + hash);
        if (userId != null) redis.srem(AuthRedisKeys.ACTIVE_TOKENS + userId, hash);
    }

    public void revokeAll(Long userId) {
        String accessKey = AuthRedisKeys.ACTIVE_TOKENS + userId;
        Set<String> accessHashes = redis.smembers(accessKey);
        if (accessHashes != null) for (String hash : accessHashes) redis.del(AuthRedisKeys.TOKEN + hash);
        redis.del(accessKey);
        String refreshKey = AuthRedisKeys.ACTIVE_REFRESH_TOKENS + userId;
        Set<String> refreshHashes = redis.smembers(refreshKey);
        if (refreshHashes != null) for (String hash : refreshHashes) redis.del(AuthRedisKeys.REFRESH + hash);
        redis.del(refreshKey);
    }

    private String hash(String rawToken) { return DigestUtils.sha256Hex(rawToken); }
}
