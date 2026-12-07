package top.zhaizz.pojo.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

@TableName("operation_log")
public class OperationLog {

    private Long id;

    private Long userId;

    private String username;

    private String action;

    private String module;

    private String method;

    private String path;

    private String params;

    private String ip;

    private String userAgent;

    private Integer status;

    private String errorMsg;

    private Long durationMs;

    private LocalDateTime createdAt;

    public OperationLog() {
    }

    public Long getId() {
        return this.id;
    }

    public Long getUserId() {
        return this.userId;
    }

    public String getUsername() {
        return this.username;
    }

    public String getAction() {
        return this.action;
    }

    public String getModule() {
        return this.module;
    }

    public String getMethod() {
        return this.method;
    }

    public String getPath() {
        return this.path;
    }

    public String getParams() {
        return this.params;
    }

    public String getIp() {
        return this.ip;
    }

    public String getUserAgent() {
        return this.userAgent;
    }

    public Integer getStatus() {
        return this.status;
    }

    public String getErrorMsg() {
        return this.errorMsg;
    }

    public Long getDurationMs() {
        return this.durationMs;
    }

    public LocalDateTime getCreatedAt() {
        return this.createdAt;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setUserId(final Long userId) {
        this.userId = userId;
    }

    public void setUsername(final String username) {
        this.username = username;
    }

    public void setAction(final String action) {
        this.action = action;
    }

    public void setModule(final String module) {
        this.module = module;
    }

    public void setMethod(final String method) {
        this.method = method;
    }

    public void setPath(final String path) {
        this.path = path;
    }

    public void setParams(final String params) {
        this.params = params;
    }

    public void setIp(final String ip) {
        this.ip = ip;
    }

    public void setUserAgent(final String userAgent) {
        this.userAgent = userAgent;
    }

    public void setStatus(final Integer status) {
        this.status = status;
    }

    public void setErrorMsg(final String errorMsg) {
        this.errorMsg = errorMsg;
    }

    public void setDurationMs(final Long durationMs) {
        this.durationMs = durationMs;
    }

    public void setCreatedAt(final LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof OperationLog)) return false;
        final OperationLog other = (OperationLog) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisUserId = this.getUserId();
        final Object otherUserId = other.getUserId();
        if (thisUserId == null ? otherUserId != null : !thisUserId.equals(otherUserId)) return false;
        final Object thisStatus = this.getStatus();
        final Object otherStatus = other.getStatus();
        if (thisStatus == null ? otherStatus != null : !thisStatus.equals(otherStatus)) return false;
        final Object thisDurationMs = this.getDurationMs();
        final Object otherDurationMs = other.getDurationMs();
        if (thisDurationMs == null ? otherDurationMs != null : !thisDurationMs.equals(otherDurationMs)) return false;
        final Object thisUsername = this.getUsername();
        final Object otherUsername = other.getUsername();
        if (thisUsername == null ? otherUsername != null : !thisUsername.equals(otherUsername)) return false;
        final Object thisAction = this.getAction();
        final Object otherAction = other.getAction();
        if (thisAction == null ? otherAction != null : !thisAction.equals(otherAction)) return false;
        final Object thisModule = this.getModule();
        final Object otherModule = other.getModule();
        if (thisModule == null ? otherModule != null : !thisModule.equals(otherModule)) return false;
        final Object thisMethod = this.getMethod();
        final Object otherMethod = other.getMethod();
        if (thisMethod == null ? otherMethod != null : !thisMethod.equals(otherMethod)) return false;
        final Object thisPath = this.getPath();
        final Object otherPath = other.getPath();
        if (thisPath == null ? otherPath != null : !thisPath.equals(otherPath)) return false;
        final Object thisParams = this.getParams();
        final Object otherParams = other.getParams();
        if (thisParams == null ? otherParams != null : !thisParams.equals(otherParams)) return false;
        final Object thisIp = this.getIp();
        final Object otherIp = other.getIp();
        if (thisIp == null ? otherIp != null : !thisIp.equals(otherIp)) return false;
        final Object thisUserAgent = this.getUserAgent();
        final Object otherUserAgent = other.getUserAgent();
        if (thisUserAgent == null ? otherUserAgent != null : !thisUserAgent.equals(otherUserAgent)) return false;
        final Object thisErrorMsg = this.getErrorMsg();
        final Object otherErrorMsg = other.getErrorMsg();
        if (thisErrorMsg == null ? otherErrorMsg != null : !thisErrorMsg.equals(otherErrorMsg)) return false;
        final Object thisCreatedAt = this.getCreatedAt();
        final Object otherCreatedAt = other.getCreatedAt();
        if (thisCreatedAt == null ? otherCreatedAt != null : !thisCreatedAt.equals(otherCreatedAt)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof OperationLog;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashUserId = this.getUserId();
        result = result * PRIME + (hashUserId == null ? 43 : hashUserId.hashCode());
        final Object hashStatus = this.getStatus();
        result = result * PRIME + (hashStatus == null ? 43 : hashStatus.hashCode());
        final Object hashDurationMs = this.getDurationMs();
        result = result * PRIME + (hashDurationMs == null ? 43 : hashDurationMs.hashCode());
        final Object hashUsername = this.getUsername();
        result = result * PRIME + (hashUsername == null ? 43 : hashUsername.hashCode());
        final Object hashAction = this.getAction();
        result = result * PRIME + (hashAction == null ? 43 : hashAction.hashCode());
        final Object hashModule = this.getModule();
        result = result * PRIME + (hashModule == null ? 43 : hashModule.hashCode());
        final Object hashMethod = this.getMethod();
        result = result * PRIME + (hashMethod == null ? 43 : hashMethod.hashCode());
        final Object hashPath = this.getPath();
        result = result * PRIME + (hashPath == null ? 43 : hashPath.hashCode());
        final Object hashParams = this.getParams();
        result = result * PRIME + (hashParams == null ? 43 : hashParams.hashCode());
        final Object hashIp = this.getIp();
        result = result * PRIME + (hashIp == null ? 43 : hashIp.hashCode());
        final Object hashUserAgent = this.getUserAgent();
        result = result * PRIME + (hashUserAgent == null ? 43 : hashUserAgent.hashCode());
        final Object hashErrorMsg = this.getErrorMsg();
        result = result * PRIME + (hashErrorMsg == null ? 43 : hashErrorMsg.hashCode());
        final Object hashCreatedAt = this.getCreatedAt();
        result = result * PRIME + (hashCreatedAt == null ? 43 : hashCreatedAt.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "OperationLog(id=" + this.getId() + ", userId=" + this.getUserId() + ", username=" + this.getUsername() + ", action=" + this.getAction() + ", module=" + this.getModule() + ", method=" + this.getMethod() + ", path=" + this.getPath() + ", params=" + this.getParams() + ", ip=" + this.getIp() + ", userAgent=" + this.getUserAgent() + ", status=" + this.getStatus() + ", errorMsg=" + this.getErrorMsg() + ", durationMs=" + this.getDurationMs() + ", createdAt=" + this.getCreatedAt() + ")";
    }
}
