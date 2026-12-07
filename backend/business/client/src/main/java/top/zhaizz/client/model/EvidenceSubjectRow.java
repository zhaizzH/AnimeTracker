package top.zhaizz.client.model;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

public class EvidenceSubjectRow {

    private Long subjectId;

    private String name;

    private String nameCn;

    private Integer type;

    private Boolean nsfw;

    private Boolean active;

    private Integer sourceId;

    private String sourceUrl;

    private BigDecimal score;

    private Integer rank;

    private Integer ratingTotal;

    private Integer collectionTotal;

    private LocalDate airDate;

    private String airStatus;

    private String summary;

    private LocalDateTime sourceFetchedAt;

    public EvidenceSubjectRow() {
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public Integer getType() {
        return this.type;
    }

    public Boolean getNsfw() {
        return this.nsfw;
    }

    public Boolean getActive() {
        return this.active;
    }

    public Integer getSourceId() {
        return this.sourceId;
    }

    public String getSourceUrl() {
        return this.sourceUrl;
    }

    public BigDecimal getScore() {
        return this.score;
    }

    public Integer getRank() {
        return this.rank;
    }

    public Integer getRatingTotal() {
        return this.ratingTotal;
    }

    public Integer getCollectionTotal() {
        return this.collectionTotal;
    }

    public LocalDate getAirDate() {
        return this.airDate;
    }

    public String getAirStatus() {
        return this.airStatus;
    }

    public String getSummary() {
        return this.summary;
    }

    public LocalDateTime getSourceFetchedAt() {
        return this.sourceFetchedAt;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setNsfw(final Boolean nsfw) {
        this.nsfw = nsfw;
    }

    public void setActive(final Boolean active) {
        this.active = active;
    }

    public void setSourceId(final Integer sourceId) {
        this.sourceId = sourceId;
    }

    public void setSourceUrl(final String sourceUrl) {
        this.sourceUrl = sourceUrl;
    }

    public void setScore(final BigDecimal score) {
        this.score = score;
    }

    public void setRank(final Integer rank) {
        this.rank = rank;
    }

    public void setRatingTotal(final Integer ratingTotal) {
        this.ratingTotal = ratingTotal;
    }

    public void setCollectionTotal(final Integer collectionTotal) {
        this.collectionTotal = collectionTotal;
    }

    public void setAirDate(final LocalDate airDate) {
        this.airDate = airDate;
    }

    public void setAirStatus(final String airStatus) {
        this.airStatus = airStatus;
    }

    public void setSummary(final String summary) {
        this.summary = summary;
    }

    public void setSourceFetchedAt(final LocalDateTime sourceFetchedAt) {
        this.sourceFetchedAt = sourceFetchedAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceSubjectRow)) return false;
        final EvidenceSubjectRow other = (EvidenceSubjectRow) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisNsfw = this.getNsfw();
        final Object otherNsfw = other.getNsfw();
        if (thisNsfw == null ? otherNsfw != null : !thisNsfw.equals(otherNsfw)) return false;
        final Object thisActive = this.getActive();
        final Object otherActive = other.getActive();
        if (thisActive == null ? otherActive != null : !thisActive.equals(otherActive)) return false;
        final Object thisSourceId = this.getSourceId();
        final Object otherSourceId = other.getSourceId();
        if (thisSourceId == null ? otherSourceId != null : !thisSourceId.equals(otherSourceId)) return false;
        final Object thisRank = this.getRank();
        final Object otherRank = other.getRank();
        if (thisRank == null ? otherRank != null : !thisRank.equals(otherRank)) return false;
        final Object thisRatingTotal = this.getRatingTotal();
        final Object otherRatingTotal = other.getRatingTotal();
        if (thisRatingTotal == null ? otherRatingTotal != null : !thisRatingTotal.equals(otherRatingTotal)) return false;
        final Object thisCollectionTotal = this.getCollectionTotal();
        final Object otherCollectionTotal = other.getCollectionTotal();
        if (thisCollectionTotal == null ? otherCollectionTotal != null : !thisCollectionTotal.equals(otherCollectionTotal)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisSourceUrl = this.getSourceUrl();
        final Object otherSourceUrl = other.getSourceUrl();
        if (thisSourceUrl == null ? otherSourceUrl != null : !thisSourceUrl.equals(otherSourceUrl)) return false;
        final Object thisScore = this.getScore();
        final Object otherScore = other.getScore();
        if (thisScore == null ? otherScore != null : !thisScore.equals(otherScore)) return false;
        final Object thisAirDate = this.getAirDate();
        final Object otherAirDate = other.getAirDate();
        if (thisAirDate == null ? otherAirDate != null : !thisAirDate.equals(otherAirDate)) return false;
        final Object thisAirStatus = this.getAirStatus();
        final Object otherAirStatus = other.getAirStatus();
        if (thisAirStatus == null ? otherAirStatus != null : !thisAirStatus.equals(otherAirStatus)) return false;
        final Object thisSummary = this.getSummary();
        final Object otherSummary = other.getSummary();
        if (thisSummary == null ? otherSummary != null : !thisSummary.equals(otherSummary)) return false;
        final Object thisSourceFetchedAt = this.getSourceFetchedAt();
        final Object otherSourceFetchedAt = other.getSourceFetchedAt();
        if (thisSourceFetchedAt == null ? otherSourceFetchedAt != null : !thisSourceFetchedAt.equals(otherSourceFetchedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceSubjectRow;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashNsfw = this.getNsfw();
        result = result * PRIME + (hashNsfw == null ? 43 : hashNsfw.hashCode());
        final Object hashActive = this.getActive();
        result = result * PRIME + (hashActive == null ? 43 : hashActive.hashCode());
        final Object hashSourceId = this.getSourceId();
        result = result * PRIME + (hashSourceId == null ? 43 : hashSourceId.hashCode());
        final Object hashRank = this.getRank();
        result = result * PRIME + (hashRank == null ? 43 : hashRank.hashCode());
        final Object hashRatingTotal = this.getRatingTotal();
        result = result * PRIME + (hashRatingTotal == null ? 43 : hashRatingTotal.hashCode());
        final Object hashCollectionTotal = this.getCollectionTotal();
        result = result * PRIME + (hashCollectionTotal == null ? 43 : hashCollectionTotal.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashSourceUrl = this.getSourceUrl();
        result = result * PRIME + (hashSourceUrl == null ? 43 : hashSourceUrl.hashCode());
        final Object hashScore = this.getScore();
        result = result * PRIME + (hashScore == null ? 43 : hashScore.hashCode());
        final Object hashAirDate = this.getAirDate();
        result = result * PRIME + (hashAirDate == null ? 43 : hashAirDate.hashCode());
        final Object hashAirStatus = this.getAirStatus();
        result = result * PRIME + (hashAirStatus == null ? 43 : hashAirStatus.hashCode());
        final Object hashSummary = this.getSummary();
        result = result * PRIME + (hashSummary == null ? 43 : hashSummary.hashCode());
        final Object hashSourceFetchedAt = this.getSourceFetchedAt();
        result = result * PRIME + (hashSourceFetchedAt == null ? 43 : hashSourceFetchedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceSubjectRow(subjectId=" + this.getSubjectId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", type=" + this.getType() + ", nsfw=" + this.getNsfw() + ", active=" + this.getActive() + ", sourceId=" + this.getSourceId() + ", sourceUrl=" + this.getSourceUrl() + ", score=" + this.getScore() + ", rank=" + this.getRank() + ", ratingTotal=" + this.getRatingTotal() + ", collectionTotal=" + this.getCollectionTotal() + ", airDate=" + this.getAirDate() + ", airStatus=" + this.getAirStatus() + ", summary=" + this.getSummary() + ", sourceFetchedAt=" + this.getSourceFetchedAt() + ")";
    }
}
