from app.admin.ports import ModelConfigRepository, PromptRepository
from app.config import Settings, resolve_llm_provider

_TRUTHY_FIELDS = ("model", "modelRoute")

class AdminConfigService:
    def __init__(self, model_configs: ModelConfigRepository, prompts: PromptRepository, settings: Settings):
        self._model_configs = model_configs
        self._prompts = prompts
        self._settings = settings

    def list_prompts(self) -> list[dict[str, str]]:
        return [{"promptKey": key, "promptContent": self._prompts.get(key)} for key in self._prompts.list_keys()]

    def get_prompt(self, key: str) -> dict[str, str]:
        self._ensure_prompt_key(key)
        return {"promptKey": key, "promptContent": self._prompts.get(key)}

    def update_prompt(self, key: str, content: str) -> dict[str, str]:
        self._ensure_prompt_key(key)
        self._prompts.set(key, content)
        return {"promptKey": key, "promptContent": self._prompts.get(key)}

    def reset_prompt(self, key: str) -> dict[str, str]:
        self._ensure_prompt_key(key)
        content = self._prompts.reset(key)
        return {"promptKey": key, "promptContent": content}

    def _defaults(self) -> dict:
        resolved = resolve_llm_provider(self._settings)
        return {
            "model": resolved.model,
            "modelRoute": resolved.route_model,
            "temperature": self._settings.llm_temperature,
            "maxTokens": self._settings.llm_max_tokens,
            "reasoningEffort": resolved.reasoning_effort,
        }

    def get_effective_config(self) -> dict:
        runtime = self._model_configs.get() or {}
        defaults = self._defaults()
        effective: dict = {}
        sources: dict = {}
        for field, default in defaults.items():
            has_override = bool(runtime.get(field)) if field in _TRUTHY_FIELDS else field in runtime and runtime[field] is not None
            if has_override:
                effective[field], sources[field] = runtime[field], "override"
            else:
                effective[field], sources[field] = default, "default"
        return {**effective, "_sources": sources}

    def get_model_config(self) -> dict:
        return self._model_configs.get() or {}

    def update_model_config(self, config: dict) -> dict:
        if not config:
            return self.get_effective_config()

        temperature = config.get("temperature")
        if temperature is not None and not 0 <= temperature <= 2:
            raise ValueError("temperature 需在 0~2 之间")
        max_tokens = config.get("maxTokens")
        if max_tokens is not None and max_tokens <= 0:
            raise ValueError("maxTokens 需为正整数")

        self._model_configs.set(config)
        return self.get_effective_config()

    def _ensure_prompt_key(self, key: str) -> None:
        if key not in self._prompts.list_keys():
            raise KeyError(key)
