package top.zhaizz.pojo.dto.collection;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

public class CollectionUpdateDTO {

    @NotNull(message = "收藏类型不能为空")
    @Min(value = 1, message = "收藏类型范围 1-5")
    @Max(value = 5, message = "收藏类型范围 1-5")
    private Integer type;

    @Min(value = 0, message = "评分范围 0-10")
    @Max(value = 10, message = "评分范围 0-10")
    private Integer rate;

    @Min(value = 0, message = "剧集进度不能为负")
    private Integer epStatus;

    public CollectionUpdateDTO() {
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

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setRate(final Integer rate) {
        this.rate = rate;
    }

    public void setEpStatus(final Integer epStatus) {
        this.epStatus = epStatus;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionUpdateDTO)) return false;
        final CollectionUpdateDTO other = (CollectionUpdateDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisRate = this.getRate();
        final Object otherRate = other.getRate();
        if (thisRate == null ? otherRate != null : !thisRate.equals(otherRate)) return false;
        final Object thisEpStatus = this.getEpStatus();
        final Object otherEpStatus = other.getEpStatus();
        if (thisEpStatus == null ? otherEpStatus != null : !thisEpStatus.equals(otherEpStatus)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionUpdateDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashRate = this.getRate();
        result = result * PRIME + (hashRate == null ? 43 : hashRate.hashCode());
        final Object hashEpStatus = this.getEpStatus();
        result = result * PRIME + (hashEpStatus == null ? 43 : hashEpStatus.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionUpdateDTO(type=" + this.getType() + ", rate=" + this.getRate() + ", epStatus=" + this.getEpStatus() + ")";
    }
}
