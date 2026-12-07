package top.zhaizz.pojo.dto.collection;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

public class CollectionQueryDTO {

    @Min(value = 1, message = "收藏类型范围 1-5")
    @Max(value = 5, message = "收藏类型范围 1-5")
    private Integer type;

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 100, message = "每页条数不能超过100")
    private int size = 20;

    public CollectionQueryDTO() {
    }

    public Integer getType() {
        return this.type;
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setPage(final int page) {
        this.page = page;
    }

    public void setSize(final int size) {
        this.size = size;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CollectionQueryDTO)) return false;
        final CollectionQueryDTO other = (CollectionQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CollectionQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CollectionQueryDTO(type=" + this.getType() + ", page=" + this.getPage() + ", size=" + this.getSize() + ")";
    }
}
