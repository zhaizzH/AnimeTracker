package top.zhaizz.client.service;

import top.zhaizz.pojo.vo.collection.CollectionProgressExecutionVO;
import top.zhaizz.pojo.vo.collection.CollectionProgressPreviewVO;

public interface CollectionProgressService {

    CollectionProgressPreviewVO createPreview(Long userId);

    CollectionProgressExecutionVO executePreview(Long userId, String previewId);
}
