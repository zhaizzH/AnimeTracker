package top.zhaizz.pojo.vo.collection;

import com.fasterxml.jackson.annotation.JsonInclude;

import java.util.ArrayList;
import java.util.List;

@JsonInclude(JsonInclude.Include.NON_NULL)
public class CollectionProgressExecutionVO {

    private CollectionProgressState state;

    private boolean replayed;

    private CollectionProgressPreviewVO preview;

    private List<CollectionProgressItemVO> succeeded;

    private List<CollectionProgressFailureVO> skipped;

    private List<CollectionProgressFailureVO> failed;

    public CollectionProgressExecutionVO() {
        this.succeeded = defaultSucceeded();
        this.skipped = defaultSkipped();
        this.failed = defaultFailed();
    }

    public CollectionProgressExecutionVO(final CollectionProgressState state, final boolean replayed, final CollectionProgressPreviewVO preview, final List<CollectionProgressItemVO> succeeded, final List<CollectionProgressFailureVO> skipped, final List<CollectionProgressFailureVO> failed) {
        this.state = state;
        this.replayed = replayed;
        this.preview = preview;
        this.succeeded = succeeded;
        this.skipped = skipped;
        this.failed = failed;
    }

    public static CollectionProgressExecutionVOBuilder builder() {
        return new CollectionProgressExecutionVOBuilder();
    }

    public CollectionProgressState getState() {
        return this.state;
    }

    public boolean isReplayed() {
        return this.replayed;
    }

    public CollectionProgressPreviewVO getPreview() {
        return this.preview;
    }

    public List<CollectionProgressItemVO> getSucceeded() {
        return this.succeeded;
    }

    public List<CollectionProgressFailureVO> getSkipped() {
        return this.skipped;
    }

    public List<CollectionProgressFailureVO> getFailed() {
        return this.failed;
    }

    public void setState(final CollectionProgressState state) {
        this.state = state;
    }

    public void setReplayed(final boolean replayed) {
        this.replayed = replayed;
    }

    public void setPreview(final CollectionProgressPreviewVO preview) {
        this.preview = preview;
    }

    public void setSucceeded(final List<CollectionProgressItemVO> succeeded) {
        this.succeeded = succeeded;
    }

    public void setSkipped(final List<CollectionProgressFailureVO> skipped) {
        this.skipped = skipped;
    }

    public void setFailed(final List<CollectionProgressFailureVO> failed) {
        this.failed = failed;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionProgressExecutionVO)) return false;
        final CollectionProgressExecutionVO other = (CollectionProgressExecutionVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.isReplayed() != other.isReplayed()) return false;
        final Object thisState = this.getState();
        final Object otherState = other.getState();
        if (thisState == null ? otherState != null : !thisState.equals(otherState)) return false;
        final Object thisPreview = this.getPreview();
        final Object otherPreview = other.getPreview();
        if (thisPreview == null ? otherPreview != null : !thisPreview.equals(otherPreview)) return false;
        final Object thisSucceeded = this.getSucceeded();
        final Object otherSucceeded = other.getSucceeded();
        if (thisSucceeded == null ? otherSucceeded != null : !thisSucceeded.equals(otherSucceeded)) return false;
        final Object thisSkipped = this.getSkipped();
        final Object otherSkipped = other.getSkipped();
        if (thisSkipped == null ? otherSkipped != null : !thisSkipped.equals(otherSkipped)) return false;
        final Object thisFailed = this.getFailed();
        final Object otherFailed = other.getFailed();
        if (thisFailed == null ? otherFailed != null : !thisFailed.equals(otherFailed)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionProgressExecutionVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + (this.isReplayed() ? 79 : 97);
        final Object hashState = this.getState();
        result = result * PRIME + (hashState == null ? 43 : hashState.hashCode());
        final Object hashPreview = this.getPreview();
        result = result * PRIME + (hashPreview == null ? 43 : hashPreview.hashCode());
        final Object hashSucceeded = this.getSucceeded();
        result = result * PRIME + (hashSucceeded == null ? 43 : hashSucceeded.hashCode());
        final Object hashSkipped = this.getSkipped();
        result = result * PRIME + (hashSkipped == null ? 43 : hashSkipped.hashCode());
        final Object hashFailed = this.getFailed();
        result = result * PRIME + (hashFailed == null ? 43 : hashFailed.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionProgressExecutionVO(state=" + this.getState() + ", replayed=" + this.isReplayed() + ", preview=" + this.getPreview() + ", succeeded=" + this.getSucceeded() + ", skipped=" + this.getSkipped() + ", failed=" + this.getFailed() + ")";
    }

    private static List<CollectionProgressItemVO> defaultSucceeded() {
        return new ArrayList<>();
    }

    private static List<CollectionProgressFailureVO> defaultSkipped() {
        return new ArrayList<>();
    }

    private static List<CollectionProgressFailureVO> defaultFailed() {
        return new ArrayList<>();
    }

    public static class CollectionProgressExecutionVOBuilder {

        private CollectionProgressState state;

        private boolean replayed;

        private CollectionProgressPreviewVO preview;

        private boolean succeededSet;

        private List<CollectionProgressItemVO> succeededValue;

        private boolean skippedSet;

        private List<CollectionProgressFailureVO> skippedValue;

        private boolean failedSet;

        private List<CollectionProgressFailureVO> failedValue;

        CollectionProgressExecutionVOBuilder() {
        }

        public CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder state(final CollectionProgressState state) {
            this.state = state;
            return this;
        }

        public CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder replayed(final boolean replayed) {
            this.replayed = replayed;
            return this;
        }

        public CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder preview(final CollectionProgressPreviewVO preview) {
            this.preview = preview;
            return this;
        }

        public CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder succeeded(final List<CollectionProgressItemVO> succeeded) {
            this.succeededValue = succeeded;
            succeededSet = true;
            return this;
        }

        public CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder skipped(final List<CollectionProgressFailureVO> skipped) {
            this.skippedValue = skipped;
            skippedSet = true;
            return this;
        }

        public CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder failed(final List<CollectionProgressFailureVO> failed) {
            this.failedValue = failed;
            failedSet = true;
            return this;
        }

        public CollectionProgressExecutionVO build() {
            List<CollectionProgressItemVO> succeededValue = this.succeededValue;
            if (!this.succeededSet) succeededValue = CollectionProgressExecutionVO.defaultSucceeded();
            List<CollectionProgressFailureVO> skippedValue = this.skippedValue;
            if (!this.skippedSet) skippedValue = CollectionProgressExecutionVO.defaultSkipped();
            List<CollectionProgressFailureVO> failedValue = this.failedValue;
            if (!this.failedSet) failedValue = CollectionProgressExecutionVO.defaultFailed();
            return new CollectionProgressExecutionVO(this.state, this.replayed, this.preview, succeededValue, skippedValue, failedValue);
        }

        @Override
        public String toString() {
            return "CollectionProgressExecutionVO.CollectionProgressExecutionVOBuilder(state=" + this.state + ", replayed=" + this.replayed + ", preview=" + this.preview + ", succeededValue=" + this.succeededValue + ", skippedValue=" + this.skippedValue + ", failedValue=" + this.failedValue + ")";
        }
    }
}
