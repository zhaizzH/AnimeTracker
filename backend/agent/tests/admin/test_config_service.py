
from __future__ import annotations

from app.admin.config_service import AdminConfigService
from app.config import Settings

class StubRepo:

    def __init__(self, initial: dict | None = None) -> None:
        self._data = dict(initial or {})
        self.set_calls: list[dict] = []

    def get(self) -> dict | None:
        return self._data or None

    def set(self, config: dict) -> None:
        self.set_calls.append(dict(config))
        self._data = dict(config)

class StubPrompts:
    def list_keys(self) -> tuple[str, ...]:
        return ()

    def get(self, key: str, fallback_path: str | None = None) -> str:
        return ""

    def set(self, key: str, content: str) -> None:
        pass

    def reset(self, key: str) -> str:
        return ""

def _settings(**overrides) -> Settings:
    base = dict(
        llm_provider="deepseek",
        deepseek_api_key="k",
        deepseek_model="MODEL-A",
        deepseek_model_route="ROUTE-A",
        llm_temperature=0.3,
        llm_max_tokens=4096,
        llm_reasoning_effort="high",
    )
    base.update(overrides)
    return Settings(_env_file=None, **base)

def _service(runtime: dict | None = None, **settings_overrides):
    repo = StubRepo(runtime)
    return AdminConfigService(repo, StubPrompts(), _settings(**settings_overrides)), repo

class TestEffectiveConfig:
    def test_empty_redis_reports_env_defaults(self):
        service, _ = _service()
        view = service.get_effective_config()

        assert view["model"] == "MODEL-A"
        assert view["modelRoute"] == "ROUTE-A"
        assert view["temperature"] == 0.3
        assert view["maxTokens"] == 4096
        assert view["reasoningEffort"] == "high"
        assert "thinkingBudget" not in view
        assert set(view["_sources"].values()) == {"default"}

    def test_partial_override_marks_only_that_field(self):
        service, _ = _service({"temperature": 0.9})
        view = service.get_effective_config()

        assert view["temperature"] == 0.9
        assert view["_sources"]["temperature"] == "override"
        assert view["model"] == "MODEL-A"
        assert view["_sources"]["model"] == "default"

    def test_zero_temperature_is_an_override_not_fallback(self):
        service, _ = _service({"temperature": 0.0})
        view = service.get_effective_config()

        assert view["temperature"] == 0.0
        assert view["_sources"]["temperature"] == "override"

    def test_blank_model_falls_back_like_the_factory(self):
        service, _ = _service({"model": ""})
        view = service.get_effective_config()

        assert view["model"] == "MODEL-A"
        assert view["_sources"]["model"] == "default"

    def test_reflects_changed_settings(self):
        service, _ = _service(llm_temperature=1.25, llm_max_tokens=999)
        view = service.get_effective_config()

        assert view["temperature"] == 1.25
        assert view["maxTokens"] == 999

class TestUpdateConfig:
    def test_sparse_update_does_not_persist_defaults(self):
        service, repo = _service()
        service.update_model_config({"model": "custom-x"})

        assert repo.set_calls == [{"model": "custom-x"}]
        view = service.get_effective_config()
        assert view["_sources"]["model"] == "override"
        assert view["_sources"]["temperature"] == "default"

    def test_clearing_a_field_removes_its_override(self):
        service, repo = _service({"model": "custom-x", "temperature": 0.9})
        service.update_model_config({"temperature": 0.9})

        assert repo.set_calls[-1] == {"temperature": 0.9}
        assert service.get_effective_config()["_sources"]["model"] == "default"

    def test_empty_body_is_a_noop(self):
        service, repo = _service({"model": "custom-x"})
        view = service.update_model_config({})

        assert repo.set_calls == []
        assert view["model"] == "custom-x"
        assert view["_sources"]["model"] == "override"

    def test_clearing_field_by_field_does_eventually_remove_all_overrides(self):
        service, repo = _service({"model": "custom-x", "maxTokens": 512})
        service.update_model_config({"maxTokens": 512})
        assert service.get_effective_config()["_sources"]["model"] == "default"

        service.update_model_config({})
        assert service.get_effective_config()["_sources"]["maxTokens"] == "override"

    def test_rejects_out_of_range_temperature(self):
        service, repo = _service()
        for bad in (-0.1, 2.1):
            try:
                service.update_model_config({"temperature": bad})
            except ValueError as exc:
                assert "temperature" in str(exc)
            else:
                raise AssertionError(f"temperature={bad} 应被拒绝")
        assert repo.set_calls == []

    def test_rejects_non_positive_max_tokens(self):
        service, repo = _service()
        try:
            service.update_model_config({"maxTokens": 0})
        except ValueError as exc:
            assert "maxTokens" in str(exc)
        else:
            raise AssertionError("maxTokens=0 应被拒绝")
        assert repo.set_calls == []

    def test_accepts_boundary_temperature(self):
        service, repo = _service()
        service.update_model_config({"temperature": 0})
        service.update_model_config({"temperature": 2})
        assert repo.set_calls == [{"temperature": 0}, {"temperature": 2}]
