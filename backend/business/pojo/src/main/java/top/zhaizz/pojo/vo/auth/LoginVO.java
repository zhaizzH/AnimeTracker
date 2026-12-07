package top.zhaizz.pojo.vo.auth;

import top.zhaizz.pojo.vo.user.UserVO;

public class LoginVO {

    private String token;

    private UserVO user;

    public LoginVO(final String token, final UserVO user) {
        this.token = token;
        this.user = user;
    }

    public String getToken() {
        return this.token;
    }

    public UserVO getUser() {
        return this.user;
    }

    public void setToken(final String token) {
        this.token = token;
    }

    public void setUser(final UserVO user) {
        this.user = user;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LoginVO)) return false;
        final LoginVO other = (LoginVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisToken = this.getToken();
        final Object otherToken = other.getToken();
        if (thisToken == null ? otherToken != null : !thisToken.equals(otherToken)) return false;
        final Object thisUser = this.getUser();
        final Object otherUser = other.getUser();
        if (thisUser == null ? otherUser != null : !thisUser.equals(otherUser)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LoginVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashToken = this.getToken();
        result = result * PRIME + (hashToken == null ? 43 : hashToken.hashCode());
        final Object hashUser = this.getUser();
        result = result * PRIME + (hashUser == null ? 43 : hashUser.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LoginVO(token=" + this.getToken() + ", user=" + this.getUser() + ")";
    }
}
