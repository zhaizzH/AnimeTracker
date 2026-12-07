package top.zhaizz.client.controller;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.client.service.ClientSubjectService;
import top.zhaizz.client.service.EpisodeService;
import top.zhaizz.common.result.PageResult;
import top.zhaizz.common.result.Result;
import top.zhaizz.auth.util.SecurityUtil;
import top.zhaizz.pojo.dto.subject.ScheduleQueryDTO;
import top.zhaizz.pojo.dto.subject.SeasonQueryDTO;
import top.zhaizz.pojo.dto.subject.SubjectBatchRequestDTO;
import top.zhaizz.pojo.dto.subject.SubjectListQueryDTO;
import top.zhaizz.pojo.dto.subject.SubjectSearchQueryDTO;
import top.zhaizz.pojo.dto.subject.LexicalSearchRequestDTO;
import top.zhaizz.pojo.vo.subject.EpisodeVO;
import top.zhaizz.pojo.vo.subject.SubjectDetailVO;
import top.zhaizz.pojo.vo.subject.SubjectBatchResultVO;
import top.zhaizz.pojo.vo.subject.SubjectListVO;
import top.zhaizz.pojo.vo.subject.LexicalSearchResultVO;

import java.util.List;

@RestController
@RequestMapping("/api/client/subjects")
public class SubjectController {

    private final ClientSubjectService clientSubjectService;

    private final EpisodeService episodeService;

    public SubjectController(final ClientSubjectService clientSubjectService, final EpisodeService episodeService) {
        this.clientSubjectService = clientSubjectService;
        this.episodeService = episodeService;
    }

    @GetMapping
    public Result<PageResult<SubjectListVO>> listSubjects(@Valid SubjectListQueryDTO request) {
        return Result.success(clientSubjectService.listSubjects(request));
    }

    @GetMapping("/search")
    public Result<PageResult<SubjectListVO>> searchSubjects(@Valid SubjectSearchQueryDTO request) {
        return Result.success(clientSubjectService.searchSubjects(request));
    }

    @PostMapping("/lexical-search")
    public Result<LexicalSearchResultVO> lexicalSearch(
            @Valid @RequestBody LexicalSearchRequestDTO request) {
        return Result.success(clientSubjectService.lexicalSearch(request));
    }

    @GetMapping("/season")
    public Result<PageResult<SubjectListVO>> listBySeason(@Valid SeasonQueryDTO request) {
        return Result.success(clientSubjectService.listBySeason(request));
    }

    @GetMapping("/schedule")
    public Result<PageResult<SubjectListVO>> listSchedule(@Valid ScheduleQueryDTO request) {
        return Result.success(clientSubjectService.listSchedule(request));
    }

    @PostMapping("/batch")
    public Result<SubjectBatchResultVO> batchSubjects(@Valid @RequestBody SubjectBatchRequestDTO request) {
        return Result.success(clientSubjectService.batch(
                request.getSubjectIds(), request.isExcludeCollected(), SecurityUtil.getCurrentUserIdQuietly()));
    }

    @GetMapping("/{id}")
    public Result<SubjectDetailVO> getSubjectDetail(@PathVariable Long id) {
        return Result.success(clientSubjectService.getSubjectDetail(id));
    }

    @GetMapping("/years")
    public Result<List<Integer>> listYears() {
        return Result.success(clientSubjectService.listYears());
    }

    @GetMapping("/{id}/episodes")
    public Result<List<EpisodeVO>> getEpisodes(@PathVariable Long id) {
        return Result.success(episodeService.getEpisodesBySubjectId(id));
    }
}
