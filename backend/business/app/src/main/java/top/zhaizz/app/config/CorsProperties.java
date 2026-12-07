package top.zhaizz.app.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.List;

@ConfigurationProperties(prefix = "at.cors")
public class CorsProperties {

    private List<String> allowedOrigins;

    public CorsProperties() {
    }

    public List<String> getAllowedOrigins() {
        return this.allowedOrigins;
    }

    public void setAllowedOrigins(final List<String> allowedOrigins) {
        this.allowedOrigins = allowedOrigins;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof CorsProperties)) return false;
        final CorsProperties other = (CorsProperties) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisAllowedOrigins = this.getAllowedOrigins();
        final Object otherAllowedOrigins = other.getAllowedOrigins();
        if (thisAllowedOrigins == null ? otherAllowedOrigins != null : !thisAllowedOrigins.equals(otherAllowedOrigins)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof CorsProperties;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashAllowedOrigins = this.getAllowedOrigins();
        result = result * PRIME + (hashAllowedOrigins == null ? 43 : hashAllowedOrigins.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "CorsProperties(allowedOrigins=" + this.getAllowedOrigins() + ")";
    }
}
