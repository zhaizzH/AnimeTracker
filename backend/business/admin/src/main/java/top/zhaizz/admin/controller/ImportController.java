package top.zhaizz.admin.controller;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.admin.service.ImportService;
import top.zhaizz.log.constant.OperationLogConstants;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.common.result.PageResult;
import top.zhaizz.common.result.Result;
import top.zhaizz.pojo.dto.imprt.ImportRecordQueryDTO;
import top.zhaizz.pojo.dto.imprt.ImportRunDTO;
import top.zhaizz.pojo.vo.imprt.ImportRecordVO;
import top.zhaizz.pojo.vo.imprt.ImportStatusVO;

@RestController
@RequestMapping("/api/admin/import")
public class ImportController {

    private final ImportService importService;

    public ImportController(final ImportService importService) {
        this.importService = importService;
    }

    @OperationLog(action = OperationLogConstants.ACTION_IMPORT_RUN, module = OperationLogConstants.MODULE_IMPORT)
    @PostMapping("/run")
    public Result<Void> runImport(@RequestHeader(value = "Authorization", required = false) String authorization,
                                  @Valid ImportRunDTO request) {
        importService.runImport(authorization, request);
        return Result.success();
    }

    @GetMapping("/status")
    public Result<ImportStatusVO> getImportStatus() {
        return Result.success(importService.getImportStatus());
    }

    @GetMapping("/records")
    public Result<PageResult<ImportRecordVO>> getImportRecords(@Valid ImportRecordQueryDTO request) {
        return Result.success(importService.getImportRecords(request));
    }
}
