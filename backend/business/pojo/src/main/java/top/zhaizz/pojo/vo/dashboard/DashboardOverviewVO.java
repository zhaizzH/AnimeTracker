package top.zhaizz.pojo.vo.dashboard;

public class DashboardOverviewVO {

    private long userCount;

    private long subjectCount;

    private long collectionCount;

    private long episodeCount;

    private long importCount;

    private long todayNewUsers;

    private long todayNewCollections;

    private long todayLogins;

    public DashboardOverviewVO() {
    }

    public long getUserCount() {
        return this.userCount;
    }

    public long getSubjectCount() {
        return this.subjectCount;
    }

    public long getCollectionCount() {
        return this.collectionCount;
    }

    public long getEpisodeCount() {
        return this.episodeCount;
    }

    public long getImportCount() {
        return this.importCount;
    }

    public long getTodayNewUsers() {
        return this.todayNewUsers;
    }

    public long getTodayNewCollections() {
        return this.todayNewCollections;
    }

    public long getTodayLogins() {
        return this.todayLogins;
    }

    public void setUserCount(final long userCount) {
        this.userCount = userCount;
    }

    public void setSubjectCount(final long subjectCount) {
        this.subjectCount = subjectCount;
    }

    public void setCollectionCount(final long collectionCount) {
        this.collectionCount = collectionCount;
    }

    public void setEpisodeCount(final long episodeCount) {
        this.episodeCount = episodeCount;
    }

    public void setImportCount(final long importCount) {
        this.importCount = importCount;
    }

    public void setTodayNewUsers(final long todayNewUsers) {
        this.todayNewUsers = todayNewUsers;
    }

    public void setTodayNewCollections(final long todayNewCollections) {
        this.todayNewCollections = todayNewCollections;
    }

    public void setTodayLogins(final long todayLogins) {
        this.todayLogins = todayLogins;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof DashboardOverviewVO)) return false;
        final DashboardOverviewVO other = (DashboardOverviewVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getUserCount() != other.getUserCount()) return false;
        if (this.getSubjectCount() != other.getSubjectCount()) return false;
        if (this.getCollectionCount() != other.getCollectionCount()) return false;
        if (this.getEpisodeCount() != other.getEpisodeCount()) return false;
        if (this.getImportCount() != other.getImportCount()) return false;
        if (this.getTodayNewUsers() != other.getTodayNewUsers()) return false;
        if (this.getTodayNewCollections() != other.getTodayNewCollections()) return false;
        if (this.getTodayLogins() != other.getTodayLogins()) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof DashboardOverviewVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashUserCount = this.getUserCount();
        result = result * PRIME + (int) (hashUserCount >>> 32 ^ hashUserCount);
        final long hashSubjectCount = this.getSubjectCount();
        result = result * PRIME + (int) (hashSubjectCount >>> 32 ^ hashSubjectCount);
        final long hashCollectionCount = this.getCollectionCount();
        result = result * PRIME + (int) (hashCollectionCount >>> 32 ^ hashCollectionCount);
        final long hashEpisodeCount = this.getEpisodeCount();
        result = result * PRIME + (int) (hashEpisodeCount >>> 32 ^ hashEpisodeCount);
        final long hashImportCount = this.getImportCount();
        result = result * PRIME + (int) (hashImportCount >>> 32 ^ hashImportCount);
        final long hashTodayNewUsers = this.getTodayNewUsers();
        result = result * PRIME + (int) (hashTodayNewUsers >>> 32 ^ hashTodayNewUsers);
        final long hashTodayNewCollections = this.getTodayNewCollections();
        result = result * PRIME + (int) (hashTodayNewCollections >>> 32 ^ hashTodayNewCollections);
        final long hashTodayLogins = this.getTodayLogins();
        result = result * PRIME + (int) (hashTodayLogins >>> 32 ^ hashTodayLogins);
        return result;
    }

    @Override
    public String toString() {
        return "DashboardOverviewVO(userCount=" + this.getUserCount() + ", subjectCount=" + this.getSubjectCount() + ", collectionCount=" + this.getCollectionCount() + ", episodeCount=" + this.getEpisodeCount() + ", importCount=" + this.getImportCount() + ", todayNewUsers=" + this.getTodayNewUsers() + ", todayNewCollections=" + this.getTodayNewCollections() + ", todayLogins=" + this.getTodayLogins() + ")";
    }
}
