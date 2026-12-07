package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

public class SeasonQueryDTO {

    @Min(value = 1970, message = "年份不能早于1970")
    @Max(value = 2100, message = "年份不能晚于2100")
    private int year;

    @NotBlank(message = "季度不能为空")
    @Pattern(regexp = "spring|summer|autumn|winter", message = "季度仅允许: spring/summer/autumn/winter")
    private String quarter;

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 100, message = "每页条数不能超过100")
    private int size = 20;

    public SeasonQueryDTO() {
    }

    public int getYear() {
        return this.year;
    }

    public String getQuarter() {
        return this.quarter;
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public void setYear(final int year) {
        this.year = year;
    }

    public void setQuarter(final String quarter) {
        this.quarter = quarter;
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
        if (!(o instanceof SeasonQueryDTO)) return false;
        final SeasonQueryDTO other = (SeasonQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getYear() != other.getYear()) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisQuarter = this.getQuarter();
        final Object otherQuarter = other.getQuarter();
        if (thisQuarter == null ? otherQuarter != null : !thisQuarter.equals(otherQuarter)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SeasonQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getYear();
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashQuarter = this.getQuarter();
        result = result * PRIME + (hashQuarter == null ? 43 : hashQuarter.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SeasonQueryDTO(year=" + this.getYear() + ", quarter=" + this.getQuarter() + ", page=" + this.getPage() + ", size=" + this.getSize() + ")";
    }
}
