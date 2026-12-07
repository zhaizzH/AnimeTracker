package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;

@TableName("subject_relation")
public class SubjectRelation {

    private Long id;

    private Long subjectId;

    private Long relatedSubjectId;

    private String relation;

    public SubjectRelation() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Long getRelatedSubjectId() {
        return this.relatedSubjectId;
    }

    public String getRelation() {
        return this.relation;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setRelatedSubjectId(final Long relatedSubjectId) {
        this.relatedSubjectId = relatedSubjectId;
    }

    public void setRelation(final String relation) {
        this.relation = relation;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectRelation)) return false;
        final SubjectRelation other = (SubjectRelation) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisRelatedSubjectId = this.getRelatedSubjectId();
        final Object otherRelatedSubjectId = other.getRelatedSubjectId();
        if (thisRelatedSubjectId == null ? otherRelatedSubjectId != null : !thisRelatedSubjectId.equals(otherRelatedSubjectId)) return false;
        final Object thisRelation = this.getRelation();
        final Object otherRelation = other.getRelation();
        if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectRelation;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashRelatedSubjectId = this.getRelatedSubjectId();
        result = result * PRIME + (hashRelatedSubjectId == null ? 43 : hashRelatedSubjectId.hashCode());
        final Object hashRelation = this.getRelation();
        result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectRelation(id=" + this.getId() + ", subjectId=" + this.getSubjectId() + ", relatedSubjectId=" + this.getRelatedSubjectId() + ", relation=" + this.getRelation() + ")";
    }
}
