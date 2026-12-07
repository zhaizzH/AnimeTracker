package top.zhaizz.pojo.dto.subject;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.time.LocalDate;

public class SubjectCreateDTO {

    @NotNull(message = "Bangumi ID 不能为空")
    private Integer bangumiId;

    @NotBlank(message = "条目名称不能为空")
    private String name;

    private String nameCn;

    private String summary;

    private Integer type;

    private Integer eps;

    private LocalDate airDate;

    private String image;

    public SubjectCreateDTO() {
    }

    public Integer getBangumiId() {
        return this.bangumiId;
    }

    public String getName() {
        return this.name;
    }

    public String getNameCn() {
        return this.nameCn;
    }

    public String getSummary() {
        return this.summary;
    }

    public Integer getType() {
        return this.type;
    }

    public Integer getEps() {
        return this.eps;
    }

    public LocalDate getAirDate() {
        return this.airDate;
    }

    public String getImage() {
        return this.image;
    }

    public void setBangumiId(final Integer bangumiId) {
        this.bangumiId = bangumiId;
    }

    public void setName(final String name) {
        this.name = name;
    }

    public void setNameCn(final String nameCn) {
        this.nameCn = nameCn;
    }

    public void setSummary(final String summary) {
        this.summary = summary;
    }

    public void setType(final Integer type) {
        this.type = type;
    }

    public void setEps(final Integer eps) {
        this.eps = eps;
    }

    public void setAirDate(final LocalDate airDate) {
        this.airDate = airDate;
    }

    public void setImage(final String image) {
        this.image = image;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectCreateDTO)) return false;
        final SubjectCreateDTO other = (SubjectCreateDTO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisBangumiId = this.getBangumiId();
        final Object otherBangumiId = other.getBangumiId();
        if (thisBangumiId == null ? otherBangumiId != null : !thisBangumiId.equals(otherBangumiId)) return false;
        final Object thisType = this.getType();
        final Object otherType = other.getType();
        if (thisType == null ? otherType != null : !thisType.equals(otherType)) return false;
        final Object thisEps = this.getEps();
        final Object otherEps = other.getEps();
        if (thisEps == null ? otherEps != null : !thisEps.equals(otherEps)) return false;
        final Object thisName = this.getName();
        final Object otherName = other.getName();
        if (thisName == null ? otherName != null : !thisName.equals(otherName)) return false;
        final Object thisNameCn = this.getNameCn();
        final Object otherNameCn = other.getNameCn();
        if (thisNameCn == null ? otherNameCn != null : !thisNameCn.equals(otherNameCn)) return false;
        final Object thisSummary = this.getSummary();
        final Object otherSummary = other.getSummary();
        if (thisSummary == null ? otherSummary != null : !thisSummary.equals(otherSummary)) return false;
        final Object thisAirDate = this.getAirDate();
        final Object otherAirDate = other.getAirDate();
        if (thisAirDate == null ? otherAirDate != null : !thisAirDate.equals(otherAirDate)) return false;
        final Object thisImage = this.getImage();
        final Object otherImage = other.getImage();
        if (thisImage == null ? otherImage != null : !thisImage.equals(otherImage)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectCreateDTO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashBangumiId = this.getBangumiId();
        result = result * PRIME + (hashBangumiId == null ? 43 : hashBangumiId.hashCode());
        final Object hashType = this.getType();
        result = result * PRIME + (hashType == null ? 43 : hashType.hashCode());
        final Object hashEps = this.getEps();
        result = result * PRIME + (hashEps == null ? 43 : hashEps.hashCode());
        final Object hashName = this.getName();
        result = result * PRIME + (hashName == null ? 43 : hashName.hashCode());
        final Object hashNameCn = this.getNameCn();
        result = result * PRIME + (hashNameCn == null ? 43 : hashNameCn.hashCode());
        final Object hashSummary = this.getSummary();
        result = result * PRIME + (hashSummary == null ? 43 : hashSummary.hashCode());
        final Object hashAirDate = this.getAirDate();
        result = result * PRIME + (hashAirDate == null ? 43 : hashAirDate.hashCode());
        final Object hashImage = this.getImage();
        result = result * PRIME + (hashImage == null ? 43 : hashImage.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectCreateDTO(bangumiId=" + this.getBangumiId() + ", name=" + this.getName() + ", nameCn=" + this.getNameCn() + ", summary=" + this.getSummary() + ", type=" + this.getType() + ", eps=" + this.getEps() + ", airDate=" + this.getAirDate() + ", image=" + this.getImage() + ")";
    }
}
