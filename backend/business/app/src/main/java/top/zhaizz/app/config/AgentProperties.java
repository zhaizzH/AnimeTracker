package top.zhaizz.app.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "at.agent")
public class AgentProperties {

    private String baseUrl;

    private long connectTimeout = 10_000;

    private long readTimeout = 30_000;

    public AgentProperties() {
    }

    public String getBaseUrl() {
        return this.baseUrl;
    }

    public long getConnectTimeout() {
        return this.connectTimeout;
    }

    public long getReadTimeout() {
        return this.readTimeout;
    }

    public void setBaseUrl(final String baseUrl) {
        this.baseUrl = baseUrl;
    }

    public void setConnectTimeout(final long connectTimeout) {
        this.connectTimeout = connectTimeout;
    }

    public void setReadTimeout(final long readTimeout) {
        this.readTimeout = readTimeout;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof AgentProperties)) return false;
        final AgentProperties other = (AgentProperties) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getConnectTimeout() != other.getConnectTimeout()) return false;
        if (this.getReadTimeout() != other.getReadTimeout()) return false;
        final Object thisBaseUrl = this.getBaseUrl();
        final Object otherBaseUrl = other.getBaseUrl();
        if (thisBaseUrl == null ? otherBaseUrl != null : !thisBaseUrl.equals(otherBaseUrl)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof AgentProperties;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashConnectTimeout = this.getConnectTimeout();
        result = result * PRIME + (int) (hashConnectTimeout >>> 32 ^ hashConnectTimeout);
        final long hashReadTimeout = this.getReadTimeout();
        result = result * PRIME + (int) (hashReadTimeout >>> 32 ^ hashReadTimeout);
        final Object hashBaseUrl = this.getBaseUrl();
        result = result * PRIME + (hashBaseUrl == null ? 43 : hashBaseUrl.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "AgentProperties(baseUrl=" + this.getBaseUrl() + ", connectTimeout=" + this.getConnectTimeout() + ", readTimeout=" + this.getReadTimeout() + ")";
    }
}
