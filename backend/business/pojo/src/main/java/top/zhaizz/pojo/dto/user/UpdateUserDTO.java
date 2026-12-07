package top.zhaizz.pojo.dto.user;

import jakarta.validation.constraints.Size;

public class UpdateUserDTO {

    @Size(max = 64, message = "昵称长度不能超过64")
    private String nickname;

    @Size(max = 512, message = "头像URL长度不能超过512")
    private String avatar;

    public UpdateUserDTO() {
    }

    public String getNickname() {
        return this.nickname;
    }

    public String getAvatar() {
        return this.avatar;
    }

    public void setNickname(final String nickname) {
        this.nickname = nickname;
    }

    public void setAvatar(final String avatar) {
        this.avatar = avatar;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof UpdateUserDTO)) return false;
        final UpdateUserDTO other = (UpdateUserDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisNickname = this.getNickname();
        final Object otherNickname = other.getNickname();
        if (thisNickname == null ? otherNickname != null : !thisNickname.equals(otherNickname)) return false;
        final Object thisAvatar = this.getAvatar();
        final Object otherAvatar = other.getAvatar();
        if (thisAvatar == null ? otherAvatar != null : !thisAvatar.equals(otherAvatar)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof UpdateUserDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashNickname = this.getNickname();
        result = result * PRIME + (hashNickname == null ? 43 : hashNickname.hashCode());
        final Object hashAvatar = this.getAvatar();
        result = result * PRIME + (hashAvatar == null ? 43 : hashAvatar.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "UpdateUserDTO(nickname=" + this.getNickname() + ", avatar=" + this.getAvatar() + ")";
    }
}
