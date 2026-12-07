package top.zhaizz.pojo.vo.imprt;

public class ImportStatVO {

    private long importTotal;

    private long importSucceeded;

    private long importFailed;

    public ImportStatVO() {
    }

    public long getImportTotal() {
        return this.importTotal;
    }

    public long getImportSucceeded() {
        return this.importSucceeded;
    }

    public long getImportFailed() {
        return this.importFailed;
    }

    public void setImportTotal(final long importTotal) {
        this.importTotal = importTotal;
    }

    public void setImportSucceeded(final long importSucceeded) {
        this.importSucceeded = importSucceeded;
    }

    public void setImportFailed(final long importFailed) {
        this.importFailed = importFailed;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ImportStatVO)) return false;
        final ImportStatVO other = (ImportStatVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getImportTotal() != other.getImportTotal()) return false;
        if (this.getImportSucceeded() != other.getImportSucceeded()) return false;
        if (this.getImportFailed() != other.getImportFailed()) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ImportStatVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashImportTotal = this.getImportTotal();
        result = result * PRIME + (int) (hashImportTotal >>> 32 ^ hashImportTotal);
        final long hashImportSucceeded = this.getImportSucceeded();
        result = result * PRIME + (int) (hashImportSucceeded >>> 32 ^ hashImportSucceeded);
        final long hashImportFailed = this.getImportFailed();
        result = result * PRIME + (int) (hashImportFailed >>> 32 ^ hashImportFailed);
        return result;
    }

    @Override
    public String toString() {
        return "ImportStatVO(importTotal=" + this.getImportTotal() + ", importSucceeded=" + this.getImportSucceeded() + ", importFailed=" + this.getImportFailed() + ")";
    }
}
