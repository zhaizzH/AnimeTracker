package top.zhaizz.pojo.vo.dashboard;

public class RatingCountVO {

    private Integer rate;

    private long count;

    public RatingCountVO() {
    }

    public Integer getRate() {
        return this.rate;
    }

    public long getCount() {
        return this.count;
    }

    public void setRate(final Integer rate) {
        this.rate = rate;
    }

    public void setCount(final long count) {
        this.count = count;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof RatingCountVO)) return false;
        final RatingCountVO other = (RatingCountVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getCount() != other.getCount()) return false;
        final Object thisRate = this.getRate();
        final Object otherRate = other.getRate();
        if (thisRate == null ? otherRate != null : !thisRate.equals(otherRate)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof RatingCountVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashCount = this.getCount();
        result = result * PRIME + (int) (hashCount >>> 32 ^ hashCount);
        final Object hashRate = this.getRate();
        result = result * PRIME + (hashRate == null ? 43 : hashRate.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "RatingCountVO(rate=" + this.getRate() + ", count=" + this.getCount() + ")";
    }
}
