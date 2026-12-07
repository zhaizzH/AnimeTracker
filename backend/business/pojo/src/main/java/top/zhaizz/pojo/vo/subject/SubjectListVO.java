package top.zhaizz.pojo.vo.subject;

import java.math.BigDecimal;
import java.time.LocalDate;

public class SubjectListVO {

    private Long id;

    private String name;

    private String nameCn;

    private String image;

    private BigDecimal score;

    private Integer rank;

    private Integer eps;

    private LocalDate airDate;

    private Integer type;

    private Integer airWeekday;

    private Integer collectionTotal;

    public SubjectListVO() {
    }

    public Long getId() {
        return this.id;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public String getImage() {
        return this.image;
    }

    public BigDecimal getScore() {
        return this.score;
    }

    public Integer getRank() {
        return this.rank;
    }

    public Integer getEps() {
        return this.eps;
    }

    public LocalDate getAirDate() {
        return this.airDate;
    }

    public Integer getType() {
        return this.type;
    }

    public Integer getAirWeekday() {
        return this.airWeekday;
    }

    public Integer getCollectionTotal() {
        return this.collectionTotal;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setImage(final String image) {
        this.image = image;
    }

    public void setScore(final BigDecimal score) {
        this.score = score;
    }

    public void setRank(final Integer rank) {
        this.rank = rank;
    }

    public void setEps(final Integer eps) {
        this.eps = eps;
    }

    public void setAirDate(final LocalDate airDate) {
        this.airDate = airDate;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setAirWeekday(final Integer airWeekday) {
        this.airWeekday = airWeekday;
    }

    public void setCollectionTotal(final Integer collectionTotal) {
        this.collectionTotal = collectionTotal;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectListVO)) return false;
        final SubjectListVO other = (SubjectListVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisRank = this.getRank();
        final Object otherRank = other.getRank();
        if (thisRank == null ? otherRank != null : !thisRank.equals(otherRank)) return false;
        final Object thisEps = this.getEps();
        final Object otherEps = other.getEps();
        if (thisEps == null ? otherEps != null : !thisEps.equals(otherEps)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisAirWeekday = this.getAirWeekday();
        final Object otherAirWeekday = other.getAirWeekday();
        if (thisAirWeekday == null ? otherAirWeekday != null : !thisAirWeekday.equals(otherAirWeekday)) return false;
        final Object thisCollectionTotal = this.getCollectionTotal();
        final Object otherCollectionTotal = other.getCollectionTotal();
        if (thisCollectionTotal == null ? otherCollectionTotal != null : !thisCollectionTotal.equals(otherCollectionTotal)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisImage = this.getImage();
        final Object otherImage = other.getImage();
        if (thisImage == null ? otherImage != null : !thisImage.equals(otherImage)) return false;
        final Object thisScore = this.getScore();
        final Object otherScore = other.getScore();
        if (thisScore == null ? otherScore != null : !thisScore.equals(otherScore)) return false;
        final Object thisAirDate = this.getAirDate();
        final Object otherAirDate = other.getAirDate();
        if (thisAirDate == null ? otherAirDate != null : !thisAirDate.equals(otherAirDate)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectListVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashRank = this.getRank();
        result = result * PRIME + (hashRank == null ? 43 : hashRank.hashCode());
        final Object hashEps = this.getEps();
        result = result * PRIME + (hashEps == null ? 43 : hashEps.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashAirWeekday = this.getAirWeekday();
        result = result * PRIME + (hashAirWeekday == null ? 43 : hashAirWeekday.hashCode());
        final Object hashCollectionTotal = this.getCollectionTotal();
        result = result * PRIME + (hashCollectionTotal == null ? 43 : hashCollectionTotal.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashImage = this.getImage();
        result = result * PRIME + (hashImage == null ? 43 : hashImage.hashCode());
        final Object hashScore = this.getScore();
        result = result * PRIME + (hashScore == null ? 43 : hashScore.hashCode());
        final Object hashAirDate = this.getAirDate();
        result = result * PRIME + (hashAirDate == null ? 43 : hashAirDate.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectListVO(id=" + this.getId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", image=" + this.getImage() + ", score=" + this.getScore() + ", rank=" + this.getRank() + ", eps=" + this.getEps() + ", airDate=" + this.getAirDate() + ", type=" + this.getType() + ", airWeekday=" + this.getAirWeekday() + ", collectionTotal=" + this.getCollectionTotal() + ")";
    }
}
