package top.zhaizz.pojo.dto.auth;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class ChangeEmailSendCodeDTO {

    @NotBlank(message = "新邮箱不能为空")
    @Email(message = "邮箱格式不正确")
    @Size(max = 128, message = "邮箱长度不能超过128")
    private String newEmail;

    public ChangeEmailSendCodeDTO() {
    }

    public String getNewEmail() {
        return this.newEmail;
    }

    public void setNewEmail(final String newEmail) {
        this.newEmail = newEmail;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ChangeEmailSendCodeDTO)) return false;
        final ChangeEmailSendCodeDTO other = (ChangeEmailSendCodeDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisNewEmail = this.getNewEmail();
        final Object otherNewEmail = other.getNewEmail();
        if (thisNewEmail == null ? otherNewEmail != null : !thisNewEmail.equals(otherNewEmail)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ChangeEmailSendCodeDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashNewEmail = this.getNewEmail();
        result = result * PRIME + (hashNewEmail == null ? 43 : hashNewEmail.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ChangeEmailSendCodeDTO(newEmail=" + this.getNewEmail() + ")";
    }
}
