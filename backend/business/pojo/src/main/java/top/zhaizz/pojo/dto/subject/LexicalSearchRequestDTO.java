package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;
import java.util.List;

public class LexicalSearchRequestDTO {

    @NotBlank(message = "搜索词不能为空")
    @Size(max = 100, message = "搜索词不能超过100字符")
    private String q;

    @Size(max = 20, message = "标签最多20个")
    private List<@NotBlank(message = "标签不能为空") @Size(max = 64, message = "标签不能超过64字符") String> tags;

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

    @Size(max = 50, message = "条目 allowlist 最多50个")
    private List<@NotNull(message = "条目 ID 不能为空") @Positive(message = "条目 ID 必须为正数") Long> subjectIds;

    @Min(value = 1, message = "召回条数不能小于1")
    @Max(value = 50, message = "召回条数不能超过50")
    private int limit = 50;

    public LexicalSearchRequestDTO() {
    }

    public String getQ() {
        return this.q;
    }

    public List<@NotBlank(message = "标签不能为空") @Size(max = 64, message = "标签不能超过64字符") String> getTags() {
        return this.tags;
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

    public List<@NotNull(message = "条目 ID 不能为空") @Positive(message = "条目 ID 必须为正数") Long> getSubjectIds() {
        return this.subjectIds;
    }

    public int getLimit() {
        return this.limit;
    }

    public void setQ(final String q) {
        this.q = q;
    }

    public void setTags(final List<@NotBlank(message = "标签不能为空") @Size(max = 64, message = "标签不能超过64字符") String> tags) {
        this.tags = tags;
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

    public void setSubjectIds(final List<@NotNull(message = "条目 ID 不能为空") @Positive(message = "条目 ID 必须为正数") Long> subjectIds) {
        this.subjectIds = subjectIds;
    }

    public void setLimit(final int limit) {
        this.limit = limit;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof LexicalSearchRequestDTO)) return false;
        final LexicalSearchRequestDTO other = (LexicalSearchRequestDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getLimit() != other.getLimit()) return false;
        final Object thisYear = this.getYear();
        final Object otherYear = other.getYear();
        if (thisYear == null ? otherYear != null : !thisYear.equals(otherYear)) return false;
        final Object thisWeekday = this.getWeekday();
        final Object otherWeekday = other.getWeekday();
        if (thisWeekday == null ? otherWeekday != null : !thisWeekday.equals(otherWeekday)) return false;
        final Object thisQ = this.getQ();
        final Object otherQ = other.getQ();
        if (thisQ == null ? otherQ != null : !thisQ.equals(otherQ)) return false;
        final Object thisTags = this.getTags();
        final Object otherTags = other.getTags();
        if (thisTags == null ? otherTags != null : !thisTags.equals(otherTags)) return false;
        final Object thisScoreMin = this.getScoreMin();
        final Object otherScoreMin = other.getScoreMin();
        if (thisScoreMin == null ? otherScoreMin != null : !thisScoreMin.equals(otherScoreMin)) return false;
        final Object thisScoreMax = this.getScoreMax();
        final Object otherScoreMax = other.getScoreMax();
        if (thisScoreMax == null ? otherScoreMax != null : !thisScoreMax.equals(otherScoreMax)) return false;
        final Object thisSubjectIds = this.getSubjectIds();
        final Object otherSubjectIds = other.getSubjectIds();
        if (thisSubjectIds == null ? otherSubjectIds != null : !thisSubjectIds.equals(otherSubjectIds)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LexicalSearchRequestDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getLimit();
        final Object hashYear = this.getYear();
        result = result * PRIME + (hashYear == null ? 43 : hashYear.hashCode());
        final Object hashWeekday = this.getWeekday();
        result = result * PRIME + (hashWeekday == null ? 43 : hashWeekday.hashCode());
        final Object hashQ = this.getQ();
        result = result * PRIME + (hashQ == null ? 43 : hashQ.hashCode());
        final Object hashTags = this.getTags();
        result = result * PRIME + (hashTags == null ? 43 : hashTags.hashCode());
        final Object hashScoreMin = this.getScoreMin();
        result = result * PRIME + (hashScoreMin == null ? 43 : hashScoreMin.hashCode());
        final Object hashScoreMax = this.getScoreMax();
        result = result * PRIME + (hashScoreMax == null ? 43 : hashScoreMax.hashCode());
        final Object hashSubjectIds = this.getSubjectIds();
        result = result * PRIME + (hashSubjectIds == null ? 43 : hashSubjectIds.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LexicalSearchRequestDTO(q=" + this.getQ() + ", tags=" + this.getTags() + ", scoreMin=" + this.getScoreMin() + ", scoreMax=" + this.getScoreMax() + ", year=" + this.getYear() + ", weekday=" + this.getWeekday() + ", subjectIds=" + this.getSubjectIds() + ", limit=" + this.getLimit() + ")";
    }
}
