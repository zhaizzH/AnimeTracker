package top.zhaizz.infrastructure.ratelimit;

import org.springframework.stereotype.Component;
import top.zhaizz.infrastructure.redis.RedisUtil;

import java.util.concurrent.TimeUnit;

@Component
public class RateLimiter {

    private final RedisUtil redisUtil;

    public RateLimiter(final RedisUtil redisUtil) {
        this.redisUtil = redisUtil;
    }

    public boolean allowOrCount(String bucket, int limit, int windowSeconds) {
        Long count = redisUtil.incr(RateLimitKeys.RATE_LIMIT + bucket, windowSeconds, TimeUnit.SECONDS);
        return count == null || count <= limit;
    }

    public void reset(String bucket) {
        redisUtil.del(RateLimitKeys.RATE_LIMIT + bucket);
    }
}
