package top.zhaizz.client.model;

public class EvidenceCharacterRow {

    private Long subjectId;

    private String characterName;

    private String relation;

    public EvidenceCharacterRow() {
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getCharacterName() {
        return this.characterName;
    }

    public String getRelation() {
        return this.relation;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setCharacterName(final String characterName) {
        this.characterName = characterName;
    }

    public void setRelation(final String relation) {
        this.relation = relation;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceCharacterRow)) return false;
        final EvidenceCharacterRow other = (EvidenceCharacterRow) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisCharacterName = this.getCharacterName();
        final Object otherCharacterName = other.getCharacterName();
        if (thisCharacterName == null ? otherCharacterName != null : !thisCharacterName.equals(otherCharacterName)) return false;
        final Object thisRelation = this.getRelation();
        final Object otherRelation = other.getRelation();
        if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceCharacterRow;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashCharacterName = this.getCharacterName();
        result = result * PRIME + (hashCharacterName == null ? 43 : hashCharacterName.hashCode());
        final Object hashRelation = this.getRelation();
        result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceCharacterRow(subjectId=" + this.getSubjectId() + ", characterName=" + this.getCharacterName() + ", relation=" + this.getRelation() + ")";
    }
}
