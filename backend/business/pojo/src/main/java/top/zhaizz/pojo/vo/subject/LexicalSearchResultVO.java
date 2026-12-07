package top.zhaizz.pojo.vo.subject;

import java.util.List;

public class LexicalSearchResultVO {

    private String indexVersion;

    private String profileVersion;

    private List<LexicalSearchCandidateVO> candidates;

    public LexicalSearchResultVO() {
    }

    public LexicalSearchResultVO(final String indexVersion, final String profileVersion, final List<LexicalSearchCandidateVO> candidates) {
        this.indexVersion = indexVersion;
        this.profileVersion = profileVersion;
        this.candidates = candidates;
    }

    public static LexicalSearchResultVO.LexicalSearchResultVOBuilder builder() {
        return new LexicalSearchResultVO.LexicalSearchResultVOBuilder();
    }

    public String getIndexVersion() {
        return this.indexVersion;
    }

    public String getProfileVersion() {
        return this.profileVersion;
    }

    public List<LexicalSearchCandidateVO> getCandidates() {
        return this.candidates;
    }

    public void setIndexVersion(final String indexVersion) {
        this.indexVersion = indexVersion;
    }

    public void setProfileVersion(final String profileVersion) {
        this.profileVersion = profileVersion;
    }

    public void setCandidates(final List<LexicalSearchCandidateVO> candidates) {
        this.candidates = candidates;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LexicalSearchResultVO)) return false;
        final LexicalSearchResultVO other = (LexicalSearchResultVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisIndexVersion = this.getIndexVersion();
        final Object otherIndexVersion = other.getIndexVersion();
        if (thisIndexVersion == null ? otherIndexVersion != null : !thisIndexVersion.equals(otherIndexVersion)) return false;
        final Object thisProfileVersion = this.getProfileVersion();
        final Object otherProfileVersion = other.getProfileVersion();
        if (thisProfileVersion == null ? otherProfileVersion != null : !thisProfileVersion.equals(otherProfileVersion)) return false;
        final Object thisCandidates = this.getCandidates();
        final Object otherCandidates = other.getCandidates();
        if (thisCandidates == null ? otherCandidates != null : !thisCandidates.equals(otherCandidates)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LexicalSearchResultVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashIndexVersion = this.getIndexVersion();
        result = result * PRIME + (hashIndexVersion == null ? 43 : hashIndexVersion.hashCode());
        final Object hashProfileVersion = this.getProfileVersion();
        result = result * PRIME + (hashProfileVersion == null ? 43 : hashProfileVersion.hashCode());
        final Object hashCandidates = this.getCandidates();
        result = result * PRIME + (hashCandidates == null ? 43 : hashCandidates.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LexicalSearchResultVO(indexVersion=" + this.getIndexVersion() + ", profileVersion=" + this.getProfileVersion() + ", candidates=" + this.getCandidates() + ")";
    }

    public static class LexicalSearchResultVOBuilder {

        private String indexVersion;

        private String profileVersion;

        private List<LexicalSearchCandidateVO> candidates;

        LexicalSearchResultVOBuilder() {
        }

        public LexicalSearchResultVO.LexicalSearchResultVOBuilder indexVersion(final String indexVersion) {
            this.indexVersion = indexVersion;
            return this;
        }

        public LexicalSearchResultVO.LexicalSearchResultVOBuilder profileVersion(final String profileVersion) {
            this.profileVersion = profileVersion;
            return this;
        }

        public LexicalSearchResultVO.LexicalSearchResultVOBuilder candidates(final List<LexicalSearchCandidateVO> candidates) {
            this.candidates = candidates;
            return this;
        }

        public LexicalSearchResultVO build() {
            return new LexicalSearchResultVO(this.indexVersion, this.profileVersion, this.candidates);
        }

        @Override
        public String toString() {
            return "LexicalSearchResultVO.LexicalSearchResultVOBuilder(indexVersion=" + this.indexVersion + ", profileVersion=" + this.profileVersion + ", candidates=" + this.candidates + ")";
        }
    }
}
