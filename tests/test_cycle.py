"""The Orchestrator DAO cycle with a fake model: who is asked, once, under which caps (D-024, D-026)."""

import json

import pytest

import comms
import founder_dashboard_server as server
import inbox
import orchestrator_runner as runner


def _send(text, receivers, ts=None, **kw):
    """Write a Founder message to the test inbox, as the console does."""
    env = comms.build_founder_query(text, receivers, **kw)
    if ts:
        env["timestamp"] = ts
    runner.INBOX_DIR.mkdir(parents=True, exist_ok=True)
    (runner.INBOX_DIR / comms.founder_query_filename(env)).write_text(json.dumps(env))
    return env


def _replies():
    return sorted(json.loads(f.read_text())["agent"] for f in runner.WAR_ROOM_DIR.glob("response_*.json"))


def _state(mid):
    return next(m["state"] for m in comms.load_messages(runner.INBOX_DIR) if m["id"] == mid)


def test_each_seat_answers_once_and_is_never_billed_twice(fake_anthropic):
    model = fake_anthropic(replies={"cfo": "On budget.", "cro": "Low risk."})
    q = _send("Where do we stand?", ["cfo", "cro"])

    report = runner.run_orchestrator_cycle()
    assert report["ok"] and report["calls"] == 2
    assert _replies() == ["cfo", "cro"] and _state(q["id"]) == "done"
    assert report["messages"][q["id"]]["answered"] == ["cfo", "cro"]
    ledger = runner.ledger_today()
    assert [e["agent"] for e in ledger] == ["cfo", "cro"] or [e["agent"] for e in ledger] == ["cro", "cfo"]
    assert report["spent_usd"] == pytest.approx(2 * (1200 * 2e-6 + 300 * 10e-6))
    assert runner.spent_today() == pytest.approx(report["spent_usd"])

    again = runner.run_orchestrator_cycle()
    assert again["calls"] == 0 and len(model.calls) == 2      # the next cycle finds nothing to redo


def test_a_scoped_cycle_touches_only_its_message(fake_anthropic):
    model = fake_anthropic()
    older = _send("Old question", ["cto"], ts="2026-12-30T09:00:00Z")
    new = _send("New question", ["cfo"])

    report = runner.run_orchestrator_cycle(only_ids=[new["id"]])
    assert [c["seat"] for c in model.calls] == ["cfo"]
    assert _state(new["id"]) == "done" and _state(older["id"]) == "queued"
    assert report["scope"] == [new["id"]] and report["left"] == 1


def test_the_seat_is_told_the_rules_and_runs_on_the_table_model(fake_anthropic):
    model = fake_anthropic()
    _send("Come stiamo?", ["cfo"])
    runner.run_orchestrator_cycle()
    [call] = model.calls
    settings = runner.table_settings()
    assert call["model"] == settings["model"] == runner.tier_model("standard")
    assert call["output_config"] == {"effort": settings["effort"]}
    assert call["max_tokens"] == settings["max_output_tokens"]
    assert not {"temperature", "thinking", "top_p"} & set(call)   # this model rejects all three
    assert "language of the Founder's latest message" in call["system"]
    assert "You have no tools" in call["system"]
    assert "tools: [" not in call["system"]                       # prompt.md front matter is stripped (G-69)
    assert "Come stiamo?" in call["messages"][0]["content"]
    assert "LIVE STATE" not in call["messages"][0]["content"]


def test_the_orchestrator_dao_answers_from_live_facts(fake_anthropic):
    model = fake_anthropic()
    _send("What is waiting?", ["orchestrator"])
    runner.run_orchestrator_cycle()
    [call] = model.calls
    assert call["seat"] == "orchestrator" and "LIVE STATE" in call["messages"][0]["content"]
    assert "Spent today: $0.0000" in call["messages"][0]["content"]


