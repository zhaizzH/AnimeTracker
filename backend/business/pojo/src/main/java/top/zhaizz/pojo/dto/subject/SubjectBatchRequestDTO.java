package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.util.List;

public class SubjectBatchRequestDTO {

    @NotEmpty(message = "条目 ID 不能为空")
    @Size(max = 100, message = "条目 ID 最多 100 个")
    private List<@NotNull(message = "条目 ID 不能为空") Long> subjectIds;

    private boolean excludeCollected;

    public SubjectBatchRequestDTO() {
    }

    public List<@NotNull(message = "条目 ID 不能为空") Long> getSubjectIds() {
        return this.subjectIds;
    }

    public boolean isExcludeCollected() {
        return this.excludeCollected;
    }

    public void setSubjectIds(final List<@NotNull(message = "条目 ID 不能为空") Long> subjectIds) {
        this.subjectIds = subjectIds;
    }

    public void setExcludeCollected(final boolean excludeCollected) {
        this.excludeCollected = excludeCollected;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectBatchRequestDTO)) return false;
        final SubjectBatchRequestDTO other = (SubjectBatchRequestDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.isExcludeCollected() != other.isExcludeCollected()) return false;
        final Object thisSubjectIds = this.getSubjectIds();
        final Object otherSubjectIds = other.getSubjectIds();
        if (thisSubjectIds == null ? otherSubjectIds != null : !thisSubjectIds.equals(otherSubjectIds)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectBatchRequestDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + (this.isExcludeCollected() ? 79 : 97);
        final Object hashSubjectIds = this.getSubjectIds();
        result = result * PRIME + (hashSubjectIds == null ? 43 : hashSubjectIds.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectBatchRequestDTO(subjectIds=" + this.getSubjectIds() + ", excludeCollected=" + this.isExcludeCollected() + ")";
    }
}
