package top.zhaizz.infrastructure.storage.minio;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "minio")
public class MinioProperties {

    private String endpoint;

    private String publicBaseUrl;

    private String accessKey;

    private String secretKey;

    private String bucket;

    public MinioProperties() {
    }

    public String getPublicBaseUrl() {
        return this.publicBaseUrl;
    }

    public void setPublicBaseUrl(final String publicBaseUrl) {
        this.publicBaseUrl = publicBaseUrl;
    }

    public String getEndpoint() {
        return this.endpoint;
    }

    public String getAccessKey() {
        return this.accessKey;
    }

    public String getSecretKey() {
        return this.secretKey;
    }

    public String getBucket() {
        return this.bucket;
    }

    public void setEndpoint(final String endpoint) {
        this.endpoint = endpoint;
    }

    public void setAccessKey(final String accessKey) {
        this.accessKey = accessKey;
    }

    public void setSecretKey(final String secretKey) {
        this.secretKey = secretKey;
    }

    public void setBucket(final String bucket) {
        this.bucket = bucket;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof MinioProperties)) return false;
        final MinioProperties other = (MinioProperties) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisEndpoint = this.getEndpoint();
        final Object otherEndpoint = other.getEndpoint();
        if (thisEndpoint == null ? otherEndpoint != null : !thisEndpoint.equals(otherEndpoint)) return false;
        final Object thisPublicBaseUrl = this.getPublicBaseUrl();
        final Object otherPublicBaseUrl = other.getPublicBaseUrl();
        if (thisPublicBaseUrl == null ? otherPublicBaseUrl != null : !thisPublicBaseUrl.equals(otherPublicBaseUrl)) return false;
        final Object thisAccessKey = this.getAccessKey();
        final Object otherAccessKey = other.getAccessKey();
        if (thisAccessKey == null ? otherAccessKey != null : !thisAccessKey.equals(otherAccessKey)) return false;
        final Object thisSecretKey = this.getSecretKey();
        final Object otherSecretKey = other.getSecretKey();
        if (thisSecretKey == null ? otherSecretKey != null : !thisSecretKey.equals(otherSecretKey)) return false;
        final Object thisBucket = this.getBucket();
        final Object otherBucket = other.getBucket();
        if (thisBucket == null ? otherBucket != null : !thisBucket.equals(otherBucket)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof MinioProperties;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashEndpoint = this.getEndpoint();
        result = result * PRIME + (hashEndpoint == null ? 43 : hashEndpoint.hashCode());
        final Object hashPublicBaseUrl = this.getPublicBaseUrl();
        result = result * PRIME + (hashPublicBaseUrl == null ? 43 : hashPublicBaseUrl.hashCode());
        final Object hashAccessKey = this.getAccessKey();
        result = result * PRIME + (hashAccessKey == null ? 43 : hashAccessKey.hashCode());
        final Object hashSecretKey = this.getSecretKey();
        result = result * PRIME + (hashSecretKey == null ? 43 : hashSecretKey.hashCode());
        final Object hashBucket = this.getBucket();
        result = result * PRIME + (hashBucket == null ? 43 : hashBucket.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "MinioProperties(endpoint=" + this.getEndpoint() + ", publicBaseUrl=" + this.getPublicBaseUrl() + ", accessKey=" + this.getAccessKey() + ", secretKey=" + this.getSecretKey() + ", bucket=" + this.getBucket() + ")";
    }
}
