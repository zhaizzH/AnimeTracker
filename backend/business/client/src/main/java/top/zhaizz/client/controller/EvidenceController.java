package top.zhaizz.client.controller;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import top.zhaizz.client.service.EvidenceService;
import top.zhaizz.common.result.Result;
import top.zhaizz.pojo.dto.evidence.EvidenceBatchRequestDTO;
import top.zhaizz.pojo.dto.evidence.EvidenceEntityBatchRequestDTO;
import top.zhaizz.pojo.vo.evidence.EvidenceCandidateVO;

import java.util.List;

@RestController
@RequestMapping("/api/client/evidence")
public class EvidenceController {

    private final EvidenceService evidenceService;

    public EvidenceController(final EvidenceService evidenceService) {
        this.evidenceService = evidenceService;
    }

    @PostMapping("/batch")
    public Result<List<EvidenceCandidateVO>> batchEvidence(
            @Valid @RequestBody EvidenceBatchRequestDTO request) {
        return Result.success(evidenceService.batchEvidence(request.getSubjectIds()));
    }

    @PostMapping("/resolve")
    public Result<List<EvidenceCandidateVO>> resolveEvidence(
            @Valid @RequestBody EvidenceEntityBatchRequestDTO request) {
        return Result.success(evidenceService.resolveEvidence(request));
    }
}
