package top.zhaizz.pojo.vo.subject;

import java.util.ArrayList;
import java.util.List;

public class SubjectBatchResultVO {

    private List<SubjectBatchItemVO> items = new ArrayList<>();

    private List<Long> missingIds = new ArrayList<>();

    private List<Long> filteredIds = new ArrayList<>();

    private List<Long> collectedIds = new ArrayList<>();

    public SubjectBatchResultVO() {
    }

    public List<SubjectBatchItemVO> getItems() {
        return this.items;
    }

    public List<Long> getMissingIds() {
        return this.missingIds;
    }

    public List<Long> getFilteredIds() {
        return this.filteredIds;
    }

    public List<Long> getCollectedIds() {
        return this.collectedIds;
    }

    public void setItems(final List<SubjectBatchItemVO> items) {
        this.items = items;
    }

    public void setMissingIds(final List<Long> missingIds) {
        this.missingIds = missingIds;
    }

    public void setFilteredIds(final List<Long> filteredIds) {
        this.filteredIds = filteredIds;
    }

    public void setCollectedIds(final List<Long> collectedIds) {
        this.collectedIds = collectedIds;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectBatchResultVO)) return false;
        final SubjectBatchResultVO other = (SubjectBatchResultVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisItems = this.getItems();
        final Object otherItems = other.getItems();
        if (thisItems == null ? otherItems != null : !thisItems.equals(otherItems)) return false;
        final Object thisMissingIds = this.getMissingIds();
        final Object otherMissingIds = other.getMissingIds();
        if (thisMissingIds == null ? otherMissingIds != null : !thisMissingIds.equals(otherMissingIds)) return false;
        final Object thisFilteredIds = this.getFilteredIds();
        final Object otherFilteredIds = other.getFilteredIds();
        if (thisFilteredIds == null ? otherFilteredIds != null : !thisFilteredIds.equals(otherFilteredIds)) return false;
        final Object thisCollectedIds = this.getCollectedIds();
        final Object otherCollectedIds = other.getCollectedIds();
        if (thisCollectedIds == null ? otherCollectedIds != null : !thisCollectedIds.equals(otherCollectedIds)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectBatchResultVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashItems = this.getItems();
        result = result * PRIME + (hashItems == null ? 43 : hashItems.hashCode());
        final Object hashMissingIds = this.getMissingIds();
        result = result * PRIME + (hashMissingIds == null ? 43 : hashMissingIds.hashCode());
        final Object hashFilteredIds = this.getFilteredIds();
        result = result * PRIME + (hashFilteredIds == null ? 43 : hashFilteredIds.hashCode());
        final Object hashCollectedIds = this.getCollectedIds();
        result = result * PRIME + (hashCollectedIds == null ? 43 : hashCollectedIds.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectBatchResultVO(items=" + this.getItems() + ", missingIds=" + this.getMissingIds() + ", filteredIds=" + this.getFilteredIds() + ", collectedIds=" + this.getCollectedIds() + ")";
    }
}
