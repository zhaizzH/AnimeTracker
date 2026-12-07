package top.zhaizz.pojo.dto.evidence;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.util.List;

public class EvidenceBatchRequestDTO {

    @NotEmpty(message = "条目 ID 不能为空")
    @Size(max = 50, message = "条目 ID 最多 50 个")
    private List<@NotNull(message = "条目 ID 不能为空") Long> subjectIds;

    public EvidenceBatchRequestDTO() {
    }

    public List<@NotNull(message = "条目 ID 不能为空") Long> getSubjectIds() {
        return this.subjectIds;
    }

    public void setSubjectIds(final List<@NotNull(message = "条目 ID 不能为空") Long> subjectIds) {
        this.subjectIds = subjectIds;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceBatchRequestDTO)) return false;
        final EvidenceBatchRequestDTO other = (EvidenceBatchRequestDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectIds = this.getSubjectIds();
        final Object otherSubjectIds = other.getSubjectIds();
        if (thisSubjectIds == null ? otherSubjectIds != null : !thisSubjectIds.equals(otherSubjectIds)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceBatchRequestDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectIds = this.getSubjectIds();
        result = result * PRIME + (hashSubjectIds == null ? 43 : hashSubjectIds.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceBatchRequestDTO(subjectIds=" + this.getSubjectIds() + ")";
    }
}
