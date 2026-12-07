package top.zhaizz.client.service;

import top.zhaizz.pojo.dto.evidence.EvidenceEntityBatchRequestDTO;
import top.zhaizz.pojo.vo.evidence.EvidenceCandidateVO;

import java.util.List;

public interface EvidenceService {

    List<EvidenceCandidateVO> batchEvidence(List<Long> subjectIds);

    List<EvidenceCandidateVO> resolveEvidence(EvidenceEntityBatchRequestDTO request);
}
