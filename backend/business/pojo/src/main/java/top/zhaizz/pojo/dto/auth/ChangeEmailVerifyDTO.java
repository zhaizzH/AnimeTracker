package top.zhaizz.pojo.dto.auth;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class ChangeEmailVerifyDTO {

    @NotBlank(message = "新邮箱不能为空")
    @Email(message = "邮箱格式不正确")
    @Size(max = 128, message = "邮箱长度不能超过128")
    private String newEmail;

    @NotBlank(message = "验证码不能为空")
    @Size(min = 6, max = 6, message = "验证码为6位")
    private String code;

    public ChangeEmailVerifyDTO() {
    }

    public String getNewEmail() {
        return this.newEmail;
    }

    public String getCode() {
        return this.code;
    }

    public void setNewEmail(final String newEmail) {
        this.newEmail = newEmail;
    }

    public void setCode(final String code) {
        this.code = code;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ChangeEmailVerifyDTO)) return false;
        final ChangeEmailVerifyDTO other = (ChangeEmailVerifyDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisNewEmail = this.getNewEmail();
        final Object otherNewEmail = other.getNewEmail();
        if (thisNewEmail == null ? otherNewEmail != null : !thisNewEmail.equals(otherNewEmail)) return false;
        final Object thisCode = this.getCode();
        final Object otherCode = other.getCode();
        if (thisCode == null ? otherCode != null : !thisCode.equals(otherCode)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ChangeEmailVerifyDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashNewEmail = this.getNewEmail();
        result = result * PRIME + (hashNewEmail == null ? 43 : hashNewEmail.hashCode());
        final Object hashCode = this.getCode();
        result = result * PRIME + (hashCode == null ? 43 : hashCode.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ChangeEmailVerifyDTO(newEmail=" + this.getNewEmail() + ", code=" + this.getCode() + ")";
    }
}
