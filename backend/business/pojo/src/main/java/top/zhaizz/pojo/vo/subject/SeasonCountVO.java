package top.zhaizz.pojo.vo.subject;

public class SeasonCountVO {

    private String seasonKey;

    private long count;

    public SeasonCountVO() {
    }

    public String getSeasonKey() {
        return this.seasonKey;
    }

    public long getCount() {
        return this.count;
    }

    public void setSeasonKey(final String seasonKey) {
        this.seasonKey = seasonKey;
    }

    public void setCount(final long count) {
        this.count = count;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SeasonCountVO)) return false;
        final SeasonCountVO other = (SeasonCountVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getCount() != other.getCount()) return false;
        final Object thisSeasonKey = this.getSeasonKey();
        final Object otherSeasonKey = other.getSeasonKey();
        if (thisSeasonKey == null ? otherSeasonKey != null : !thisSeasonKey.equals(otherSeasonKey)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SeasonCountVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashCount = this.getCount();
        result = result * PRIME + (int) (hashCount >>> 32 ^ hashCount);
        final Object hashSeasonKey = this.getSeasonKey();
        result = result * PRIME + (hashSeasonKey == null ? 43 : hashSeasonKey.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SeasonCountVO(seasonKey=" + this.getSeasonKey() + ", count=" + this.getCount() + ")";
    }
}
