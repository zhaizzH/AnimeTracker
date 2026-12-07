package top.zhaizz.client.constant;

public final class ClientRedisKeys {

    private ClientRedisKeys() {
    }

    public static final String EMAIL = "auth:email:";

    public static final String EMAIL_CHANGE = "auth:email-change:";

    public static final String PASSWORD_RESET = "auth:password-reset:";

    public static final String LOGIN_FAIL = "auth:login-fail:";
}
