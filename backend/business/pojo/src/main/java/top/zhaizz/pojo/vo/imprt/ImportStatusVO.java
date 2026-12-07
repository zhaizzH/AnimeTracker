package top.zhaizz.pojo.vo.imprt;

import java.time.LocalDateTime;
import java.util.List;

public class ImportStatusVO {

    private LocalDateTime lastImportedAt;

    private Long totalLogs;

    private Long completedCount;

    private Long failedCount;

    private List<ImportRecordVO> recentRecords;

    public ImportStatusVO() {
    }

    public LocalDateTime getLastImportedAt() {
        return this.lastImportedAt;
    }

    public Long getTotalLogs() {
        return this.totalLogs;
    }

    public Long getCompletedCount() {
        return this.completedCount;
    }

    public Long getFailedCount() {
        return this.failedCount;
    }

    public List<ImportRecordVO> getRecentRecords() {
        return this.recentRecords;
    }

    public void setLastImportedAt(final LocalDateTime lastImportedAt) {
        this.lastImportedAt = lastImportedAt;
    }

    public void setTotalLogs(final Long totalLogs) {
        this.totalLogs = totalLogs;
    }

    public void setCompletedCount(final Long completedCount) {
        this.completedCount = completedCount;
    }

    public void setFailedCount(final Long failedCount) {
        this.failedCount = failedCount;
    }

    public void setRecentRecords(final List<ImportRecordVO> recentRecords) {
        this.recentRecords = recentRecords;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ImportStatusVO)) return false;
        final ImportStatusVO other = (ImportStatusVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisTotalLogs = this.getTotalLogs();
        final Object otherTotalLogs = other.getTotalLogs();
        if (thisTotalLogs == null ? otherTotalLogs != null : !thisTotalLogs.equals(otherTotalLogs)) return false;
        final Object thisCompletedCount = this.getCompletedCount();
        final Object otherCompletedCount = other.getCompletedCount();
        if (thisCompletedCount == null ? otherCompletedCount != null : !thisCompletedCount.equals(otherCompletedCount)) return false;
        final Object thisFailedCount = this.getFailedCount();
        final Object otherFailedCount = other.getFailedCount();
        if (thisFailedCount == null ? otherFailedCount != null : !thisFailedCount.equals(otherFailedCount)) return false;
        final Object thisLastImportedAt = this.getLastImportedAt();
        final Object otherLastImportedAt = other.getLastImportedAt();
        if (thisLastImportedAt == null ? otherLastImportedAt != null : !thisLastImportedAt.equals(otherLastImportedAt)) return false;
        final Object thisRecentRecords = this.getRecentRecords();
        final Object otherRecentRecords = other.getRecentRecords();
        if (thisRecentRecords == null ? otherRecentRecords != null : !thisRecentRecords.equals(otherRecentRecords)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ImportStatusVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashTotalLogs = this.getTotalLogs();
        result = result * PRIME + (hashTotalLogs == null ? 43 : hashTotalLogs.hashCode());
        final Object hashCompletedCount = this.getCompletedCount();
        result = result * PRIME + (hashCompletedCount == null ? 43 : hashCompletedCount.hashCode());
        final Object hashFailedCount = this.getFailedCount();
        result = result * PRIME + (hashFailedCount == null ? 43 : hashFailedCount.hashCode());
        final Object hashLastImportedAt = this.getLastImportedAt();
        result = result * PRIME + (hashLastImportedAt == null ? 43 : hashLastImportedAt.hashCode());
        final Object hashRecentRecords = this.getRecentRecords();
        result = result * PRIME + (hashRecentRecords == null ? 43 : hashRecentRecords.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ImportStatusVO(lastImportedAt=" + this.getLastImportedAt() + ", totalLogs=" + this.getTotalLogs() + ", completedCount=" + this.getCompletedCount() + ", failedCount=" + this.getFailedCount() + ", recentRecords=" + this.getRecentRecords() + ")";
    }
}
