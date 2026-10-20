from kitchen.models.router import ModelConfig, ModelRouter
from langchain_core.messages import AIMessage


class _StubClient:
    def __init__(self, content):
        self.content = content

    async def ainvoke(self, messages):
        return AIMessage(content=self.content)


def test_no_openai_and_current_models_by_default():
    for agent, cfg in ModelRouter.DEFAULT_CONFIGS.items():
        assert cfg.provider == "anthropic", agent
        assert cfg.model in {"claude-sonnet-5-5", "claude-haiku-4-5-20251001"}, agent


def test_no_sampling_params_sent_to_5_5_models():
    # Opus/Sonnet 5.5 return HTTP 400 for non-default temperature.
    assert ModelConfig(provider="anthropic", model="claude-sonnet-5-5").temperature is None
    client = ModelRouter().get_client("maestro")
    assert client.temperature is None


async def test_call_returns_text_when_content_is_blocks(monkeypatch):
    monkeypatch.delenv("PIZZAFORGE_DRY_RUN", raising=False)
    router = ModelRouter()
    router.clients_cache["maestro"] = _StubClient(
        [{"type": "thinking", "thinking": ""}, {"type": "text", "text": '{"ok": true}'}]
    )
    assert await router.call("maestro", "sys", "hi") == '{"ok": true}'


async def test_call_passes_through_plain_string(monkeypatch):
    monkeypatch.delenv("PIZZAFORGE_DRY_RUN", raising=False)
    router = ModelRouter()
    router.clients_cache["prep"] = _StubClient("plain")
    assert await router.call("prep", "sys", "hi") == "plain"
