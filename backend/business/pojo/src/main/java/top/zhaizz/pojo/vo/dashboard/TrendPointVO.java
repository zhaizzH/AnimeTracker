package top.zhaizz.pojo.vo.dashboard;

import java.time.LocalDate;

public class TrendPointVO {

    private LocalDate date;

    private long newUsers;

    private long newCollections;

    private long logins;

    public TrendPointVO() {
    }

    public LocalDate getDate() {
        return this.date;
    }

    public long getNewUsers() {
        return this.newUsers;
    }

    public long getNewCollections() {
        return this.newCollections;
    }

    public long getLogins() {
        return this.logins;
    }

    public void setDate(final LocalDate date) {
        this.date = date;
    }

    public void setNewUsers(final long newUsers) {
        this.newUsers = newUsers;
    }

    public void setNewCollections(final long newCollections) {
        this.newCollections = newCollections;
    }

    public void setLogins(final long logins) {
        this.logins = logins;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof TrendPointVO)) return false;
        final TrendPointVO other = (TrendPointVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getNewUsers() != other.getNewUsers()) return false;
        if (this.getNewCollections() != other.getNewCollections()) return false;
        if (this.getLogins() != other.getLogins()) return false;
        final Object thisDate = this.getDate();
        final Object otherDate = other.getDate();
        if (thisDate == null ? otherDate != null : !thisDate.equals(otherDate)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof TrendPointVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashNewUsers = this.getNewUsers();
        result = result * PRIME + (int) (hashNewUsers >>> 32 ^ hashNewUsers);
        final long hashNewCollections = this.getNewCollections();
        result = result * PRIME + (int) (hashNewCollections >>> 32 ^ hashNewCollections);
        final long hashLogins = this.getLogins();
        result = result * PRIME + (int) (hashLogins >>> 32 ^ hashLogins);
        final Object hashDate = this.getDate();
        result = result * PRIME + (hashDate == null ? 43 : hashDate.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "TrendPointVO(date=" + this.getDate() + ", newUsers=" + this.getNewUsers() + ", newCollections=" + this.getNewCollections() + ", logins=" + this.getLogins() + ")";
    }
}
