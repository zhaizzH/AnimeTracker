package top.zhaizz.log.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;
import top.zhaizz.log.mapper.OperationLogMapper;
import top.zhaizz.log.mapper.LogStatsMapper;
import top.zhaizz.log.service.LogQueryService;
import top.zhaizz.pojo.dto.log.LogQueryDTO;
import top.zhaizz.pojo.dto.log.LogQueryResultDTO;
import top.zhaizz.pojo.entity.OperationLog;

@Service
public class LogQueryServiceImpl implements LogQueryService {

    private final OperationLogMapper operationLogMapper;

    private final LogStatsMapper logStatsMapper;

    public LogQueryServiceImpl(final OperationLogMapper operationLogMapper, final LogStatsMapper logStatsMapper) {
        this.operationLogMapper = operationLogMapper;
        this.logStatsMapper = logStatsMapper;
    }

    @Override
    public LogQueryResultDTO query(LogQueryDTO query) {
        LambdaQueryWrapper<OperationLog> filter = buildWrapper(query);
        Page<OperationLog> page = operationLogMapper.selectPage(
                new Page<>(query.getPage(), query.getSize()), filter);
        return new LogQueryResultDTO(page.getRecords(), page.getTotal(), logStatsMapper.selectStats(filter));
    }

    private LambdaQueryWrapper<OperationLog> buildWrapper(LogQueryDTO q) {
        LambdaQueryWrapper<OperationLog> wrapper = Wrappers.<OperationLog>lambdaQuery()
                .eq(StringUtils.hasText(q.getAction()), OperationLog::getAction, q.getAction())
                .eq(StringUtils.hasText(q.getModule()), OperationLog::getModule, q.getModule())
                .eq(StringUtils.hasText(q.getUsername()), OperationLog::getUsername, q.getUsername())
                .eq(q.getUserId() != null, OperationLog::getUserId, q.getUserId())
                .eq(q.getStatus() != null, OperationLog::getStatus, q.getStatus());
        if (q.getStart() != null) {
            wrapper.ge(OperationLog::getCreatedAt, q.getStart().atStartOfDay());
        }
        if (q.getEnd() != null) {
            wrapper.lt(OperationLog::getCreatedAt, q.getEnd().plusDays(1).atStartOfDay());
        }
        return wrapper;
    }
}
