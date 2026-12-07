package top.zhaizz.client.controller;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.client.service.CollectionService;
import top.zhaizz.common.result.PageResult;
import top.zhaizz.common.result.Result;
import top.zhaizz.auth.util.SecurityUtil;
import top.zhaizz.pojo.dto.collection.CollectionQueryDTO;
import top.zhaizz.pojo.dto.collection.CollectionUpdateDTO;
import top.zhaizz.pojo.dto.collection.EpisodeStatusDTO;
import top.zhaizz.pojo.dto.subject.ScheduleQueryDTO;
import top.zhaizz.pojo.vo.collection.UserCollectionVO;
import top.zhaizz.pojo.vo.collection.WishlistAddResultVO;

import java.util.Map;

@RestController
@RequestMapping("/api/client/collections")
public class CollectionController {

    private final CollectionService collectionService;

    public CollectionController(final CollectionService collectionService) {
        this.collectionService = collectionService;
    }

    @GetMapping
    public Result<PageResult<UserCollectionVO>> listCollections(@Valid CollectionQueryDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionService.listCollections(userId, request));
    }

    @GetMapping("/counts")
    public Result<Map<Integer, Long>> listCounts() {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionService.listCounts(userId));
    }

    @GetMapping("/{subjectId}")
    public Result<UserCollectionVO> getCollection(@PathVariable Long subjectId) {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionService.getCollection(userId, subjectId));
    }

    @PostMapping("/{subjectId}/save")
    public Result<Void> saveOrUpdate(
            @PathVariable Long subjectId,
            @Valid @RequestBody CollectionUpdateDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        collectionService.saveOrUpdate(userId, subjectId, request);
        return Result.success();
    }

    @PostMapping("/{subjectId}/wishlist")
    public Result<WishlistAddResultVO> addToWishlist(@PathVariable Long subjectId) {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionService.addToWishlistIfAbsent(userId, subjectId));
    }

    @PostMapping("/{subjectId}/remove")
    public Result<Void> deleteCollection(@PathVariable Long subjectId) {
        Long userId = SecurityUtil.getCurrentUserId();
        collectionService.deleteCollection(userId, subjectId);
        return Result.success();
    }

    @GetMapping("/schedule")
    public Result<PageResult<UserCollectionVO>> listSchedule(@Valid ScheduleQueryDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionService.listSchedule(userId, request));
    }

    @PostMapping("/{subjectId}/ep-status")
    public Result<Void> updateEpStatus(
            @PathVariable Long subjectId,
            @RequestBody @Valid EpisodeStatusDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        collectionService.updateEpStatus(userId, subjectId, request.getEpStatus());
        return Result.success();
    }
}
