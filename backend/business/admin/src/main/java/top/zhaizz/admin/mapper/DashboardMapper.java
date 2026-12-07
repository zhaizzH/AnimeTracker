package top.zhaizz.admin.mapper;

import org.apache.ibatis.annotations.Param;
import top.zhaizz.pojo.vo.dashboard.DailyCountVO;
import top.zhaizz.pojo.vo.dashboard.DashboardOverviewVO;
import top.zhaizz.pojo.vo.subject.HotSubjectVO;
import top.zhaizz.pojo.vo.imprt.ImportStatVO;
import top.zhaizz.pojo.vo.dashboard.RatingCountVO;
import top.zhaizz.pojo.vo.subject.SeasonCountVO;
import top.zhaizz.pojo.vo.subject.SubjectStatusCountVO;
import top.zhaizz.pojo.vo.dashboard.TypeCountVO;

import java.time.LocalDate;
import java.util.List;

public interface DashboardMapper {

    DashboardOverviewVO overview();

    List<DailyCountVO> countUsersByDay(@Param("since") LocalDate since);

    List<DailyCountVO> countCollectionsByDay(@Param("since") LocalDate since);

    List<DailyCountVO> countLoginsByDay(@Param("since") LocalDate since);

    List<TypeCountVO> collectionTypeCounts();

    List<RatingCountVO> ratingCounts();

    List<RatingCountVO> subjectScoreCounts();

    List<SeasonCountVO> seasonCounts();

    List<SubjectStatusCountVO> subjectStatusCounts();

    ImportStatVO importStats();

    List<HotSubjectVO> hotSubjects(@Param("limit") int limit);
}
