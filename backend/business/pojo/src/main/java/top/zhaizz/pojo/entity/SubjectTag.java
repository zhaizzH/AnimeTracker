package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;

@TableName("subject_tag")
public class SubjectTag {

    private Long id;

    private Long subjectId;

    private String name;

    private Integer count;

    public SubjectTag() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getName() {
        return this.name;
    }

    public Integer getCount() {
        return this.count;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setCount(final Integer count) {
        this.count = count;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectTag)) return false;
        final SubjectTag other = (SubjectTag) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisCount = this.getCount();
        final Object otherCount = other.getCount();
        if (thisCount == null ? otherCount != null : !thisCount.equals(otherCount)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectTag;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashCount = this.getCount();
        result = result * PRIME + (hashCount == null ? 43 : hashCount.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectTag(id=" + this.getId() + ", subjectId=" + this.getSubjectId() + ", name=" + this.getName() + ", count=" + this.getCount() + ")";
    }
}
