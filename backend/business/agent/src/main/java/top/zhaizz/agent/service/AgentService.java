package top.zhaizz.agent.service;

import org.springframework.http.HttpMethod;
import top.zhaizz.common.result.Result;

import java.util.function.Consumer;

public interface AgentService {

    Result<?> exchange(String path, HttpMethod method, String authorization, Object body);

    void stream(String path, HttpMethod method, String authorization, Object body, Consumer<String> lineConsumer);

    void streamGet(String path, String query, String authorization, Consumer<String> lineConsumer);
}
