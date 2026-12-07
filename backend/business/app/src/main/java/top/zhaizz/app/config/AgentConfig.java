package top.zhaizz.app.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.MDC;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.web.client.RestTemplate;
import top.zhaizz.agent.gateway.HttpImportAgentGateway;
import top.zhaizz.agent.gateway.ImportAgentGateway;
import top.zhaizz.agent.service.AgentService;
import top.zhaizz.agent.service.impl.AgentServiceImpl;
import top.zhaizz.agent.constant.TraceConstants;

import java.time.Duration;

@Configuration
@EnableConfigurationProperties(AgentProperties.class)
public class AgentConfig {

    @Bean
    public RestTemplate restTemplate(RestTemplateBuilder builder, AgentProperties agentProperties) {
        return builder
                .setConnectTimeout(Duration.ofMillis(agentProperties.getConnectTimeout()))
                .setReadTimeout(Duration.ofMillis(agentProperties.getReadTimeout()))

                .additionalInterceptors(traceForwardingInterceptor())
                .build();
    }

    @Bean
    public AgentService agentService(RestTemplate restTemplate, AgentProperties agentProperties,
                                    ObjectMapper objectMapper) {
        return new AgentServiceImpl(restTemplate, objectMapper, agentProperties.getBaseUrl(),
                agentProperties.getConnectTimeout());
    }

    @Bean
    public ImportAgentGateway importAgentGateway(RestTemplate restTemplate, AgentProperties agentProperties) {
        return new HttpImportAgentGateway(restTemplate, agentProperties.getBaseUrl());
    }

    @Bean
    public ClientHttpRequestInterceptor traceForwardingInterceptor() {
        return (request, body, execution) -> {
            String traceId = MDC.get(TraceConstants.MDC_TRACE_ID);
            if (traceId != null) {
                request.getHeaders().set(TraceConstants.HEADER_X_REQUEST_ID, traceId);
            }
            return execution.execute(request, body);
        };
    }
}
