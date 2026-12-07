package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("person")
public class Person {

    private Long id;

    private Integer bangumiPersonId;

    private String personType;

    private String name;

    private String summary;

    private String careerJson;

    private String infoboxJson;

    private String image;

    private String imageSourceUrl;

    private String imageStorageStatus;

    private String detailStatus;

    private String sourceHash;

    private LocalDateTime sourceFetchedAt;

    private Long lastSeenImportId;

    private Boolean sourceActive;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public Person() {
    }

    public Long getId() {
        return this.id;
    }

    public Integer getBangumiPersonId() {
        return this.bangumiPersonId;
    }

    public String getPersonType() {
        return this.personType;
    }

    public String getName() {
        return this.name;
    }

    public String getSummary() {
        return this.summary;
    }

    public String getCareerJson() {
        return this.careerJson;
    }

    public String getInfoboxJson() {
        return this.infoboxJson;
    }

    public String getImage() {
        return this.image;
    }

    public String getImageSourceUrl() {
        return this.imageSourceUrl;
    }

    public String getImageStorageStatus() {
        return this.imageStorageStatus;
    }

    public String getDetailStatus() {
        return this.detailStatus;
    }

    public String getSourceHash() {
        return this.sourceHash;
    }

    public LocalDateTime getSourceFetchedAt() {
        return this.sourceFetchedAt;
    }

    public Long getLastSeenImportId() {
        return this.lastSeenImportId;
    }

