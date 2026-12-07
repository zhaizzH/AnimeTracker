package top.zhaizz.admin.service;

import top.zhaizz.pojo.dto.log.LogQueryDTO;
import top.zhaizz.pojo.vo.log.LogVO;

public interface AdminLogService {

    LogVO listLogs(LogQueryDTO request);
}
