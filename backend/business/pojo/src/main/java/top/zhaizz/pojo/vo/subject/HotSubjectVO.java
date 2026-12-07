package top.zhaizz.pojo.vo.subject;

public class HotSubjectVO {

    private Long id;

    private String name;

    private String nameCn;

    private String image;

    private long collectionCount;

    public HotSubjectVO() {
    }

    public Long getId() {
        return this.id;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public String getImage() {
        return this.image;
    }

    public long getCollectionCount() {
        return this.collectionCount;
    }

    public void setId(final Long id) {
        this.id = id;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setImage(final String image) {
        this.image = image;
    }

    public void setCollectionCount(final long collectionCount) {
        this.collectionCount = collectionCount;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof HotSubjectVO)) return false;
        final HotSubjectVO other = (HotSubjectVO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getCollectionCount() != other.getCollectionCount()) return false;
        final Object thisId = this.getId();
        final Object otherId = other.getId();
        if (thisId == null ? otherId != null : !thisId.equals(otherId)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisImage = this.getImage();
        final Object otherImage = other.getImage();
        if (thisImage == null ? otherImage != null : !thisImage.equals(otherImage)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof HotSubjectVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final long hashCollectionCount = this.getCollectionCount();
        result = result * PRIME + (int) (hashCollectionCount >>> 32 ^ hashCollectionCount);
        final Object hashId = this.getId();
        result = result * PRIME + (hashId == null ? 43 : hashId.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashImage = this.getImage();
        result = result * PRIME + (hashImage == null ? 43 : hashImage.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "HotSubjectVO(id=" + this.getId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", image=" + this.getImage() + ", collectionCount=" + this.getCollectionCount() + ")";
    }
}
