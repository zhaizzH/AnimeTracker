package top.zhaizz.client.archfixture;
import top.zhaizz.agent.service.AgentService;
import top.zhaizz.log.mapper.OperationLogMapper;
import top.zhaizz.infrastructure.storage.minio.MinioImageStorageGateway;

public class ForbiddenCapabilities {

    AgentService agent;

    OperationLogMapper mapper;

    MinioImageStorageGateway vendor;
}
