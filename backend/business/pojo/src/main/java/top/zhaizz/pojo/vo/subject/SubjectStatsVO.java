package top.zhaizz.pojo.vo.subject;

import top.zhaizz.pojo.vo.imprt.ImportStatVO;
import top.zhaizz.pojo.vo.dashboard.RatingCountVO;

import java.util.List;

public class SubjectStatsVO {

    private List<SeasonCountVO> seasons;

    private List<SubjectStatusCountVO> importStatuses;

    private ImportStatVO importStat;

    private List<RatingCountVO> scoreCounts;

    public SubjectStatsVO() {
    }

    public List<SeasonCountVO> getSeasons() {
        return this.seasons;
    }

    public List<SubjectStatusCountVO> getImportStatuses() {
        return this.importStatuses;
    }

    public ImportStatVO getImportStat() {
        return this.importStat;
    }

    public List<RatingCountVO> getScoreCounts() {
        return this.scoreCounts;
    }

    public void setSeasons(final List<SeasonCountVO> seasons) {
        this.seasons = seasons;
    }

    public void setImportStatuses(final List<SubjectStatusCountVO> importStatuses) {
        this.importStatuses = importStatuses;
    }

    public void setImportStat(final ImportStatVO importStat) {
        this.importStat = importStat;
    }

    public void setScoreCounts(final List<RatingCountVO> scoreCounts) {
        this.scoreCounts = scoreCounts;
    }

    @Override
    public boolean equals(final Object o) {
        if (o == this) return true;
        if (!(o instanceof SubjectStatsVO)) return false;
        final SubjectStatsVO other = (SubjectStatsVO) o;
        if (!other.canEqual((Object) this)) return false;
        final Object thisSeasons = this.getSeasons();
        final Object otherSeasons = other.getSeasons();
        if (thisSeasons == null ? otherSeasons != null : !thisSeasons.equals(otherSeasons)) return false;
        final Object thisImportStatuses = this.getImportStatuses();
        final Object otherImportStatuses = other.getImportStatuses();
        if (thisImportStatuses == null ? otherImportStatuses != null : !thisImportStatuses.equals(otherImportStatuses)) return false;
        final Object thisImportStat = this.getImportStat();
        final Object otherImportStat = other.getImportStat();
        if (thisImportStat == null ? otherImportStat != null : !thisImportStat.equals(otherImportStat)) return false;
        final Object thisScoreCounts = this.getScoreCounts();
        final Object otherScoreCounts = other.getScoreCounts();
        if (thisScoreCounts == null ? otherScoreCounts != null : !thisScoreCounts.equals(otherScoreCounts)) return false;
        return true;
    }

    protected boolean canEqual(final Object other) {
        return other instanceof SubjectStatsVO;
    }

    @Override
    public int hashCode() {
        final int PRIME = 59;
        int result = 1;
        final Object hashSeasons = this.getSeasons();
        result = result * PRIME + (hashSeasons == null ? 43 : hashSeasons.hashCode());
        final Object hashImportStatuses = this.getImportStatuses();
        result = result * PRIME + (hashImportStatuses == null ? 43 : hashImportStatuses.hashCode());
        final Object hashImportStat = this.getImportStat();
        result = result * PRIME + (hashImportStat == null ? 43 : hashImportStat.hashCode());
        final Object hashScoreCounts = this.getScoreCounts();
        result = result * PRIME + (hashScoreCounts == null ? 43 : hashScoreCounts.hashCode());
        return result;
    }

    @Override
    public String toString() {
        return "SubjectStatsVO(seasons=" + this.getSeasons() + ", importStatuses=" + this.getImportStatuses() + ", importStat=" + this.getImportStat() + ", scoreCounts=" + this.getScoreCounts() + ")";
    }
}
