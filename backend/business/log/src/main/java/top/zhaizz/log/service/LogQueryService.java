package top.zhaizz.log.service;

import top.zhaizz.pojo.dto.log.LogQueryDTO;
import top.zhaizz.pojo.dto.log.LogQueryResultDTO;

public interface LogQueryService {

    LogQueryResultDTO query(LogQueryDTO query);
}
