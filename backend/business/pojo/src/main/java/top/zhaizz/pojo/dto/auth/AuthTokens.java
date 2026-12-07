package top.zhaizz.pojo.dto.auth;

public record AuthTokens(String accessToken, String refreshToken, long refreshMaxAgeSeconds) {
}
