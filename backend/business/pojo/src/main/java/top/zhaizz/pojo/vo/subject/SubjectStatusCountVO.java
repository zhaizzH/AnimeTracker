package top.zhaizz.pojo.vo.subject;

public class SubjectStatusCountVO {

    private Integer importStatus;

    private long count;

    public SubjectStatusCountVO() {
    }

    public Integer getImportStatus() {
        return this.importStatus;
    }

    public long getCount() {
        return this.count;
    }

    public void setImportStatus(final Integer importStatus) {
        this.importStatus = importStatus;
    }

    public void setCount(final long count) {
        this.count = count;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectStatusCountVO)) return false;
        final SubjectStatusCountVO other = (SubjectStatusCountVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getCount() != other.getCount()) return false;
        final Object thisImportStatus = this.getImportStatus();
        final Object otherImportStatus = other.getImportStatus();
        if (thisImportStatus == null ? otherImportStatus != null : !thisImportStatus.equals(otherImportStatus)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectStatusCountVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashCount = this.getCount();
        result = result * PRIME + (int) (hashCount >>> 32 ^ hashCount);
        final Object hashImportStatus = this.getImportStatus();
        result = result * PRIME + (hashImportStatus == null ? 43 : hashImportStatus.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectStatusCountVO(importStatus=" + this.getImportStatus() + ", count=" + this.getCount() + ")";
    }
}
