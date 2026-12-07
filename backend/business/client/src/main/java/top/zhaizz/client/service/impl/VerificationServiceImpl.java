package top.zhaizz.client.service.impl;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import top.zhaizz.infrastructure.email.EmailGateway;
import top.zhaizz.client.mapper.UserMapper;
import top.zhaizz.client.service.VerificationService;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.infrastructure.ratelimit.RateLimiter;
import top.zhaizz.client.constant.ClientRedisKeys;
import top.zhaizz.infrastructure.redis.RedisUtil;
import top.zhaizz.pojo.entity.User;

import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.concurrent.TimeUnit;

@Service
public class VerificationServiceImpl implements VerificationService {

    private static final Logger log = LoggerFactory.getLogger(VerificationServiceImpl.class);

    private final RedisUtil redisUtil;

    private final UserMapper userMapper;

    private final EmailGateway emailGateway;

    private final RateLimiter rateLimiter;

    public VerificationServiceImpl(RedisUtil redisUtil, UserMapper userMapper,
                                   EmailGateway emailGateway, RateLimiter rateLimiter) {
        this.redisUtil = redisUtil;
        this.userMapper = userMapper;
        this.emailGateway = emailGateway;
        this.rateLimiter = rateLimiter;
    }

    private static final long CODE_TTL_MINUTES = 5;

    private static final int CODE_LENGTH = 6;

    private static final String ALPHANUMERIC = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789";

    private static final SecureRandom RANDOM = new SecureRandom();

    private String generateCode() {
        StringBuilder code = new StringBuilder(CODE_LENGTH);
        for (int i = 0; i < CODE_LENGTH; i++) {
            code.append(ALPHANUMERIC.charAt(RANDOM.nextInt(ALPHANUMERIC.length())));
        }
        return code.toString();
    }

    @Override
    public void sendVerificationCode(String email) {

        String code = generateCode();

        redisUtil.set(ClientRedisKeys.EMAIL + email, code, CODE_TTL_MINUTES, TimeUnit.MINUTES);

        try {
            emailGateway.send(email, "[AnimeTracker] 邮箱验证码",
                    "你的验证码是：" + code + "\n\n此验证码5分钟内有效，请勿泄露给他人。");
        } catch (Exception e) {
            redisUtil.del(ClientRedisKeys.EMAIL + email);
            log.error("验证码邮件发送失败", e);
            throw new BizException(ErrorType.SERVICE_UNAVAILABLE, "验证码发送失败，请稍后重试");
        }
    }

    @Override
    public void verifyEmail(String email, String code) {
        String bucket = "verify:email:" + email;
        if (!rateLimiter.allowOrCount(bucket, 5, 300)) {
            throw new BizException(ErrorType.TOO_MANY_REQUESTS, "尝试次数过多，请 5 分钟后再试");
        }

        String storedCode = redisUtil.get(ClientRedisKeys.EMAIL + email);

        if (storedCode == null) {
            throw new BizException(ErrorType.VERIFICATION_FAILED, "验证码已过期，请重新发送");
        }

        if (!storedCode.equalsIgnoreCase(code)) {
            throw new BizException(ErrorType.VERIFICATION_FAILED, "验证码不正确");
        }
        rateLimiter.reset(bucket);

        redisUtil.del(ClientRedisKeys.EMAIL + email);

        User user = userMapper.selectOne(
                new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<User>()
                        .eq(User::getEmail, email)
        );
        if (user == null) {
            throw new BizException(ErrorType.NOT_FOUND, "用户不存在");
        }
        user.setEmailVerified(true);
        user.setUpdatedAt(LocalDateTime.now());
        userMapper.updateById(user);
    }

