package top.zhaizz.client.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.apache.ibatis.annotations.Param;
import top.zhaizz.pojo.entity.Subject;
import top.zhaizz.client.model.LexicalSearchRow;
import top.zhaizz.client.model.SearchIndexReleaseRow;

import java.math.BigDecimal;
import java.util.List;

public interface SubjectMapper extends BaseMapper<Subject> {

    IPage<Subject> searchWithFilters(
            Page<?> page,
            @Param("keyword") String keyword,
            @Param("tagList") List<String> tagList,
            @Param("scoreMin") BigDecimal scoreMin,
            @Param("scoreMax") BigDecimal scoreMax,
            @Param("year") Integer year,
            @Param("weekday") Integer weekday,
            @Param("sortField") String sortField,
            @Param("order") String order);

    List<Long> findSubjectIdsByTag(@Param("tagName") String tagName);

    List<Integer> selectYears();

    SearchIndexReleaseRow selectActiveSearchIndexRelease();

    List<LexicalSearchRow> lexicalSearch(
            @Param("query") String query,
            @Param("tags") List<String> tags,
            @Param("scoreMin") BigDecimal scoreMin,
            @Param("scoreMax") BigDecimal scoreMax,
            @Param("year") Integer year,
            @Param("weekday") Integer weekday,
            @Param("subjectIds") List<Long> subjectIds,
            @Param("indexVersion") String indexVersion,
            @Param("limit") int limit);
}
