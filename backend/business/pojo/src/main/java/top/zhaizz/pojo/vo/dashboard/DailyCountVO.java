package top.zhaizz.pojo.vo.dashboard;

import java.time.LocalDate;

public class DailyCountVO {

    private LocalDate statDate;

    private long cnt;

    public DailyCountVO() {
    }

    public LocalDate getStatDate() {
        return this.statDate;
    }

    public long getCnt() {
        return this.cnt;
    }

    public void setStatDate(final LocalDate statDate) {
        this.statDate = statDate;
    }

    public void setCnt(final long cnt) {
        this.cnt = cnt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof DailyCountVO)) return false;
        final DailyCountVO other = (DailyCountVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getCnt() != other.getCnt()) return false;
        final Object thisStatDate = this.getStatDate();
        final Object otherStatDate = other.getStatDate();
        if (thisStatDate == null ? otherStatDate != null : !thisStatDate.equals(otherStatDate)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof DailyCountVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashCnt = this.getCnt();
        result = result * PRIME + (int) (hashCnt >>> 32 ^ hashCnt);
        final Object hashStatDate = this.getStatDate();
        result = result * PRIME + (hashStatDate == null ? 43 : hashStatDate.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "DailyCountVO(statDate=" + this.getStatDate() + ", cnt=" + this.getCnt() + ")";
    }
}
