package top.zhaizz.pojo.vo.collection;

import top.zhaizz.pojo.vo.dashboard.RatingCountVO;
import top.zhaizz.pojo.vo.dashboard.TypeCountVO;

import java.util.List;

public class CollectionStatsVO {

    private List<TypeCountVO> types;

    private List<RatingCountVO> ratings;

    public CollectionStatsVO() {
    }

    public List<TypeCountVO> getTypes() {
        return this.types;
    }

    public List<RatingCountVO> getRatings() {
        return this.ratings;
    }

    public void setTypes(final List<TypeCountVO> types) {
        this.types = types;
    }

    public void setRatings(final List<RatingCountVO> ratings) {
        this.ratings = ratings;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionStatsVO)) return false;
        final CollectionStatsVO other = (CollectionStatsVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisTypes = this.getTypes();
        final Object otherTypes = other.getTypes();
        if (thisTypes == null ? otherTypes != null : !thisTypes.equals(otherTypes)) return false;
        final Object thisRatings = this.getRatings();
        final Object otherRatings = other.getRatings();
        if (thisRatings == null ? otherRatings != null : !thisRatings.equals(otherRatings)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionStatsVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashTypes = this.getTypes();
        result = result * PRIME + (hashTypes == null ? 43 : hashTypes.hashCode());
        final Object hashRatings = this.getRatings();
        result = result * PRIME + (hashRatings == null ? 43 : hashRatings.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionStatsVO(types=" + this.getTypes() + ", ratings=" + this.getRatings() + ")";
    }
}
