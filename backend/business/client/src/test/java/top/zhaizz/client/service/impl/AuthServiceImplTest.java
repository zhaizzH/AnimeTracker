package top.zhaizz.client.service.impl;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.util.ReflectionTestUtils;
import top.zhaizz.auth.security.AuthSessionStore;
import top.zhaizz.auth.security.AuthTokenService;
import top.zhaizz.client.constant.ClientRedisKeys;
import top.zhaizz.client.mapper.UserMapper;
import top.zhaizz.client.service.VerificationService;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.infrastructure.redis.RedisUtil;
import top.zhaizz.pojo.dto.auth.*;
import top.zhaizz.pojo.entity.User;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.Optional;
import java.util.concurrent.TimeUnit;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;
import static org.mockito.ArgumentMatchers.*;

class AuthServiceImplTest {

    private static final long NOW = 1_800_000_000_000L;

    private final UserMapper users = mock(UserMapper.class);

    private final PasswordEncoder passwords = mock(PasswordEncoder.class);

    private final RedisUtil redis = mock(RedisUtil.class);

    private final AuthTokenService tokens = mock(AuthTokenService.class);

    private final VerificationService verification = mock(VerificationService.class);

    private final AuthSessionStore sessions = mock(AuthSessionStore.class);

    private final AuthServiceImpl service = new AuthServiceImpl(users, passwords, redis, tokens, verification, sessions);

    @BeforeEach
    void configure() {
        ReflectionTestUtils.setField(service, "clock", Clock.fixed(Instant.ofEpochMilli(NOW), ZoneOffset.UTC));
        ReflectionTestUtils.setField(service, "maxLoginFails", 5);
        ReflectionTestUtils.setField(service, "loginFailWindowMinutes", 5L);
    }

    @Test
    void loginIssuesFirstSession() {
        User user = user();
        when(users.selectOne(any())).thenReturn(user);
        when(passwords.matches("password", "hash")).thenReturn(true);
        when(tokens.issue(7L, "USER", NOW, false)).thenReturn(new AuthTokens("access", "refresh", 90L));
        IssuedAuthSession result = service.login(login());
        assertThat(result.body().getToken()).isEqualTo("access");
        assertThat(result.body().getUser().getId()).isEqualTo(7L);
        assertThat(result.refreshToken()).isEqualTo("refresh");
        assertThat(result.refreshMaxAgeSeconds()).isEqualTo(90L);
        verify(redis).del(ClientRedisKeys.LOGIN_FAIL + "alice");
        verify(tokens).issue(7L, "USER", NOW, false);
    }

    @Test
    void wrongPasswordIncrementsFailures() {
        when(users.selectOne(any())).thenReturn(user());
        assertThatThrownBy(() -> service.login(login())).isInstanceOf(BizException.class).hasMessage("用户名或密码错误");
        verify(redis).incr(ClientRedisKeys.LOGIN_FAIL + "alice", 5L, TimeUnit.MINUTES);
        verifyNoInteractions(tokens);
    }

    @Test
    void lockedLoginSkipsAccountLookup() {
        when(redis.get(ClientRedisKeys.LOGIN_FAIL + "alice")).thenReturn("5");
        assertThatThrownBy(() -> service.login(login())).isInstanceOf(BizException.class).hasMessageContaining("次数过多");
        verifyNoInteractions(users, passwords, tokens);
    }

    @Test
    void disabledAccountCannotLogin() {
        User user = user(); user.setEnabled(false);
        when(users.selectOne(any())).thenReturn(user);
        when(passwords.matches("password", "hash")).thenReturn(true);
        assertThatThrownBy(() -> service.login(login())).isInstanceOf(BizException.class).hasMessage("账号不可用");
        verifyNoInteractions(tokens);
    }

    @Test
    void unverifiedAccountCannotLogin() {
        User user = user(); user.setEmailVerified(false);
        when(users.selectOne(any())).thenReturn(user);
        when(passwords.matches("password", "hash")).thenReturn(true);
        BizException error = catchThrowableOfType(() -> service.login(login()), BizException.class);
        assertThat(error.getCode()).isEqualTo(ErrorType.EMAIL_NOT_VERIFIED.getCode());
        assertThat(error.getData()).isEqualTo(java.util.Map.of("email", "alice@example.test"));
        verifyNoInteractions(tokens);
    }

    @Test
    void refreshPreservesAbsoluteSessionStartAndRejectsReuse() {
        long originalStart = NOW - 60_000L;
        when(sessions.consumeRefresh("old")).thenReturn(Optional.of(new ConsumedRefreshSession(7L, originalStart)), Optional.empty());
        when(users.selectById(7L)).thenReturn(user());
        when(tokens.issue(7L, "USER", originalStart, true)).thenReturn(new AuthTokens("new-access", "new-refresh", 30L));
        IssuedAuthSession result = service.refresh("old");
        assertThat(result.refreshToken()).isEqualTo("new-refresh");
        assertThat(result.refreshMaxAgeSeconds()).isEqualTo(30L);
        var order = inOrder(sessions, users, tokens);
        order.verify(sessions).consumeRefresh("old");
        order.verify(users).selectById(7L);
        order.verify(tokens).issue(7L, "USER", originalStart, true);
        assertThatThrownBy(() -> service.refresh("old")).isInstanceOf(BizException.class).hasMessageContaining("无效或已过期");
        verify(tokens, times(1)).issue(anyLong(), anyString(), anyLong(), anyBoolean());
        verify(users, times(1)).selectById(7L);
    }

