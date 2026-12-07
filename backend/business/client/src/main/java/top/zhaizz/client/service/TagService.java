package top.zhaizz.client.service;

import top.zhaizz.common.result.PageResult;
import top.zhaizz.pojo.vo.subject.SubjectListVO;
import top.zhaizz.pojo.vo.tag.TagVO;

import java.util.List;

public interface TagService {

    List<TagVO> listTags();

    PageResult<SubjectListVO> listSubjectsByTag(String tagName, int page, int size);
}
