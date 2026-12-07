package top.zhaizz.client.service;

import top.zhaizz.common.result.PageResult;
import top.zhaizz.pojo.dto.collection.CollectionQueryDTO;
import top.zhaizz.pojo.dto.collection.CollectionUpdateDTO;
import top.zhaizz.pojo.dto.subject.ScheduleQueryDTO;
import top.zhaizz.pojo.vo.collection.UserCollectionVO;
import top.zhaizz.pojo.vo.collection.WishlistAddResultVO;

import java.util.Map;

public interface CollectionService {

    PageResult<UserCollectionVO> listCollections(Long userId, CollectionQueryDTO request);

    Map<Integer, Long> listCounts(Long userId);

    WishlistAddResultVO addToWishlistIfAbsent(Long userId, Long subjectId);

    UserCollectionVO getCollection(Long userId, Long subjectId);

    void saveOrUpdate(Long userId, Long subjectId, CollectionUpdateDTO request);

    void deleteCollection(Long userId, Long subjectId);

    void updateEpStatus(Long userId, Long subjectId, Integer epStatus);

    PageResult<UserCollectionVO> listSchedule(Long userId, ScheduleQueryDTO request);
}
