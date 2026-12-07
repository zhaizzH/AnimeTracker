package top.zhaizz.client.converter;

import org.junit.jupiter.api.Test;
import top.zhaizz.pojo.entity.UserCollection;
import top.zhaizz.pojo.vo.collection.UserCollectionSubjectVO;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.Arrays;
import java.util.List;
import static org.assertj.core.api.Assertions.*;

class CollectionConverterTest {

    @Test
    void handlesAbsentInputs() {
        assertThat(CollectionConverter.toUserCollectionVO(null)).isNull();
        assertThat(CollectionConverter.toSimpleVO(null)).isNull();
        assertThat(CollectionConverter.toUserCollectionVOList(null)).isEmpty();
        assertThat(CollectionConverter.toUserCollectionVOList(List.of())).isEmpty();
    }

    @Test
    void mapsCollectionAndNestedSubject() {
        UserCollectionSubjectVO row = new UserCollectionSubjectVO();
        row.setId(7L); row.setSubjectId(42L); row.setType(3); row.setRate(0); row.setEpStatus(5);
        row.setName("Original"); row.setNameCn("中文标题"); row.setImage("cover");
        row.setScore(new BigDecimal("8.5")); row.setEps(12); row.setAirDate(LocalDate.of(2026, 7, 1));
        row.setAirWeekday(3); row.setSubjectType(2);
        var result = CollectionConverter.toUserCollectionVO(row);
        assertThat(result).extracting("id", "subjectId", "type", "rate", "epStatus").containsExactly(7L, 42L, 3, 0, 5);
        assertThat(result.getSubject()).extracting("id", "name", "nameCn", "image", "score", "eps", "airDate", "airWeekday", "type")
                .containsExactly(42L, "Original", "中文标题", "cover", new BigDecimal("8.5"), 12, LocalDate.of(2026, 7, 1), 3, 2);
        result.getSubject().setName("修改");
        assertThat(row.getName()).isEqualTo("Original");
    }

    @Test
    void preservesOrderAndNullFields() {
        UserCollectionSubjectVO first = new UserCollectionSubjectVO(); first.setId(9L);
        UserCollectionSubjectVO last = new UserCollectionSubjectVO(); last.setId(2L);
        var result = CollectionConverter.toUserCollectionVOList(Arrays.asList(first, null, last));
        assertThat(result).hasSize(3);
        assertThat(result.get(0).getId()).isEqualTo(9L);
        assertThat(result.get(1)).isNull();
        assertThat(result.get(2).getId()).isEqualTo(2L);
        assertThat(result.get(0).getSubject()).isNotNull();
        assertThat(result.get(0).getSubject().getName()).isNull();
        assertThat(result.get(0).getRate()).isNull();
    }

    @Test
    void mapsSimpleCollectionWithoutSubject() {
        UserCollection source = new UserCollection();
        source.setId(7L); source.setSubjectId(42L); source.setType(3); source.setRate(8); source.setEpStatus(5);
        var result = CollectionConverter.toSimpleVO(source);
        assertThat(result).extracting("id", "subjectId", "type", "rate", "epStatus").containsExactly(7L, 42L, 3, 8, 5);
        assertThat(result.getSubject()).isNull();
    }
}
