package top.zhaizz.pojo.dto.imprt;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

public class ImportRunDTO {

    @NotBlank(message = "导入模式不能为空")
    @Pattern(regexp = "full|season|recent|since", message = "导入模式仅允许: full/season/recent/since")
    private String mode;

    private String key;

    private String since;

    private Integer workers;

    public ImportRunDTO() {
    }

    public String getMode() {
        return this.mode;
    }

    public String getKey() {
        return this.key;
    }

    public String getSince() {
        return this.since;
    }

    public Integer getWorkers() {
        return this.workers;
    }

    public void setMode(final String mode) {
        this.mode = mode;
    }

    public void setKey(final String key) {
        this.key = key;
    }

    public void setSince(final String since) {
        this.since = since;
    }

    public void setWorkers(final Integer workers) {
        this.workers = workers;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ImportRunDTO)) return false;
        final ImportRunDTO other = (ImportRunDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisWorkers = this.getWorkers();
        final Object otherWorkers = other.getWorkers();
        if (thisWorkers == null ? otherWorkers != null : !thisWorkers.equals(otherWorkers)) return false;
        final Object thisMode = this.getMode();
        final Object otherMode = other.getMode();
        if (thisMode == null ? otherMode != null : !thisMode.equals(otherMode)) return false;
        final Object thisKey = this.getKey();
        final Object otherKey = other.getKey();
        if (thisKey == null ? otherKey != null : !thisKey.equals(otherKey)) return false;
        final Object thisSince = this.getSince();
        final Object otherSince = other.getSince();
        if (thisSince == null ? otherSince != null : !thisSince.equals(otherSince)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ImportRunDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashWorkers = this.getWorkers();
        result = result * PRIME + (hashWorkers == null ? 43 : hashWorkers.hashCode());
        final Object hashMode = this.getMode();
        result = result * PRIME + (hashMode == null ? 43 : hashMode.hashCode());
        final Object hashKey = this.getKey();
        result = result * PRIME + (hashKey == null ? 43 : hashKey.hashCode());
        final Object hashSince = this.getSince();
        result = result * PRIME + (hashSince == null ? 43 : hashSince.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ImportRunDTO(mode=" + this.getMode() + ", key=" + this.getKey() + ", since=" + this.getSince() + ", workers=" + this.getWorkers() + ")";
    }
}
