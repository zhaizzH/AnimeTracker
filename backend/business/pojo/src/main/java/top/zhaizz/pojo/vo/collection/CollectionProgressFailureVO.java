package top.zhaizz.pojo.vo.collection;

public class CollectionProgressFailureVO {

    private Long subjectId;

    private String subjectName;

    private Integer currentEpStatus;

    private Integer targetEpStatus;

    private String reason;

    public CollectionProgressFailureVO() {
    }

    public CollectionProgressFailureVO(final Long subjectId, final String subjectName, final Integer currentEpStatus, final Integer targetEpStatus, final String reason) {
        this.subjectId = subjectId;
        this.subjectName = subjectName;
        this.currentEpStatus = currentEpStatus;
        this.targetEpStatus = targetEpStatus;
        this.reason = reason;
    }

    public static CollectionProgressFailureVOBuilder builder() {
        return new CollectionProgressFailureVOBuilder();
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

    public String getReason() {
        return this.reason;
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

    public void setReason(final String reason) {
        this.reason = reason;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionProgressFailureVO)) return false;
        final CollectionProgressFailureVO other = (CollectionProgressFailureVO) o;
        if (!other.canEqual((Object) this)) return false;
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
        final Object thisReason = this.getReason();
        final Object otherReason = other.getReason();
        if (thisReason == null ? otherReason != null : !thisReason.equals(otherReason)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionProgressFailureVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashCurrentEpStatus = this.getCurrentEpStatus();
        result = result * PRIME + (hashCurrentEpStatus == null ? 43 : hashCurrentEpStatus.hashCode());
        final Object hashTargetEpStatus = this.getTargetEpStatus();
        result = result * PRIME + (hashTargetEpStatus == null ? 43 : hashTargetEpStatus.hashCode());
        final Object hashSubjectName = this.getSubjectName();
        result = result * PRIME + (hashSubjectName == null ? 43 : hashSubjectName.hashCode());
        final Object hashReason = this.getReason();
        result = result * PRIME + (hashReason == null ? 43 : hashReason.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionProgressFailureVO(subjectId=" + this.getSubjectId() + ", subjectName=" + this.getSubjectName() + ", currentEpStatus=" + this.getCurrentEpStatus() + ", targetEpStatus=" + this.getTargetEpStatus() + ", reason=" + this.getReason() + ")";
    }

    public static class CollectionProgressFailureVOBuilder {

        private Long subjectId;

        private String subjectName;

        private Integer currentEpStatus;

        private Integer targetEpStatus;

        private String reason;

        CollectionProgressFailureVOBuilder() {
        }

        public CollectionProgressFailureVO.CollectionProgressFailureVOBuilder subjectId(final Long subjectId) {
            this.subjectId = subjectId;
            return this;
        }

        public CollectionProgressFailureVO.CollectionProgressFailureVOBuilder subjectName(final String subjectName) {
            this.subjectName = subjectName;
            return this;
        }

        public CollectionProgressFailureVO.CollectionProgressFailureVOBuilder currentEpStatus(final Integer currentEpStatus) {
            this.currentEpStatus = currentEpStatus;
            return this;
        }

        public CollectionProgressFailureVO.CollectionProgressFailureVOBuilder targetEpStatus(final Integer targetEpStatus) {
            this.targetEpStatus = targetEpStatus;
            return this;
        }

        public CollectionProgressFailureVO.CollectionProgressFailureVOBuilder reason(final String reason) {
            this.reason = reason;
            return this;
        }

        public CollectionProgressFailureVO build() {
            return new CollectionProgressFailureVO(this.subjectId, this.subjectName, this.currentEpStatus, this.targetEpStatus, this.reason);
        }

        @Override
        public String toString() {
            return "CollectionProgressFailureVO.CollectionProgressFailureVOBuilder(subjectId=" + this.subjectId + ", subjectName=" + this.subjectName + ", currentEpStatus=" + this.currentEpStatus + ", targetEpStatus=" + this.targetEpStatus + ", reason=" + this.reason + ")";
        }
    }
}
