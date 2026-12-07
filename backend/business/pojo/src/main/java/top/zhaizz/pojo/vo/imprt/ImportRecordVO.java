package top.zhaizz.pojo.vo.imprt;

import java.time.LocalDateTime;

public class ImportRecordVO {

    private Long id;

    private String season;

    private LocalDateTime startedAt;

    private LocalDateTime completedAt;

    private String status;

    private Integer subjectCount;

    private String errorMessage;

    public ImportRecordVO() {
    }

    public Long getId() {
        return this.id;
    }

    public String getSeason() {
        return this.season;
    }

    public LocalDateTime getStartedAt() {
        return this.startedAt;
    }

    public LocalDateTime getCompletedAt() {
        return this.completedAt;
    }

    public String getStatus() {
        return this.status;
    }

    public Integer getSubjectCount() {
        return this.subjectCount;
    }

    public String getErrorMessage() {
        return this.errorMessage;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setSeason(final String season) {
        this.season = season;
    }

    public void setStartedAt(final LocalDateTime startedAt) {
        this.startedAt = startedAt;
    }

    public void setCompletedAt(final LocalDateTime completedAt) {
        this.completedAt = completedAt;
    }

    public void setStatus(final String status) {
        this.status = status;
    }

    public void setSubjectCount(final Integer subjectCount) {
        this.subjectCount = subjectCount;
    }

    public void setErrorMessage(final String errorMessage) {
        this.errorMessage = errorMessage;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ImportRecordVO)) return false;
        final ImportRecordVO other = (ImportRecordVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectCount = this.getSubjectCount();
        final Object otherSubjectCount = other.getSubjectCount();
        if (thisSubjectCount == null ? otherSubjectCount != null : !thisSubjectCount.equals(otherSubjectCount)) return false;
        final Object thisSeason = this.getSeason();
        final Object otherSeason = other.getSeason();
        if (thisSeason == null ? otherSeason != null : !thisSeason.equals(otherSeason)) return false;
        final Object thisStartedAt = this.getStartedAt();
        final Object otherStartedAt = other.getStartedAt();
        if (thisStartedAt == null ? otherStartedAt != null : !thisStartedAt.equals(otherStartedAt)) return false;
        final Object thisCompletedAt = this.getCompletedAt();
        final Object otherCompletedAt = other.getCompletedAt();
        if (thisCompletedAt == null ? otherCompletedAt != null : !thisCompletedAt.equals(otherCompletedAt)) return false;
        final Object thisStatus = this.getStatus();
        final Object otherStatus = other.getStatus();
        if (thisStatus == null ? otherStatus != null : !thisStatus.equals(otherStatus)) return false;
        final Object thisErrorMessage = this.getErrorMessage();
        final Object otherErrorMessage = other.getErrorMessage();
        if (thisErrorMessage == null ? otherErrorMessage != null : !thisErrorMessage.equals(otherErrorMessage)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ImportRecordVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectCount = this.getSubjectCount();
        result = result * PRIME + (hashSubjectCount == null ? 43 : hashSubjectCount.hashCode());
        final Object hashSeason = this.getSeason();
        result = result * PRIME + (hashSeason == null ? 43 : hashSeason.hashCode());
        final Object hashStartedAt = this.getStartedAt();
        result = result * PRIME + (hashStartedAt == null ? 43 : hashStartedAt.hashCode());
        final Object hashCompletedAt = this.getCompletedAt();
        result = result * PRIME + (hashCompletedAt == null ? 43 : hashCompletedAt.hashCode());
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        final Object hashErrorMessage = this.getErrorMessage();
        result = result * PRIME + (hashErrorMessage == null ? 43 : hashErrorMessage.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ImportRecordVO(id=" + this.getId() + ", season=" + this.getSeason() + ", startedAt=" + this.getStartedAt() + ", completedAt=" + this.getCompletedAt() + ", status=" + this.getStatus() + ", subjectCount=" + this.getSubjectCount() + ", errorMessage=" + this.getErrorMessage() + ")";
    }
}
