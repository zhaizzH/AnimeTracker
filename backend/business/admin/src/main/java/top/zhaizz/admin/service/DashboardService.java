package top.zhaizz.admin.service;

import top.zhaizz.pojo.vo.collection.CollectionStatsVO;
import top.zhaizz.pojo.vo.dashboard.DashboardOverviewVO;
import top.zhaizz.pojo.vo.subject.HotSubjectVO;
import top.zhaizz.pojo.vo.subject.SubjectStatsVO;
import top.zhaizz.pojo.vo.dashboard.TrendPointVO;

import java.util.List;

public interface DashboardService {

    DashboardOverviewVO overview();

    List<TrendPointVO> trends(int days);

    CollectionStatsVO collectionStats();

    SubjectStatsVO subjectStats();

    List<HotSubjectVO> hot(int limit);
}
