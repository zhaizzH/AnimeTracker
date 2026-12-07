package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;
import java.util.List;

public class SubjectSearchQueryDTO {

    @Size(max = 100, message = "搜索词不能超过100字符")
    private String q;

    @Size(max = 20, message = "标签最多20个")
    private List<String> tag;

    @DecimalMin(value = "0", message = "最低评分不能小于0")
    @DecimalMax(value = "10", message = "最低评分不能大于10")
    private BigDecimal scoreMin;

    @DecimalMin(value = "0", message = "最高评分不能小于0")
    @DecimalMax(value = "10", message = "最高评分不能大于10")
    private BigDecimal scoreMax;

    @Min(value = 1970, message = "年份不能早于1970")
    @Max(value = 2100, message = "年份不能晚于2100")
    private Integer year;

    @Min(value = 0, message = "星期范围 0-6")
    @Max(value = 6, message = "星期范围 0-6")
    private Integer weekday;

    private String sort = "score";

    private String order = "desc";

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 100, message = "每页条数不能超过100")
    private int size = 20;

    public SubjectSearchQueryDTO() {
    }

    public String getQ() {
        return this.q;
    }

    public List<String> getTag() {
        return this.tag;
    }

    public BigDecimal getScoreMin() {
        return this.scoreMin;
    }

    public BigDecimal getScoreMax() {
        return this.scoreMax;
    }

    public Integer getYear() {
        return this.year;
    }

    public Integer getWeekday() {
        return this.weekday;
    }

    public String getSort() {
        return this.sort;
    }

    public String getOrder() {
        return this.order;
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public void setQ(final String q) {
        this.q = q;
    }

    public void setTag(final List<String> tag) {
        this.tag = tag;
    }

    public void setScoreMin(final BigDecimal scoreMin) {
        this.scoreMin = scoreMin;
    }

    public void setScoreMax(final BigDecimal scoreMax) {
        this.scoreMax = scoreMax;
    }

    public void setYear(final Integer year) {
        this.year = year;
    }

    public void setWeekday(final Integer weekday) {
        this.weekday = weekday;
    }

    public void setSort(final String sort) {
        this.sort = sort;
    }

    public void setOrder(final String order) {
        this.order = order;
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
        if (!(o instanceof SubjectSearchQueryDTO)) return false;
        final SubjectSearchQueryDTO other = (SubjectSearchQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisYear = this.getYear();
        final Object otherYear = other.getYear();
        if (thisYear == null ? otherYear != null : !thisYear.equals(otherYear)) return false;
        final Object thisWeekday = this.getWeekday();
        final Object otherWeekday = other.getWeekday();
        if (thisWeekday == null ? otherWeekday != null : !thisWeekday.equals(otherWeekday)) return false;
        final Object thisQ = this.getQ();
        final Object otherQ = other.getQ();
        if (thisQ == null ? otherQ != null : !thisQ.equals(otherQ)) return false;
        final Object thisTag = this.getTag();
        final Object otherTag = other.getTag();
        if (thisTag == null ? otherTag != null : !thisTag.equals(otherTag)) return false;
        final Object thisScoreMin = this.getScoreMin();
        final Object otherScoreMin = other.getScoreMin();
        if (thisScoreMin == null ? otherScoreMin != null : !thisScoreMin.equals(otherScoreMin)) return false;
        final Object thisScoreMax = this.getScoreMax();
        final Object otherScoreMax = other.getScoreMax();
        if (thisScoreMax == null ? otherScoreMax != null : !thisScoreMax.equals(otherScoreMax)) return false;
        final Object thisSort = this.getSort();
        final Object otherSort = other.getSort();
        if (thisSort == null ? otherSort != null : !thisSort.equals(otherSort)) return false;
        final Object thisOrder = this.getOrder();
        final Object otherOrder = other.getOrder();
        if (thisOrder == null ? otherOrder != null : !thisOrder.equals(otherOrder)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectSearchQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashYear = this.getYear();
        result = result * PRIME + (hashYear == null ? 43 : hashYear.hashCode());
        final Object hashWeekday = this.getWeekday();
        result = result * PRIME + (hashWeekday == null ? 43 : hashWeekday.hashCode());
        final Object hashQ = this.getQ();
        result = result * PRIME + (hashQ == null ? 43 : hashQ.hashCode());
        final Object hashTag = this.getTag();
        result = result * PRIME + (hashTag == null ? 43 : hashTag.hashCode());
        final Object hashScoreMin = this.getScoreMin();
        result = result * PRIME + (hashScoreMin == null ? 43 : hashScoreMin.hashCode());
        final Object hashScoreMax = this.getScoreMax();
        result = result * PRIME + (hashScoreMax == null ? 43 : hashScoreMax.hashCode());
        final Object hashSort = this.getSort();
        result = result * PRIME + (hashSort == null ? 43 : hashSort.hashCode());
        final Object hashOrder = this.getOrder();
        result = result * PRIME + (hashOrder == null ? 43 : hashOrder.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectSearchQueryDTO(q=" + this.getQ() + ", tag=" + this.getTag() + ", scoreMin=" + this.getScoreMin() + ", scoreMax=" + this.getScoreMax() + ", year=" + this.getYear() + ", weekday=" + this.getWeekday() + ", sort=" + this.getSort() + ", order=" + this.getOrder() + ", page=" + this.getPage() + ", size=" + this.getSize() + ")";
    }
}
