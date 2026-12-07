package top.zhaizz.agent.controller;

import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import top.zhaizz.agent.service.AgentService;
import top.zhaizz.log.constant.OperationLogConstants;
import top.zhaizz.log.annotation.OperationLog;
import top.zhaizz.common.result.Result;

import static top.zhaizz.agent.constant.AgentApiPaths.*;

import java.io.IOException;
import java.util.Map;

@RestController
@RequestMapping("/api/admin/agent")
public class AdminAgentController {

    private final AgentService agentService;

    public AdminAgentController(final AgentService agentService) {
        this.agentService = agentService;
    }

    @GetMapping("/prompts")
    public Result<?> listPrompts(@RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_PROMPTS, HttpMethod.GET, auth, null);
    }

    @GetMapping("/prompts/{key}")
    public Result<?> getPrompt(@PathVariable String key, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_PROMPTS + "/" + key, HttpMethod.GET, auth, null);
    }

    @OperationLog(action = OperationLogConstants.ACTION_PROMPT_UPDATE, module = OperationLogConstants.MODULE_AGENT)
    @PostMapping("/prompts/{key}/update")
    public Result<?> updatePrompt(@PathVariable String key, @RequestBody Map<String, Object> body,
                                  @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_PROMPTS + "/" + key + "/update", HttpMethod.POST, auth, body);
    }

    @OperationLog(action = OperationLogConstants.ACTION_PROMPT_RESET, module = OperationLogConstants.MODULE_AGENT)
    @PostMapping("/prompts/{key}/reset")
    public Result<?> resetPrompt(@PathVariable String key, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_PROMPTS + "/" + key + "/reset", HttpMethod.POST, auth, null);
    }

    @GetMapping("/config")
    public Result<?> getConfig(@RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_CONFIG, HttpMethod.GET, auth, null);
    }

    @OperationLog(action = OperationLogConstants.ACTION_CONFIG_UPDATE, module = OperationLogConstants.MODULE_AGENT)
    @PostMapping("/config/update")
    public Result<?> updateConfig(@RequestBody Map<String, Object> body, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_CONFIG + "/update", HttpMethod.POST, auth, body);
    }

    @PostMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public void stream(@RequestHeader("Authorization") String auth, @RequestBody Map<String, Object> body, HttpServletResponse response) throws IOException {
        AgentSseResponseWriter.forward(
                lines -> agentService.stream(ADMIN_CHAT_STREAM, HttpMethod.POST, auth, body, lines), response);
    }

    @GetMapping(value = "/chat/runs/{runId}/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public void runStream(@PathVariable String runId,
                          @RequestParam(defaultValue = "0") int after,
                          @RequestHeader("Authorization") String auth,
                          HttpServletResponse response) throws IOException {
        AgentSseResponseWriter.forward(
                lines -> agentService.streamGet(ADMIN_RUNS + "/" + runId + "/stream", "after=" + after, auth, lines),
                response);
    }

    @GetMapping("/chat/sessions/{sessionId}/run")
    public Result<?> sessionRun(@PathVariable String sessionId,
                                @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_CHAT_SESSIONS + "/" + sessionId + "/run", HttpMethod.GET, auth, null);
    }

    @PostMapping("/chat/runs/{runId}/stop")
    public Result<?> stopRun(@PathVariable String runId,
                             @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_RUNS + "/" + runId + "/stop", HttpMethod.POST, auth, null);
    }

    @GetMapping("/chat/sessions")
    public Result<?> listSessions(@RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_CHAT_SESSIONS, HttpMethod.GET, auth, null);
    }

    @PostMapping("/chat/sessions")
    public Result<?> createSession(@RequestHeader("Authorization") String auth, @RequestBody(required = false) Map<String, Object> body) {
        return agentService.exchange(ADMIN_CHAT_SESSIONS, HttpMethod.POST, auth, body != null ? body : Map.of());
    }

    @GetMapping("/chat/sessions/{sessionId}/history")
    public Result<?> getHistory(@PathVariable String sessionId, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_CHAT_SESSIONS + "/" + sessionId + "/history", HttpMethod.GET, auth, null);
    }

    @PostMapping("/chat/sessions/{sessionId}/remove")
    public Result<?> deleteSession(@PathVariable String sessionId, @RequestHeader("Authorization") String auth) {
        return agentService.exchange(ADMIN_CHAT_SESSIONS + "/" + sessionId, HttpMethod.POST, auth, null);
    }
}
