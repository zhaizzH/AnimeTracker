package top.zhaizz.admin.controller;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import top.zhaizz.admin.service.DashboardService;
import top.zhaizz.common.result.Result;
import top.zhaizz.pojo.vo.collection.CollectionStatsVO;
import top.zhaizz.pojo.vo.dashboard.DashboardOverviewVO;
import top.zhaizz.pojo.vo.subject.HotSubjectVO;
import top.zhaizz.pojo.vo.subject.SubjectStatsVO;
import top.zhaizz.pojo.vo.dashboard.TrendPointVO;

import java.util.List;

@RestController
@RequestMapping("/api/admin/dashboard")
@Validated
public class AdminDashboardController {

    private final DashboardService dashboardService;

    public AdminDashboardController(final DashboardService dashboardService) {
        this.dashboardService = dashboardService;
    }

    @GetMapping("/overview")
    public Result<DashboardOverviewVO> overview() {
        return Result.success(dashboardService.overview());
    }

    @GetMapping("/trends")
    public Result<List<TrendPointVO>> trends(
            @RequestParam(defaultValue = "30") @Min(1) @Max(90) int days) {
        return Result.success(dashboardService.trends(days));
    }

    @GetMapping("/collection-stats")
    public Result<CollectionStatsVO> collectionStats() {
        return Result.success(dashboardService.collectionStats());
    }

    @GetMapping("/subject-stats")
    public Result<SubjectStatsVO> subjectStats() {
        return Result.success(dashboardService.subjectStats());
    }

    @GetMapping("/hot")
    public Result<List<HotSubjectVO>> hot(
            @RequestParam(defaultValue = "10") @Min(1) @Max(50) int limit) {
        return Result.success(dashboardService.hot(limit));
    }
}
