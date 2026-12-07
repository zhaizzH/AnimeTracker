package top.zhaizz.log.task;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import top.zhaizz.log.mapper.OperationLogMapper;
import top.zhaizz.pojo.entity.OperationLog;

import java.time.LocalDateTime;

@Component
public class OperationLogCleanupTask {

    private static final Logger log = LoggerFactory.getLogger(OperationLogCleanupTask.class);

    private static final int RETENTION_DAYS = 90;

    private final OperationLogMapper operationLogMapper;

    public OperationLogCleanupTask(OperationLogMapper operationLogMapper) {
        this.operationLogMapper = operationLogMapper;
    }

    @Scheduled(cron = "0 30 3 * * ?")
    public void cleanup() {
        int deleted = operationLogMapper.delete(new LambdaQueryWrapper<top.zhaizz.pojo.entity.OperationLog>()
                .lt(OperationLog::getCreatedAt, LocalDateTime.now().minusDays(RETENTION_DAYS)));
        if (deleted > 0) {
            log.info("清理 operation_log {} 条", deleted);
        }
    }
}
