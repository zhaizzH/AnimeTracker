package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("character_alias")
public class CharacterAlias {

    private Long id;

    private Long characterId;

    private String name;

    private String language;

    private String source;

    private Boolean sourceActive;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;

    public CharacterAlias() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getCharacterId() {
        return this.characterId;
    }

    public String getName() {
        return this.name;
    }

    public String getLanguage() {
        return this.language;
    }

    public String getSource() {
        return this.source;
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

    public void setCharacterId(final Long characterId) {
        this.characterId = characterId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setLanguage(final String language) {
        this.language = language;
    }

    public void setSource(final String source) {
        this.source = source;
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
        if (!(o instanceof CharacterAlias)) return false;
        final CharacterAlias other = (CharacterAlias) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisCharacterId = this.getCharacterId();
        final Object otherCharacterId = other.getCharacterId();
        if (thisCharacterId == null ? otherCharacterId != null : !thisCharacterId.equals(otherCharacterId)) return false;
        final Object thisSourceActive = this.getSourceActive();
        final Object otherSourceActive = other.getSourceActive();
        if (thisSourceActive == null ? otherSourceActive != null : !thisSourceActive.equals(otherSourceActive)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisLanguage = this.getLanguage();
        final Object otherLanguage = other.getLanguage();
        if (thisLanguage == null ? otherLanguage != null : !thisLanguage.equals(otherLanguage)) return false;
        final Object thisSource = this.getSource();
        final Object otherSource = other.getSource();
        if (thisSource == null ? otherSource != null : !thisSource.equals(otherSource)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        final Object thisUpdatedAt = this.getUpdatedAt();
        final Object otherUpdatedAt = other.getUpdatedAt();
        if (thisUpdatedAt == null ? otherUpdatedAt != null : !thisUpdatedAt.equals(otherUpdatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CharacterAlias;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashCharacterId = this.getCharacterId();
        result = result * PRIME + (hashCharacterId == null ? 43 : hashCharacterId.hashCode());
        final Object hashSourceActive = this.getSourceActive();
        result = result * PRIME + (hashSourceActive == null ? 43 : hashSourceActive.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashLanguage = this.getLanguage();
        result = result * PRIME + (hashLanguage == null ? 43 : hashLanguage.hashCode());
        final Object hashSource = this.getSource();
        result = result * PRIME + (hashSource == null ? 43 : hashSource.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        final Object hashUpdatedAt = this.getUpdatedAt();
        result = result * PRIME + (hashUpdatedAt == null ? 43 : hashUpdatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CharacterAlias(id=" + this.getId() + ", characterId=" + this.getCharacterId() + ", name=" + this.getName() + ", language=" + this.getLanguage() + ", source=" + this.getSource() + ", sourceActive=" + this.getSourceActive() + ", createdAt=" + this.getCreatedAt() + ", updatedAt=" + this.getUpdatedAt() + ")";
    }
}