def test_a_later_message_in_the_thread_covers_the_earlier_one(fake_anthropic):
    model = fake_anthropic()
    first = _send("what we build today?", ["council"], ts="2026-12-13T08:19:04Z")
    second = _send("What are we building today?", ["council"], ts="2026-12-31T15:18:03Z",
                   thread_id=first["id"], in_reply_to=first["id"])

    report = runner.run_orchestrator_cycle()
    assert sorted(c["seat"] for c in model.calls) == sorted(comms.COUNCIL)   # 8 calls, not 16
    assert _state(first["id"]) == "done" and _state(second["id"]) == "done"
    assert report["messages"][first["id"]]["note"] == "nothing owed"
    assert len(runner.ledger_today()) == 8                       # parallel writers lose no ledger entry
    # every seat saw the earlier message in the transcript
    assert all("what we build today?" in c["messages"][0]["content"] for c in model.calls)


def test_the_daily_cap_refuses_before_any_call(fake_anthropic, monkeypatch):
    model = fake_anthropic()
    monkeypatch.setenv("BORING_DAILY_USD_CAP", "0.001")
    q = _send("Status?", ["cfo"])
    report = runner.run_orchestrator_cycle()
    assert model.calls == [] and report["spent_usd"] == 0
    assert "spend cap" in report["messages"][q["id"]]["failed"]["cfo"]
    assert _state(q["id"]) == "queued" and _replies() == []


def test_the_cycle_cap_holds_with_parallel_seats_and_the_rest_is_retried(fake_anthropic, monkeypatch):
    model = fake_anthropic()
    q = _send("Status?", ["council"])
    monkeypatch.setattr(runner, "caps", lambda: {"daily_usd": 10.0, "cycle_usd": 0.10})
    report = runner.run_orchestrator_cycle()
    assert len(model.calls) == 2                                  # worst case of a third call would pass $0.10
    assert len(report["messages"][q["id"]]["failed"]) == 6 and _state(q["id"]) == "queued"

    monkeypatch.setattr(runner, "caps", lambda: {"daily_usd": 10.0, "cycle_usd": 1.0})
    runner.run_orchestrator_cycle()
    assert len(model.calls) == 8 and len({c["seat"] for c in model.calls}) == 8   # nobody asked twice
    assert _state(q["id"]) == "done"


def test_the_cap_override_can_only_lower_the_daily_cap(monkeypatch):
    base = runner.caps()["daily_usd"]
    monkeypatch.setenv("BORING_DAILY_USD_CAP", str(base * 10))
    assert runner.caps()["daily_usd"] == base
    monkeypatch.setenv("BORING_DAILY_USD_CAP", "1")
    assert runner.caps()["daily_usd"] == 1.0
    monkeypatch.setenv("BORING_DAILY_USD_CAP", "one dollar")
    assert runner.caps()["daily_usd"] == 0.0                      # unreadable: spend nothing


def test_a_failed_seat_is_retried_alone(fake_anthropic):
    broken = fake_anthropic(fail={"cro": RuntimeError("boom")})
    q = _send("Status?", ["cfo", "cro"])
    report = runner.run_orchestrator_cycle()
    assert report["messages"][q["id"]]["answered"] == ["cfo"]
    assert "boom" in report["messages"][q["id"]]["failed"]["cro"]
    assert _state(q["id"]) == "queued" and len(runner.ledger_today()) == 1
    assert sorted(c["seat"] for c in broken.calls) == ["cfo", "cro"]

    fixed = fake_anthropic()
    runner.run_orchestrator_cycle()
    assert [c["seat"] for c in fixed.calls] == ["cro"] and _state(q["id"]) == "done"


def test_a_refusal_is_filed_once_and_not_retried(fake_anthropic):
    model = fake_anthropic(replies={"ciso": ("", "refusal")})
    q = _send("Status?", ["ciso"])
    report = runner.run_orchestrator_cycle()
    assert "declined" in report["messages"][q["id"]]["failed"]["ciso"] and _state(q["id"]) == "done"
    [note] = [json.loads(f.read_text()) for f in runner.WAR_ROOM_DIR.glob("response_*.json")]
    assert note["status"] == "declined" and "declined to answer" in note["content"]
    runner.run_orchestrator_cycle()
    assert len(model.calls) == 1


def test_fyi_and_older_message_types_cost_nothing(fake_anthropic):
    model = fake_anthropic()
    fyi = _send("Heads up", ["council"], intent="fyi")
    (runner.INBOX_DIR / "task.json").write_text(json.dumps(
        {"id": "task-1", "type": "TASK_REQUEST", "assignee": "cto", "task": "Analyse everything"}))
    report = runner.run_orchestrator_cycle()
    assert model.calls == [] and _state(fyi["id"]) == "done"
    assert report["left"] == 1 and (runner.INBOX_DIR / "task.json").exists()   # only with --all-types


