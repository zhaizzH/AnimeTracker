package top.zhaizz.auth.security;

import java.security.SecureRandom;
import java.time.Clock;
import java.util.HexFormat;
import java.util.concurrent.TimeUnit;
import org.apache.commons.codec.digest.DigestUtils;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import top.zhaizz.auth.constant.AuthRedisKeys;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.infrastructure.redis.RedisUtil;
import top.zhaizz.pojo.dto.auth.AuthTokens;

@Service
public class AuthTokenService {

    private final JwtTokenProvider jwtTokenProvider;

    private final RedisUtil redis;

    private final AuthSessionStore sessionStore;

    @Value("${jwt.expiration}")
    private long jwtExpiration;

    @Value("${jwt.refresh-expiration}")
    private long jwtRefreshExpiration;

    @Value("${jwt.max-session-expiration}")
    private long jwtMaxSessionExpiration;

    private Clock clock = Clock.systemUTC();

    private static final SecureRandom SECURE_RANDOM = new SecureRandom();

    public AuthTokenService(final JwtTokenProvider jwtTokenProvider, final RedisUtil redis, final AuthSessionStore sessionStore) {
        this.jwtTokenProvider = jwtTokenProvider;
        this.redis = redis;
        this.sessionStore = sessionStore;
    }

    public AuthTokens issue(Long userId, String role, long startedAtEpochMs, boolean refreshing) {
        long refreshTtlMs = jwtRefreshExpiration;
        if (refreshing) {
            long remaining = Math.addExact(startedAtEpochMs, jwtMaxSessionExpiration) - clock.millis();
            if (remaining <= 0) throw new BizException(ErrorType.UNAUTHORIZED, "登录会话已达到最长有效期");
            refreshTtlMs = Math.min(refreshTtlMs, remaining);
        }
        String accessToken = jwtTokenProvider.generateToken(userId, role);
        String accessHash = DigestUtils.sha256Hex(accessToken);
        redis.set(AuthRedisKeys.TOKEN + accessHash, userId.toString(), jwtExpiration, TimeUnit.MILLISECONDS);
        redis.sadd(AuthRedisKeys.ACTIVE_TOKENS + userId, accessHash);
        String refreshToken = generateRefreshToken();
        sessionStore.saveRefresh(refreshToken, userId, startedAtEpochMs, refreshTtlMs);
        return new AuthTokens(accessToken, refreshToken, Math.max(1, refreshTtlMs / 1000));
    }

    private String generateRefreshToken() {
        byte[] bytes = new byte[32];
        SECURE_RANDOM.nextBytes(bytes);
        return HexFormat.of().formatHex(bytes);
    }
}
