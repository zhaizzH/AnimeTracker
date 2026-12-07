package top.zhaizz.pojo.dto.log;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import org.springframework.format.annotation.DateTimeFormat;
import java.time.LocalDate;

public class LogQueryDTO {

    private String action;

    private String module;

    private String username;

    private Long userId;

    private Integer status;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate start;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate end;

    @Min(value = 1, message = "页码不能小于1")
    private int page = 1;

    @Min(value = 1, message = "每页条数不能小于1")
    @Max(value = 100, message = "每页条数不能超过100")
    private int size = 20;

    public LogQueryDTO() {
    }

    public String getAction() {
        return this.action;
    }

    public String getModule() {
        return this.module;
    }

    public String getUsername() {
        return this.username;
    }

    public Long getUserId() {
        return this.userId;
    }

    public Integer getStatus() {
        return this.status;
    }

    public LocalDate getStart() {
        return this.start;
    }

    public LocalDate getEnd() {
        return this.end;
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public void setAction(final String action) {
        this.action = action;
    }

    public void setModule(final String module) {
        this.module = module;
    }

    public void setUsername(final String username) {
        this.username = username;
    }

    public void setUserId(final Long userId) {
        this.userId = userId;
    }

    public void setStatus(final Integer status) {
        this.status = status;
    }

    public void setStart(final LocalDate start) {
        this.start = start;
    }

    public void setEnd(final LocalDate end) {
        this.end = end;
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
        if (!(o instanceof LogQueryDTO)) return false;
        final LogQueryDTO other = (LogQueryDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getPage() != other.getPage()) return false;
        if (this.getSize() != other.getSize()) return false;
        final Object thisUserId = this.getUserId();
        final Object otherUserId = other.getUserId();
        if (thisUserId == null ? otherUserId != null : !thisUserId.equals(otherUserId)) return false;
        final Object thisStatus = this.getStatus();
        final Object otherStatus = other.getStatus();
        if (thisStatus == null ? otherStatus != null : !thisStatus.equals(otherStatus)) return false;
        final Object thisAction = this.getAction();
        final Object otherAction = other.getAction();
        if (thisAction == null ? otherAction != null : !thisAction.equals(otherAction)) return false;
        final Object thisModule = this.getModule();
        final Object otherModule = other.getModule();
        if (thisModule == null ? otherModule != null : !thisModule.equals(otherModule)) return false;
        final Object thisUsername = this.getUsername();
        final Object otherUsername = other.getUsername();
        if (thisUsername == null ? otherUsername != null : !thisUsername.equals(otherUsername)) return false;
        final Object thisStart = this.getStart();
        final Object otherStart = other.getStart();
        if (thisStart == null ? otherStart != null : !thisStart.equals(otherStart)) return false;
        final Object thisEnd = this.getEnd();
        final Object otherEnd = other.getEnd();
        if (thisEnd == null ? otherEnd != null : !thisEnd.equals(otherEnd)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof LogQueryDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getPage();
        result = result * PRIME + this.getSize();
        final Object hashUserId = this.getUserId();
        result = result * PRIME + (hashUserId == null ? 43 : hashUserId.hashCode());
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        final Object hashAction = this.getAction();
        result = result * PRIME + (hashAction == null ? 43 : hashAction.hashCode());
        final Object hashModule = this.getModule();
        result = result * PRIME + (hashModule == null ? 43 : hashModule.hashCode());
        final Object hashUsername = this.getUsername();
        result = result * PRIME + (hashUsername == null ? 43 : hashUsername.hashCode());
        final Object hashStart = this.getStart();
        result = result * PRIME + (hashStart == null ? 43 : hashStart.hashCode());
        final Object hashEnd = this.getEnd();
        result = result * PRIME + (hashEnd == null ? 43 : hashEnd.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "LogQueryDTO(action=" + this.getAction() + ", module=" + this.getModule() + ", username=" + this.getUsername() + ", userId=" + this.getUserId() + ", status=" + this.getStatus() + ", start=" + this.getStart() + ", end=" + this.getEnd() + ", page=" + this.getPage() + ", size=" + this.getSize() + ")";
    }
}
