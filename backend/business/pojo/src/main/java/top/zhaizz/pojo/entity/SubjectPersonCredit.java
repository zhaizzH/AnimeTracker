package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("subject_person_credit")
public class SubjectPersonCredit {

    private Long id;

    private Long subjectId;

    private Long personId;

    private String name;

    private String creditType;

    private String role;

    private String relation;

    private Integer sortOrder;

    private Boolean sourceActive;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public SubjectPersonCredit() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Long getPersonId() {
        return this.personId;
    }

    public String getName() {
        return this.name;
    }

    public String getCreditType() {
        return this.creditType;
    }

    public String getRole() {
        return this.role;
    }

    public String getRelation() {
        return this.relation;
    }

    public Integer getSortOrder() {
        return this.sortOrder;
    }

    public Boolean getSourceActive() {
        return this.sourceActive;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return this.updatedAt;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setPersonId(final Long personId) {
        this.personId = personId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setCreditType(final String creditType) {
        this.creditType = creditType;
    }

    public void setRole(final String role) {
        this.role = role;
    }

    public void setRelation(final String relation) {
        this.relation = relation;
    }

    public void setSortOrder(final Integer sortOrder) {
        this.sortOrder = sortOrder;
    }

    public void setSourceActive(final Boolean sourceActive) {
        this.sourceActive = sourceActive;
    }

    public void setCreatedAt(final LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public void setUpdatedAt(final LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectPersonCredit)) return false;
        final SubjectPersonCredit other = (SubjectPersonCredit) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisPersonId = this.getPersonId();
        final Object otherPersonId = other.getPersonId();
        if (thisPersonId == null ? otherPersonId != null : !thisPersonId.equals(otherPersonId)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisCreditType = this.getCreditType();
        final Object otherCreditType = other.getCreditType();
        if (thisCreditType == null ? otherCreditType != null : !thisCreditType.equals(otherCreditType)) return false;
        final Object thisSortOrder = this.getSortOrder();
        final Object otherSortOrder = other.getSortOrder();
        if (thisSortOrder == null ? otherSortOrder != null : !thisSortOrder.equals(otherSortOrder)) return false;
        final Object thisSourceActive = this.getSourceActive();
        final Object otherSourceActive = other.getSourceActive();
        if (thisSourceActive == null ? otherSourceActive != null : !thisSourceActive.equals(otherSourceActive)) return false;
        final Object thisRole = this.getRole();
        final Object otherRole = other.getRole();
        if (thisRole == null ? otherRole != null : !thisRole.equals(otherRole)) return false;
        final Object thisRelation = this.getRelation();
        final Object otherRelation = other.getRelation();
        if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectPersonCredit;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashPersonId = this.getPersonId();
        result = result * PRIME + (hashPersonId == null ? 43 : hashPersonId.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashCreditType = this.getCreditType();
        result = result * PRIME + (hashCreditType == null ? 43 : hashCreditType.hashCode());
        final Object hashSortOrder = this.getSortOrder();
        result = result * PRIME + (hashSortOrder == null ? 43 : hashSortOrder.hashCode());
        final Object hashSourceActive = this.getSourceActive();
        result = result * PRIME + (hashSourceActive == null ? 43 : hashSourceActive.hashCode());
        final Object hashRole = this.getRole();
        result = result * PRIME + (hashRole == null ? 43 : hashRole.hashCode());
        final Object hashRelation = this.getRelation();
        result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectPersonCredit(id=" + this.getId() + ", subjectId=" + this.getSubjectId() + ", personId=" + this.getPersonId() + ", name=" + this.getName() + ", creditType=" + this.getCreditType() + ", role=" + this.getRole() + ", relation=" + this.getRelation() + ", sortOrder=" + this.getSortOrder() + ", sourceActive=" + this.getSourceActive() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
