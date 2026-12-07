package top.zhaizz.client.model;

public class CollectionProgressCandidate {

    private Long subjectId;

    private String subjectName;

    private Integer currentEpStatus;

    private Integer targetEpStatus;

    private Integer totalEpisodes;

    public CollectionProgressCandidate() {
    }

    public CollectionProgressCandidate(final Long subjectId, final String subjectName, final Integer currentEpStatus, final Integer targetEpStatus, final Integer totalEpisodes) {
        this.subjectId = subjectId;
        this.subjectName = subjectName;
        this.currentEpStatus = currentEpStatus;
        this.targetEpStatus = targetEpStatus;
        this.totalEpisodes = totalEpisodes;
    }

    public static CollectionProgressCandidate.CollectionProgressCandidateBuilder builder() {
        return new CollectionProgressCandidate.CollectionProgressCandidateBuilder();
    }

    public static class CollectionProgressCandidateBuilder {

        private Long subjectId;

        private String subjectName;

        private Integer currentEpStatus;

        private Integer targetEpStatus;

        private Integer totalEpisodes;

        CollectionProgressCandidateBuilder() {
        }

        public CollectionProgressCandidate.CollectionProgressCandidateBuilder subjectId(final Long subjectId) {
            this.subjectId = subjectId;
            return this;
        }

        public CollectionProgressCandidate.CollectionProgressCandidateBuilder subjectName(final String subjectName) {
            this.subjectName = subjectName;
            return this;
        }

        public CollectionProgressCandidate.CollectionProgressCandidateBuilder currentEpStatus(final Integer currentEpStatus) {
            this.currentEpStatus = currentEpStatus;
            return this;
        }

        public CollectionProgressCandidate.CollectionProgressCandidateBuilder targetEpStatus(final Integer targetEpStatus) {
            this.targetEpStatus = targetEpStatus;
            return this;
        }

        public CollectionProgressCandidate.CollectionProgressCandidateBuilder totalEpisodes(final Integer totalEpisodes) {
            this.totalEpisodes = totalEpisodes;
            return this;
        }

        public CollectionProgressCandidate build() {
            return new CollectionProgressCandidate(this.subjectId, this.subjectName, this.currentEpStatus, this.targetEpStatus, this.totalEpisodes);
        }

        @Override
        public String toString() {
            return "CollectionProgressCandidate.CollectionProgressCandidateBuilder(subjectId=" + this.subjectId + ", subjectName=" + this.subjectName + ", currentEpStatus=" + this.currentEpStatus + ", targetEpStatus=" + this.targetEpStatus + ", totalEpisodes=" + this.totalEpisodes + ")";
        }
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

    public Integer getTotalEpisodes() {
        return this.totalEpisodes;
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

    public void setTotalEpisodes(final Integer totalEpisodes) {
        this.totalEpisodes = totalEpisodes;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionProgressCandidate)) return false;
        final CollectionProgressCandidate other = (CollectionProgressCandidate) o;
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
        final Object thisTotalEpisodes = this.getTotalEpisodes();
        final Object otherTotalEpisodes = other.getTotalEpisodes();
        if (thisTotalEpisodes == null ? otherTotalEpisodes != null : !thisTotalEpisodes.equals(otherTotalEpisodes)) return false;
        final Object thisSubjectName = this.getSubjectName();
        final Object otherSubjectName = other.getSubjectName();
        if (thisSubjectName == null ? otherSubjectName != null : !thisSubjectName.equals(otherSubjectName)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionProgressCandidate;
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
        final Object hashTotalEpisodes = this.getTotalEpisodes();
        result = result * PRIME + (hashTotalEpisodes == null ? 43 : hashTotalEpisodes.hashCode());
        final Object hashSubjectName = this.getSubjectName();
        result = result * PRIME + (hashSubjectName == null ? 43 : hashSubjectName.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionProgressCandidate(subjectId=" + this.getSubjectId() + ", subjectName=" + this.getSubjectName() + ", currentEpStatus=" + this.getCurrentEpStatus() + ", targetEpStatus=" + this.getTargetEpStatus() + ", totalEpisodes=" + this.getTotalEpisodes() + ")";
    }
}
