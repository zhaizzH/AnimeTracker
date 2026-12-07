package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

@TableName("subject")
public class Subject {

    private Long id;

    private Integer bangumiId;

    private String name;

    private String nameCn;

    private String summary;

    private Integer type;

    private Integer eps;

    private Integer volumes;

    private LocalDate airDate;

    private Integer airWeekday;

    private String image;

    private BigDecimal score;

    @TableField("`rank`")
    private Integer rank;

    private Integer collectionTotal;

    private Integer ratingTotal;

    private String ratingCountJson;

    private Integer collectionWish;

    private Integer collectionCollect;

    private Integer collectionDoing;

    private Integer collectionOnHold;

    private Integer collectionDropped;

    private String imageSourceUrl;

    private String imageStorageStatus;

    private LocalDateTime imageCheckedAt;

    private LocalDateTime sourceFetchedAt;

    private Boolean nsfw;

    private Integer importStatus;

    private LocalDateTime lastImportedAt;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public Subject() {
    }

    public Long getId() {
        return this.id;
    }

    public Integer getBangumiId() {
        return this.bangumiId;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public String getSummary() {
        return this.summary;
    }

    public Integer getType() {
        return this.type;
    }

    public Integer getEps() {
        return this.eps;
    }

    public Integer getVolumes() {
        return this.volumes;
    }

    public LocalDate getAirDate() {
        return this.airDate;
    }

    public Integer getAirWeekday() {
        return this.airWeekday;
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

    public Integer getCollectionTotal() {
        return this.collectionTotal;
    }

    public Integer getRatingTotal() {
        return this.ratingTotal;
    }

    public String getRatingCountJson() {
        return this.ratingCountJson;
    }

    public Integer getCollectionWish() {
        return this.collectionWish;
    }

    public Integer getCollectionCollect() {
        return this.collectionCollect;
    }

    public Integer getCollectionDoing() {
        return this.collectionDoing;
    }

    public Integer getCollectionOnHold() {
        return this.collectionOnHold;
    }

    public Integer getCollectionDropped() {
        return this.collectionDropped;
    }

    public String getImageSourceUrl() {
        return this.imageSourceUrl;
    }

    public String getImageStorageStatus() {
        return this.imageStorageStatus;
    }

    public LocalDateTime getImageCheckedAt() {
        return this.imageCheckedAt;
    }

    public LocalDateTime getSourceFetchedAt() {
        return this.sourceFetchedAt;
    }

    public Boolean getNsfw() {
        return this.nsfw;
    }

    public Integer getImportStatus() {
        return this.importStatus;
    }

    public LocalDateTime getLastImportedAt() {
        return this.lastImportedAt;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return this.updatedAt;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setBangumiId(final Integer bangumiId) {
        this.bangumiId = bangumiId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setSummary(final String summary) {
        this.summary = summary;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setEps(final Integer eps) {
        this.eps = eps;
    }

    public void setVolumes(final Integer volumes) {
        this.volumes = volumes;
    }

    public void setAirDate(final LocalDate airDate) {
        this.airDate = airDate;
    }

    public void setAirWeekday(final Integer airWeekday) {
        this.airWeekday = airWeekday;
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

    public void setCollectionTotal(final Integer collectionTotal) {
        this.collectionTotal = collectionTotal;
    }

    public void setRatingTotal(final Integer ratingTotal) {
        this.ratingTotal = ratingTotal;
    }

    public void setRatingCountJson(final String ratingCountJson) {
        this.ratingCountJson = ratingCountJson;
    }

    public void setCollectionWish(final Integer collectionWish) {
        this.collectionWish = collectionWish;
    }

    public void setCollectionCollect(final Integer collectionCollect) {
        this.collectionCollect = collectionCollect;
    }

    public void setCollectionDoing(final Integer collectionDoing) {
        this.collectionDoing = collectionDoing;
    }

    public void setCollectionOnHold(final Integer collectionOnHold) {
        this.collectionOnHold = collectionOnHold;
    }

    public void setCollectionDropped(final Integer collectionDropped) {
        this.collectionDropped = collectionDropped;
    }

    public void setImageSourceUrl(final String imageSourceUrl) {
        this.imageSourceUrl = imageSourceUrl;
    }

    public void setImageStorageStatus(final String imageStorageStatus) {
        this.imageStorageStatus = imageStorageStatus;
    }

    public void setImageCheckedAt(final LocalDateTime imageCheckedAt) {
        this.imageCheckedAt = imageCheckedAt;
    }

    public void setSourceFetchedAt(final LocalDateTime sourceFetchedAt) {
        this.sourceFetchedAt = sourceFetchedAt;
    }

    public void setNsfw(final Boolean nsfw) {
        this.nsfw = nsfw;
    }

    public void setImportStatus(final Integer importStatus) {
        this.importStatus = importStatus;
    }

    public void setLastImportedAt(final LocalDateTime lastImportedAt) {
        this.lastImportedAt = lastImportedAt;
    }

    public void setCreatedAt(final LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public void setUpdatedAt(final LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof Subject)) return false;
        final Subject other = (Subject) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisBangumiId = this.getBangumiId();
        final Object otherBangumiId = other.getBangumiId();
        if (thisBangumiId == null ? otherBangumiId != null : !thisBangumiId.equals(otherBangumiId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisEps = this.getEps();
        final Object otherEps = other.getEps();
        if (thisEps == null ? otherEps != null : !thisEps.equals(otherEps)) return false;
        final Object thisVolumes = this.getVolumes();
        final Object otherVolumes = other.getVolumes();
        if (thisVolumes == null ? otherVolumes != null : !thisVolumes.equals(otherVolumes)) return false;
        final Object thisAirWeekday = this.getAirWeekday();
        final Object otherAirWeekday = other.getAirWeekday();
        if (thisAirWeekday == null ? otherAirWeekday != null : !thisAirWeekday.equals(otherAirWeekday)) return false;
        final Object thisRank = this.getRank();
        final Object otherRank = other.getRank();
        if (thisRank == null ? otherRank != null : !thisRank.equals(otherRank)) return false;
        final Object thisCollectionTotal = this.getCollectionTotal();
        final Object otherCollectionTotal = other.getCollectionTotal();
        if (thisCollectionTotal == null ? otherCollectionTotal != null : !thisCollectionTotal.equals(otherCollectionTotal)) return false;
        final Object thisRatingTotal = this.getRatingTotal();
        final Object otherRatingTotal = other.getRatingTotal();
        if (thisRatingTotal == null ? otherRatingTotal != null : !thisRatingTotal.equals(otherRatingTotal)) return false;
        final Object thisCollectionWish = this.getCollectionWish();
        final Object otherCollectionWish = other.getCollectionWish();
        if (thisCollectionWish == null ? otherCollectionWish != null : !thisCollectionWish.equals(otherCollectionWish)) return false;
        final Object thisCollectionCollect = this.getCollectionCollect();
        final Object otherCollectionCollect = other.getCollectionCollect();
        if (thisCollectionCollect == null ? otherCollectionCollect != null : !thisCollectionCollect.equals(otherCollectionCollect)) return false;
        final Object thisCollectionDoing = this.getCollectionDoing();
        final Object otherCollectionDoing = other.getCollectionDoing();
        if (thisCollectionDoing == null ? otherCollectionDoing != null : !thisCollectionDoing.equals(otherCollectionDoing)) return false;
        final Object thisCollectionOnHold = this.getCollectionOnHold();
        final Object otherCollectionOnHold = other.getCollectionOnHold();
        if (thisCollectionOnHold == null ? otherCollectionOnHold != null : !thisCollectionOnHold.equals(otherCollectionOnHold)) return false;
        final Object thisCollectionDropped = this.getCollectionDropped();
        final Object otherCollectionDropped = other.getCollectionDropped();
        if (thisCollectionDropped == null ? otherCollectionDropped != null : !thisCollectionDropped.equals(otherCollectionDropped)) return false;
        final Object thisNsfw = this.getNsfw();
        final Object otherNsfw = other.getNsfw();
        if (thisNsfw == null ? otherNsfw != null : !thisNsfw.equals(otherNsfw)) return false;
        final Object thisImportStatus = this.getImportStatus();
        final Object otherImportStatus = other.getImportStatus();
        if (thisImportStatus == null ? otherImportStatus != null : !thisImportStatus.equals(otherImportStatus)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisSummary = this.getSummary();
        final Object otherSummary = other.getSummary();
        if (thisSummary == null ? otherSummary != null : !thisSummary.equals(otherSummary)) return false;
        final Object thisAirDate = this.getAirDate();
        final Object otherAirDate = other.getAirDate();
        if (thisAirDate == null ? otherAirDate != null : !thisAirDate.equals(otherAirDate)) return false;
        final Object thisImage = this.getImage();
        final Object otherImage = other.getImage();
        if (thisImage == null ? otherImage != null : !thisImage.equals(otherImage)) return false;
        final Object thisScore = this.getScore();
        final Object otherScore = other.getScore();
        if (thisScore == null ? otherScore != null : !thisScore.equals(otherScore)) return false;
        final Object thisRatingCountJson = this.getRatingCountJson();
        final Object otherRatingCountJson = other.getRatingCountJson();
        if (thisRatingCountJson == null ? otherRatingCountJson != null : !thisRatingCountJson.equals(otherRatingCountJson)) return false;
        final Object thisImageSourceUrl = this.getImageSourceUrl();
        final Object otherImageSourceUrl = other.getImageSourceUrl();
        if (thisImageSourceUrl == null ? otherImageSourceUrl != null : !thisImageSourceUrl.equals(otherImageSourceUrl)) return false;
        final Object thisImageStorageStatus = this.getImageStorageStatus();
        final Object otherImageStorageStatus = other.getImageStorageStatus();
        if (thisImageStorageStatus == null ? otherImageStorageStatus != null : !thisImageStorageStatus.equals(otherImageStorageStatus)) return false;
        final Object thisImageCheckedAt = this.getImageCheckedAt();
        final Object otherImageCheckedAt = other.getImageCheckedAt();
        if (thisImageCheckedAt == null ? otherImageCheckedAt != null : !thisImageCheckedAt.equals(otherImageCheckedAt)) return false;
        final Object thisSourceFetchedAt = this.getSourceFetchedAt();
        final Object otherSourceFetchedAt = other.getSourceFetchedAt();
        if (thisSourceFetchedAt == null ? otherSourceFetchedAt != null : !thisSourceFetchedAt.equals(otherSourceFetchedAt)) return false;
        final Object thisLastImportedAt = this.getLastImportedAt();
        final Object otherLastImportedAt = other.getLastImportedAt();
        if (thisLastImportedAt == null ? otherLastImportedAt != null : !thisLastImportedAt.equals(otherLastImportedAt)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof Subject;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashBangumiId = this.getBangumiId();
        result = result * PRIME + (hashBangumiId == null ? 43 : hashBangumiId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashEps = this.getEps();
        result = result * PRIME + (hashEps == null ? 43 : hashEps.hashCode());
        final Object hashVolumes = this.getVolumes();
        result = result * PRIME + (hashVolumes == null ? 43 : hashVolumes.hashCode());
        final Object hashAirWeekday = this.getAirWeekday();
        result = result * PRIME + (hashAirWeekday == null ? 43 : hashAirWeekday.hashCode());
        final Object hashRank = this.getRank();
        result = result * PRIME + (hashRank == null ? 43 : hashRank.hashCode());
        final Object hashCollectionTotal = this.getCollectionTotal();
        result = result * PRIME + (hashCollectionTotal == null ? 43 : hashCollectionTotal.hashCode());
        final Object hashRatingTotal = this.getRatingTotal();
        result = result * PRIME + (hashRatingTotal == null ? 43 : hashRatingTotal.hashCode());
        final Object hashCollectionWish = this.getCollectionWish();
        result = result * PRIME + (hashCollectionWish == null ? 43 : hashCollectionWish.hashCode());
        final Object hashCollectionCollect = this.getCollectionCollect();
        result = result * PRIME + (hashCollectionCollect == null ? 43 : hashCollectionCollect.hashCode());
        final Object hashCollectionDoing = this.getCollectionDoing();
        result = result * PRIME + (hashCollectionDoing == null ? 43 : hashCollectionDoing.hashCode());
        final Object hashCollectionOnHold = this.getCollectionOnHold();
        result = result * PRIME + (hashCollectionOnHold == null ? 43 : hashCollectionOnHold.hashCode());
        final Object hashCollectionDropped = this.getCollectionDropped();
        result = result * PRIME + (hashCollectionDropped == null ? 43 : hashCollectionDropped.hashCode());
        final Object hashNsfw = this.getNsfw();
        result = result * PRIME + (hashNsfw == null ? 43 : hashNsfw.hashCode());
        final Object hashImportStatus = this.getImportStatus();
        result = result * PRIME + (hashImportStatus == null ? 43 : hashImportStatus.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashSummary = this.getSummary();
        result = result * PRIME + (hashSummary == null ? 43 : hashSummary.hashCode());
        final Object hashAirDate = this.getAirDate();
        result = result * PRIME + (hashAirDate == null ? 43 : hashAirDate.hashCode());
        final Object hashImage = this.getImage();
        result = result * PRIME + (hashImage == null ? 43 : hashImage.hashCode());
        final Object hashScore = this.getScore();
        result = result * PRIME + (hashScore == null ? 43 : hashScore.hashCode());
        final Object hashRatingCountJson = this.getRatingCountJson();
        result = result * PRIME + (hashRatingCountJson == null ? 43 : hashRatingCountJson.hashCode());
        final Object hashImageSourceUrl = this.getImageSourceUrl();
        result = result * PRIME + (hashImageSourceUrl == null ? 43 : hashImageSourceUrl.hashCode());
        final Object hashImageStorageStatus = this.getImageStorageStatus();
        result = result * PRIME + (hashImageStorageStatus == null ? 43 : hashImageStorageStatus.hashCode());
        final Object hashImageCheckedAt = this.getImageCheckedAt();
        result = result * PRIME + (hashImageCheckedAt == null ? 43 : hashImageCheckedAt.hashCode());
        final Object hashSourceFetchedAt = this.getSourceFetchedAt();
        result = result * PRIME + (hashSourceFetchedAt == null ? 43 : hashSourceFetchedAt.hashCode());
        final Object hashLastImportedAt = this.getLastImportedAt();
        result = result * PRIME + (hashLastImportedAt == null ? 43 : hashLastImportedAt.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "Subject(id=" + this.getId() + ", bangumiId=" + this.getBangumiId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", summary=" + this.getSummary() + ", type=" + this.getType() + ", eps=" + this.getEps() + ", volumes=" + this.getVolumes() + ", airDate=" + this.getAirDate() + ", airWeekday=" + this.getAirWeekday() + ", image=" + this.getImage() + ", score=" + this.getScore() + ", rank=" + this.getRank() + ", collectionTotal=" + this.getCollectionTotal() + ", ratingTotal=" + this.getRatingTotal() + ", ratingCountJson=" + this.getRatingCountJson() + ", collectionWish=" + this.getCollectionWish() + ", collectionCollect=" + this.getCollectionCollect() + ", collectionDoing=" + this.getCollectionDoing() + ", collectionOnHold=" + this.getCollectionOnHold() + ", collectionDropped=" + this.getCollectionDropped() + ", imageSourceUrl=" + this.getImageSourceUrl() + ", imageStorageStatus=" + this.getImageStorageStatus() + ", imageCheckedAt=" + this.getImageCheckedAt() + ", sourceFetchedAt=" + this.getSourceFetchedAt() + ", nsfw=" + this.getNsfw() + ", importStatus=" + this.getImportStatus() + ", lastImportedAt=" + this.getLastImportedAt() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
