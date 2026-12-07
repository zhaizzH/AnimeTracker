package top.zhaizz.client.controller;

import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import top.zhaizz.client.service.CollectionProgressService;
import top.zhaizz.common.result.Result;
import top.zhaizz.auth.util.SecurityUtil;
import top.zhaizz.pojo.vo.collection.CollectionProgressExecutionVO;
import top.zhaizz.pojo.vo.collection.CollectionProgressPreviewVO;

@RestController
@RequestMapping("/api/client/collections")
public class CollectionProgressController {

    private final CollectionProgressService collectionProgressService;

    public CollectionProgressController(final CollectionProgressService collectionProgressService) {
        this.collectionProgressService = collectionProgressService;
    }

    @PostMapping("/progress-preview")
    public Result<CollectionProgressPreviewVO> createProgressPreview() {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionProgressService.createPreview(userId));
    }

    @PostMapping("/progress-preview/{previewId}/execute")
    public Result<CollectionProgressExecutionVO> executeProgressPreview(@PathVariable String previewId) {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(collectionProgressService.executePreview(userId, previewId));
    }
}
