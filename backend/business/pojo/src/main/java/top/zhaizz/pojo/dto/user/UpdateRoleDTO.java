package top.zhaizz.pojo.dto.user;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

public class UpdateRoleDTO {

    @NotBlank(message = "角色不能为空")
    @Pattern(regexp = "USER|ADMIN", message = "角色值必须是 USER 或 ADMIN")
    private String role;

    public UpdateRoleDTO() {
    }

    public String getRole() {
        return this.role;
    }

    public void setRole(final String role) {
        this.role = role;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof UpdateRoleDTO)) return false;
        final UpdateRoleDTO other = (UpdateRoleDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisRole = this.getRole();
        final Object otherRole = other.getRole();
        if (thisRole == null ? otherRole != null : !thisRole.equals(otherRole)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof UpdateRoleDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashRole = this.getRole();
        result = result * PRIME + (hashRole == null ? 43 : hashRole.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "UpdateRoleDTO(role=" + this.getRole() + ")";
    }
}
