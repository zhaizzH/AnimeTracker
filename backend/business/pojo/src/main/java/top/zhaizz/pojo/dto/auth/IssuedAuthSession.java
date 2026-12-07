package top.zhaizz.pojo.dto.auth;

import top.zhaizz.pojo.vo.auth.LoginVO;

public record IssuedAuthSession(LoginVO body, String refreshToken, long refreshMaxAgeSeconds) {
}
