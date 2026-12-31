"""Shared pytest fixtures. No test may call a real LLM or touch the real .claude/ runtime dirs."""

import json

import pytest


class FakeRouter:
    """Drop-in for kitchen.models.ModelRouter: returns canned replies per agent, records calls."""

    def __init__(self, replies: dict | None = None):
        self.replies = replies or {}
        self.calls: list[tuple[str, str, str]] = []

    async def call(self, agent: str, system: str, user_message: str, dry_run: bool = False) -> str:
        self.calls.append((agent, system, user_message))
        reply = self.replies.get(agent, "")
        return reply if isinstance(reply, str) else json.dumps(reply)


@pytest.fixture
def fake_router():
    return FakeRouter


@pytest.fixture(autouse=True)
def _no_real_api_keys(monkeypatch):
    """Guarantee tests can't spend money: any real client gets a bogus key."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-not-a-real-key")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)


@pytest.fixture(autouse=True)
def _isolate_dao_dirs(monkeypatch, tmp_path):
    """Redirect every module-level inbox/alerts path to a temp dir (never write the real bus)."""
    inbox, alerts = tmp_path / "inbox", tmp_path / "alerts"
    inbox.mkdir()
    alerts.mkdir()
    import bridge.bridge as inbox_bridge
    from kitchen.agents import maestro_budget_negotiation as budget
    monkeypatch.setattr(inbox_bridge, "INBOX_DIR", inbox)
    monkeypatch.setattr(budget, "INBOX_DIR", inbox)
    monkeypatch.setattr(budget, "ALERTS_DIR", alerts)
    for var, value in (("DAO_INBOX_DIR", inbox), ("DAO_ALERTS_DIR", alerts)):
        monkeypatch.setenv(var, str(value))
    return inbox, alerts


class FakeAnthropic:
    """Drop-in for the Anthropic client used by the orchestrator: canned replies, recorded calls."""

    def __init__(self, replies: dict | None = None, default: str = "Noted.", fail: dict | None = None,
                 usage: tuple = (1200, 300)):
        self.replies, self.default, self.fail, self.usage = replies or {}, default, fail or {}, usage
        self.calls: list[dict] = []
        self.messages = self

    def _seat(self, system: str) -> str:
        # Each seat's system prompt opens with its own title ("# CFO Agent — System Prompt").
        return system.lstrip("# ").split()[0].lower()

    def create(self, **kw):
        from types import SimpleNamespace as NS
        seat = self._seat(kw["system"])
        self.calls.append({"seat": seat, **kw})
        if seat in self.fail:
            raise self.fail[seat]
        reply = self.replies.get(seat, self.default)
        stop = "end_turn"
        if isinstance(reply, tuple):
            reply, stop = reply
        return NS(content=[NS(type="thinking", thinking=""), NS(type="text", text=reply)], stop_reason=stop,
                  stop_details=NS(category="test") if stop == "refusal" else None, model=kw["model"],
                  usage=NS(input_tokens=self.usage[0], output_tokens=self.usage[1],
                           cache_read_input_tokens=0, cache_creation_input_tokens=0))


class _NoClient:
    """What the orchestrator gets unless a test injects a fake: any model call fails the test."""

    @property
    def messages(self):
        raise AssertionError("a test reached for the real Anthropic client; inject FakeAnthropic")


@pytest.fixture(autouse=True)
def _isolate_orchestrator(monkeypatch, tmp_path):
    """Point the orchestrator and the API at a temp bus and ledger; no cycle starts on its own."""
    import founder_dashboard_server as server
    import orchestrator_runner as runner
    dirs = {"INBOX_DIR": tmp_path / "inbox", "WAR_ROOM_DIR": tmp_path / "war_room",
            "COST_LOGS_DIR": tmp_path / "cost_logs"}
    for name, path in dirs.items():
        monkeypatch.setattr(runner, name, path)
        monkeypatch.setattr(server, name, path)
    monkeypatch.setattr(server, "ALERTS_DIR", tmp_path / "alerts")
    monkeypatch.setattr(runner, "STATE_FILE", tmp_path / "status" / "cycle_state.json")
    monkeypatch.setattr(runner, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(runner, "LOG_FILE", tmp_path / "orchestrator.log")
    monkeypatch.setattr(runner, "create_task", None)   # never write the real task database
    monkeypatch.setattr(runner, "_client", _NoClient())
    monkeypatch.setattr(server, "AUTORUN", False)
    monkeypatch.setattr(server, "cycles", server.Cycles())
    monkeypatch.delenv("BORING_DAILY_USD_CAP", raising=False)
    return runner


@pytest.fixture
def fake_anthropic(monkeypatch):
    """Install a FakeAnthropic as the orchestrator's client and return it."""
    def install(**kw):
        import orchestrator_runner as runner
        client = FakeAnthropic(**kw)
        monkeypatch.setattr(runner, "_client", client)
        return client
    return install
