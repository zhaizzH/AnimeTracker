package top.zhaizz.pojo.dto.auth;

import jakarta.validation.constraints.NotBlank;

public class LoginDTO {

    @NotBlank(message = "用户名或邮箱不能为空")
    private String username;

    @NotBlank(message = "密码不能为空")
    private String password;

    public LoginDTO() {
    }

    public LoginDTO(final String username, final String password) {
        this.username = username;
        this.password = password;
    }

    public String getUsername() {
        return this.username;
    }

    public String getPassword() {
        return this.password;
    }

    public void setUsername(final String username) {
        this.username = username;
    }

    public void setPassword(final String password) {
        this.password = password;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LoginDTO)) return false;
        final LoginDTO other = (LoginDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisUsername = this.getUsername();
        final Object otherUsername = other.getUsername();
        if (thisUsername == null ? otherUsername != null : !thisUsername.equals(otherUsername)) return false;
        final Object thisPassword = this.getPassword();
        final Object otherPassword = other.getPassword();
        if (thisPassword == null ? otherPassword != null : !thisPassword.equals(otherPassword)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LoginDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashUsername = this.getUsername();
        result = result * PRIME + (hashUsername == null ? 43 : hashUsername.hashCode());
        final Object hashPassword = this.getPassword();
        result = result * PRIME + (hashPassword == null ? 43 : hashPassword.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LoginDTO(username=" + this.getUsername() + ", password=" + this.getPassword() + ")";
    }
}
