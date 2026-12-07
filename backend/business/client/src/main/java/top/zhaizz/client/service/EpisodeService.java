package top.zhaizz.client.service;

import top.zhaizz.pojo.vo.subject.EpisodeVO;

import java.util.List;

public interface EpisodeService {

    List<EpisodeVO> getEpisodesBySubjectId(Long subjectId);
}
