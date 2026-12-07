package top.zhaizz.common.result;

import java.util.List;

public class PageResult<T> {

    private List<T> content;

    private long total;

    private int page;

    private int size;

    public PageResult() {}

    public PageResult(List<T> content, long total, int page, int size) {
        this.content = content;
        this.total = total;
        this.page = page;
        this.size = size;
    }

    public static <T> PageResult<T> of(List<T> content, long total, int page, int size) {
        return new PageResult<>(content, total, page, size);
    }

    public List<T> getContent() {
        return this.content;
    }

    public long getTotal() {
        return this.total;
    }

    public int getPage() {
        return this.page;
    }

    public int getSize() {
        return this.size;
    }

    public void setContent(final List<T> content) {
        this.content = content;
    }

    public void setTotal(final long total) {
        this.total = total;
    }

    public void setPage(final int page) {
        this.page = page;
    }

    public void setSize(final int size) {
        this.size = size;
    }
}
