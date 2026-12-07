package top.zhaizz.pojo.vo.collection;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

public class UserCollectionSubjectVO {

    private Long id;

    private Long userId;

    private Long subjectId;

    private Integer type;

    private Integer rate;

    private Integer epStatus;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    private String name;

    private String nameCn;

    private String image;

    private BigDecimal score;

    private Integer eps;

    private LocalDate airDate;

    private Integer airWeekday;

    private Integer subjectType;

    public UserCollectionSubjectVO() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getUserId() {
        return this.userId;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Integer getType() {
        return this.type;
    }

    public Integer getRate() {
        return this.rate;
    }

    public Integer getEpStatus() {
        return this.epStatus;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return this.updatedAt;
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

    public Integer getEps() {
        return this.eps;
    }

    public LocalDate getAirDate() {
        return this.airDate;
    }

    public Integer getAirWeekday() {
        return this.airWeekday;
    }

    public Integer getSubjectType() {
        return this.subjectType;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setUserId(final Long userId) {
        this.userId = userId;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setRate(final Integer rate) {
        this.rate = rate;
    }

    public void setEpStatus(final Integer epStatus) {
        this.epStatus = epStatus;
    }

    public void setCreatedAt(final LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public void setUpdatedAt(final LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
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

    public void setEps(final Integer eps) {
        this.eps = eps;
    }

    public void setAirDate(final LocalDate airDate) {
        this.airDate = airDate;
    }

    public void setAirWeekday(final Integer airWeekday) {
        this.airWeekday = airWeekday;
    }

    public void setSubjectType(final Integer subjectType) {
        this.subjectType = subjectType;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof UserCollectionSubjectVO)) return false;
        final UserCollectionSubjectVO other = (UserCollectionSubjectVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisUserId = this.getUserId();
        final Object otherUserId = other.getUserId();
        if (thisUserId == null ? otherUserId != null : !thisUserId.equals(otherUserId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisRate = this.getRate();
        final Object otherRate = other.getRate();
        if (thisRate == null ? otherRate != null : !thisRate.equals(otherRate)) return false;
        final Object thisEpStatus = this.getEpStatus();
        final Object otherEpStatus = other.getEpStatus();
        if (thisEpStatus == null ? otherEpStatus != null : !thisEpStatus.equals(otherEpStatus)) return false;
        final Object thisEps = this.getEps();
        final Object otherEps = other.getEps();
        if (thisEps == null ? otherEps != null : !thisEps.equals(otherEps)) return false;
        final Object thisAirWeekday = this.getAirWeekday();
        final Object otherAirWeekday = other.getAirWeekday();
        if (thisAirWeekday == null ? otherAirWeekday != null : !thisAirWeekday.equals(otherAirWeekday)) return false;
        final Object thisSubjectType = this.getSubjectType();
        final Object otherSubjectType = other.getSubjectType();
        if (thisSubjectType == null ? otherSubjectType != null : !thisSubjectType.equals(otherSubjectType)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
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
        return other instanceof UserCollectionSubjectVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashUserId = this.getUserId();
        result = result * PRIME + (hashUserId == null ? 43 : hashUserId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashRate = this.getRate();
        result = result * PRIME + (hashRate == null ? 43 : hashRate.hashCode());
        final Object hashEpStatus = this.getEpStatus();
        result = result * PRIME + (hashEpStatus == null ? 43 : hashEpStatus.hashCode());
        final Object hashEps = this.getEps();
        result = result * PRIME + (hashEps == null ? 43 : hashEps.hashCode());
        final Object hashAirWeekday = this.getAirWeekday();
        result = result * PRIME + (hashAirWeekday == null ? 43 : hashAirWeekday.hashCode());
        final Object hashSubjectType = this.getSubjectType();
        result = result * PRIME + (hashSubjectType == null ? 43 : hashSubjectType.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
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
        return "UserCollectionSubjectVO(id=" + this.getId() + ", userId=" + this.getUserId() + ", subjectId=" + this.getSubjectId() + ", type=" + this.getType() + ", rate=" + this.getRate() + ", epStatus=" + this.getEpStatus() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", image=" + this.getImage() + ", score=" + this.getScore() + ", eps=" + this.getEps() + ", airDate=" + this.getAirDate() + ", airWeekday=" + this.getAirWeekday() + ", subjectType=" + this.getSubjectType() + ")";
    }
}
