package top.zhaizz.pojo.dto.auth;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class VerifyEmailDTO {

    @NotBlank(message = "邮箱不能为空")
    @Email(message = "邮箱格式不正确")
    private String email;

    @NotBlank(message = "验证码不能为空")
    @Size(min = 6, max = 6, message = "验证码为6位")
    private String code;

    public VerifyEmailDTO() {
    }

    public String getEmail() {
        return this.email;
    }

    public String getCode() {
        return this.code;
    }

    public void setEmail(final String email) {
        this.email = email;
    }

    public void setCode(final String code) {
        this.code = code;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof VerifyEmailDTO)) return false;
        final VerifyEmailDTO other = (VerifyEmailDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisEmail = this.getEmail();
        final Object otherEmail = other.getEmail();
        if (thisEmail == null ? otherEmail != null : !thisEmail.equals(otherEmail)) return false;
        final Object thisCode = this.getCode();
        final Object otherCode = other.getCode();
        if (thisCode == null ? otherCode != null : !thisCode.equals(otherCode)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof VerifyEmailDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashEmail = this.getEmail();
        result = result * PRIME + (hashEmail == null ? 43 : hashEmail.hashCode());
        final Object hashCode = this.getCode();
        result = result * PRIME + (hashCode == null ? 43 : hashCode.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "VerifyEmailDTO(email=" + this.getEmail() + ", code=" + this.getCode() + ")";
    }
}
