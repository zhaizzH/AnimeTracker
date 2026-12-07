package top.zhaizz.pojo.vo.evidence;

import com.fasterxml.jackson.annotation.JsonInclude;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@JsonInclude(JsonInclude.Include.NON_NULL)
public class EvidenceCandidateVO {

    private Long subjectId;

    private String name;

    private String nameCn;

    private Integer type;

    private Boolean nsfw;

    private Boolean active;

    private Integer sourceId;

    private String sourceUrl;

    private BigDecimal score;

    private Integer rank;

    private Integer ratingTotal;

    private Integer collectionTotal;

    private LocalDate airDate;

    private String airStatus;

    private String summary;

    private List<String> aliases;

    private List<String> metaTags;

    private List<CreditItem> credits;

    private List<CharacterItem> characters;

    private List<RelationItem> relations;

    private LocalDateTime sourceTime;

    private LocalDateTime sourceFetchedAt;

    public EvidenceCandidateVO() {
    }

    public EvidenceCandidateVO(final Long subjectId, final String name, final String nameCn, final Integer type, final Boolean nsfw, final Boolean active, final Integer sourceId, final String sourceUrl, final BigDecimal score, final Integer rank, final Integer ratingTotal, final Integer collectionTotal, final LocalDate airDate, final String airStatus, final String summary, final List<String> aliases, final List<String> metaTags, final List<CreditItem> credits, final List<CharacterItem> characters, final List<RelationItem> relations, final LocalDateTime sourceTime, final LocalDateTime sourceFetchedAt) {
        this.subjectId = subjectId;
        this.name = name;
        this.nameCn = nameCn;
        this.type = type;
        this.nsfw = nsfw;
        this.active = active;
        this.sourceId = sourceId;
        this.sourceUrl = sourceUrl;
        this.score = score;
        this.rank = rank;
        this.ratingTotal = ratingTotal;
        this.collectionTotal = collectionTotal;
        this.airDate = airDate;
        this.airStatus = airStatus;
        this.summary = summary;
        this.aliases = aliases;
        this.metaTags = metaTags;
        this.credits = credits;
        this.characters = characters;
        this.relations = relations;
        this.sourceTime = sourceTime;
        this.sourceFetchedAt = sourceFetchedAt;
    }

    public static EvidenceCandidateVOBuilder builder() {
        return new EvidenceCandidateVOBuilder();
    }

