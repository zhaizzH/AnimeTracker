package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

public class SubjectListQueryDTO {

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 100, message = "每页条数不能超过100")
    private int size = 20;

    private String sort = "score";

    private String order = "desc";

    public SubjectListQueryDTO() {
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public String getSort() {
        return this.sort;
    }

    public String getOrder() {
        return this.order;
    }

    public void setPage(final int page) {
        this.page = page;
    }

    public void setSize(final int size) {
        this.size = size;
    }

    public void setSort(final String sort) {
        this.sort = sort;
    }

    public void setOrder(final String order) {
        this.order = order;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectListQueryDTO)) return false;
        final SubjectListQueryDTO other = (SubjectListQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisSort = this.getSort();
        final Object otherSort = other.getSort();
        if (thisSort == null ? otherSort != null : !thisSort.equals(otherSort)) return false;
        final Object thisOrder = this.getOrder();
        final Object otherOrder = other.getOrder();
        if (thisOrder == null ? otherOrder != null : !thisOrder.equals(otherOrder)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectListQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashSort = this.getSort();
        result = result * PRIME + (hashSort == null ? 43 : hashSort.hashCode());
        final Object hashOrder = this.getOrder();
        result = result * PRIME + (hashOrder == null ? 43 : hashOrder.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectListQueryDTO(page=" + this.getPage() + ", size=" + this.getSize() + ", sort=" + this.getSort() + ", order=" + this.getOrder() + ")";
    }
}