    @Override
    public void sendEmailChangeCode(Long userId, String newEmail) {
        newEmail = newEmail.toLowerCase();

        if (userMapper.existsByEmail(newEmail)) {
            throw new BizException(ErrorType.CONFLICT, "该邮箱已被其他账号使用");
        }

        String code = generateCode();

        redisUtil.set(ClientRedisKeys.EMAIL_CHANGE + userId + ":" + newEmail, code, CODE_TTL_MINUTES, TimeUnit.MINUTES);

        try {
            emailGateway.send(newEmail, "[AnimeTracker] 邮箱修改验证码",
                    "你正在修改邮箱绑定，验证码是：" + code + "\n\n此验证码5分钟内有效，请勿泄露给他人。");
        } catch (Exception e) {
            redisUtil.del(ClientRedisKeys.EMAIL_CHANGE + userId + ":" + newEmail);
            log.error("验证码邮件发送失败", e);
            throw new BizException(ErrorType.SERVICE_UNAVAILABLE, "验证码发送失败，请稍后重试");
        }
    }

    @Override
    @Transactional
    public void verifyEmailChangeCode(Long userId, String newEmail, String code) {
        newEmail = newEmail.toLowerCase();

        String bucket = "verify:change:" + userId + ":" + newEmail;
        if (!rateLimiter.allowOrCount(bucket, 5, 300)) {
            throw new BizException(ErrorType.TOO_MANY_REQUESTS, "尝试次数过多，请 5 分钟后再试");
        }

        String storedCode = redisUtil.get(ClientRedisKeys.EMAIL_CHANGE + userId + ":" + newEmail);
        if (storedCode == null) {
            throw new BizException(ErrorType.VERIFICATION_FAILED, "验证码已过期，请重新发送");
        }
        if (!storedCode.equalsIgnoreCase(code)) {
            throw new BizException(ErrorType.VERIFICATION_FAILED, "验证码不正确");
        }
        rateLimiter.reset(bucket);

        if (userMapper.existsByEmail(newEmail)) {
            throw new BizException(ErrorType.CONFLICT, "该邮箱已被其他账号使用");
        }

        redisUtil.del(ClientRedisKeys.EMAIL_CHANGE + userId + ":" + newEmail);

        User user = userMapper.selectById(userId);
        if (user == null) {
            throw new BizException(ErrorType.NOT_FOUND, "用户不存在");
        }
        String oldEmail = user.getEmail();

        user.setEmail(newEmail);
        user.setEmailVerified(true);
        user.setUpdatedAt(LocalDateTime.now());
        userMapper.updateById(user);

        if (oldEmail != null && !oldEmail.isEmpty()) {
            try {
                emailGateway.send(oldEmail, "[AnimeTracker] 邮箱变更通知",
                        "你的 AnimeTracker 账号邮箱已变更为：" + newEmail + "\n\n如非本人操作，请立即联系管理员。");
            } catch (Exception e) {

                log.warn("旧邮箱通知发送失败: {}", oldEmail, e);
            }
        }
    }

    @Override
    public void sendPasswordResetCode(String email) {
        String code = generateCode();
        redisUtil.set(ClientRedisKeys.PASSWORD_RESET + email, code, CODE_TTL_MINUTES, TimeUnit.MINUTES);

        try {
            emailGateway.send(email, "[AnimeTracker] 密码重置验证码",
                    "你的密码重置验证码是：" + code + "\n\n此验证码5分钟内有效，请勿泄露给他人。");
        } catch (Exception e) {
            redisUtil.del(ClientRedisKeys.PASSWORD_RESET + email);
            log.error("验证码邮件发送失败", e);
            throw new BizException(ErrorType.SERVICE_UNAVAILABLE, "验证码发送失败，请稍后重试");
        }
    }

    @Override
    public void verifyPasswordResetCode(String email, String code) {
        String bucket = "verify:reset:" + email;
        if (!rateLimiter.allowOrCount(bucket, 5, 300)) {
            throw new BizException(ErrorType.TOO_MANY_REQUESTS, "尝试次数过多，请 5 分钟后再试");
        }
        String storedCode = redisUtil.get(ClientRedisKeys.PASSWORD_RESET + email);

        if (storedCode == null) {
            throw new BizException(ErrorType.VERIFICATION_FAILED, "验证码已过期，请重新发送");
        }

        if (!storedCode.equalsIgnoreCase(code)) {
            throw new BizException(ErrorType.VERIFICATION_FAILED, "验证码不正确");
        }
        rateLimiter.reset(bucket);
    }
}
