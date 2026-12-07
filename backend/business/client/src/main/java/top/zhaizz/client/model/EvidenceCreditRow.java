package top.zhaizz.client.model;

public class EvidenceCreditRow {

    private Long subjectId;

    private String personName;

    private String role;

    private String relation;

    public EvidenceCreditRow() {
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getPersonName() {
        return this.personName;
    }

    public String getRole() {
        return this.role;
    }

    public String getRelation() {
        return this.relation;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setPersonName(final String personName) {
        this.personName = personName;
    }

    public void setRole(final String role) {
        this.role = role;
    }

    public void setRelation(final String relation) {
        this.relation = relation;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceCreditRow)) return false;
        final EvidenceCreditRow other = (EvidenceCreditRow) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisPersonName = this.getPersonName();
        final Object otherPersonName = other.getPersonName();
        if (thisPersonName == null ? otherPersonName != null : !thisPersonName.equals(otherPersonName)) return false;
        final Object thisRole = this.getRole();
        final Object otherRole = other.getRole();
        if (thisRole == null ? otherRole != null : !thisRole.equals(otherRole)) return false;
        final Object thisRelation = this.getRelation();
        final Object otherRelation = other.getRelation();
        if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceCreditRow;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashPersonName = this.getPersonName();
        result = result * PRIME + (hashPersonName == null ? 43 : hashPersonName.hashCode());
        final Object hashRole = this.getRole();
        result = result * PRIME + (hashRole == null ? 43 : hashRole.hashCode());
        final Object hashRelation = this.getRelation();
        result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceCreditRow(subjectId=" + this.getSubjectId() + ", personName=" + this.getPersonName() + ", role=" + this.getRole() + ", relation=" + this.getRelation() + ")";
    }
}
