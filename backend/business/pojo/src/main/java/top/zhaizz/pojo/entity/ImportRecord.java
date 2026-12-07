package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("import_record")
public class ImportRecord {

    private Long id;

    private String mode;

    private String seasonKey;

    private LocalDateTime startedAt;

    private LocalDateTime completedAt;

    private String status;

    private int subjectCount;

    private String errorMessage;

    private String checkpointJson;

    private Integer scannedCount;

    private Integer successCount;

    private Integer failureCount;

    private Integer skippedCount;

    private LocalDateTime sourceSnapshotAt;

    private LocalDateTime heartbeatAt;

    private LocalDateTime createdAt;

    public ImportRecord() {
    }

    public Long getId() {
        return this.id;
    }

    public String getMode() {
        return this.mode;
    }

    public String getSeasonKey() {
        return this.seasonKey;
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

    public int getSubjectCount() {
        return this.subjectCount;
    }

    public String getErrorMessage() {
        return this.errorMessage;
    }

    public String getCheckpointJson() {
        return this.checkpointJson;
    }

    public Integer getScannedCount() {
        return this.scannedCount;
    }

    public Integer getSuccessCount() {
        return this.successCount;
    }

    public Integer getFailureCount() {
        return this.failureCount;
    }

    public Integer getSkippedCount() {
        return this.skippedCount;
    }

    public LocalDateTime getSourceSnapshotAt() {
        return this.sourceSnapshotAt;
    }

    public LocalDateTime getHeartbeatAt() {
        return this.heartbeatAt;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setMode(final String mode) {
        this.mode = mode;
    }

    public void setSeasonKey(final String seasonKey) {
        this.seasonKey = seasonKey;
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

    public void setSubjectCount(final int subjectCount) {
        this.subjectCount = subjectCount;
    }

    public void setErrorMessage(final String errorMessage) {
        this.errorMessage = errorMessage;
    }

    public void setCheckpointJson(final String checkpointJson) {
        this.checkpointJson = checkpointJson;
    }

    public void setScannedCount(final Integer scannedCount) {
        this.scannedCount = scannedCount;
    }

    public void setSuccessCount(final Integer successCount) {
        this.successCount = successCount;
    }

    public void setFailureCount(final Integer failureCount) {
        this.failureCount = failureCount;
    }

    public void setSkippedCount(final Integer skippedCount) {
        this.skippedCount = skippedCount;
    }

    public void setSourceSnapshotAt(final LocalDateTime sourceSnapshotAt) {
        this.sourceSnapshotAt = sourceSnapshotAt;
    }

    public void setHeartbeatAt(final LocalDateTime heartbeatAt) {
        this.heartbeatAt = heartbeatAt;
    }

    public void setCreatedAt(final LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ImportRecord)) return false;
        final ImportRecord other = (ImportRecord) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getSubjectCount() != other.getSubjectCount()) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisScannedCount = this.getScannedCount();
        final Object otherScannedCount = other.getScannedCount();
        if (thisScannedCount == null ? otherScannedCount != null : !thisScannedCount.equals(otherScannedCount)) return false;
        final Object thisSuccessCount = this.getSuccessCount();
        final Object otherSuccessCount = other.getSuccessCount();
        if (thisSuccessCount == null ? otherSuccessCount != null : !thisSuccessCount.equals(otherSuccessCount)) return false;
        final Object thisFailureCount = this.getFailureCount();
        final Object otherFailureCount = other.getFailureCount();
        if (thisFailureCount == null ? otherFailureCount != null : !thisFailureCount.equals(otherFailureCount)) return false;
        final Object thisSkippedCount = this.getSkippedCount();
        final Object otherSkippedCount = other.getSkippedCount();
        if (thisSkippedCount == null ? otherSkippedCount != null : !thisSkippedCount.equals(otherSkippedCount)) return false;
        final Object thisMode = this.getMode();
        final Object otherMode = other.getMode();
        if (thisMode == null ? otherMode != null : !thisMode.equals(otherMode)) return false;
        final Object thisSeasonKey = this.getSeasonKey();
        final Object otherSeasonKey = other.getSeasonKey();
        if (thisSeasonKey == null ? otherSeasonKey != null : !thisSeasonKey.equals(otherSeasonKey)) return false;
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
        final Object thisCheckpointJson = this.getCheckpointJson();
        final Object otherCheckpointJson = other.getCheckpointJson();
        if (thisCheckpointJson == null ? otherCheckpointJson != null : !thisCheckpointJson.equals(otherCheckpointJson)) return false;
        final Object thisSourceSnapshotAt = this.getSourceSnapshotAt();
        final Object otherSourceSnapshotAt = other.getSourceSnapshotAt();
        if (thisSourceSnapshotAt == null ? otherSourceSnapshotAt != null : !thisSourceSnapshotAt.equals(otherSourceSnapshotAt)) return false;
        final Object thisHeartbeatAt = this.getHeartbeatAt();
        final Object otherHeartbeatAt = other.getHeartbeatAt();
        if (thisHeartbeatAt == null ? otherHeartbeatAt != null : !thisHeartbeatAt.equals(otherHeartbeatAt)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ImportRecord;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getSubjectCount();
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashScannedCount = this.getScannedCount();
        result = result * PRIME + (hashScannedCount == null ? 43 : hashScannedCount.hashCode());
        final Object hashSuccessCount = this.getSuccessCount();
        result = result * PRIME + (hashSuccessCount == null ? 43 : hashSuccessCount.hashCode());
        final Object hashFailureCount = this.getFailureCount();
        result = result * PRIME + (hashFailureCount == null ? 43 : hashFailureCount.hashCode());
        final Object hashSkippedCount = this.getSkippedCount();
        result = result * PRIME + (hashSkippedCount == null ? 43 : hashSkippedCount.hashCode());
        final Object hashMode = this.getMode();
        result = result * PRIME + (hashMode == null ? 43 : hashMode.hashCode());
        final Object hashSeasonKey = this.getSeasonKey();
        result = result * PRIME + (hashSeasonKey == null ? 43 : hashSeasonKey.hashCode());
        final Object hashStartedAt = this.getStartedAt();
        result = result * PRIME + (hashStartedAt == null ? 43 : hashStartedAt.hashCode());
        final Object hashCompletedAt = this.getCompletedAt();
        result = result * PRIME + (hashCompletedAt == null ? 43 : hashCompletedAt.hashCode());
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        final Object hashErrorMessage = this.getErrorMessage();
        result = result * PRIME + (hashErrorMessage == null ? 43 : hashErrorMessage.hashCode());
        final Object hashCheckpointJson = this.getCheckpointJson();
        result = result * PRIME + (hashCheckpointJson == null ? 43 : hashCheckpointJson.hashCode());
        final Object hashSourceSnapshotAt = this.getSourceSnapshotAt();
        result = result * PRIME + (hashSourceSnapshotAt == null ? 43 : hashSourceSnapshotAt.hashCode());
        final Object hashHeartbeatAt = this.getHeartbeatAt();
        result = result * PRIME + (hashHeartbeatAt == null ? 43 : hashHeartbeatAt.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ImportRecord(id=" + this.getId() + ", mode=" + this.getMode() + ", seasonKey=" + this.getSeasonKey() + ", startedAt=" + this.getStartedAt() + ", completedAt=" + this.getCompletedAt() + ", status=" + this.getStatus() + ", subjectCount=" + this.getSubjectCount() + ", errorMessage=" + this.getErrorMessage() + ", checkpointJson=" + this.getCheckpointJson() + ", scannedCount=" + this.getScannedCount() + ", successCount=" + this.getSuccessCount() + ", failureCount=" + this.getFailureCount() + ", skippedCount=" + this.getSkippedCount() + ", sourceSnapshotAt=" + this.getSourceSnapshotAt() + ", heartbeatAt=" + this.getHeartbeatAt() + ", createdAt=" + this.getCreatedAt() + ")";
    }
}
