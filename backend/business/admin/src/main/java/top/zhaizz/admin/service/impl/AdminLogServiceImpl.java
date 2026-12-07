package top.zhaizz.admin.service.impl;

import org.springframework.stereotype.Service;
import top.zhaizz.admin.converter.LogConverter;
import top.zhaizz.admin.service.AdminLogService;
import top.zhaizz.log.service.LogQueryService;
import top.zhaizz.pojo.dto.log.LogQueryDTO;
import top.zhaizz.pojo.dto.log.LogQueryResultDTO;
import top.zhaizz.pojo.vo.log.LogVO;

@Service
public class AdminLogServiceImpl implements AdminLogService {

    private final LogQueryService logQueryService;

    public AdminLogServiceImpl(final LogQueryService logQueryService) {
        this.logQueryService = logQueryService;
    }

    @Override
    public LogVO listLogs(LogQueryDTO request) {
        LogQueryResultDTO result = logQueryService.query(request);
        return LogConverter.toLogVO(result.records(), result.total(),
                request.getPage(), request.getSize(), result.stats());
    }
}
