package top.zhaizz.pojo.vo.dashboard;

public class TypeCountVO {

    private Integer type;

    private long count;

    public TypeCountVO() {
    }

    public Integer getType() {
        return this.type;
    }

    public long getCount() {
        return this.count;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setCount(final long count) {
        this.count = count;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof TypeCountVO)) return false;
        final TypeCountVO other = (TypeCountVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getCount() != other.getCount()) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof TypeCountVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashCount = this.getCount();
        result = result * PRIME + (int) (hashCount >>> 32 ^ hashCount);
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "TypeCountVO(type=" + this.getType() + ", count=" + this.getCount() + ")";
    }
}
