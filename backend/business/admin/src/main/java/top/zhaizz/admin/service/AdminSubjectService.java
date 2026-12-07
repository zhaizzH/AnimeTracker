package top.zhaizz.admin.service;

import top.zhaizz.pojo.dto.subject.SubjectCreateDTO;
import top.zhaizz.pojo.dto.subject.SubjectUpdateDTO;
import top.zhaizz.pojo.vo.subject.SubjectDetailVO;

public interface AdminSubjectService {

    SubjectDetailVO createSubject(SubjectCreateDTO request);

    SubjectDetailVO updateSubject(Long id, SubjectUpdateDTO request);

    void deleteSubject(Long id);
}
