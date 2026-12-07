package top.zhaizz.pojo.vo.collection;

public class CollectionProgressItemVO {

    private Long subjectId;

    private String subjectName;

    private Integer currentEpStatus;

    private Integer targetEpStatus;

    private boolean completedAfterUpdate;

    private boolean suggestMarkAsWatched;

    public CollectionProgressItemVO() {
    }

    public CollectionProgressItemVO(final Long subjectId, final String subjectName, final Integer currentEpStatus, final Integer targetEpStatus, final boolean completedAfterUpdate, final boolean suggestMarkAsWatched) {
        this.subjectId = subjectId;
        this.subjectName = subjectName;
        this.currentEpStatus = currentEpStatus;
        this.targetEpStatus = targetEpStatus;
        this.completedAfterUpdate = completedAfterUpdate;
        this.suggestMarkAsWatched = suggestMarkAsWatched;
    }

    public static CollectionProgressItemVOBuilder builder() {
        return new CollectionProgressItemVOBuilder();
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getSubjectName() {
        return this.subjectName;
    }

    public Integer getCurrentEpStatus() {
        return this.currentEpStatus;
    }

    public Integer getTargetEpStatus() {
        return this.targetEpStatus;
    }

    public boolean isCompletedAfterUpdate() {
        return this.completedAfterUpdate;
    }

    public boolean isSuggestMarkAsWatched() {
        return this.suggestMarkAsWatched;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setSubjectName(final String subjectName) {
        this.subjectName = subjectName;
    }

    public void setCurrentEpStatus(final Integer currentEpStatus) {
        this.currentEpStatus = currentEpStatus;
    }

    public void setTargetEpStatus(final Integer targetEpStatus) {
        this.targetEpStatus = targetEpStatus;
    }

    public void setCompletedAfterUpdate(final boolean completedAfterUpdate) {
        this.completedAfterUpdate = completedAfterUpdate;
    }

    public void setSuggestMarkAsWatched(final boolean suggestMarkAsWatched) {
        this.suggestMarkAsWatched = suggestMarkAsWatched;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionProgressItemVO)) return false;
        final CollectionProgressItemVO other = (CollectionProgressItemVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.isCompletedAfterUpdate() != other.isCompletedAfterUpdate()) return false;
        if (this.isSuggestMarkAsWatched() != other.isSuggestMarkAsWatched()) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisCurrentEpStatus = this.getCurrentEpStatus();
        final Object otherCurrentEpStatus = other.getCurrentEpStatus();
        if (thisCurrentEpStatus == null ? otherCurrentEpStatus != null : !thisCurrentEpStatus.equals(otherCurrentEpStatus)) return false;
        final Object thisTargetEpStatus = this.getTargetEpStatus();
        final Object otherTargetEpStatus = other.getTargetEpStatus();
        if (thisTargetEpStatus == null ? otherTargetEpStatus != null : !thisTargetEpStatus.equals(otherTargetEpStatus)) return false;
        final Object thisSubjectName = this.getSubjectName();
        final Object otherSubjectName = other.getSubjectName();
        if (thisSubjectName == null ? otherSubjectName != null : !thisSubjectName.equals(otherSubjectName)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionProgressItemVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + (this.isCompletedAfterUpdate() ? 79 : 97);
        result = result * PRIME + (this.isSuggestMarkAsWatched() ? 79 : 97);
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashCurrentEpStatus = this.getCurrentEpStatus();
        result = result * PRIME + (hashCurrentEpStatus == null ? 43 : hashCurrentEpStatus.hashCode());
        final Object hashTargetEpStatus = this.getTargetEpStatus();
        result = result * PRIME + (hashTargetEpStatus == null ? 43 : hashTargetEpStatus.hashCode());
        final Object hashSubjectName = this.getSubjectName();
        result = result * PRIME + (hashSubjectName == null ? 43 : hashSubjectName.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionProgressItemVO(subjectId=" + this.getSubjectId() + ", subjectName=" + this.getSubjectName() + ", currentEpStatus=" + this.getCurrentEpStatus() + ", targetEpStatus=" + this.getTargetEpStatus() + ", completedAfterUpdate=" + this.isCompletedAfterUpdate() + ", suggestMarkAsWatched=" + this.isSuggestMarkAsWatched() + ")";
    }

    public static class CollectionProgressItemVOBuilder {

        private Long subjectId;

        private String subjectName;

        private Integer currentEpStatus;

        private Integer targetEpStatus;

        private boolean completedAfterUpdate;

        private boolean suggestMarkAsWatched;

        CollectionProgressItemVOBuilder() {
        }

        public CollectionProgressItemVO.CollectionProgressItemVOBuilder subjectId(final Long subjectId) {
            this.subjectId = subjectId;
            return this;
        }

        public CollectionProgressItemVO.CollectionProgressItemVOBuilder subjectName(final String subjectName) {
            this.subjectName = subjectName;
            return this;
        }

        public CollectionProgressItemVO.CollectionProgressItemVOBuilder currentEpStatus(final Integer currentEpStatus) {
            this.currentEpStatus = currentEpStatus;
            return this;
        }

        public CollectionProgressItemVO.CollectionProgressItemVOBuilder targetEpStatus(final Integer targetEpStatus) {
            this.targetEpStatus = targetEpStatus;
            return this;
        }

        public CollectionProgressItemVO.CollectionProgressItemVOBuilder completedAfterUpdate(final boolean completedAfterUpdate) {
            this.completedAfterUpdate = completedAfterUpdate;
            return this;
        }

        public CollectionProgressItemVO.CollectionProgressItemVOBuilder suggestMarkAsWatched(final boolean suggestMarkAsWatched) {
            this.suggestMarkAsWatched = suggestMarkAsWatched;
            return this;
        }

        public CollectionProgressItemVO build() {
            return new CollectionProgressItemVO(this.subjectId, this.subjectName, this.currentEpStatus, this.targetEpStatus, this.completedAfterUpdate, this.suggestMarkAsWatched);
        }

        @Override
        public String toString() {
            return "CollectionProgressItemVO.CollectionProgressItemVOBuilder(subjectId=" + this.subjectId + ", subjectName=" + this.subjectName + ", currentEpStatus=" + this.currentEpStatus + ", targetEpStatus=" + this.targetEpStatus + ", completedAfterUpdate=" + this.completedAfterUpdate + ", suggestMarkAsWatched=" + this.suggestMarkAsWatched + ")";
        }
    }
}
