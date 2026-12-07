package top.zhaizz.pojo.dto.evidence;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;
import java.util.List;

public class EvidenceEntityBatchRequestDTO {

    @NotNull(message = "实体类型不能为空")
    private EvidenceEntityType entityType;

    @NotEmpty(message = "实体 ID 不能为空")
    @Size(max = 50, message = "实体 ID 最多 50 个")
    private List<@NotNull(message = "实体 ID 不能为空") @Positive(message = "实体 ID 必须为正数") Long> ids;

    public EvidenceEntityBatchRequestDTO() {
    }

    public EvidenceEntityBatchRequestDTO(final EvidenceEntityType entityType, final List<@NotNull(message = "实体 ID 不能为空") @Positive(message = "实体 ID 必须为正数") Long> ids) {
        this.entityType = entityType;
        this.ids = ids;
    }

    public EvidenceEntityType getEntityType() {
        return this.entityType;
    }

    public List<@NotNull(message = "实体 ID 不能为空") @Positive(message = "实体 ID 必须为正数") Long> getIds() {
        return this.ids;
    }

    public void setEntityType(final EvidenceEntityType entityType) {
        this.entityType = entityType;
    }

    public void setIds(final List<@NotNull(message = "实体 ID 不能为空") @Positive(message = "实体 ID 必须为正数") Long> ids) {
        this.ids = ids;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceEntityBatchRequestDTO)) return false;
        final EvidenceEntityBatchRequestDTO other = (EvidenceEntityBatchRequestDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisEntityType = this.getEntityType();
        final Object otherEntityType = other.getEntityType();
        if (thisEntityType == null ? otherEntityType != null : !thisEntityType.equals(otherEntityType)) return false;
        final Object thisIds = this.getIds();
        final Object otherIds = other.getIds();
        if (thisIds == null ? otherIds != null : !thisIds.equals(otherIds)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceEntityBatchRequestDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashEntityType = this.getEntityType();
        result = result * PRIME + (hashEntityType == null ? 43 : hashEntityType.hashCode());
        final Object hashIds = this.getIds();
        result = result * PRIME + (hashIds == null ? 43 : hashIds.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceEntityBatchRequestDTO(entityType=" + this.getEntityType() + ", ids=" + this.getIds() + ")";
    }
}
