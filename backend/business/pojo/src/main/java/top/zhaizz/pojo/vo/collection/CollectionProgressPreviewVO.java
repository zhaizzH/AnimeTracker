package top.zhaizz.pojo.vo.collection;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;

public class CollectionProgressPreviewVO {

    private String previewId;

    private CollectionProgressState state;

    private OffsetDateTime expiresAt;

    private LocalDate weekStart;

    private LocalDate cutoffDate;

    private List<CollectionProgressItemVO> items;

    public CollectionProgressPreviewVO() {
        this.items = defaultItems();
    }

    public CollectionProgressPreviewVO(final String previewId, final CollectionProgressState state, final OffsetDateTime expiresAt, final LocalDate weekStart, final LocalDate cutoffDate, final List<CollectionProgressItemVO> items) {
        this.previewId = previewId;
        this.state = state;
        this.expiresAt = expiresAt;
        this.weekStart = weekStart;
        this.cutoffDate = cutoffDate;
        this.items = items;
    }

    public static CollectionProgressPreviewVOBuilder builder() {
        return new CollectionProgressPreviewVOBuilder();
    }

    public String getPreviewId() {
        return this.previewId;
    }

    public CollectionProgressState getState() {
        return this.state;
    }

    public OffsetDateTime getExpiresAt() {
        return this.expiresAt;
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

    public void setPreviewId(final String previewId) {
        this.previewId = previewId;
    }

    public void setState(final CollectionProgressState state) {
        this.state = state;
    }

    public void setExpiresAt(final OffsetDateTime expiresAt) {
        this.expiresAt = expiresAt;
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

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionProgressPreviewVO)) return false;
        final CollectionProgressPreviewVO other = (CollectionProgressPreviewVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisPreviewId = this.getPreviewId();
        final Object otherPreviewId = other.getPreviewId();
        if (thisPreviewId == null ? otherPreviewId != null : !thisPreviewId.equals(otherPreviewId)) return false;
        final Object thisState = this.getState();
        final Object otherState = other.getState();
        if (thisState == null ? otherState != null : !thisState.equals(otherState)) return false;
        final Object thisExpiresAt = this.getExpiresAt();
        final Object otherExpiresAt = other.getExpiresAt();
        if (thisExpiresAt == null ? otherExpiresAt != null : !thisExpiresAt.equals(otherExpiresAt)) return false;
        final Object thisWeekStart = this.getWeekStart();
        final Object otherWeekStart = other.getWeekStart();
        if (thisWeekStart == null ? otherWeekStart != null : !thisWeekStart.equals(otherWeekStart)) return false;
        final Object thisCutoffDate = this.getCutoffDate();
        final Object otherCutoffDate = other.getCutoffDate();
        if (thisCutoffDate == null ? otherCutoffDate != null : !thisCutoffDate.equals(otherCutoffDate)) return false;
        final Object thisItems = this.getItems();
        final Object otherItems = other.getItems();
        if (thisItems == null ? otherItems != null : !thisItems.equals(otherItems)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionProgressPreviewVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashPreviewId = this.getPreviewId();
        result = result * PRIME + (hashPreviewId == null ? 43 : hashPreviewId.hashCode());
        final Object hashState = this.getState();
        result = result * PRIME + (hashState == null ? 43 : hashState.hashCode());
        final Object hashExpiresAt = this.getExpiresAt();
        result = result * PRIME + (hashExpiresAt == null ? 43 : hashExpiresAt.hashCode());
        final Object hashWeekStart = this.getWeekStart();
        result = result * PRIME + (hashWeekStart == null ? 43 : hashWeekStart.hashCode());
        final Object hashCutoffDate = this.getCutoffDate();
        result = result * PRIME + (hashCutoffDate == null ? 43 : hashCutoffDate.hashCode());
        final Object hashItems = this.getItems();
        result = result * PRIME + (hashItems == null ? 43 : hashItems.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionProgressPreviewVO(previewId=" + this.getPreviewId() + ", state=" + this.getState() + ", expiresAt=" + this.getExpiresAt() + ", weekStart=" + this.getWeekStart() + ", cutoffDate=" + this.getCutoffDate() + ", items=" + this.getItems() + ")";
    }

    private static List<CollectionProgressItemVO> defaultItems() {
        return new ArrayList<>();
    }

    public static class CollectionProgressPreviewVOBuilder {

        private String previewId;

        private CollectionProgressState state;

        private OffsetDateTime expiresAt;

        private LocalDate weekStart;

        private LocalDate cutoffDate;

        private boolean itemsSet;

        private List<CollectionProgressItemVO> itemsValue;

        CollectionProgressPreviewVOBuilder() {
        }

        public CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder previewId(final String previewId) {
            this.previewId = previewId;
            return this;
        }

        public CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder state(final CollectionProgressState state) {
            this.state = state;
            return this;
        }

        public CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder expiresAt(final OffsetDateTime expiresAt) {
            this.expiresAt = expiresAt;
            return this;
        }

        public CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder weekStart(final LocalDate weekStart) {
            this.weekStart = weekStart;
            return this;
        }

        public CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder cutoffDate(final LocalDate cutoffDate) {
            this.cutoffDate = cutoffDate;
            return this;
        }

        public CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder items(final List<CollectionProgressItemVO> items) {
            this.itemsValue = items;
            itemsSet = true;
            return this;
        }

        public CollectionProgressPreviewVO build() {
            List<CollectionProgressItemVO> itemsValue = this.itemsValue;
            if (!this.itemsSet) itemsValue = CollectionProgressPreviewVO.defaultItems();
            return new CollectionProgressPreviewVO(this.previewId, this.state, this.expiresAt, this.weekStart, this.cutoffDate, itemsValue);
        }

        @Override
        public String toString() {
            return "CollectionProgressPreviewVO.CollectionProgressPreviewVOBuilder(previewId=" + this.previewId + ", state=" + this.state + ", expiresAt=" + this.expiresAt + ", weekStart=" + this.weekStart + ", cutoffDate=" + this.cutoffDate + ", itemsValue=" + this.itemsValue + ")";
        }
    }
}
