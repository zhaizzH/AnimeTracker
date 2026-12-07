package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("user")
public class User {

    private Long id;

    private String username;

    private String password;

    private String email;

    private String nickname;

    private String avatar;

    private String role;

    private Boolean emailVerified;

    private Boolean enabled = true;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public User() {
    }

    public Long getId() {
        return this.id;
    }

    public String getUsername() {
        return this.username;
    }

    public String getPassword() {
        return this.password;
    }

    public String getEmail() {
        return this.email;
    }

    public String getNickname() {
        return this.nickname;
    }

    public String getAvatar() {
        return this.avatar;
    }

    public String getRole() {
        return this.role;
    }

    public Boolean getEmailVerified() {
        return this.emailVerified;
    }

    public Boolean getEnabled() {
        return this.enabled;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return this.updatedAt;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setUsername(final String username) {
        this.username = username;
    }

    public void setPassword(final String password) {
        this.password = password;
    }

    public void setEmail(final String email) {
        this.email = email;
    }

    public void setNickname(final String nickname) {
        this.nickname = nickname;
    }

    public void setAvatar(final String avatar) {
        this.avatar = avatar;
    }

    public void setRole(final String role) {
        this.role = role;
    }

    public void setEmailVerified(final Boolean emailVerified) {
        this.emailVerified = emailVerified;
    }

    public void setEnabled(final Boolean enabled) {
        this.enabled = enabled;
    }

    public void setCreatedAt(final LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public void setUpdatedAt(final LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof User)) return false;
        final User other = (User) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisEmailVerified = this.getEmailVerified();
        final Object otherEmailVerified = other.getEmailVerified();
        if (thisEmailVerified == null ? otherEmailVerified != null : !thisEmailVerified.equals(otherEmailVerified)) return false;
        final Object thisEnabled = this.getEnabled();
        final Object otherEnabled = other.getEnabled();
        if (thisEnabled == null ? otherEnabled != null : !thisEnabled.equals(otherEnabled)) return false;
        final Object thisUsername = this.getUsername();
        final Object otherUsername = other.getUsername();
        if (thisUsername == null ? otherUsername != null : !thisUsername.equals(otherUsername)) return false;
        final Object thisPassword = this.getPassword();
        final Object otherPassword = other.getPassword();
        if (thisPassword == null ? otherPassword != null : !thisPassword.equals(otherPassword)) return false;
        final Object thisEmail = this.getEmail();
        final Object otherEmail = other.getEmail();
        if (thisEmail == null ? otherEmail != null : !thisEmail.equals(otherEmail)) return false;
        final Object thisNickname = this.getNickname();
        final Object otherNickname = other.getNickname();
        if (thisNickname == null ? otherNickname != null : !thisNickname.equals(otherNickname)) return false;
        final Object thisAvatar = this.getAvatar();
        final Object otherAvatar = other.getAvatar();
        if (thisAvatar == null ? otherAvatar != null : !thisAvatar.equals(otherAvatar)) return false;
        final Object thisRole = this.getRole();
        final Object otherRole = other.getRole();
        if (thisRole == null ? otherRole != null : !thisRole.equals(otherRole)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof User;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashEmailVerified = this.getEmailVerified();
        result = result * PRIME + (hashEmailVerified == null ? 43 : hashEmailVerified.hashCode());
        final Object hashEnabled = this.getEnabled();
        result = result * PRIME + (hashEnabled == null ? 43 : hashEnabled.hashCode());
        final Object hashUsername = this.getUsername();
        result = result * PRIME + (hashUsername == null ? 43 : hashUsername.hashCode());
        final Object hashPassword = this.getPassword();
        result = result * PRIME + (hashPassword == null ? 43 : hashPassword.hashCode());
        final Object hashEmail = this.getEmail();
        result = result * PRIME + (hashEmail == null ? 43 : hashEmail.hashCode());
        final Object hashNickname = this.getNickname();
        result = result * PRIME + (hashNickname == null ? 43 : hashNickname.hashCode());
        final Object hashAvatar = this.getAvatar();
        result = result * PRIME + (hashAvatar == null ? 43 : hashAvatar.hashCode());
        final Object hashRole = this.getRole();
        result = result * PRIME + (hashRole == null ? 43 : hashRole.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "User(id=" + this.getId() + ", username=" + this.getUsername() + ", password=" + this.getPassword() + ", email=" + this.getEmail() + ", nickname=" + this.getNickname() + ", avatar=" + this.getAvatar() + ", role=" + this.getRole() + ", emailVerified=" + this.getEmailVerified() + ", enabled=" + this.getEnabled() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
