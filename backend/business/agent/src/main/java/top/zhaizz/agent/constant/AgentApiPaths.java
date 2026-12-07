package top.zhaizz.agent.constant;

public final class AgentApiPaths {

    private AgentApiPaths() {
    }

    public static final String ADMIN_PROMPTS = "/api/admin/agent/prompts";

    public static final String ADMIN_CONFIG = "/api/admin/agent/config";

    public static final String ADMIN_CHAT_STREAM = "/api/admin/agent/chat/stream";

    public static final String ADMIN_CHAT_SESSIONS = "/api/admin/agent/chat/sessions";

    public static final String ADMIN_IMPORT_RUN = "/api/admin/agent/import/run";

    public static final String CLIENT_HEALTH = "/api/client/agent/health";

    public static final String CLIENT_STREAM = "/api/client/agent/stream";

    public static final String CLIENT_SESSIONS = "/api/client/agent/sessions";

    public static final String CLIENT_RUNS = "/api/client/agent/runs";

    public static final String ADMIN_RUNS = "/api/admin/agent/chat/runs";
}
