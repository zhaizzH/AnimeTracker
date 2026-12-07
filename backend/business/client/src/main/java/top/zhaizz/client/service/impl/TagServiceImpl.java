package top.zhaizz.client.service.impl;

import org.springframework.stereotype.Service;
import top.zhaizz.client.converter.SubjectConverter;
import top.zhaizz.client.mapper.SubjectMapper;
import top.zhaizz.client.mapper.SubjectTagMapper;
import top.zhaizz.client.service.TagService;
import top.zhaizz.client.converter.SubjectVoConverter;
import top.zhaizz.common.result.PageResult;
import top.zhaizz.pojo.entity.Subject;
import top.zhaizz.pojo.vo.subject.SubjectListVO;
import top.zhaizz.pojo.vo.tag.TagVO;

import java.util.List;
import java.util.Objects;
import java.util.stream.Collectors;

@Service
public class TagServiceImpl implements TagService {

    private final SubjectTagMapper subjectTagMapper;

    private final SubjectMapper subjectMapper;

    public TagServiceImpl(final SubjectTagMapper subjectTagMapper, final SubjectMapper subjectMapper) {
        this.subjectTagMapper = subjectTagMapper;
        this.subjectMapper = subjectMapper;
    }

    @Override
    public List<TagVO> listTags() {
        return subjectTagMapper.selectTagCountList().stream()
                .map(SubjectVoConverter::toTagVO)
                .collect(Collectors.toList());
    }

    @Override
    public PageResult<SubjectListVO> listSubjectsByTag(String tagName, int page, int size) {
        List<Long> subjectIds = subjectMapper.findSubjectIdsByTag(tagName);

        if (subjectIds.isEmpty()) {
            return PageResult.of(List.of(), 0, page, size);
        }

        int total = subjectIds.size();
        int startIndex = (page - 1) * size;
        int endIndex = Math.min(startIndex + size, total);

        List<Long> pageIds;
        if (startIndex >= total) {
            pageIds = List.of();
        } else {
            pageIds = subjectIds.subList(startIndex, endIndex);
        }

        List<Subject> subjects = subjectMapper.selectBatchIds(pageIds);
        List<Subject> sorted = pageIds.stream()
                .map(id -> subjects.stream().filter(s -> s.getId().equals(id)).findFirst().orElse(null))
                .filter(Objects::nonNull)
                .toList();

        return PageResult.of(
                sorted.stream()
                        .map(SubjectConverter::toSubjectListVO)
                        .collect(Collectors.toList()),
                total,
                page,
                size
        );
    }
}
