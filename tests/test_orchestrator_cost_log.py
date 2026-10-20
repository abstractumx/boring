"""G-30 regression: the orchestrator logs exact cost from response.usage."""

import json
from types import SimpleNamespace

import pytest


def test_log_cost_uses_real_usage(monkeypatch, tmp_path):
    import orchestrator_runner as runner
    monkeypatch.setattr(runner, "COST_LOGS_DIR", tmp_path)
    monkeypatch.setattr(runner, "LOG_FILE", tmp_path / "orchestrator.log")

    usage = SimpleNamespace(input_tokens=3000, output_tokens=859,
                            cache_read_input_tokens=0, cache_creation_input_tokens=0)
    cost = runner.log_cost("cfo", "task-1", "claude-sonnet-5-5", usage)

    assert cost == pytest.approx(3000 * 2e-6 + 859 * 10e-6)
    [entry] = json.loads(next(tmp_path.glob("agent_costs_*.json")).read_text())
    assert entry["input_tokens"] == 3000 and entry["output_tokens"] == 859
    assert entry["cost_usd"] == pytest.approx(round(cost, 6))
    # fields required by .claude/hooks/validate_cost_log.sh
    for field in ("date", "agent", "task_id", "model", "input_tokens", "output_tokens", "cost_usd"):
        assert field in entry