def test_no_key_means_no_call(monkeypatch):
    monkeypatch.setattr(runner, "_client", None)
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    q = _send("Status?", ["cfo"])
    report = runner.run_orchestrator_cycle()
    assert "no API key" in report["messages"][q["id"]]["failed"]["cfo"] and _state(q["id"]) == "queued"


def test_a_second_cycle_is_refused_while_one_runs(fake_anthropic):
    model = fake_anthropic()
    _send("Status?", ["cfo"])
    with inbox.cycle_lock(runner.INBOX_DIR):
        report = runner.run_orchestrator_cycle()
    assert not report["ok"] and "another cycle" in report["error"] and model.calls == []


# ── Through the API, as the console does ──────────────────────────────────────

def test_sending_starts_a_cycle_for_that_message_only(fake_anthropic, monkeypatch):
    model = fake_anthropic(replies={"cfo": "Fine."})
    monkeypatch.setattr(server, "AUTORUN", True)
    older = _send("Old question", ["cto"], ts="2026-12-30T09:00:00Z")
    client = server.app.test_client()

    r = client.post("/api/comms/send", json={"text": "Budget?", "receivers": ["cfo"]}).get_json()
    assert r["cycle"]["mode"] == "started"
    server.cycles.wait()
    assert [c["seat"] for c in model.calls] == ["cfo"] and _replies() == ["cfo"]
    assert _state(older["id"]) == "queued"

    table = client.get("/api/table").get_json()
    states = {t["subject"]: t["state"] for t in table["threads"]}
    assert states == {"Budget?": "closed", "Old question": "queued"}

    state = client.get("/api/cycle/state").get_json()
    assert not state["running"] and state["can_run"] and state["queue"]["open"] == 1
    assert state["queue"]["owed_by"] == ["cto"] and state["last"]["calls"] == 1
    assert state["spend"]["calls_today"] == 1 and state["spend"]["today_usd"] > 0
    bar = client.get("/api/status-bar").get_json()
    assert bar["status"] == "ready" and bar["pending"] == 1 and bar["spent_usd"] == state["spend"]["today_usd"]

    assert client.post("/api/cycle/run").get_json()["mode"] == "started"       # "Run cycle" takes the rest
    server.cycles.wait()
    assert sorted(c["seat"] for c in model.calls) == ["cfo", "cto"] and _state(older["id"]) == "done"


def test_without_a_key_the_message_waits_and_run_cycle_says_why(monkeypatch):
    monkeypatch.setattr(server, "AUTORUN", True)
    monkeypatch.setattr(runner, "_client", None)
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    client = server.app.test_client()
    r = client.post("/api/comms/send", json={"text": "Budget?", "receivers": ["cfo"]}).get_json()
    assert r["cycle"] == {"mode": "queued", "reason": "no_api_key"}
    run = client.post("/api/cycle/run")
    assert run.status_code == 409 and "make up" in run.get_json()["error"]
    state = client.get("/api/cycle/state").get_json()
    assert state["can_run"] is False and state["reason"] == "no_api_key" and state["queue"]["open"] == 1
    assert client.get("/api/status-bar").get_json()["status"] == "no api key"


def test_a_failure_is_shown_on_its_thread(fake_anthropic, monkeypatch):
    fake_anthropic()
    monkeypatch.setenv("BORING_DAILY_USD_CAP", "0.001")
    _send("Status?", ["cfo"])
    runner.run_orchestrator_cycle()
    [thread] = server.app.test_client().get("/api/table").get_json()["threads"]
    assert thread["state"] == "queued" and "spend cap" in thread["failures"]["cfo"]


def test_the_api_never_reads_env_files_by_itself(monkeypatch):
    """D-026: Flask would load the nearest .env on its own; the key may only come from `make up`."""
    seen = {}
    monkeypatch.setattr(server.app, "run", lambda **kw: seen.update(kw))
    server.serve()
    assert seen["load_dotenv"] is False and seen["host"] == "127.0.0.1" and seen["debug"] is False
