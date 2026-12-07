package top.zhaizz.pojo.dto.auth;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

public class ForgotPasswordDTO {

    @NotBlank(message = "邮箱不能为空")
    @Email(message = "邮箱格式不正确")
    private String email;

    public ForgotPasswordDTO() {
    }

    public String getEmail() {
        return this.email;
    }

    public void setEmail(final String email) {
        this.email = email;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ForgotPasswordDTO)) return false;
        final ForgotPasswordDTO other = (ForgotPasswordDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisEmail = this.getEmail();
        final Object otherEmail = other.getEmail();
        if (thisEmail == null ? otherEmail != null : !thisEmail.equals(otherEmail)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ForgotPasswordDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashEmail = this.getEmail();
        result = result * PRIME + (hashEmail == null ? 43 : hashEmail.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ForgotPasswordDTO(email=" + this.getEmail() + ")";
    }
}
