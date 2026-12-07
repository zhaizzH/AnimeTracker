package top.zhaizz.pojo.dto.log;

import top.zhaizz.pojo.entity.OperationLog;
import top.zhaizz.pojo.vo.log.OperationLogStatsVO;
import java.util.List;

public record LogQueryResultDTO(List<OperationLog> records, long total, OperationLogStatsVO stats) {
}
