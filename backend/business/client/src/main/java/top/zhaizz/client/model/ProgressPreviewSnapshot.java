package top.zhaizz.client.model;

import top.zhaizz.pojo.vo.collection.CollectionProgressExecutionVO;
import top.zhaizz.pojo.vo.collection.CollectionProgressItemVO;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;

public class ProgressPreviewSnapshot {

    private String previewId;

    private Long userId;

    private ProgressPreviewStatus status;

    private LocalDate weekStart;

    private LocalDate cutoffDate;

    private List<CollectionProgressItemVO> items;

    private OffsetDateTime createdAt;

    private OffsetDateTime expiresAt;

    private CollectionProgressExecutionVO executionResult;

    public ProgressPreviewSnapshot() {
        this.items = ProgressPreviewSnapshot.defaultItems();
    }

    public ProgressPreviewSnapshot(final String previewId, final Long userId, final ProgressPreviewStatus status, final LocalDate weekStart, final LocalDate cutoffDate, final List<CollectionProgressItemVO> items, final OffsetDateTime createdAt, final OffsetDateTime expiresAt, final CollectionProgressExecutionVO executionResult) {
        this.previewId = previewId;
        this.userId = userId;
        this.status = status;
        this.weekStart = weekStart;
        this.cutoffDate = cutoffDate;
        this.items = items;
        this.createdAt = createdAt;
        this.expiresAt = expiresAt;
        this.executionResult = executionResult;
    }

    public static ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder builder() {
        return new ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder();
    }

    private static List<CollectionProgressItemVO> defaultItems() {
        return new ArrayList<>();
    }

    public static class ProgressPreviewSnapshotBuilder {

        private String previewId;

        private Long userId;

        private ProgressPreviewStatus status;

        private LocalDate weekStart;

        private LocalDate cutoffDate;

        private boolean itemsSet;

        private List<CollectionProgressItemVO> itemsValue;

        private OffsetDateTime createdAt;

        private OffsetDateTime expiresAt;

        private CollectionProgressExecutionVO executionResult;

