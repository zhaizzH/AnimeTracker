package top.zhaizz.pojo.vo.collection;

import com.fasterxml.jackson.annotation.JsonInclude;

@JsonInclude(JsonInclude.Include.NON_NULL)
public class WishlistAddResultVO {

    private String state;

    private Integer existingType;

    public WishlistAddResultVO() {
    }

    public WishlistAddResultVO(final String state, final Integer existingType) {
        this.state = state;
        this.existingType = existingType;
    }

    public static WishlistAddResultVO added() {
        return WishlistAddResultVO.builder().state("ADDED").build();
    }

    public static WishlistAddResultVO alreadyCollected(Integer existingType) {
        return WishlistAddResultVO.builder()
                .state("ALREADY_COLLECTED")
                .existingType(existingType)
                .build();
    }

    public static WishlistAddResultVOBuilder builder() {
        return new WishlistAddResultVOBuilder();
    }

    public String getState() {
        return this.state;
    }

    public Integer getExistingType() {
        return this.existingType;
    }

    public void setState(final String state) {
        this.state = state;
    }

    public void setExistingType(final Integer existingType) {
        this.existingType = existingType;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof WishlistAddResultVO)) return false;
        final WishlistAddResultVO other = (WishlistAddResultVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisExistingType = this.getExistingType();
        final Object otherExistingType = other.getExistingType();
        if (thisExistingType == null ? otherExistingType != null : !thisExistingType.equals(otherExistingType)) return false;
        final Object thisState = this.getState();
        final Object otherState = other.getState();
        if (thisState == null ? otherState != null : !thisState.equals(otherState)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof WishlistAddResultVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashExistingType = this.getExistingType();
        result = result * PRIME + (hashExistingType == null ? 43 : hashExistingType.hashCode());
        final Object hashState = this.getState();
        result = result * PRIME + (hashState == null ? 43 : hashState.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "WishlistAddResultVO(state=" + this.getState() + ", existingType=" + this.getExistingType() + ")";
    }

    public static class WishlistAddResultVOBuilder {

        private String state;

        private Integer existingType;

        WishlistAddResultVOBuilder() {
        }

        public WishlistAddResultVO.WishlistAddResultVOBuilder state(final String state) {
            this.state = state;
            return this;
        }

        public WishlistAddResultVO.WishlistAddResultVOBuilder existingType(final Integer existingType) {
            this.existingType = existingType;
            return this;
        }

        public WishlistAddResultVO build() {
            return new WishlistAddResultVO(this.state, this.existingType);
        }

        @Override
        public String toString() {
            return "WishlistAddResultVO.WishlistAddResultVOBuilder(state=" + this.state + ", existingType=" + this.existingType + ")";
        }
    }
}
