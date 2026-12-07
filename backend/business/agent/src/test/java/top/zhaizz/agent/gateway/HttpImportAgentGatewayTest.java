package top.zhaizz.agent.gateway;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.http.*;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestTemplate;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.pojo.dto.imprt.ImportRunDTO;
import java.io.IOException;
import static org.assertj.core.api.Assertions.*;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.*;
import static org.springframework.test.web.client.response.MockRestResponseCreators.*;

@ExtendWith(OutputCaptureExtension.class)
class HttpImportAgentGatewayTest {

    private final RestTemplate rest = new RestTemplate();

    private final MockRestServiceServer server = MockRestServiceServer.bindTo(rest).build();

    private final HttpImportAgentGateway gateway = new HttpImportAgentGateway(rest, "http://agent");

    @Test
    void forwardsImportRequest() {
        ImportRunDTO request = request();
        request.setKey("2026-summer");
        request.setSince("2026-01-01");
        request.setWorkers(4);
        server.expect(requestTo("http://agent/api/admin/agent/import/run?mode=recent&key=2026-summer&since=2026-01-01&workers=4"))
                .andExpect(method(HttpMethod.POST)).andExpect(header("Authorization", "Bearer test"))
                .andExpect(content().string(""))
                .andRespond(withSuccess("{}", MediaType.APPLICATION_JSON));
        gateway.runImport("Bearer test", request);
        server.verify();
    }

    @Test
    void omitsAbsentOptions() {
        server.expect(requestTo("http://agent/api/admin/agent/import/run?mode=recent"))
                .andExpect(headerDoesNotExist("Authorization"))
                .andRespond(withSuccess());
        gateway.runImport(null, request());
        server.verify();
    }

    @ParameterizedTest
    @CsvSource({"409,409,已有导入任务运行中", "400,400,导入任务启动失败", "403,400,导入任务启动失败", "500,500,导入任务启动失败", "503,500,导入任务启动失败"})
    void classifiesErrorsWithoutLeakingBody(int status, int code, String message) {
        server.expect(anything()).andRespond(withStatus(HttpStatus.valueOf(status))
                .body("private-token-and-upstream-stack"));
        BizException error = catchThrowableOfType(() -> gateway.runImport(null, request()), BizException.class);
        assertThat(error.getCode()).isEqualTo(code);
        assertThat(error).hasMessage(message).hasNoCause();
        assertThat(error.getData()).isNull();
        server.verify();
    }

    @Test
    void classifiesConnectionFailure() {
        server.expect(anything()).andRespond(withException(new IOException("private-network-detail")));
        BizException error = catchThrowableOfType(() -> gateway.runImport(null, request()), BizException.class);
        assertThat(error.getCode()).isEqualTo(500);
        assertThat(error).hasMessage("Agent 导入服务连接失败").hasNoCause();
        server.verify();
    }

    @Test
    void logsNeverIncludeRequestOrNetworkDetails(CapturedOutput output) {
        ImportRunDTO request = request();
        request.setKey("private-input-key");
        request.setSince("private-input-since");
        server.expect(anything()).andRespond(withSuccess());
        gateway.runImport("Bearer private-credential", request);
        server.verify();
        server.reset();
        server.expect(anything()).andRespond(withException(new IOException("private-network-error")));
        assertThatThrownBy(() -> gateway.runImport("Bearer private-credential", request))
                .isInstanceOf(BizException.class);
        server.verify();
        assertThat(output.getAll()).contains("已触发导入任务", "Agent 导入服务连接失败")
                .doesNotContain("private-input", "private-credential", "private-network-error",
                        "http://agent", "java.io.IOException", "ResourceAccessException");
    }

    private static ImportRunDTO request() {
        ImportRunDTO request = new ImportRunDTO();
        request.setMode("recent");
        return request;
    }
}
