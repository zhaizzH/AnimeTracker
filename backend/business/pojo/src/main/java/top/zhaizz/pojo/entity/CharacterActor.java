package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("character_actor")
public class CharacterActor {

    private Long id;

    private Long subjectId;

    private Long characterId;

    private Long personId;

    private String actorRelation;

    private Integer sortOrder;

    private Boolean sourceActive;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public CharacterActor() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public Long getCharacterId() {
        return this.characterId;
    }

    public Long getPersonId() {
        return this.personId;
    }

    public String getActorRelation() {
        return this.actorRelation;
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

    public void setCharacterId(final Long characterId) {
        this.characterId = characterId;
    }

    public void setPersonId(final Long personId) {
        this.personId = personId;
    }

    public void setActorRelation(final String actorRelation) {
        this.actorRelation = actorRelation;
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
        if (!(o instanceof CharacterActor)) return false;
        final CharacterActor other = (CharacterActor) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisCharacterId = this.getCharacterId();
        final Object otherCharacterId = other.getCharacterId();
        if (thisCharacterId == null ? otherCharacterId != null : !thisCharacterId.equals(otherCharacterId)) return false;
        final Object thisPersonId = this.getPersonId();
        final Object otherPersonId = other.getPersonId();
        if (thisPersonId == null ? otherPersonId != null : !thisPersonId.equals(otherPersonId)) return false;
        final Object thisSortOrder = this.getSortOrder();
        final Object otherSortOrder = other.getSortOrder();
        if (thisSortOrder == null ? otherSortOrder != null : !thisSortOrder.equals(otherSortOrder)) return false;
        final Object thisSourceActive = this.getSourceActive();
        final Object otherSourceActive = other.getSourceActive();
        if (thisSourceActive == null ? otherSourceActive != null : !thisSourceActive.equals(otherSourceActive)) return false;
        final Object thisActorRelation = this.getActorRelation();
        final Object otherActorRelation = other.getActorRelation();
        if (thisActorRelation == null ? otherActorRelation != null : !thisActorRelation.equals(otherActorRelation)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CharacterActor;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashCharacterId = this.getCharacterId();
        result = result * PRIME + (hashCharacterId == null ? 43 : hashCharacterId.hashCode());
        final Object hashPersonId = this.getPersonId();
        result = result * PRIME + (hashPersonId == null ? 43 : hashPersonId.hashCode());
        final Object hashSortOrder = this.getSortOrder();
        result = result * PRIME + (hashSortOrder == null ? 43 : hashSortOrder.hashCode());
        final Object hashSourceActive = this.getSourceActive();
        result = result * PRIME + (hashSourceActive == null ? 43 : hashSourceActive.hashCode());
        final Object hashActorRelation = this.getActorRelation();
        result = result * PRIME + (hashActorRelation == null ? 43 : hashActorRelation.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CharacterActor(id=" + this.getId() + ", subjectId=" + this.getSubjectId() + ", characterId=" + this.getCharacterId() + ", personId=" + this.getPersonId() + ", actorRelation=" + this.getActorRelation() + ", sortOrder=" + this.getSortOrder() + ", sourceActive=" + this.getSourceActive() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
