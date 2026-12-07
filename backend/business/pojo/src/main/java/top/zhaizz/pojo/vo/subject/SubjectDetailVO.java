package top.zhaizz.pojo.vo.subject;

import top.zhaizz.pojo.vo.tag.TagVO;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

public class SubjectDetailVO extends SubjectListVO {

    private Integer bangumiId;

    private String summary;

    private Integer volumes;

    private Integer airWeekday;

    private Integer collectionTotal;

    private Boolean nsfw;

    private List<TagVO> tags;

    private List<SubjectRelationVO> relations = new ArrayList<>();

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public SubjectDetailVO() {
    }

    public Integer getBangumiId() {
        return this.bangumiId;
    }

    public String getSummary() {
        return this.summary;
    }

    public Integer getVolumes() {
        return this.volumes;
    }

    public Integer getAirWeekday() {
        return this.airWeekday;
    }

    public Integer getCollectionTotal() {
        return this.collectionTotal;
    }

    public Boolean getNsfw() {
        return this.nsfw;
    }

    public List<TagVO> getTags() {
        return this.tags;
    }

    public List<SubjectRelationVO> getRelations() {
        return this.relations;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return this.updatedAt;
    }

    public void setBangumiId(final Integer bangumiId) {
        this.bangumiId = bangumiId;
    }

    public void setSummary(final String summary) {
        this.summary = summary;
    }

    public void setVolumes(final Integer volumes) {
        this.volumes = volumes;
    }

    public void setAirWeekday(final Integer airWeekday) {
        this.airWeekday = airWeekday;
    }

    public void setCollectionTotal(final Integer collectionTotal) {
        this.collectionTotal = collectionTotal;
    }

    public void setNsfw(final Boolean nsfw) {
        this.nsfw = nsfw;
    }

    public void setTags(final List<TagVO> tags) {
        this.tags = tags;
    }

    public void setRelations(final List<SubjectRelationVO> relations) {
        this.relations = relations;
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
        if (!(o instanceof SubjectDetailVO)) return false;
        final SubjectDetailVO other = (SubjectDetailVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (!super.equals(o)) return false;
        final Object thisBangumiId = this.getBangumiId();
        final Object otherBangumiId = other.getBangumiId();
        if (thisBangumiId == null ? otherBangumiId != null : !thisBangumiId.equals(otherBangumiId)) return false;
        final Object thisVolumes = this.getVolumes();
        final Object otherVolumes = other.getVolumes();
        if (thisVolumes == null ? otherVolumes != null : !thisVolumes.equals(otherVolumes)) return false;
        final Object thisAirWeekday = this.getAirWeekday();
        final Object otherAirWeekday = other.getAirWeekday();
        if (thisAirWeekday == null ? otherAirWeekday != null : !thisAirWeekday.equals(otherAirWeekday)) return false;
        final Object thisCollectionTotal = this.getCollectionTotal();
        final Object otherCollectionTotal = other.getCollectionTotal();
        if (thisCollectionTotal == null ? otherCollectionTotal != null : !thisCollectionTotal.equals(otherCollectionTotal)) return false;
        final Object thisNsfw = this.getNsfw();
        final Object otherNsfw = other.getNsfw();
        if (thisNsfw == null ? otherNsfw != null : !thisNsfw.equals(otherNsfw)) return false;
        final Object thisSummary = this.getSummary();
        final Object otherSummary = other.getSummary();
        if (thisSummary == null ? otherSummary != null : !thisSummary.equals(otherSummary)) return false;
        final Object thisTags = this.getTags();
        final Object otherTags = other.getTags();
        if (thisTags == null ? otherTags != null : !thisTags.equals(otherTags)) return false;
        final Object thisRelations = this.getRelations();
        final Object otherRelations = other.getRelations();
        if (thisRelations == null ? otherRelations != null : !thisRelations.equals(otherRelations)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    @Override
    protected boolean canEqual(final Object other) {
        return other instanceof SubjectDetailVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = super.hashCode();
        final Object hashBangumiId = this.getBangumiId();
        result = result * PRIME + (hashBangumiId == null ? 43 : hashBangumiId.hashCode());
        final Object hashVolumes = this.getVolumes();
        result = result * PRIME + (hashVolumes == null ? 43 : hashVolumes.hashCode());
        final Object hashAirWeekday = this.getAirWeekday();
        result = result * PRIME + (hashAirWeekday == null ? 43 : hashAirWeekday.hashCode());
        final Object hashCollectionTotal = this.getCollectionTotal();
        result = result * PRIME + (hashCollectionTotal == null ? 43 : hashCollectionTotal.hashCode());
        final Object hashNsfw = this.getNsfw();
        result = result * PRIME + (hashNsfw == null ? 43 : hashNsfw.hashCode());
        final Object hashSummary = this.getSummary();
        result = result * PRIME + (hashSummary == null ? 43 : hashSummary.hashCode());
        final Object hashTags = this.getTags();
        result = result * PRIME + (hashTags == null ? 43 : hashTags.hashCode());
        final Object hashRelations = this.getRelations();
        result = result * PRIME + (hashRelations == null ? 43 : hashRelations.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectDetailVO(bangumiId=" + this.getBangumiId() + ", summary=" + this.getSummary() + ", volumes=" + this.getVolumes() + ", airWeekday=" + this.getAirWeekday() + ", collectionTotal=" + this.getCollectionTotal() + ", nsfw=" + this.getNsfw() + ", tags=" + this.getTags() + ", relations=" + this.getRelations() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
