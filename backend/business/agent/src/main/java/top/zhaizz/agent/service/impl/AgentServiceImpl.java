package top.zhaizz.agent.service.impl;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.HttpStatusCodeException;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestTemplate;
import top.zhaizz.agent.service.AgentService;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.agent.constant.TraceConstants;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.common.result.Result;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

public class AgentServiceImpl implements AgentService {

    private static final Logger log = LoggerFactory.getLogger(AgentServiceImpl.class);

    private final RestTemplate restTemplate;

    private final ObjectMapper objectMapper;

    private final String baseUrl;

    private final long connectTimeout;

    private volatile RestTemplate streamRestTemplate;

    public AgentServiceImpl(RestTemplate restTemplate, ObjectMapper objectMapper,
                            String baseUrl, long connectTimeout) {
        this.restTemplate = restTemplate;
        this.objectMapper = objectMapper;
        this.baseUrl = baseUrl;
        this.connectTimeout = connectTimeout;
    }

    @Override
    public Result<?> exchange(String path, HttpMethod method, String authorization, Object body) {
        ResponseEntity<String> response = forward(path, method, authorization, toJsonOrNull(body));
        return wrapResult(response.getBody());
    }

    @Override
    public void stream(String path, HttpMethod method, String authorization, Object body,
                       Consumer<String> lineConsumer) {
        forwardStream(path, method, authorization, toJsonOrNull(body), lineConsumer);
    }

    @Override
    public void streamGet(String path, String query, String authorization, Consumer<String> lineConsumer) {
        String target = (query == null || query.isBlank()) ? path : path + "?" + query;
        forwardStream(target, HttpMethod.GET, authorization, null, lineConsumer);
    }

    private String toJsonOrNull(Object value) {
        if (value == null) {
            return null;
        }
        try {
            return objectMapper.writeValueAsString(value);
        } catch (JsonProcessingException e) {
            log.error("请求数据序列化失败", e);
            throw new BizException(ErrorType.INTERNAL_ERROR, "请求数据序列化失败");
        }
    }

    private String agentUrl(String path) {
        return baseUrl + path;
    }

    private RestTemplate getStreamRestTemplate() {
        if (streamRestTemplate == null) {
            synchronized (this) {
                if (streamRestTemplate == null) {
                    SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
                    factory.setConnectTimeout((int) connectTimeout);
                    factory.setReadTimeout(0);
                    streamRestTemplate = new RestTemplate(factory);
                }
            }
        }
        return streamRestTemplate;
    }

    private ResponseEntity<String> forward(String path, HttpMethod method,
                                           String authorization, String body) {
        String url = agentUrl(path);
        HttpHeaders headers = new HttpHeaders();
        if (authorization != null && !authorization.isEmpty()) {
            headers.set(HttpHeaders.AUTHORIZATION, authorization);
        }
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setAccept(Collections.singletonList(MediaType.APPLICATION_JSON));

        HttpEntity<String> entity = new HttpEntity<>(body, headers);
        try {
            return restTemplate.exchange(url, method, entity, String.class);
        } catch (HttpStatusCodeException e) {
            log.warn("Agent 请求失败: {} {} -> status={}", method, url, e.getStatusCode().value());
            throw mapUpstreamError(e);
        } catch (ResourceAccessException e) {
            log.error("Agent 服务连接失败: {}", url, e);
            throw new BizException(ErrorType.SERVICE_UNAVAILABLE, "AI 服务暂不可用");
        }
    }

    private void forwardStream(String path, HttpMethod method, String authorization, String body,
                               Consumer<String> lineConsumer) {
        String url = agentUrl(path);
        HttpHeaders headers = new HttpHeaders();
        if (authorization != null && !authorization.isEmpty()) {
            headers.set(HttpHeaders.AUTHORIZATION, authorization);
        }

        if (!HttpMethod.GET.equals(method)) {
            headers.setContentType(MediaType.APPLICATION_JSON);
        }
        headers.setAccept(Collections.singletonList(MediaType.TEXT_EVENT_STREAM));
        String traceId = MDC.get(TraceConstants.MDC_TRACE_ID);
        if (traceId != null) {
            headers.set(TraceConstants.HEADER_X_REQUEST_ID, traceId);
        }

        try {
            getStreamRestTemplate().execute(url, method, request -> {
                request.getHeaders().addAll(headers);
                if (body != null && !HttpMethod.GET.equals(method)) {
                    request.getBody().write(body.getBytes(StandardCharsets.UTF_8));
                }
            }, response -> {
                try (BufferedReader br = new BufferedReader(
                        new InputStreamReader(response.getBody(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) {
                        lineConsumer.accept(line);
                    }
                }
                return null;
            });
        } catch (HttpStatusCodeException e) {
            log.warn("Agent 流式请求失败: {} {} -> status={}", method, url, e.getStatusCode().value());
            throw mapUpstreamError(e);
        } catch (ResourceAccessException e) {
            log.error("Agent 流式连接失败: {}", url, e);
            throw new BizException(ErrorType.SERVICE_UNAVAILABLE, "AI 服务暂不可用");
        }
    }

    private BizException mapUpstreamError(HttpStatusCodeException e) {
        if (e.getStatusCode().is5xxServerError()) {
            return new BizException(ErrorType.SERVICE_UNAVAILABLE);
        }
        if (e.getStatusCode().value() == ErrorType.CONFLICT.getCode()) {
            return new BizException(ErrorType.CONFLICT, "同一会话已有正在生成的回答", conflictDetail(e));
        }
        return new BizException(mapUpstream4xx(e.getStatusCode().value()));
    }

    private Object conflictDetail(HttpStatusCodeException e) {
        String body = e.getResponseBodyAsString();
        if (body == null || body.isBlank()) {
            return null;
        }
        try {
            Map<?, ?> payload = objectMapper.readValue(body, Map.class);
            if (payload == null) {
                return null;
            }
            Object detail = payload.get("detail");
            return detail instanceof Map<?, ?> ? detail : null;
        } catch (JsonProcessingException | IllegalArgumentException parseFailure) {
            log.warn("Agent 409 响应未携带可解析的 detail: {}", parseFailure.getMessage());
            return null;
        }
    }

    private ErrorType mapUpstream4xx(int status) {
        return switch (status) {
            case 401 -> ErrorType.UNAUTHORIZED;
            case 403 -> ErrorType.FORBIDDEN;
            case 404 -> ErrorType.NOT_FOUND;
            case 429 -> ErrorType.TOO_MANY_REQUESTS;
            default -> ErrorType.BAD_REQUEST;
        };
    }

    private Result<?> wrapResult(String agentBody) {
        if (agentBody == null || agentBody.isBlank()) {
            return Result.success();
        }
        try {
            if (agentBody.trim().startsWith("[")) {
                List<?> list = objectMapper.readValue(agentBody, List.class);
                return Result.success(list);
            }
            Map<?, ?> map = objectMapper.readValue(agentBody, Map.class);
            return Result.success(map);
        } catch (JsonProcessingException e) {
            log.warn("Agent 响应解析失败，返回原始内容: {}", e.getMessage());
            return Result.success(agentBody);
        }
    }
}
