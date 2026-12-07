package top.zhaizz.pojo.vo.collection;

import top.zhaizz.pojo.vo.subject.SubjectListVO;

public class UserCollectionVO {

    private Long id;

    private Long subjectId;

    private Integer type;

    private Integer rate;

    private Integer epStatus;

    private SubjectListVO subject;

    public UserCollectionVO() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Integer getType() {
        return this.type;
    }

    public Integer getRate() {
        return this.rate;
    }

    public Integer getEpStatus() {
        return this.epStatus;
    }

    public SubjectListVO getSubject() {
        return this.subject;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setRate(final Integer rate) {
        this.rate = rate;
    }

    public void setEpStatus(final Integer epStatus) {
        this.epStatus = epStatus;
    }

    public void setSubject(final SubjectListVO subject) {
        this.subject = subject;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof UserCollectionVO)) return false;
        final UserCollectionVO other = (UserCollectionVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisRate = this.getRate();
        final Object otherRate = other.getRate();
        if (thisRate == null ? otherRate != null : !thisRate.equals(otherRate)) return false;
        final Object thisEpStatus = this.getEpStatus();
        final Object otherEpStatus = other.getEpStatus();
        if (thisEpStatus == null ? otherEpStatus != null : !thisEpStatus.equals(otherEpStatus)) return false;
        final Object thisSubject = this.getSubject();
        final Object otherSubject = other.getSubject();
        if (thisSubject == null ? otherSubject != null : !thisSubject.equals(otherSubject)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof UserCollectionVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashRate = this.getRate();
        result = result * PRIME + (hashRate == null ? 43 : hashRate.hashCode());
        final Object hashEpStatus = this.getEpStatus();
        result = result * PRIME + (hashEpStatus == null ? 43 : hashEpStatus.hashCode());
        final Object hashSubject = this.getSubject();
        result = result * PRIME + (hashSubject == null ? 43 : hashSubject.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "UserCollectionVO(id=" + this.getId() + ", subjectId=" + this.getSubjectId() + ", type=" + this.getType() + ", rate=" + this.getRate() + ", epStatus=" + this.getEpStatus() + ", subject=" + this.getSubject() + ")";
    }
}
