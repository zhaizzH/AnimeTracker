package top.zhaizz.pojo.dto.auth;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class ChangePasswordDTO {

    @NotBlank(message = "旧密码不能为空")
    private String oldPassword;

    @NotBlank(message = "新密码不能为空")
    @Size(min = 6, max = 128, message = "密码长度需在6~128之间")
    private String newPassword;

    public ChangePasswordDTO() {
    }

    public String getOldPassword() {
        return this.oldPassword;
    }

    public String getNewPassword() {
        return this.newPassword;
    }

    public void setOldPassword(final String oldPassword) {
        this.oldPassword = oldPassword;
    }

    public void setNewPassword(final String newPassword) {
        this.newPassword = newPassword;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ChangePasswordDTO)) return false;
        final ChangePasswordDTO other = (ChangePasswordDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisOldPassword = this.getOldPassword();
        final Object otherOldPassword = other.getOldPassword();
        if (thisOldPassword == null ? otherOldPassword != null : !thisOldPassword.equals(otherOldPassword)) return false;
        final Object thisNewPassword = this.getNewPassword();
        final Object otherNewPassword = other.getNewPassword();
        if (thisNewPassword == null ? otherNewPassword != null : !thisNewPassword.equals(otherNewPassword)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ChangePasswordDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashOldPassword = this.getOldPassword();
        result = result * PRIME + (hashOldPassword == null ? 43 : hashOldPassword.hashCode());
        final Object hashNewPassword = this.getNewPassword();
        result = result * PRIME + (hashNewPassword == null ? 43 : hashNewPassword.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ChangePasswordDTO(oldPassword=" + this.getOldPassword() + ", newPassword=" + this.getNewPassword() + ")";
    }
}