    @Test
    void disabledAccountCannotRefresh() {
        when(sessions.consumeRefresh("old")).thenReturn(Optional.of(new ConsumedRefreshSession(7L, NOW - 1000)));
        User user = user(); user.setEnabled(false);
        when(users.selectById(7L)).thenReturn(user);
        assertThatThrownBy(() -> service.refresh("old")).isInstanceOf(BizException.class).hasMessage("账号不可用");
        verify(sessions).consumeRefresh("old");
        verifyNoInteractions(tokens);
    }

    @Test
    void absoluteExpiryFailsRefresh() {
        long originalStart = NOW - 60_000L;
        when(sessions.consumeRefresh("old")).thenReturn(Optional.of(new ConsumedRefreshSession(7L, originalStart)));
        when(users.selectById(7L)).thenReturn(user());
        BizException expired = new BizException(ErrorType.UNAUTHORIZED, "会话已过期");
        when(tokens.issue(7L, "USER", originalStart, true)).thenThrow(expired);
        assertThatThrownBy(() -> service.refresh("old")).isSameAs(expired);
    }

    @Test
    void absentRefreshSkipsStores() {
        assertThatThrownBy(() -> service.refresh(null)).isInstanceOf(BizException.class);
        assertThatThrownBy(() -> service.refresh(" ")).isInstanceOf(BizException.class);
        verifyNoInteractions(sessions, users, tokens);
    }

    @Test
    void logoutRevokesOnlyProvidedTokens() {
        service.logout("access", "refresh");
        verify(sessions).revokeAccess("access");
        verify(sessions).revokeRefresh("refresh");
        service.logout(null, " ");
        service.logout(" ", null);
        verifyNoMoreInteractions(sessions);
        verifyNoInteractions(tokens, users);
    }

    @Test
    void registerSendsCodeBeforeInsertingAccount() {
        when(users.existsByUsername("alice")).thenReturn(false);
        when(users.existsByEmail("alice@example.test")).thenReturn(false);
        when(passwords.encode("password")).thenReturn("hash");
        service.register(register());
        var order = inOrder(verification, users);
        order.verify(verification).sendVerificationCode("alice@example.test");
        order.verify(users).insert(any(User.class));
    }

    @Test
    void registerAbortsBeforeInsertWhenMailFails() {
        when(users.existsByUsername("alice")).thenReturn(false);
        when(users.existsByEmail("alice@example.test")).thenReturn(false);
        BizException unavailable = new BizException(ErrorType.SERVICE_UNAVAILABLE, "验证码发送失败，请稍后重试");
        doThrow(unavailable).when(verification).sendVerificationCode("alice@example.test");
        assertThatThrownBy(() -> service.register(register())).isSameAs(unavailable);
        verify(users, never()).insert(any(User.class));
    }

    @Test
    void resendCodeAllowedForUnverifiedAccount() {
        User user = user(); user.setEmailVerified(false);
        when(users.selectOne(any())).thenReturn(user);
        service.resendCode("alice@example.test");
        verify(verification).sendVerificationCode("alice@example.test");
    }

    @Test
    void resendCodeRejectsUnknownEmail() {
        when(users.selectOne(any())).thenReturn(null);
        BizException error = catchThrowableOfType(() -> service.resendCode("nobody@example.test"), BizException.class);
        assertThat(error.getCode()).isEqualTo(ErrorType.NOT_FOUND.getCode());
        verifyNoInteractions(verification);
    }

    @Test
    void resendCodeRejectsVerifiedEmail() {
        when(users.selectOne(any())).thenReturn(user());
        BizException error = catchThrowableOfType(() -> service.resendCode("alice@example.test"), BizException.class);
        assertThat(error.getCode()).isEqualTo(ErrorType.CONFLICT.getCode());
        verifyNoInteractions(verification);
    }

    private static User user() {
        User user = new User(); user.setId(7L); user.setUsername("alice"); user.setPassword("hash");
        user.setEmail("alice@example.test"); user.setRole("USER"); user.setEmailVerified(true); user.setEnabled(true);
        return user;
    }

    private static RegisterDTO register() {
        RegisterDTO request = new RegisterDTO();
        request.setUsername("alice");
        request.setEmail("alice@example.test");
        request.setPassword("password");
        return request;
    }

    private static LoginDTO login() {
        LoginDTO request = new LoginDTO(); request.setUsername("alice"); request.setPassword("password"); return request;
    }
}
