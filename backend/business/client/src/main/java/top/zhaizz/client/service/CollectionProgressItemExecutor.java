package top.zhaizz.client.service;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import top.zhaizz.client.mapper.CollectionMapper;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.pojo.entity.UserCollection;
import top.zhaizz.pojo.vo.collection.CollectionProgressItemVO;

import java.time.LocalDateTime;

@Service
public class CollectionProgressItemExecutor {

    private final CollectionMapper collectionMapper;

    public CollectionProgressItemExecutor(final CollectionMapper collectionMapper) {
        this.collectionMapper = collectionMapper;
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void update(Long userId, CollectionProgressItemVO item) {
        int affected = collectionMapper.update(null,
                Wrappers.<UserCollection>lambdaUpdate()
                        .eq(UserCollection::getUserId, userId)
                        .eq(UserCollection::getSubjectId, item.getSubjectId())
                        .eq(UserCollection::getType, 3)
                        .eq(UserCollection::getEpStatus, item.getCurrentEpStatus())
                        .set(UserCollection::getEpStatus, item.getTargetEpStatus())
                        .set(UserCollection::getUpdatedAt, LocalDateTime.now()));
        if (affected != 1) {
            throw new BizException(ErrorType.CONFLICT, "收藏进度已发生变化");
        }
    }
}