        ProgressPreviewSnapshotBuilder() {
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder previewId(final String previewId) {
            this.previewId = previewId;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder userId(final Long userId) {
            this.userId = userId;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder status(final ProgressPreviewStatus status) {
            this.status = status;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder weekStart(final LocalDate weekStart) {
            this.weekStart = weekStart;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder cutoffDate(final LocalDate cutoffDate) {
            this.cutoffDate = cutoffDate;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder items(final List<CollectionProgressItemVO> items) {
            this.itemsValue = items;
            itemsSet = true;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder createdAt(final OffsetDateTime createdAt) {
            this.createdAt = createdAt;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder expiresAt(final OffsetDateTime expiresAt) {
            this.expiresAt = expiresAt;
            return this;
        }

        public ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder executionResult(final CollectionProgressExecutionVO executionResult) {
            this.executionResult = executionResult;
            return this;
        }

        public ProgressPreviewSnapshot build() {
            List<CollectionProgressItemVO> itemsValue = this.itemsValue;
            if (!this.itemsSet) itemsValue = ProgressPreviewSnapshot.defaultItems();
            return new ProgressPreviewSnapshot(this.previewId, this.userId, this.status, this.weekStart, this.cutoffDate, itemsValue, this.createdAt, this.expiresAt, this.executionResult);
        }

        @Override
        public String toString() {
            return "ProgressPreviewSnapshot.ProgressPreviewSnapshotBuilder(previewId=" + this.previewId + ", userId=" + this.userId + ", status=" + this.status + ", weekStart=" + this.weekStart + ", cutoffDate=" + this.cutoffDate + ", itemsValue=" + this.itemsValue + ", createdAt=" + this.createdAt + ", expiresAt=" + this.expiresAt + ", executionResult=" + this.executionResult + ")";
        }
    }

    public String getPreviewId() {
        return this.previewId;
    }

    public Long getUserId() {
        return this.userId;
    }

    public ProgressPreviewStatus getStatus() {
        return this.status;
    }

    public LocalDate getWeekStart() {
        return this.weekStart;
    }

    public LocalDate getCutoffDate() {
        return this.cutoffDate;
    }

    public List<CollectionProgressItemVO> getItems() {
        return this.items;
    }

    public OffsetDateTime getCreatedAt() {
        return this.createdAt;
    }

    public OffsetDateTime getExpiresAt() {
        return this.expiresAt;
    }

    public CollectionProgressExecutionVO getExecutionResult() {
        return this.executionResult;
    }

    public void setPreviewId(final String previewId) {
        this.previewId = previewId;
    }

    public void setUserId(final Long userId) {
        this.userId = userId;
    }

    public void setStatus(final ProgressPreviewStatus status) {
        this.status = status;
    }

    public void setWeekStart(final LocalDate weekStart) {
        this.weekStart = weekStart;
    }

    public void setCutoffDate(final LocalDate cutoffDate) {
        this.cutoffDate = cutoffDate;
    }

    public void setItems(final List<CollectionProgressItemVO> items) {
        this.items = items;
    }

    public void setCreatedAt(final OffsetDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public void setExpiresAt(final OffsetDateTime expiresAt) {
        this.expiresAt = expiresAt;
    }

    public void setExecutionResult(final CollectionProgressExecutionVO executionResult) {
        this.executionResult = executionResult;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ProgressPreviewSnapshot)) return false;
        final ProgressPreviewSnapshot other = (ProgressPreviewSnapshot) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisUserId = this.getUserId();
        final Object otherUserId = other.getUserId();
        if (thisUserId == null ? otherUserId != null : !thisUserId.equals(otherUserId)) return false;
        final Object thisPreviewId = this.getPreviewId();
        final Object otherPreviewId = other.getPreviewId();
        if (thisPreviewId == null ? otherPreviewId != null : !thisPreviewId.equals(otherPreviewId)) return false;
        final Object thisStatus = this.getStatus();
        final Object otherStatus = other.getStatus();
        if (thisStatus == null ? otherStatus != null : !thisStatus.equals(otherStatus)) return false;
        final Object thisWeekStart = this.getWeekStart();
        final Object otherWeekStart = other.getWeekStart();
        if (thisWeekStart == null ? otherWeekStart != null : !thisWeekStart.equals(otherWeekStart)) return false;
        final Object thisCutoffDate = this.getCutoffDate();
        final Object otherCutoffDate = other.getCutoffDate();
        if (thisCutoffDate == null ? otherCutoffDate != null : !thisCutoffDate.equals(otherCutoffDate)) return false;
        final Object thisItems = this.getItems();
        final Object otherItems = other.getItems();
        if (thisItems == null ? otherItems != null : !thisItems.equals(otherItems)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisExpiresAt = this.getExpiresAt();
        final Object otherExpiresAt = other.getExpiresAt();
        if (thisExpiresAt == null ? otherExpiresAt != null : !thisExpiresAt.equals(otherExpiresAt)) return false;
        final Object thisExecutionResult = this.getExecutionResult();
        final Object otherExecutionResult = other.getExecutionResult();
        if (thisExecutionResult == null ? otherExecutionResult != null : !thisExecutionResult.equals(otherExecutionResult)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ProgressPreviewSnapshot;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashUserId = this.getUserId();
        result = result * PRIME + (hashUserId == null ? 43 : hashUserId.hashCode());
        final Object hashPreviewId = this.getPreviewId();
        result = result * PRIME + (hashPreviewId == null ? 43 : hashPreviewId.hashCode());
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        final Object hashWeekStart = this.getWeekStart();
        result = result * PRIME + (hashWeekStart == null ? 43 : hashWeekStart.hashCode());
        final Object hashCutoffDate = this.getCutoffDate();
        result = result * PRIME + (hashCutoffDate == null ? 43 : hashCutoffDate.hashCode());
        final Object hashItems = this.getItems();
        result = result * PRIME + (hashItems == null ? 43 : hashItems.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashExpiresAt = this.getExpiresAt();
        result = result * PRIME + (hashExpiresAt == null ? 43 : hashExpiresAt.hashCode());
        final Object hashExecutionResult = this.getExecutionResult();
        result = result * PRIME + (hashExecutionResult == null ? 43 : hashExecutionResult.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ProgressPreviewSnapshot(previewId=" + this.getPreviewId() + ", userId=" + this.getUserId() + ", status=" + this.getStatus() + ", weekStart=" + this.getWeekStart() + ", cutoffDate=" + this.getCutoffDate() + ", items=" + this.getItems() + ", createdAt=" + this.getCreatedAt() + ", expiresAt=" + this.getExpiresAt() + ", executionResult=" + this.getExecutionResult() + ")";
    }
}
