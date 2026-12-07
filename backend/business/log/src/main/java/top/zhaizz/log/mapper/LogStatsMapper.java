package top.zhaizz.log.mapper;

import com.baomidou.mybatisplus.core.conditions.Wrapper;
import com.baomidou.mybatisplus.core.toolkit.Constants;
import org.apache.ibatis.annotations.Param;
import top.zhaizz.pojo.entity.OperationLog;
import top.zhaizz.pojo.vo.log.OperationLogStatsVO;

public interface LogStatsMapper {

    OperationLogStatsVO selectStats(@Param(Constants.WRAPPER) Wrapper<OperationLog> query);
}
