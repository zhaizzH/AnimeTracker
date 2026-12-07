package top.zhaizz.auth.constant;

public final class AuthRedisKeys {

    private AuthRedisKeys() {}

    public static final String TOKEN = "auth:token:";

    public static final String REFRESH = "auth:refresh:";

    public static final String ACTIVE_TOKENS = "auth:active-tokens:";

    public static final String ACTIVE_REFRESH_TOKENS = "auth:active-refresh:";
}
