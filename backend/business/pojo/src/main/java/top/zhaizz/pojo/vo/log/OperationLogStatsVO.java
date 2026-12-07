package top.zhaizz.pojo.vo.log;

public class OperationLogStatsVO {

    private Long total;

    private Long failedCount;

    private Long successCount;

    private Long avgDurationMs;

    public OperationLogStatsVO() {
    }

    public Long getTotal() {
        return this.total;
    }

    public Long getFailedCount() {
        return this.failedCount;
    }

    public Long getSuccessCount() {
        return this.successCount;
    }

    public Long getAvgDurationMs() {
        return this.avgDurationMs;
    }

    public void setTotal(final Long total) {
        this.total = total;
    }

    public void setFailedCount(final Long failedCount) {
        this.failedCount = failedCount;
    }

    public void setSuccessCount(final Long successCount) {
        this.successCount = successCount;
    }

    public void setAvgDurationMs(final Long avgDurationMs) {
        this.avgDurationMs = avgDurationMs;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof OperationLogStatsVO)) return false;
        final OperationLogStatsVO other = (OperationLogStatsVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisTotal = this.getTotal();
        final Object otherTotal = other.getTotal();
        if (thisTotal == null ? otherTotal != null : !thisTotal.equals(otherTotal)) return false;
        final Object thisFailedCount = this.getFailedCount();
        final Object otherFailedCount = other.getFailedCount();
        if (thisFailedCount == null ? otherFailedCount != null : !thisFailedCount.equals(otherFailedCount)) return false;
        final Object thisSuccessCount = this.getSuccessCount();
        final Object otherSuccessCount = other.getSuccessCount();
        if (thisSuccessCount == null ? otherSuccessCount != null : !thisSuccessCount.equals(otherSuccessCount)) return false;
        final Object thisAvgDurationMs = this.getAvgDurationMs();
        final Object otherAvgDurationMs = other.getAvgDurationMs();
        if (thisAvgDurationMs == null ? otherAvgDurationMs != null : !thisAvgDurationMs.equals(otherAvgDurationMs)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof OperationLogStatsVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashTotal = this.getTotal();
        result = result * PRIME + (hashTotal == null ? 43 : hashTotal.hashCode());
        final Object hashFailedCount = this.getFailedCount();
        result = result * PRIME + (hashFailedCount == null ? 43 : hashFailedCount.hashCode());
        final Object hashSuccessCount = this.getSuccessCount();
        result = result * PRIME + (hashSuccessCount == null ? 43 : hashSuccessCount.hashCode());
        final Object hashAvgDurationMs = this.getAvgDurationMs();
        result = result * PRIME + (hashAvgDurationMs == null ? 43 : hashAvgDurationMs.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "OperationLogStatsVO(total=" + this.getTotal() + ", failedCount=" + this.getFailedCount() + ", successCount=" + this.getSuccessCount() + ", avgDurationMs=" + this.getAvgDurationMs() + ")";
    }
}
