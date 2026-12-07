package top.zhaizz.agent.controller;

import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.agent.service.AgentService;
import top.zhaizz.common.result.Result;

import static top.zhaizz.agent.constant.AgentApiPaths.*;

import java.io.IOException;
import java.util.Map;

@RestController
@RequestMapping("/api/client/agent")
public class ClientAgentController {

    private final AgentService agentService;

    public ClientAgentController(final AgentService agentService) {
        this.agentService = agentService;
    }

    @GetMapping("/health")
    public Result<?> health(@RequestHeader("Authorization") String auth) {
        return agentService.exchange(CLIENT_HEALTH, HttpMethod.GET, auth, null);
    }

    @PostMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public void stream(@RequestHeader("Authorization") String auth, @RequestBody Map<String, Object> body, HttpServletResponse response) throws IOException {
        AgentSseResponseWriter.forward(
                lines -> agentService.stream(CLIENT_STREAM, HttpMethod.POST, auth, body, lines), response);
    }

    @GetMapping(value = "/runs/{runId}/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public void runStream(@PathVariable String runId,
                          @RequestParam(defaultValue = "0") int after,
                          @RequestHeader("Authorization") String auth,
                          HttpServletResponse response) throws IOException {
        AgentSseResponseWriter.forward(
                lines -> agentService.streamGet(CLIENT_RUNS + "/" + runId + "/stream", "after=" + after, auth, lines),
                response);
    }

    @GetMapping("/sessions/{sessionId}/run")
    public Result<?> sessionRun(@PathVariable String sessionId,
                                @RequestHeader("Authorization") String auth) {
        return agentService.exchange(CLIENT_SESSIONS + "/" + sessionId + "/run", HttpMethod.GET, auth, null);
    }

    @PostMapping("/runs/{runId}/stop")
    public Result<?> stopRun(@PathVariable String runId,
                             @RequestHeader("Authorization") String auth) {
        return agentService.exchange(CLIENT_RUNS + "/" + runId + "/stop", HttpMethod.POST, auth, null);
    }

    @GetMapping("/sessions")
    public Result<?> listSessions(@RequestHeader("Authorization") String auth) {
        return agentService.exchange(CLIENT_SESSIONS, HttpMethod.GET, auth, null);
    }

    @PostMapping("/sessions")
    public Result<?> createSession(@RequestHeader("Authorization") String auth, @RequestBody(required = false) Map<String, Object> body) {
        return agentService.exchange(CLIENT_SESSIONS, HttpMethod.POST, auth, body != null ? body : Map.of());
    }

    @GetMapping("/sessions/{sessionId}/history")
    public Result<?> getHistory(@PathVariable String sessionId, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(CLIENT_SESSIONS + "/" + sessionId + "/history", HttpMethod.GET, auth, null);
    }

    @PostMapping("/sessions/{sessionId}/remove")
    public Result<?> deleteSession(@PathVariable String sessionId, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(CLIENT_SESSIONS + "/" + sessionId, HttpMethod.POST, auth, null);
    }
}
