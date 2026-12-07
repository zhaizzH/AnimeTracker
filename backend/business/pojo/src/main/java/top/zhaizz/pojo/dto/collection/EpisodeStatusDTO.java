package top.zhaizz.pojo.dto.collection;

import jakarta.validation.constraints.Min;

public class EpisodeStatusDTO {

    @Min(value = 0, message = "剧集进度不能为负")
    private int epStatus;

    public EpisodeStatusDTO() {
    }

    public int getEpStatus() {
        return this.epStatus;
    }

    public void setEpStatus(final int epStatus) {
        this.epStatus = epStatus;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof EpisodeStatusDTO)) return false;
        final EpisodeStatusDTO other = (EpisodeStatusDTO) o;
        if (!other.canEqual((Object) this)) return false;
        if (this.getEpStatus() != other.getEpStatus()) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof EpisodeStatusDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        result = result * PRIME + this.getEpStatus();
        return result;
    }

    @Override
    public String toString() {
        return "EpisodeStatusDTO(epStatus=" + this.getEpStatus() + ")";
    }
}
