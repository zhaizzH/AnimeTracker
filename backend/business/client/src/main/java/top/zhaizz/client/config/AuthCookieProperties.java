package top.zhaizz.client.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

@Component
@ConfigurationProperties(prefix = "at.auth.refresh-cookie")
public class AuthCookieProperties {

    private String name = "at_refresh";

    private String path = "/api/client/auth";

    private boolean secure = true;

    private String sameSite = "Lax";

    public AuthCookieProperties() {
    }

    public String getName() {
        return this.name;
    }

    public String getPath() {
        return this.path;
    }

    public boolean isSecure() {
        return this.secure;
    }

    public String getSameSite() {
        return this.sameSite;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setPath(final String path) {
        this.path = path;
    }

    public void setSecure(final boolean secure) {
        this.secure = secure;
    }

    public void setSameSite(final String sameSite) {
        this.sameSite = sameSite;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof AuthCookieProperties)) return false;
        final AuthCookieProperties other = (AuthCookieProperties) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.isSecure() != other.isSecure()) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisPath = this.getPath();
        final Object otherPath = other.getPath();
        if (thisPath == null ? otherPath != null : !thisPath.equals(otherPath)) return false;
        final Object thisSameSite = this.getSameSite();
        final Object otherSameSite = other.getSameSite();
        if (thisSameSite == null ? otherSameSite != null : !thisSameSite.equals(otherSameSite)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof AuthCookieProperties;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + (this.isSecure() ? 79 : 97);
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashPath = this.getPath();
        result = result * PRIME + (hashPath == null ? 43 : hashPath.hashCode());
        final Object hashSameSite = this.getSameSite();
        result = result * PRIME + (hashSameSite == null ? 43 : hashSameSite.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "AuthCookieProperties(name=" + this.getName() + ", path=" + this.getPath() + ", secure=" + this.isSecure() + ", sameSite=" + this.getSameSite() + ")";
    }
}
