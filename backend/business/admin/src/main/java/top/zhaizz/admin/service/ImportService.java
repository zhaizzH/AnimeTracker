package top.zhaizz.admin.service;

import top.zhaizz.common.result.PageResult;
import top.zhaizz.pojo.dto.imprt.ImportRecordQueryDTO;
import top.zhaizz.pojo.dto.imprt.ImportRunDTO;
import top.zhaizz.pojo.vo.imprt.ImportRecordVO;
import top.zhaizz.pojo.vo.imprt.ImportStatusVO;

public interface ImportService {

    void runImport(String authorization, ImportRunDTO request);

    ImportStatusVO getImportStatus();

    PageResult<ImportRecordVO> getImportRecords(ImportRecordQueryDTO request);
}
