package top.zhaizz.pojo.vo.subject;

import java.math.BigDecimal;

public class LexicalSearchCandidateVO {

    private Long subjectId;

    private String name;

    private String nameCn;

    private BigDecimal lexicalScore;

    private Integer rank;

    public LexicalSearchCandidateVO() {
    }

    public LexicalSearchCandidateVO(final Long subjectId, final String name, final String nameCn, final BigDecimal lexicalScore, final Integer rank) {
        this.subjectId = subjectId;
        this.name = name;
        this.nameCn = nameCn;
        this.lexicalScore = lexicalScore;
        this.rank = rank;
    }

    public static LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder builder() {
        return new LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder();
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public BigDecimal getLexicalScore() {
        return this.lexicalScore;
    }

    public Integer getRank() {
        return this.rank;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setLexicalScore(final BigDecimal lexicalScore) {
        this.lexicalScore = lexicalScore;
    }

    public void setRank(final Integer rank) {
        this.rank = rank;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LexicalSearchCandidateVO)) return false;
        final LexicalSearchCandidateVO other = (LexicalSearchCandidateVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisRank = this.getRank();
        final Object otherRank = other.getRank();
        if (thisRank == null ? otherRank != null : !thisRank.equals(otherRank)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisLexicalScore = this.getLexicalScore();
        final Object otherLexicalScore = other.getLexicalScore();
        if (thisLexicalScore == null ? otherLexicalScore != null : !thisLexicalScore.equals(otherLexicalScore)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LexicalSearchCandidateVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashRank = this.getRank();
        result = result * PRIME + (hashRank == null ? 43 : hashRank.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashLexicalScore = this.getLexicalScore();
        result = result * PRIME + (hashLexicalScore == null ? 43 : hashLexicalScore.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LexicalSearchCandidateVO(subjectId=" + this.getSubjectId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", lexicalScore=" + this.getLexicalScore() + ", rank=" + this.getRank() + ")";
    }

    public static class LexicalSearchCandidateVOBuilder {

        private Long subjectId;

        private String name;

        private String nameCn;

        private BigDecimal lexicalScore;

        private Integer rank;

        LexicalSearchCandidateVOBuilder() {
        }

        public LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder subjectId(final Long subjectId) {
            this.subjectId = subjectId;
            return this;
        }

        public LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder name(final String name) {
            this.name = name;
            return this;
        }

        public LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder nameCn(final String nameCn) {
            this.nameCn = nameCn;
            return this;
        }

        public LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder lexicalScore(final BigDecimal lexicalScore) {
            this.lexicalScore = lexicalScore;
            return this;
        }

        public LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder rank(final Integer rank) {
            this.rank = rank;
            return this;
        }

        public LexicalSearchCandidateVO build() {
            return new LexicalSearchCandidateVO(this.subjectId, this.name, this.nameCn, this.lexicalScore, this.rank);
        }

        @Override
        public String toString() {
            return "LexicalSearchCandidateVO.LexicalSearchCandidateVOBuilder(subjectId=" + this.subjectId + ", name=" + this.name + ", nameCn=" + this.nameCn + ", lexicalScore=" + this.lexicalScore + ", rank=" + this.rank + ")";
        }
    }
}
