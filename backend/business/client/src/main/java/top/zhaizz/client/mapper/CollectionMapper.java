package top.zhaizz.client.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.apache.ibatis.annotations.Param;
import top.zhaizz.client.model.CollectionProgressCandidate;
import top.zhaizz.pojo.entity.UserCollection;
import top.zhaizz.pojo.vo.collection.UserCollectionSubjectVO;

import java.time.LocalDate;
import java.util.List;

public interface CollectionMapper extends BaseMapper<UserCollection> {

    List<CollectionProgressCandidate> selectProgressCandidates(
            @Param("userId") Long userId,
            @Param("weekStart") LocalDate weekStart,
            @Param("cutoffDate") LocalDate cutoffDate
    );

    Page<UserCollectionSubjectVO> selectCollectionPage(
            Page<?> page,
            @Param("userId") Long userId,
            @Param("type") Integer type
    );

    Page<UserCollectionSubjectVO> selectSchedulePage(
            Page<?> page,
            @Param("userId") Long userId,
            @Param("startDate") LocalDate startDate,
            @Param("endDate") LocalDate endDate,
            @Param("weekday") Integer weekday
    );

    List<Long> findCollectedSubjectIds(
            @Param("userId") Long userId,
            @Param("subjectIds") List<Long> subjectIds
    );
}
