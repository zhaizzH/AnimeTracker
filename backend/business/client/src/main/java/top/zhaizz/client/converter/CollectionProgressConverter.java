package top.zhaizz.client.converter;

import top.zhaizz.pojo.vo.collection.CollectionProgressFailureVO;
import top.zhaizz.pojo.vo.collection.CollectionProgressItemVO;
import top.zhaizz.pojo.vo.collection.CollectionProgressPreviewVO;
import top.zhaizz.pojo.vo.collection.CollectionProgressState;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.List;

public final class CollectionProgressConverter {

    private CollectionProgressConverter() {
    }

    public static CollectionProgressFailureVO toFailure(CollectionProgressItemVO item, String reason) {
        return CollectionProgressFailureVO.builder()
                .subjectId(item.getSubjectId()).subjectName(item.getSubjectName())
                .currentEpStatus(item.getCurrentEpStatus()).targetEpStatus(item.getTargetEpStatus())
                .reason(reason).build();
    }

    public static CollectionProgressPreviewVO toPreviewVO(CollectionProgressState state, String previewId,
                                                          List<CollectionProgressItemVO> items,
                                                          LocalDate weekStart, LocalDate cutoffDate,
                                                          OffsetDateTime expiresAt) {
        return CollectionProgressPreviewVO.builder().previewId(previewId).state(state)
                .expiresAt(expiresAt).weekStart(weekStart).cutoffDate(cutoffDate).items(items).build();
    }
}
