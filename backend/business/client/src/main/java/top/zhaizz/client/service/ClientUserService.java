package top.zhaizz.client.service;

import top.zhaizz.pojo.dto.auth.ChangePasswordDTO;
import top.zhaizz.pojo.dto.user.UpdateUserDTO;
import top.zhaizz.pojo.vo.user.UserVO;

public interface ClientUserService {

    UserVO getUserById(Long userId);

    UserVO updateUser(Long userId, UpdateUserDTO request);

    void changePassword(Long userId, ChangePasswordDTO request);
}
