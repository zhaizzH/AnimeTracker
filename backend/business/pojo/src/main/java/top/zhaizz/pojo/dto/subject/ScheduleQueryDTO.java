package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Pattern;

public class ScheduleQueryDTO {

    @Min(value = -1, message = "星期范围 -1 到 6")
    @Max(value = 6, message = "星期范围 -1 到 6")
    private int weekday = -1;

    @Min(value = 1970, message = "年份不能早于1970")
    @Max(value = 2100, message = "年份不能晚于2100")
    private Integer year;

    @Pattern(regexp = "spring|summer|autumn|winter", message = "季度仅允许: spring/summer/autumn/winter")
    private String quarter;

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 100, message = "每页条数不能超过100")
    private int size = 20;

    public ScheduleQueryDTO() {
    }

    public int getWeekday() {
        return this.weekday;
    }

    public Integer getYear() {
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

    public void setWeekday(final int weekday) {
        this.weekday = weekday;
    }

    public void setYear(final Integer year) {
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
        if (!(o instanceof ScheduleQueryDTO)) return false;
        final ScheduleQueryDTO other = (ScheduleQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getWeekday() != other.getWeekday()) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisYear = this.getYear();
        final Object otherYear = other.getYear();
        if (thisYear == null ? otherYear != null : !thisYear.equals(otherYear)) return false;
        final Object thisQuarter = this.getQuarter();
        final Object otherQuarter = other.getQuarter();
        if (thisQuarter == null ? otherQuarter != null : !thisQuarter.equals(otherQuarter)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ScheduleQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getWeekday();
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashYear = this.getYear();
        result = result * PRIME + (hashYear == null ? 43 : hashYear.hashCode());
        final Object hashQuarter = this.getQuarter();
        result = result * PRIME + (hashQuarter == null ? 43 : hashQuarter.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ScheduleQueryDTO(weekday=" + this.getWeekday() + ", year=" + this.getYear() + ", quarter=" + this.getQuarter() + ", page=" + this.getPage() + ", size=" + this.getSize() + ")";
    }
}
