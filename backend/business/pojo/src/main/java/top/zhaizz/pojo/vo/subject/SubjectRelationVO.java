package top.zhaizz.pojo.vo.subject;

public class SubjectRelationVO {

    private String relation;

    private SubjectListVO relatedSubject;

    public SubjectRelationVO() {
    }

    public SubjectRelationVO(final String relation, final SubjectListVO relatedSubject) {
        this.relation = relation;
        this.relatedSubject = relatedSubject;
    }

    public String getRelation() {
        return this.relation;
    }

    public SubjectListVO getRelatedSubject() {
        return this.relatedSubject;
    }

    public void setRelation(final String relation) {
        this.relation = relation;
    }

    public void setRelatedSubject(final SubjectListVO relatedSubject) {
        this.relatedSubject = relatedSubject;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectRelationVO)) return false;
        final SubjectRelationVO other = (SubjectRelationVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisRelation = this.getRelation();
        final Object otherRelation = other.getRelation();
        if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
        final Object thisRelatedSubject = this.getRelatedSubject();
        final Object otherRelatedSubject = other.getRelatedSubject();
        if (thisRelatedSubject == null ? otherRelatedSubject != null : !thisRelatedSubject.equals(otherRelatedSubject)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectRelationVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashRelation = this.getRelation();
        result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
        final Object hashRelatedSubject = this.getRelatedSubject();
        result = result * PRIME + (hashRelatedSubject == null ? 43 : hashRelatedSubject.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectRelationVO(relation=" + this.getRelation() + ", relatedSubject=" + this.getRelatedSubject() + ")";
    }
}
