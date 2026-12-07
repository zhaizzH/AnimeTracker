package top.zhaizz.client.service;

import top.zhaizz.common.result.PageResult;
import top.zhaizz.pojo.dto.subject.ScheduleQueryDTO;
import top.zhaizz.pojo.dto.subject.SeasonQueryDTO;
import top.zhaizz.pojo.dto.subject.SubjectListQueryDTO;
import top.zhaizz.pojo.dto.subject.SubjectSearchQueryDTO;
import top.zhaizz.pojo.vo.subject.SubjectDetailVO;
import top.zhaizz.pojo.vo.subject.SubjectBatchResultVO;
import top.zhaizz.pojo.vo.subject.SubjectListVO;
import top.zhaizz.pojo.dto.subject.LexicalSearchRequestDTO;
import top.zhaizz.pojo.vo.subject.LexicalSearchResultVO;

import java.util.List;

public interface ClientSubjectService {

    PageResult<SubjectListVO> listSubjects(SubjectListQueryDTO request);

    SubjectDetailVO getSubjectDetail(Long id);

    PageResult<SubjectListVO> searchSubjects(SubjectSearchQueryDTO request);

    LexicalSearchResultVO lexicalSearch(LexicalSearchRequestDTO request);

    PageResult<SubjectListVO> listBySeason(SeasonQueryDTO request);

    PageResult<SubjectListVO> listSchedule(ScheduleQueryDTO request);

    SubjectBatchResultVO batch(List<Long> subjectIds, boolean excludeCollected, Long userId);

    List<Integer> listYears();
}
