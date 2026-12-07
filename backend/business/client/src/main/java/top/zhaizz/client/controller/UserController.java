package top.zhaizz.client.controller;

import jakarta.validation.Valid;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.client.service.ClientUserService;
import top.zhaizz.client.service.RefreshCookieService;
import top.zhaizz.client.service.VerificationService;
import top.zhaizz.log.constant.OperationLogConstants;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.common.result.Result;
import top.zhaizz.auth.util.SecurityUtil;
import top.zhaizz.pojo.dto.auth.ChangeEmailSendCodeDTO;
import top.zhaizz.pojo.dto.auth.ChangeEmailVerifyDTO;
import top.zhaizz.pojo.dto.auth.ChangePasswordDTO;
import top.zhaizz.pojo.dto.user.UpdateUserDTO;
import top.zhaizz.pojo.vo.user.UserVO;

@RestController
@RequestMapping("/api/client/me")
public class UserController {

    private final ClientUserService clientUserService;

    private final VerificationService verificationService;

    private final RefreshCookieService refreshCookieService;

    public UserController(final ClientUserService clientUserService, final VerificationService verificationService, final RefreshCookieService refreshCookieService) {
        this.clientUserService = clientUserService;
        this.verificationService = verificationService;
        this.refreshCookieService = refreshCookieService;
    }

    @GetMapping
    public Result<UserVO> getMyProfile() {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(clientUserService.getUserById(userId));
    }

    @PostMapping("/update")
    public Result<UserVO> updateMyProfile(@Valid @RequestBody UpdateUserDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        return Result.success(clientUserService.updateUser(userId, request));
    }

    @OperationLog(action = OperationLogConstants.ACTION_PASSWORD_CHANGE, module = OperationLogConstants.MODULE_USER)
    @PostMapping("/update-password")
    public Result<Void> changePassword(@Valid @RequestBody ChangePasswordDTO request, HttpServletResponse response) {
        Long userId = SecurityUtil.getCurrentUserId();
        clientUserService.changePassword(userId, request);
        refreshCookieService.clear(response);
        return Result.success(null);
    }

    @PostMapping("/send-email-code")
    public Result<Void> sendEmailCode(@Valid @RequestBody ChangeEmailSendCodeDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        verificationService.sendEmailChangeCode(userId, request.getNewEmail());
        return Result.success(null);
    }

    @PostMapping("/verify-email-code")
    public Result<Void> verifyEmailCode(@Valid @RequestBody ChangeEmailVerifyDTO request) {
        Long userId = SecurityUtil.getCurrentUserId();
        verificationService.verifyEmailChangeCode(userId, request.getNewEmail(), request.getCode());
        return Result.success(null);
    }
}
