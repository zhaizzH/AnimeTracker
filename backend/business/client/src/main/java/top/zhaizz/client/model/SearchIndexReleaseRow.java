package top.zhaizz.client.model;

public class SearchIndexReleaseRow {

    private String indexVersion;

    private String profileVersion;

    public SearchIndexReleaseRow() {
    }

    public String getIndexVersion() {
        return this.indexVersion;
    }

    public String getProfileVersion() {
        return this.profileVersion;
    }

    public void setIndexVersion(final String indexVersion) {
        this.indexVersion = indexVersion;
    }

    public void setProfileVersion(final String profileVersion) {
        this.profileVersion = profileVersion;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SearchIndexReleaseRow)) return false;
        final SearchIndexReleaseRow other = (SearchIndexReleaseRow) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisIndexVersion = this.getIndexVersion();
        final Object otherIndexVersion = other.getIndexVersion();
        if (thisIndexVersion == null ? otherIndexVersion != null : !thisIndexVersion.equals(otherIndexVersion)) return false;
        final Object thisProfileVersion = this.getProfileVersion();
        final Object otherProfileVersion = other.getProfileVersion();
        if (thisProfileVersion == null ? otherProfileVersion != null : !thisProfileVersion.equals(otherProfileVersion)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SearchIndexReleaseRow;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashIndexVersion = this.getIndexVersion();
        result = result * PRIME + (hashIndexVersion == null ? 43 : hashIndexVersion.hashCode());
        final Object hashProfileVersion = this.getProfileVersion();
        result = result * PRIME + (hashProfileVersion == null ? 43 : hashProfileVersion.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SearchIndexReleaseRow(indexVersion=" + this.getIndexVersion() + ", profileVersion=" + this.getProfileVersion() + ")";
    }
}
