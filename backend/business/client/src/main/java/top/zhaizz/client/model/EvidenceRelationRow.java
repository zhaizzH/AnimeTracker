package top.zhaizz.client.model;

public class EvidenceRelationRow {

    private Long subjectId;

    private Long relatedSubjectId;

    private String relatedSubjectName;

    private String relatedSubjectNameCn;

    private String relation;

    public EvidenceRelationRow() {
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Long getRelatedSubjectId() {
        return this.relatedSubjectId;
    }

    public String getRelatedSubjectName() {
        return this.relatedSubjectName;
    }

    public String getRelatedSubjectNameCn() {
        return this.relatedSubjectNameCn;
    }

    public String getRelation() {
        return this.relation;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setRelatedSubjectId(final Long relatedSubjectId) {
        this.relatedSubjectId = relatedSubjectId;
    }

    public void setRelatedSubjectName(final String relatedSubjectName) {
        this.relatedSubjectName = relatedSubjectName;
    }

    public void setRelatedSubjectNameCn(final String relatedSubjectNameCn) {
        this.relatedSubjectNameCn = relatedSubjectNameCn;
    }

    public void setRelation(final String relation) {
        this.relation = relation;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceRelationRow)) return false;
        final EvidenceRelationRow other = (EvidenceRelationRow) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisRelatedSubjectId = this.getRelatedSubjectId();
        final Object otherRelatedSubjectId = other.getRelatedSubjectId();
        if (thisRelatedSubjectId == null ? otherRelatedSubjectId != null : !thisRelatedSubjectId.equals(otherRelatedSubjectId)) return false;
        final Object thisRelatedSubjectName = this.getRelatedSubjectName();
        final Object otherRelatedSubjectName = other.getRelatedSubjectName();
        if (thisRelatedSubjectName == null ? otherRelatedSubjectName != null : !thisRelatedSubjectName.equals(otherRelatedSubjectName)) return false;
        final Object thisRelatedSubjectNameCn = this.getRelatedSubjectNameCn();
        final Object otherRelatedSubjectNameCn = other.getRelatedSubjectNameCn();
        if (thisRelatedSubjectNameCn == null ? otherRelatedSubjectNameCn != null : !thisRelatedSubjectNameCn.equals(otherRelatedSubjectNameCn)) return false;
        final Object thisRelation = this.getRelation();
        final Object otherRelation = other.getRelation();
        if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceRelationRow;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashRelatedSubjectId = this.getRelatedSubjectId();
        result = result * PRIME + (hashRelatedSubjectId == null ? 43 : hashRelatedSubjectId.hashCode());
        final Object hashRelatedSubjectName = this.getRelatedSubjectName();
        result = result * PRIME + (hashRelatedSubjectName == null ? 43 : hashRelatedSubjectName.hashCode());
        final Object hashRelatedSubjectNameCn = this.getRelatedSubjectNameCn();
        result = result * PRIME + (hashRelatedSubjectNameCn == null ? 43 : hashRelatedSubjectNameCn.hashCode());
        final Object hashRelation = this.getRelation();
        result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceRelationRow(subjectId=" + this.getSubjectId() + ", relatedSubjectId=" + this.getRelatedSubjectId() + ", relatedSubjectName=" + this.getRelatedSubjectName() + ", relatedSubjectNameCn=" + this.getRelatedSubjectNameCn() + ", relation=" + this.getRelation() + ")";
    }
}
