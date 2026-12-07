package top.zhaizz.pojo.vo.log;

import java.util.List;

public class LogVO {

    private List<OperationLogVO> content;

    private long total;

    private int page;

    private int size;

    private OperationLogStatsVO stats;

    public LogVO() {
    }

    public List<OperationLogVO> getContent() {
        return this.content;
    }

    public long getTotal() {
        return this.total;
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public OperationLogStatsVO getStats() {
        return this.stats;
    }

    public void setContent(final List<OperationLogVO> content) {
        this.content = content;
    }

    public void setTotal(final long total) {
        this.total = total;
    }

    public void setPage(final int page) {
        this.page = page;
    }

    public void setSize(final int size) {
        this.size = size;
    }

    public void setStats(final OperationLogStatsVO stats) {
        this.stats = stats;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LogVO)) return false;
        final LogVO other = (LogVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getTotal() != other.getTotal()) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisContent = this.getContent();
        final Object otherContent = other.getContent();
        if (thisContent == null ? otherContent != null : !thisContent.equals(otherContent)) return false;
        final Object thisStats = this.getStats();
        final Object otherStats = other.getStats();
        if (thisStats == null ? otherStats != null : !thisStats.equals(otherStats)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LogVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashTotal = this.getTotal();
        result = result * PRIME + (int) (hashTotal >>> 32 ^ hashTotal);
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashContent = this.getContent();
        result = result * PRIME + (hashContent == null ? 43 : hashContent.hashCode());
        final Object hashStats = this.getStats();
        result = result * PRIME + (hashStats == null ? 43 : hashStats.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LogVO(content=" + this.getContent() + ", total=" + this.getTotal() + ", page=" + this.getPage() + ", size=" + this.getSize() + ", stats=" + this.getStats() + ")";
    }
}
