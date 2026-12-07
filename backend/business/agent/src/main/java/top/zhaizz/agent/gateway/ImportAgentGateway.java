package top.zhaizz.agent.gateway;

import top.zhaizz.pojo.dto.imprt.ImportRunDTO;

public interface ImportAgentGateway {

    void runImport(String authorization, ImportRunDTO request);
}
