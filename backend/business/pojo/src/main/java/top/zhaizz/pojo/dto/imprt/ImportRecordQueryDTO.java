package top.zhaizz.pojo.dto.imprt;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

public class ImportRecordQueryDTO {

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 1000, message = "每页条数不能超过1000")
    private int size = 10;

    private String status;

    public ImportRecordQueryDTO() {
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public String getStatus() {
        return this.status;
    }

    public void setPage(final int page) {
        this.page = page;
    }

    public void setSize(final int size) {
        this.size = size;
    }

    public void setStatus(final String status) {
        this.status = status;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof ImportRecordQueryDTO)) return false;
        final ImportRecordQueryDTO other = (ImportRecordQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisStatus = this.getStatus();
        final Object otherStatus = other.getStatus();
        if (thisStatus == null ? otherStatus != null : !thisStatus.equals(otherStatus)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof ImportRecordQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "ImportRecordQueryDTO(page=" + this.getPage() + ", size=" + this.getSize() + ", status=" + this.getStatus() + ")";
    }
}
