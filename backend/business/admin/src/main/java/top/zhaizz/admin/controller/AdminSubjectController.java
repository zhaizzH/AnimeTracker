package top.zhaizz.admin.controller;

import jakarta.validation.Valid;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.admin.service.AdminSubjectService;
import top.zhaizz.log.constant.OperationLogConstants;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.common.result.Result;
import top.zhaizz.pojo.dto.subject.SubjectCreateDTO;
import top.zhaizz.pojo.dto.subject.SubjectUpdateDTO;
import top.zhaizz.pojo.vo.subject.SubjectDetailVO;

@RestController
@RequestMapping("/api/admin/subjects")
@Validated
public class AdminSubjectController {

    private final AdminSubjectService adminSubjectService;

    public AdminSubjectController(final AdminSubjectService adminSubjectService) {
        this.adminSubjectService = adminSubjectService;
    }

    @PostMapping
    public Result<SubjectDetailVO> createSubject(@Valid @RequestBody SubjectCreateDTO request) {
        return Result.success(adminSubjectService.createSubject(request));
    }

    @PostMapping("/{id}/update")
    public Result<SubjectDetailVO> updateSubject(
            @PathVariable Long id,
            @Valid @RequestBody SubjectUpdateDTO request) {
        return Result.success(adminSubjectService.updateSubject(id, request));
    }

    @OperationLog(action = OperationLogConstants.ACTION_SUBJECT_DELETE, module = OperationLogConstants.MODULE_SUBJECT)
    @PostMapping("/{id}/remove")
    public Result<Void> deleteSubject(@PathVariable Long id) {
        adminSubjectService.deleteSubject(id);
        return Result.success();
    }
}
