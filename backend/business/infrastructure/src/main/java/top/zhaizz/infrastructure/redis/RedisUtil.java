package top.zhaizz.infrastructure.redis;

import jakarta.annotation.Resource;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

import java.util.Set;
import java.util.concurrent.TimeUnit;

@Component
public class RedisUtil {

    @Resource
    private StringRedisTemplate stringRedisTemplate;

    public void set(String key, String value) {
        stringRedisTemplate.opsForValue().set(key, value);
    }

    public void set(String key, String value, long ttl, TimeUnit unit) {
        stringRedisTemplate.opsForValue().set(key, value, ttl, unit);
    }

    public boolean setIfAbsent(String key, String value, long ttl, TimeUnit unit) {
        return Boolean.TRUE.equals(stringRedisTemplate.opsForValue().setIfAbsent(key, value, ttl, unit));
    }

    public String get(String key) {
        return stringRedisTemplate.opsForValue().get(key);
    }

    public void expire(String key, long timeout, TimeUnit unit) {
        stringRedisTemplate.expire(key, timeout, unit);
    }

    public String getAndDelete(String key) {
        return stringRedisTemplate.opsForValue().getAndDelete(key);
    }

    public Long incr(String key) {
        return stringRedisTemplate.opsForValue().increment(key);
    }

    public Long incr(String key, long ttl, TimeUnit unit) {
        Long value = stringRedisTemplate.opsForValue().increment(key);
        if (value != null && value == 1) {
            stringRedisTemplate.expire(key, ttl, unit);
        }
        return value;
    }

    public void del(String key) {
        stringRedisTemplate.delete(key);
    }

    public Boolean exists(String key) {
        return stringRedisTemplate.hasKey(key);
    }

    public Set<String> smembers(String key) {
        return stringRedisTemplate.opsForSet().members(key);
    }

    public void sadd(String key, String... values) {
        stringRedisTemplate.opsForSet().add(key, values);
    }

    public void srem(String key, String... values) {
        stringRedisTemplate.opsForSet().remove(key, (Object[]) values);
    }
}