    public Boolean getSourceActive() {
        return this.sourceActive;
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

    public void setBangumiPersonId(final Integer bangumiPersonId) {
        this.bangumiPersonId = bangumiPersonId;
    }

    public void setPersonType(final String personType) {
        this.personType = personType;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setSummary(final String summary) {
        this.summary = summary;
    }

    public void setCareerJson(final String careerJson) {
        this.careerJson = careerJson;
    }

    public void setInfoboxJson(final String infoboxJson) {
        this.infoboxJson = infoboxJson;
    }

    public void setImage(final String image) {
        this.image = image;
    }

    public void setImageSourceUrl(final String imageSourceUrl) {
        this.imageSourceUrl = imageSourceUrl;
    }

    public void setImageStorageStatus(final String imageStorageStatus) {
        this.imageStorageStatus = imageStorageStatus;
    }

    public void setDetailStatus(final String detailStatus) {
        this.detailStatus = detailStatus;
    }

    public void setSourceHash(final String sourceHash) {
        this.sourceHash = sourceHash;
    }

    public void setSourceFetchedAt(final LocalDateTime sourceFetchedAt) {
        this.sourceFetchedAt = sourceFetchedAt;
    }

    public void setLastSeenImportId(final Long lastSeenImportId) {
        this.lastSeenImportId = lastSeenImportId;
    }

    public void setSourceActive(final Boolean sourceActive) {
        this.sourceActive = sourceActive;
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
        if (!(o instanceof Person)) return false;
        final Person other = (Person) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisBangumiPersonId = this.getBangumiPersonId();
        final Object otherBangumiPersonId = other.getBangumiPersonId();
        if (thisBangumiPersonId == null ? otherBangumiPersonId != null : !thisBangumiPersonId.equals(otherBangumiPersonId)) return false;
        final Object thisLastSeenImportId = this.getLastSeenImportId();
        final Object otherLastSeenImportId = other.getLastSeenImportId();
        if (thisLastSeenImportId == null ? otherLastSeenImportId != null : !thisLastSeenImportId.equals(otherLastSeenImportId)) return false;
        final Object thisSourceActive = this.getSourceActive();
        final Object otherSourceActive = other.getSourceActive();
        if (thisSourceActive == null ? otherSourceActive != null : !thisSourceActive.equals(otherSourceActive)) return false;
        final Object thisPersonType = this.getPersonType();
        final Object otherPersonType = other.getPersonType();
        if (thisPersonType == null ? otherPersonType != null : !thisPersonType.equals(otherPersonType)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisSummary = this.getSummary();
        final Object otherSummary = other.getSummary();
        if (thisSummary == null ? otherSummary != null : !thisSummary.equals(otherSummary)) return false;
        final Object thisCareerJson = this.getCareerJson();
        final Object otherCareerJson = other.getCareerJson();
        if (thisCareerJson == null ? otherCareerJson != null : !thisCareerJson.equals(otherCareerJson)) return false;
        final Object thisInfoboxJson = this.getInfoboxJson();
        final Object otherInfoboxJson = other.getInfoboxJson();
        if (thisInfoboxJson == null ? otherInfoboxJson != null : !thisInfoboxJson.equals(otherInfoboxJson)) return false;
        final Object thisImage = this.getImage();
        final Object otherImage = other.getImage();
        if (thisImage == null ? otherImage != null : !thisImage.equals(otherImage)) return false;
        final Object thisImageSourceUrl = this.getImageSourceUrl();
        final Object otherImageSourceUrl = other.getImageSourceUrl();
        if (thisImageSourceUrl == null ? otherImageSourceUrl != null : !thisImageSourceUrl.equals(otherImageSourceUrl)) return false;
        final Object thisImageStorageStatus = this.getImageStorageStatus();
        final Object otherImageStorageStatus = other.getImageStorageStatus();
        if (thisImageStorageStatus == null ? otherImageStorageStatus != null : !thisImageStorageStatus.equals(otherImageStorageStatus)) return false;
        final Object thisDetailStatus = this.getDetailStatus();
        final Object otherDetailStatus = other.getDetailStatus();
        if (thisDetailStatus == null ? otherDetailStatus != null : !thisDetailStatus.equals(otherDetailStatus)) return false;
        final Object thisSourceHash = this.getSourceHash();
        final Object otherSourceHash = other.getSourceHash();
        if (thisSourceHash == null ? otherSourceHash != null : !thisSourceHash.equals(otherSourceHash)) return false;
        final Object thisSourceFetchedAt = this.getSourceFetchedAt();
        final Object otherSourceFetchedAt = other.getSourceFetchedAt();
        if (thisSourceFetchedAt == null ? otherSourceFetchedAt != null : !thisSourceFetchedAt.equals(otherSourceFetchedAt)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof Person;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashBangumiPersonId = this.getBangumiPersonId();
        result = result * PRIME + (hashBangumiPersonId == null ? 43 : hashBangumiPersonId.hashCode());
        final Object hashLastSeenImportId = this.getLastSeenImportId();
        result = result * PRIME + (hashLastSeenImportId == null ? 43 : hashLastSeenImportId.hashCode());
        final Object hashSourceActive = this.getSourceActive();
        result = result * PRIME + (hashSourceActive == null ? 43 : hashSourceActive.hashCode());
        final Object hashPersonType = this.getPersonType();
        result = result * PRIME + (hashPersonType == null ? 43 : hashPersonType.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashSummary = this.getSummary();
        result = result * PRIME + (hashSummary == null ? 43 : hashSummary.hashCode());
        final Object hashCareerJson = this.getCareerJson();
        result = result * PRIME + (hashCareerJson == null ? 43 : hashCareerJson.hashCode());
        final Object hashInfoboxJson = this.getInfoboxJson();
        result = result * PRIME + (hashInfoboxJson == null ? 43 : hashInfoboxJson.hashCode());
        final Object hashImage = this.getImage();
        result = result * PRIME + (hashImage == null ? 43 : hashImage.hashCode());
        final Object hashImageSourceUrl = this.getImageSourceUrl();
        result = result * PRIME + (hashImageSourceUrl == null ? 43 : hashImageSourceUrl.hashCode());
        final Object hashImageStorageStatus = this.getImageStorageStatus();
        result = result * PRIME + (hashImageStorageStatus == null ? 43 : hashImageStorageStatus.hashCode());
        final Object hashDetailStatus = this.getDetailStatus();
        result = result * PRIME + (hashDetailStatus == null ? 43 : hashDetailStatus.hashCode());
        final Object hashSourceHash = this.getSourceHash();
        result = result * PRIME + (hashSourceHash == null ? 43 : hashSourceHash.hashCode());
        final Object hashSourceFetchedAt = this.getSourceFetchedAt();
        result = result * PRIME + (hashSourceFetchedAt == null ? 43 : hashSourceFetchedAt.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "Person(id=" + this.getId() + ", bangumiPersonId=" + this.getBangumiPersonId() + ", personType=" + this.getPersonType() + ", name=" + this.getName() + ", summary=" + this.getSummary() + ", careerJson=" + this.getCareerJson() + ", infoboxJson=" + this.getInfoboxJson() + ", image=" + this.getImage() + ", imageSourceUrl=" + this.getImageSourceUrl() + ", imageStorageStatus=" + this.getImageStorageStatus() + ", detailStatus=" + this.getDetailStatus() + ", sourceHash=" + this.getSourceHash() + ", sourceFetchedAt=" + this.getSourceFetchedAt() + ", lastSeenImportId=" + this.getLastSeenImportId() + ", sourceActive=" + this.getSourceActive() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
