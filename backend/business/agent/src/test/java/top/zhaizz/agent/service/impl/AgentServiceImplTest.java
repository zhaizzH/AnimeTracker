package top.zhaizz.agent.service.impl;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestTemplate;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.common.exception.BizException;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;

class AgentServiceImplTest {

    private final AtomicReference<String> seenMethod = new AtomicReference<>();

    private final AtomicReference<String> seenQuery = new AtomicReference<>();

    private final AtomicReference<String> seenBody = new AtomicReference<>();

    private final AtomicReference<String> seenContentType = new AtomicReference<>();

    private HttpServer server;

    @AfterEach
    void stopServer() {
        if (server != null) {
            server.stop(0);
        }
    }

    private HttpServer startServer(String path, int status, String contentType, String payload) throws IOException {
        server = HttpServer.create(new InetSocketAddress(0), 0);
        server.createContext(path, exchange -> {
            seenMethod.set(exchange.getRequestMethod());
            seenQuery.set(exchange.getRequestURI().getRawQuery());
            seenBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
            seenContentType.set(exchange.getRequestHeaders().getFirst("Content-Type"));
            byte[] bytes = payload.getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", contentType);
            exchange.sendResponseHeaders(status, bytes.length == 0 ? -1 : bytes.length);
            try (OutputStream output = exchange.getResponseBody()) {
                output.write(bytes);
            }
        });
        server.start();
        return server;
    }

    private AgentServiceImpl service(RestTemplate restTemplate) {
        return new AgentServiceImpl(restTemplate, new ObjectMapper(),
                "http://localhost:" + server.getAddress().getPort(), 1000);
    }

    private Object activeRunId(BizException error) {
        assertThat(error.getData()).isInstanceOf(Map.class);
        @SuppressWarnings("unchecked")
        Map<String, Object> detail = (Map<String, Object>) error.getData();
        return detail.get("active_run_id");
    }

    @Test
    void streamGetSendsQueryWithoutBody() throws Exception {
        startServer("/api/client/agent/runs/r1/stream", 200,
                MediaType.TEXT_EVENT_STREAM_VALUE, "data: {\"type\":\"answer\"}\n\n");
        AgentServiceImpl service = service(new RestTemplate());
        List<String> lines = new ArrayList<>();

        service.streamGet("/api/client/agent/runs/r1/stream", "after=3", "Bearer token", lines::add);

        assertThat(seenMethod.get()).isEqualTo("GET");
        assertThat(seenQuery.get()).isEqualTo("after=3");
        assertThat(seenBody.get()).isEmpty();
        assertThat(seenContentType.get()).isNull();
        assertThat(lines).contains("data: {\"type\":\"answer\"}");
    }

    @Test
    void streamGetConflictExposesActiveRunId() throws Exception {
        startServer("/api/client/agent/runs/r1/stream", 409, MediaType.APPLICATION_JSON_VALUE,
                "{\"detail\":{\"active_run_id\":\"abc\",\"status\":\"running\",\"capabilities\":[\"interrupt\"]}}");
        AgentServiceImpl service = service(new RestTemplate());

        Throwable thrown = catchThrowable(
                () -> service.streamGet("/api/client/agent/runs/r1/stream", "after=0", "Bearer token", line -> { }));

        assertThat(thrown).isInstanceOf(BizException.class);
        BizException error = (BizException) thrown;
        assertThat(error.getCode()).isEqualTo(409);
        assertThat(activeRunId(error)).isEqualTo("abc");
    }

    @Test
    void exchangeConflictExposesDetailWithoutLeakingRawBody() {
        RestTemplate restTemplate = new RestTemplate();
        MockRestServiceServer mock = MockRestServiceServer.bindTo(restTemplate).build();
        mock.expect(requestTo("http://agent/api/client/agent/stream"))
                .andRespond(withStatus(HttpStatus.CONFLICT).contentType(MediaType.APPLICATION_JSON)
                        .body("{\"detail\":{\"active_run_id\":\"abc\",\"status\":\"running\"}}"));
        AgentServiceImpl service = new AgentServiceImpl(restTemplate, new ObjectMapper(), "http://agent", 1000);

        Throwable thrown = catchThrowable(
                () -> service.exchange("/api/client/agent/stream", HttpMethod.POST, "Bearer token", Map.of()));

        assertThat(thrown).isInstanceOf(BizException.class);
        BizException error = (BizException) thrown;
        assertThat(error.getCode()).isEqualTo(ErrorType.CONFLICT.getCode());
        assertThat(activeRunId(error)).isEqualTo("abc");
        assertThat(error.getMessage()).doesNotContain("abc").doesNotContain("detail");
    }

    @Test
    void exchangeConflictWithoutDetailHasNoData() {
        RestTemplate restTemplate = new RestTemplate();
        MockRestServiceServer mock = MockRestServiceServer.bindTo(restTemplate).build();
        mock.expect(requestTo("http://agent/api/client/agent/stream"))
                .andRespond(withStatus(HttpStatus.CONFLICT).contentType(MediaType.TEXT_PLAIN).body("conflict"));
        AgentServiceImpl service = new AgentServiceImpl(restTemplate, new ObjectMapper(), "http://agent", 1000);

        Throwable thrown = catchThrowable(
                () -> service.exchange("/api/client/agent/stream", HttpMethod.POST, "Bearer token", Map.of()));

        assertThat(thrown).isInstanceOf(BizException.class);
        BizException error = (BizException) thrown;
        assertThat(error.getCode()).isEqualTo(409);
        assertThat(error.getData()).isNull();
    }

    @Test
    void exchangeConflictWithNullPayloadHasNoData() {
        RestTemplate restTemplate = new RestTemplate();
        MockRestServiceServer mock = MockRestServiceServer.bindTo(restTemplate).build();
        mock.expect(requestTo("http://agent/api/client/agent/stream"))
                .andRespond(withStatus(HttpStatus.CONFLICT).contentType(MediaType.APPLICATION_JSON).body("null"));
        AgentServiceImpl service = new AgentServiceImpl(restTemplate, new ObjectMapper(), "http://agent", 1000);

        Throwable thrown = catchThrowable(
                () -> service.exchange("/api/client/agent/stream", HttpMethod.POST, "Bearer token", Map.of()));

        assertThat(thrown).isInstanceOf(BizException.class);
        BizException error = (BizException) thrown;
        assertThat(error.getCode()).isEqualTo(409);
        assertThat(error.getData()).isNull();
    }

    @Test
    void exchangeNotFoundMappingIsUnchanged() {
        RestTemplate restTemplate = new RestTemplate();
        MockRestServiceServer mock = MockRestServiceServer.bindTo(restTemplate).build();
        mock.expect(requestTo("http://agent/api/client/agent/sessions/s1/run"))
                .andRespond(withStatus(HttpStatus.NOT_FOUND).contentType(MediaType.APPLICATION_JSON)
                        .body("{\"detail\":\"run 不存在或无权限\"}"));
        AgentServiceImpl service = new AgentServiceImpl(restTemplate, new ObjectMapper(), "http://agent", 1000);

        Throwable thrown = catchThrowable(
                () -> service.exchange("/api/client/agent/sessions/s1/run", HttpMethod.GET, "Bearer token", null));

        assertThat(thrown).isInstanceOf(BizException.class);
        BizException error = (BizException) thrown;
        assertThat(error.getCode()).isEqualTo(404);
        assertThat(error.getData()).isNull();
    }
}