    public Long getSubjectId() {
        return this.subjectId;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public Integer getType() {
        return this.type;
    }

    public Boolean getNsfw() {
        return this.nsfw;
    }

    public Boolean getActive() {
        return this.active;
    }

    public Integer getSourceId() {
        return this.sourceId;
    }

    public String getSourceUrl() {
        return this.sourceUrl;
    }

    public BigDecimal getScore() {
        return this.score;
    }

    public Integer getRank() {
        return this.rank;
    }

    public Integer getRatingTotal() {
        return this.ratingTotal;
    }

    public Integer getCollectionTotal() {
        return this.collectionTotal;
    }

    public LocalDate getAirDate() {
        return this.airDate;
    }

    public String getAirStatus() {
        return this.airStatus;
    }

    public String getSummary() {
        return this.summary;
    }

    public List<String> getAliases() {
        return this.aliases;
    }

    public List<String> getMetaTags() {
        return this.metaTags;
    }

    public List<CreditItem> getCredits() {
        return this.credits;
    }

    public List<CharacterItem> getCharacters() {
        return this.characters;
    }

    public List<RelationItem> getRelations() {
        return this.relations;
    }

    public LocalDateTime getSourceTime() {
        return this.sourceTime;
    }

    public LocalDateTime getSourceFetchedAt() {
        return this.sourceFetchedAt;
    }

    public void setSubjectId(final Long subjectId) {
        this.subjectId = subjectId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setNsfw(final Boolean nsfw) {
        this.nsfw = nsfw;
    }

    public void setActive(final Boolean active) {
        this.active = active;
    }

    public void setSourceId(final Integer sourceId) {
        this.sourceId = sourceId;
    }

    public void setSourceUrl(final String sourceUrl) {
        this.sourceUrl = sourceUrl;
    }

    public void setScore(final BigDecimal score) {
        this.score = score;
    }

    public void setRank(final Integer rank) {
        this.rank = rank;
    }

    public void setRatingTotal(final Integer ratingTotal) {
        this.ratingTotal = ratingTotal;
    }

    public void setCollectionTotal(final Integer collectionTotal) {
        this.collectionTotal = collectionTotal;
    }

    public void setAirDate(final LocalDate airDate) {
        this.airDate = airDate;
    }

    public void setAirStatus(final String airStatus) {
        this.airStatus = airStatus;
    }

    public void setSummary(final String summary) {
        this.summary = summary;
    }

    public void setAliases(final List<String> aliases) {
        this.aliases = aliases;
    }

    public void setMetaTags(final List<String> metaTags) {
        this.metaTags = metaTags;
    }

    public void setCredits(final List<CreditItem> credits) {
        this.credits = credits;
    }

    public void setCharacters(final List<CharacterItem> characters) {
        this.characters = characters;
    }

    public void setRelations(final List<RelationItem> relations) {
        this.relations = relations;
    }

    public void setSourceTime(final LocalDateTime sourceTime) {
        this.sourceTime = sourceTime;
    }

    public void setSourceFetchedAt(final LocalDateTime sourceFetchedAt) {
        this.sourceFetchedAt = sourceFetchedAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EvidenceCandidateVO)) return false;
        final EvidenceCandidateVO other = (EvidenceCandidateVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSubjectId = this.getSubjectId();
        final Object otherSubjectId = other.getSubjectId();
        if (thisSubjectId == null ? otherSubjectId != null : !thisSubjectId.equals(otherSubjectId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisNsfw = this.getNsfw();
        final Object otherNsfw = other.getNsfw();
        if (thisNsfw == null ? otherNsfw != null : !thisNsfw.equals(otherNsfw)) return false;
        final Object thisActive = this.getActive();
        final Object otherActive = other.getActive();
        if (thisActive == null ? otherActive != null : !thisActive.equals(otherActive)) return false;
        final Object thisSourceId = this.getSourceId();
        final Object otherSourceId = other.getSourceId();
        if (thisSourceId == null ? otherSourceId != null : !thisSourceId.equals(otherSourceId)) return false;
        final Object thisRank = this.getRank();
        final Object otherRank = other.getRank();
        if (thisRank == null ? otherRank != null : !thisRank.equals(otherRank)) return false;
        final Object thisRatingTotal = this.getRatingTotal();
        final Object otherRatingTotal = other.getRatingTotal();
        if (thisRatingTotal == null ? otherRatingTotal != null : !thisRatingTotal.equals(otherRatingTotal)) return false;
        final Object thisCollectionTotal = this.getCollectionTotal();
        final Object otherCollectionTotal = other.getCollectionTotal();
        if (thisCollectionTotal == null ? otherCollectionTotal != null : !thisCollectionTotal.equals(otherCollectionTotal)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisSourceUrl = this.getSourceUrl();
        final Object otherSourceUrl = other.getSourceUrl();
        if (thisSourceUrl == null ? otherSourceUrl != null : !thisSourceUrl.equals(otherSourceUrl)) return false;
        final Object thisScore = this.getScore();
        final Object otherScore = other.getScore();
        if (thisScore == null ? otherScore != null : !thisScore.equals(otherScore)) return false;
        final Object thisAirDate = this.getAirDate();
        final Object otherAirDate = other.getAirDate();
        if (thisAirDate == null ? otherAirDate != null : !thisAirDate.equals(otherAirDate)) return false;
        final Object thisAirStatus = this.getAirStatus();
        final Object otherAirStatus = other.getAirStatus();
        if (thisAirStatus == null ? otherAirStatus != null : !thisAirStatus.equals(otherAirStatus)) return false;
        final Object thisSummary = this.getSummary();
        final Object otherSummary = other.getSummary();
        if (thisSummary == null ? otherSummary != null : !thisSummary.equals(otherSummary)) return false;
        final Object thisAliases = this.getAliases();
        final Object otherAliases = other.getAliases();
        if (thisAliases == null ? otherAliases != null : !thisAliases.equals(otherAliases)) return false;
        final Object thisMetaTags = this.getMetaTags();
        final Object otherMetaTags = other.getMetaTags();
        if (thisMetaTags == null ? otherMetaTags != null : !thisMetaTags.equals(otherMetaTags)) return false;
        final Object thisCredits = this.getCredits();
        final Object otherCredits = other.getCredits();
        if (thisCredits == null ? otherCredits != null : !thisCredits.equals(otherCredits)) return false;
        final Object thisCharacters = this.getCharacters();
        final Object otherCharacters = other.getCharacters();
        if (thisCharacters == null ? otherCharacters != null : !thisCharacters.equals(otherCharacters)) return false;
        final Object thisRelations = this.getRelations();
        final Object otherRelations = other.getRelations();
        if (thisRelations == null ? otherRelations != null : !thisRelations.equals(otherRelations)) return false;
        final Object thisSourceTime = this.getSourceTime();
        final Object otherSourceTime = other.getSourceTime();
        if (thisSourceTime == null ? otherSourceTime != null : !thisSourceTime.equals(otherSourceTime)) return false;
        final Object thisSourceFetchedAt = this.getSourceFetchedAt();
        final Object otherSourceFetchedAt = other.getSourceFetchedAt();
        if (thisSourceFetchedAt == null ? otherSourceFetchedAt != null : !thisSourceFetchedAt.equals(otherSourceFetchedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EvidenceCandidateVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSubjectId = this.getSubjectId();
        result = result * PRIME + (hashSubjectId == null ? 43 : hashSubjectId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashNsfw = this.getNsfw();
        result = result * PRIME + (hashNsfw == null ? 43 : hashNsfw.hashCode());
        final Object hashActive = this.getActive();
        result = result * PRIME + (hashActive == null ? 43 : hashActive.hashCode());
        final Object hashSourceId = this.getSourceId();
        result = result * PRIME + (hashSourceId == null ? 43 : hashSourceId.hashCode());
        final Object hashRank = this.getRank();
        result = result * PRIME + (hashRank == null ? 43 : hashRank.hashCode());
        final Object hashRatingTotal = this.getRatingTotal();
        result = result * PRIME + (hashRatingTotal == null ? 43 : hashRatingTotal.hashCode());
        final Object hashCollectionTotal = this.getCollectionTotal();
        result = result * PRIME + (hashCollectionTotal == null ? 43 : hashCollectionTotal.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashSourceUrl = this.getSourceUrl();
        result = result * PRIME + (hashSourceUrl == null ? 43 : hashSourceUrl.hashCode());
        final Object hashScore = this.getScore();
        result = result * PRIME + (hashScore == null ? 43 : hashScore.hashCode());
        final Object hashAirDate = this.getAirDate();
        result = result * PRIME + (hashAirDate == null ? 43 : hashAirDate.hashCode());
        final Object hashAirStatus = this.getAirStatus();
        result = result * PRIME + (hashAirStatus == null ? 43 : hashAirStatus.hashCode());
        final Object hashSummary = this.getSummary();
        result = result * PRIME + (hashSummary == null ? 43 : hashSummary.hashCode());
        final Object hashAliases = this.getAliases();
        result = result * PRIME + (hashAliases == null ? 43 : hashAliases.hashCode());
        final Object hashMetaTags = this.getMetaTags();
        result = result * PRIME + (hashMetaTags == null ? 43 : hashMetaTags.hashCode());
        final Object hashCredits = this.getCredits();
        result = result * PRIME + (hashCredits == null ? 43 : hashCredits.hashCode());
        final Object hashCharacters = this.getCharacters();
        result = result * PRIME + (hashCharacters == null ? 43 : hashCharacters.hashCode());
        final Object hashRelations = this.getRelations();
        result = result * PRIME + (hashRelations == null ? 43 : hashRelations.hashCode());
        final Object hashSourceTime = this.getSourceTime();
        result = result * PRIME + (hashSourceTime == null ? 43 : hashSourceTime.hashCode());
        final Object hashSourceFetchedAt = this.getSourceFetchedAt();
        result = result * PRIME + (hashSourceFetchedAt == null ? 43 : hashSourceFetchedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "EvidenceCandidateVO(subjectId=" + this.getSubjectId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", type=" + this.getType() + ", nsfw=" + this.getNsfw() + ", active=" + this.getActive() + ", sourceId=" + this.getSourceId() + ", sourceUrl=" + this.getSourceUrl() + ", score=" + this.getScore() + ", rank=" + this.getRank() + ", ratingTotal=" + this.getRatingTotal() + ", collectionTotal=" + this.getCollectionTotal() + ", airDate=" + this.getAirDate() + ", airStatus=" + this.getAirStatus() + ", summary=" + this.getSummary() + ", aliases=" + this.getAliases() + ", metaTags=" + this.getMetaTags() + ", credits=" + this.getCredits() + ", characters=" + this.getCharacters() + ", relations=" + this.getRelations() + ", sourceTime=" + this.getSourceTime() + ", sourceFetchedAt=" + this.getSourceFetchedAt() + ")";
    }

    public static class EvidenceCandidateVOBuilder {

        private Long subjectId;

        private String name;

        private String nameCn;

        private Integer type;

        private Boolean nsfw;

        private Boolean active;

        private Integer sourceId;

        private String sourceUrl;

        private BigDecimal score;

        private Integer rank;

        private Integer ratingTotal;

        private Integer collectionTotal;

        private LocalDate airDate;

        private String airStatus;

        private String summary;

        private List<String> aliases;

        private List<String> metaTags;

        private List<CreditItem> credits;

        private List<CharacterItem> characters;

        private List<RelationItem> relations;

        private LocalDateTime sourceTime;

        private LocalDateTime sourceFetchedAt;

        EvidenceCandidateVOBuilder() {
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder subjectId(final Long subjectId) {
            this.subjectId = subjectId;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder name(final String name) {
            this.name = name;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder nameCn(final String nameCn) {
            this.nameCn = nameCn;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder type(final Integer type) {
            this.type = type;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder nsfw(final Boolean nsfw) {
            this.nsfw = nsfw;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder active(final Boolean active) {
            this.active = active;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder sourceId(final Integer sourceId) {
            this.sourceId = sourceId;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder sourceUrl(final String sourceUrl) {
            this.sourceUrl = sourceUrl;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder score(final BigDecimal score) {
            this.score = score;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder rank(final Integer rank) {
            this.rank = rank;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder ratingTotal(final Integer ratingTotal) {
            this.ratingTotal = ratingTotal;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder collectionTotal(final Integer collectionTotal) {
            this.collectionTotal = collectionTotal;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder airDate(final LocalDate airDate) {
            this.airDate = airDate;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder airStatus(final String airStatus) {
            this.airStatus = airStatus;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder summary(final String summary) {
            this.summary = summary;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder aliases(final List<String> aliases) {
            this.aliases = aliases;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder metaTags(final List<String> metaTags) {
            this.metaTags = metaTags;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder credits(final List<CreditItem> credits) {
            this.credits = credits;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder characters(final List<CharacterItem> characters) {
            this.characters = characters;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder relations(final List<RelationItem> relations) {
            this.relations = relations;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder sourceTime(final LocalDateTime sourceTime) {
            this.sourceTime = sourceTime;
            return this;
        }

        public EvidenceCandidateVO.EvidenceCandidateVOBuilder sourceFetchedAt(final LocalDateTime sourceFetchedAt) {
            this.sourceFetchedAt = sourceFetchedAt;
            return this;
        }

        public EvidenceCandidateVO build() {
            return new EvidenceCandidateVO(this.subjectId, this.name, this.nameCn, this.type, this.nsfw, this.active, this.sourceId, this.sourceUrl, this.score, this.rank, this.ratingTotal, this.collectionTotal, this.airDate, this.airStatus, this.summary, this.aliases, this.metaTags, this.credits, this.characters, this.relations, this.sourceTime, this.sourceFetchedAt);
        }

        @Override
        public String toString() {
            return "EvidenceCandidateVO.EvidenceCandidateVOBuilder(subjectId=" + this.subjectId + ", name=" + this.name + ", nameCn=" + this.nameCn + ", type=" + this.type + ", nsfw=" + this.nsfw + ", active=" + this.active + ", sourceId=" + this.sourceId + ", sourceUrl=" + this.sourceUrl + ", score=" + this.score + ", rank=" + this.rank + ", ratingTotal=" + this.ratingTotal + ", collectionTotal=" + this.collectionTotal + ", airDate=" + this.airDate + ", airStatus=" + this.airStatus + ", summary=" + this.summary + ", aliases=" + this.aliases + ", metaTags=" + this.metaTags + ", credits=" + this.credits + ", characters=" + this.characters + ", relations=" + this.relations + ", sourceTime=" + this.sourceTime + ", sourceFetchedAt=" + this.sourceFetchedAt + ")";
        }
    }

    public static class CreditItem {

        private String personName;

        private String role;

        private String relation;

        public CreditItem() {
        }

        public CreditItem(final String personName, final String role, final String relation) {
            this.personName = personName;
            this.role = role;
            this.relation = relation;
        }

        public static CreditItemBuilder builder() {
            return new CreditItemBuilder();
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
            if (!(o instanceof EvidenceCandidateVO.CreditItem)) return false;
            final EvidenceCandidateVO.CreditItem other = (EvidenceCandidateVO.CreditItem) o;
            if (!other.canEqual((Object) this)) return false;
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
            return other instanceof EvidenceCandidateVO.CreditItem;
        }

        @Override
        public int hashCode() {
            final int PRIME = 59;
            int result = 1;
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
            return "EvidenceCandidateVO.CreditItem(personName=" + this.getPersonName() + ", role=" + this.getRole() + ", relation=" + this.getRelation() + ")";
        }

        public static class CreditItemBuilder {

            private String personName;

            private String role;

            private String relation;

            CreditItemBuilder() {
            }

            public EvidenceCandidateVO.CreditItem.CreditItemBuilder personName(final String personName) {
                this.personName = personName;
                return this;
            }

            public EvidenceCandidateVO.CreditItem.CreditItemBuilder role(final String role) {
                this.role = role;
                return this;
            }

            public EvidenceCandidateVO.CreditItem.CreditItemBuilder relation(final String relation) {
                this.relation = relation;
                return this;
            }

            public EvidenceCandidateVO.CreditItem build() {
                return new EvidenceCandidateVO.CreditItem(this.personName, this.role, this.relation);
            }

            @Override
            public String toString() {
                return "EvidenceCandidateVO.CreditItem.CreditItemBuilder(personName=" + this.personName + ", role=" + this.role + ", relation=" + this.relation + ")";
            }
        }
    }

    public static class CharacterItem {

        private String characterName;

        private String relation;

        public CharacterItem() {
        }

        public CharacterItem(final String characterName, final String relation) {
            this.characterName = characterName;
            this.relation = relation;
        }

        public static CharacterItemBuilder builder() {
            return new CharacterItemBuilder();
        }

        public String getCharacterName() {
            return this.characterName;
        }

        public String getRelation() {
            return this.relation;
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
            if (!(o instanceof EvidenceCandidateVO.CharacterItem)) return false;
            final EvidenceCandidateVO.CharacterItem other = (EvidenceCandidateVO.CharacterItem) o;
            if (!other.canEqual((Object) this)) return false;
            final Object thisCharacterName = this.getCharacterName();
            final Object otherCharacterName = other.getCharacterName();
            if (thisCharacterName == null ? otherCharacterName != null : !thisCharacterName.equals(otherCharacterName)) return false;
            final Object thisRelation = this.getRelation();
            final Object otherRelation = other.getRelation();
            if (thisRelation == null ? otherRelation != null : !thisRelation.equals(otherRelation)) return false;
            return true;
        }

        protected boolean canEqual(final Object other) {
            return other instanceof EvidenceCandidateVO.CharacterItem;
        }

        @Override
        public int hashCode() {
            final int PRIME = 59;
            int result = 1;
            final Object hashCharacterName = this.getCharacterName();
            result = result * PRIME + (hashCharacterName == null ? 43 : hashCharacterName.hashCode());
            final Object hashRelation = this.getRelation();
            result = result * PRIME + (hashRelation == null ? 43 : hashRelation.hashCode());
            return result;
        }

        @Override
        public String toString() {
            return "EvidenceCandidateVO.CharacterItem(characterName=" + this.getCharacterName() + ", relation=" + this.getRelation() + ")";
        }

        public static class CharacterItemBuilder {

            private String characterName;

            private String relation;

            CharacterItemBuilder() {
            }

            public EvidenceCandidateVO.CharacterItem.CharacterItemBuilder characterName(final String characterName) {
                this.characterName = characterName;
                return this;
            }

            public EvidenceCandidateVO.CharacterItem.CharacterItemBuilder relation(final String relation) {
                this.relation = relation;
                return this;
            }

            public EvidenceCandidateVO.CharacterItem build() {
                return new EvidenceCandidateVO.CharacterItem(this.characterName, this.relation);
            }

            @Override
            public String toString() {
                return "EvidenceCandidateVO.CharacterItem.CharacterItemBuilder(characterName=" + this.characterName + ", relation=" + this.relation + ")";
            }
        }
    }

    public static class RelationItem {

        private Long relatedSubjectId;

        private String relatedSubjectName;

        private String relatedSubjectNameCn;

        private String relation;

        public RelationItem() {
        }

        public RelationItem(final Long relatedSubjectId, final String relatedSubjectName, final String relatedSubjectNameCn, final String relation) {
            this.relatedSubjectId = relatedSubjectId;
            this.relatedSubjectName = relatedSubjectName;
            this.relatedSubjectNameCn = relatedSubjectNameCn;
            this.relation = relation;
        }

        public static RelationItemBuilder builder() {
            return new RelationItemBuilder();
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
            if (!(o instanceof EvidenceCandidateVO.RelationItem)) return false;
            final EvidenceCandidateVO.RelationItem other = (EvidenceCandidateVO.RelationItem) o;
            if (!other.canEqual((Object) this)) return false;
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
            return other instanceof EvidenceCandidateVO.RelationItem;
        }

        @Override
        public int hashCode() {
            final int PRIME = 59;
            int result = 1;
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
            return "EvidenceCandidateVO.RelationItem(relatedSubjectId=" + this.getRelatedSubjectId() + ", relatedSubjectName=" + this.getRelatedSubjectName() + ", relatedSubjectNameCn=" + this.getRelatedSubjectNameCn() + ", relation=" + this.getRelation() + ")";
        }

        public static class RelationItemBuilder {

            private Long relatedSubjectId;

            private String relatedSubjectName;

            private String relatedSubjectNameCn;

            private String relation;

            RelationItemBuilder() {
            }

            public EvidenceCandidateVO.RelationItem.RelationItemBuilder relatedSubjectId(final Long relatedSubjectId) {
                this.relatedSubjectId = relatedSubjectId;
                return this;
            }

            public EvidenceCandidateVO.RelationItem.RelationItemBuilder relatedSubjectName(final String relatedSubjectName) {
                this.relatedSubjectName = relatedSubjectName;
                return this;
            }

            public EvidenceCandidateVO.RelationItem.RelationItemBuilder relatedSubjectNameCn(final String relatedSubjectNameCn) {
                this.relatedSubjectNameCn = relatedSubjectNameCn;
                return this;
            }

            public EvidenceCandidateVO.RelationItem.RelationItemBuilder relation(final String relation) {
                this.relation = relation;
                return this;
            }

            public EvidenceCandidateVO.RelationItem build() {
                return new EvidenceCandidateVO.RelationItem(this.relatedSubjectId, this.relatedSubjectName, this.relatedSubjectNameCn, this.relation);
            }

            @Override
            public String toString() {
                return "EvidenceCandidateVO.RelationItem.RelationItemBuilder(relatedSubjectId=" + this.relatedSubjectId + ", relatedSubjectName=" + this.relatedSubjectName + ", relatedSubjectNameCn=" + this.relatedSubjectNameCn + ", relation=" + this.relation + ")";
            }
        }
    }
}
