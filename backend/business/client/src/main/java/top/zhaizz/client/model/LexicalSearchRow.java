package top.zhaizz.client.model;

import java.math.BigDecimal;

public class LexicalSearchRow {

    private Long subjectId;

    private String name;

    private String nameCn;

    private BigDecimal lexicalScore;

    public LexicalSearchRow() {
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

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LexicalSearchRow)) return false;
        final LexicalSearchRow other = (LexicalSearchRow) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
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
        return other instanceof LexicalSearchRow;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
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
        return "LexicalSearchRow(subjectId=" + this.getSubjectId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", lexicalScore=" + this.getLexicalScore() + ")";
    }
}
