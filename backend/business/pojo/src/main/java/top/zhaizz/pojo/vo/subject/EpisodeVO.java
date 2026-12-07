package top.zhaizz.pojo.vo.subject;

import java.math.BigDecimal;
import java.time.LocalDate;

public class EpisodeVO {

    private Long id;

    private Long subjectId;

    private Integer type;

    private BigDecimal sort;

    private String name;

    private String nameCn;

    private String duration;

    private LocalDate airdate;

    private String description;

    private String status;

    public EpisodeVO() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Integer getType() {
        return this.type;
    }

    public BigDecimal getSort() {
        return this.sort;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public String getDuration() {
        return this.duration;
    }

    public LocalDate getAirdate() {
        return this.airdate;
    }

    public String getDescription() {
        return this.description;
    }

    public String getStatus() {
        return this.status;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setSort(final BigDecimal sort) {
        this.sort = sort;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setDuration(final String duration) {
        this.duration = duration;
    }

    public void setAirdate(final LocalDate airdate) {
        this.airdate = airdate;
    }

    public void setDescription(final String description) {
        this.description = description;
    }

    public void setStatus(final String status) {
        this.status = status;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EpisodeVO)) return false;
        final EpisodeVO other = (EpisodeVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisSort = this.getSort();
        final Object otherSort = other.getSort();
        if (thisSort == null ? otherSort != null : !thisSort.equals(otherSort)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisDuration = this.getDuration();
        final Object otherDuration = other.getDuration();
        if (thisDuration == null ? otherDuration != null : !thisDuration.equals(otherDuration)) return false;
        final Object thisAirdate = this.getAirdate();
        final Object otherAirdate = other.getAirdate();
        if (thisAirdate == null ? otherAirdate != null : !thisAirdate.equals(otherAirdate)) return false;
        final Object thisDescription = this.getDescription();
        final Object otherDescription = other.getDescription();
        if (thisDescription == null ? otherDescription != null : !thisDescription.equals(otherDescription)) return false;
        final Object thisStatus = this.getStatus();
        final Object otherStatus = other.getStatus();
        if (thisStatus == null ? otherStatus != null : !thisStatus.equals(otherStatus)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EpisodeVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashSort = this.getSort();
        result = result * PRIME + (hashSort == null ? 43 : hashSort.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashDuration = this.getDuration();
        result = result * PRIME + (hashDuration == null ? 43 : hashDuration.hashCode());
        final Object hashAirdate = this.getAirdate();
        result = result * PRIME + (hashAirdate == null ? 43 : hashAirdate.hashCode());
        final Object hashDescription = this.getDescription();
        result = result * PRIME + (hashDescription == null ? 43 : hashDescription.hashCode());
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EpisodeVO(id=" + this.getId() + ", subjectId=" + this.getSubjectId() + ", type=" + this.getType() + ", sort=" + this.getSort() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", duration=" + this.getDuration() + ", airdate=" + this.getAirdate() + ", description=" + this.getDescription() + ", status=" + this.getStatus() + ")";
    }
}
