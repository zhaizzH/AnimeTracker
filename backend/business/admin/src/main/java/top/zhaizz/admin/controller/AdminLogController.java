package top.zhaizz.admin.controller;

import jakarta.validation.Valid;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import top.zhaizz.admin.service.AdminLogService;
import top.zhaizz.common.result.Result;
import top.zhaizz.pojo.dto.log.LogQueryDTO;
import top.zhaizz.pojo.vo.log.LogVO;

@RestController
@RequestMapping("/api/admin/logs")
@Validated
public class AdminLogController {

    private final AdminLogService adminLogService;

    public AdminLogController(final AdminLogService adminLogService) {
        this.adminLogService = adminLogService;
    }

    @GetMapping
    public Result<LogVO> listLogs(@Valid LogQueryDTO request) {
        return Result.success(adminLogService.listLogs(request));
    }
}
