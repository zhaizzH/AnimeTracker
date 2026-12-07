package top.zhaizz.pojo.dto.user;

import jakarta.validation.constraints.NotNull;

public class UpdateEnabledDTO {

    @NotNull(message = "启用状态不能为空")
    private Boolean enabled;

    public UpdateEnabledDTO() {
    }

    public Boolean getEnabled() {
        return this.enabled;
    }

    public void setEnabled(final Boolean enabled) {
        this.enabled = enabled;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof UpdateEnabledDTO)) return false;
        final UpdateEnabledDTO other = (UpdateEnabledDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisEnabled = this.getEnabled();
        final Object otherEnabled = other.getEnabled();
        if (thisEnabled == null ? otherEnabled != null : !thisEnabled.equals(otherEnabled)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof UpdateEnabledDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashEnabled = this.getEnabled();
        result = result * PRIME + (hashEnabled == null ? 43 : hashEnabled.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "UpdateEnabledDTO(enabled=" + this.getEnabled() + ")";
    }
}
