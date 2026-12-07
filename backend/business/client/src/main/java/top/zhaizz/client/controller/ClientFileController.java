package top.zhaizz.client.controller;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;
import top.zhaizz.log.constant.OperationLogConstants;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.common.result.Result;
import top.zhaizz.infrastructure.storage.ImageCategory;
import top.zhaizz.infrastructure.storage.ImageStorageGateway;

@RestController
@RequestMapping("/api/client/files")
public class ClientFileController {

    private final ImageStorageGateway imageStorageGateway;

    public ClientFileController(final ImageStorageGateway imageStorageGateway) {
        this.imageStorageGateway = imageStorageGateway;
    }

    @OperationLog(action = OperationLogConstants.ACTION_FILE_UPLOAD, module = OperationLogConstants.MODULE_FILE)
    @PostMapping("/avatar")
    public Result<String> uploadAvatar(@RequestParam("file") MultipartFile file) {
        return Result.success(imageStorageGateway.upload(file, ImageCategory.AVATAR));
    }
}
