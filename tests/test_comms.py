"""Comms Center: ACP envelopes, threads, audit and journal over a temp bus."""

import json
from datetime import datetime, timezone

import pytest

import comms


def _write(d, name, obj):
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(json.dumps(obj))


def test_build_founder_query_is_valid_acp():
    env = comms.build_founder_query("Who is working?", ["council"], intent="ask", priority="high")
    assert env["protocol"] == "acp/1" and env["type"] == "FOUNDER_QUERY"
    assert env["query"] == "Who is working?" and env["thread_id"] == env["id"]
    assert env["timestamp"].endswith("Z") and "+00:00" not in env["timestamp"]
    assert comms.task_text(env) == "Who is working?"


@pytest.mark.parametrize("kwargs", [{"receivers": ["nobody"]}, {"receivers": ["cfo"], "intent": "shout"},
                                    {"receivers": ["cfo"], "priority": "urgent"}])
def test_build_founder_query_rejects_bad_input(kwargs):
    with pytest.raises(ValueError):
        comms.build_founder_query("hi", **kwargs)


def test_aliases_resolve_to_roster():
    env = comms.build_founder_query("hi", ["dev", "all"])
    assert env["receivers"] == ["developers", "broadcast"]


def test_task_text_reads_every_legacy_field():
    # the old dashboard wrote `body`, the old War Room wrote `message`; both reached agents as blank
    assert comms.task_text({"body": "a"}) == "a"
    assert comms.task_text({"message": "b"}) == "b"


@pytest.mark.parametrize("raw,ok", [("2026-05-17T20:34:12.801171+00:00Z", False),
                                    ("2026-05-16T21:04:39.677177", False),
                                    ("2026-05-17T20:02:13Z", True), (None, False)])
def test_parse_ts(raw, ok):
    dt, well_formed = comms.parse_ts(raw)
    assert well_formed is ok
    if raw:
        assert dt is not None and dt.tzinfo is not None


def test_thread_tracks_awaiting_and_answered(tmp_path):
    inbox, war = tmp_path / "inbox", tmp_path / "war_room"
    q = comms.build_founder_query("Budget?", ["cfo", "cro"])
    _write(inbox, "q.json", q)
    _write(war, "response_cfo_x.json", {"type": "AGENT_RESPONSE", "agent": "cfo", "response_to": q["id"],
                                        "timestamp": "2099-01-01T00:00:00Z", "content": "On track."})
    [t] = comms.threads(comms.load_messages(inbox, war))
    assert t["answered"] == ["cfo"] and t["awaiting"] == ["cro"]
    assert [m["sender"] for m in t["messages"]] == ["founder", "cfo"]
    assert comms.answered_by(war, q["id"]) == {"cfo"}


def test_council_expands_and_chat_context_mentions_thread(tmp_path):
    assert comms.expand("council") == comms.COUNCIL
    q = comms.build_founder_query("Plan?", ["council"], intent="decision")
    ctx = comms.chat_context({**q, "thread_transcript": "[t] FOUNDER → council: earlier"})
    assert "INTENT: decision" in ctx and "earlier" in ctx and "speak only for your own role" in ctx


def test_audit_flags_undocumented_and_unvalidated(tmp_path):
    inbox = tmp_path / "inbox"
    _write(inbox, "a.json", {"id": "1", "timestamp": "2026-01-01T00:00:00Z", "sender": "cfo",
                             "receiver": "ghost", "type": "MADE_UP_TYPE"})
    (inbox / "README.md").write_text("### COST_APPROVAL\n")
    hook = tmp_path / "hook.sh"
    hook.write_text('ALLOWED_TYPES=("COST_APPROVAL")\n')
    agents = tmp_path / "agents"
    (agents / "cfo").mkdir(parents=True)
    report = comms.audit(comms.load_messages(inbox), agents, inbox / "README.md", hook,
                         now=datetime(2026, 1, 2, tzinfo=timezone.utc))
    titles = " | ".join(f["title"] for f in report["findings"])
    assert "not documented" in titles and "rejected by the inbox validator" in titles
    assert "not on the roster" in titles
    row = next(r for r in report["registry"] if r["type"] == "MADE_UP_TYPE")
    assert row["seen"] == 1 and not row["documented"]


def test_journal_outcomes(tmp_path):
    pf = tmp_path / "pizzaforge"
    _write(pf, "kitchen-state.json", {"good": {"created_at": "2026-05-16T10:00:00Z"}})
    _write(pf / "pizzaslice" / "good", "pizza-state.json", {
        "pizza_id": "P1", "status": "done", "last_updated": "2026-05-17T10:00:00Z",
        "recipe": {"project_objective": "JWT", "quality_target": 0.9},
        "slice_results": [{"subtask_id": "slice_0", "success": True, "quality_score": 0.91}]})
    _write(pf / "pizzaslice" / "bad", "pizza-state.json", {"status": "burnt", "last_updated": "2026-05-17T11:00:00Z"})
    _write(pf, "pizza-index.json", {"delivered": [{"pizza_name": "good", "delivered_at": "2026-05-17T10:05:00Z"}]})
    by_name = {p["name"]: p for p in comms.journal(pf)}
    assert [e["kind"] for e in by_name["good"]["events"]] == ["ordered", "slice", "delivered"]
    assert by_name["good"]["status"] == "delivered"
    assert by_name["bad"]["events"][-1]["kind"] == "burnt"


def test_send_endpoint_writes_atomic_envelope(monkeypatch, tmp_path):
    import founder_dashboard_server as server
    monkeypatch.setattr(server, "INBOX_DIR", tmp_path)
    client = server.app.test_client()
    r = client.post("/api/comms/send", json={"text": "Status?", "receivers": ["ciso"], "intent": "ask"})
    assert r.status_code == 200
    [f] = list(tmp_path.glob("*.json"))
    assert json.loads(f.read_text())["query"] == "Status?"
    assert not list(tmp_path.glob("*.tmp"))
    assert client.post("/api/comms/send", json={"text": "x", "receivers": ["nobody"]}).status_code == 400
    assert client.post("/api/comms/send", json={"text": ""}).status_code == 400


# ── Round table: the Founder's scope ──────────────────────────────────────────

def _env(sender, receivers, type_="AGENT_RESPONSE", **kw):
    return comms.normalize({"id": kw.pop("id", f"{sender}-{'-'.join(receivers)}"), "type": type_,
                            "sender": sender, "receivers": receivers,
                            "timestamp": kw.pop("ts", "2026-12-31T10:00:00Z"), "body": "x", **kw}, "inbox/t.json")


@pytest.mark.parametrize("sender,receivers,shown", [
    ("founder", ["orchestrator"], True),
    ("founder", ["council"], True),
    ("cfo", ["ciso"], True),
    ("ceo", ["founder"], True),
    ("cfo", ["developers"], False),          # C-level to a sub-level agent
    ("workflow_economist", ["coo"], False),  # sub-level agent speaking
    ("quality_guardian", ["workflow_economist"], False),
    ("?", [], False),
])
def test_at_table_keeps_only_c_level_talk(sender, receivers, shown):
    assert comms.at_table(_env(sender, receivers)) is shown


def test_round_table_splits_channels_and_counts_what_is_off_table():
    msgs = [
        _env("founder", ["orchestrator"], "FOUNDER_QUERY", id="q1", ts="2026-12-31T09:00:00Z"),
        _env("founder", ["council"], "FOUNDER_QUERY", id="q2", ts="2026-12-31T09:05:00Z"),
        _env("cfo", ["founder"], id="r1", thread_id="q2", in_reply_to="q2", ts="2026-12-31T09:06:00Z"),
        _env("workflow_economist", ["coo"], "ECONOMIST_CONSULT_RESPONSE", id="e1"),
    ]
    table = comms.round_table(msgs)
    assert [s["id"] for s in table["seats"]] == comms.TABLE_SEATS
    assert {t["thread_id"]: t["channel"] for t in table["threads"]} == {"q1": "orchestrator", "q2": "table"}
    assert table["shown_messages"] == 3 and table["off_table_messages"] == 1
    cfo = next(s for s in table["seats"] if s["id"] == "cfo")
    ceo = next(s for s in table["seats"] if s["id"] == "ceo")
    assert (cfo["said"], cfo["awaiting"], ceo["awaiting"]) == (1, 0, 1)
    assert table["orchestrator"]["awaiting"] == 1


def test_seat_drilldown_and_unknown_seat(tmp_path):
    (tmp_path / "cfo").mkdir()
    (tmp_path / "cfo" / "role.md").write_text("# CFO\n\n**Reports to**: Founder  \n**Mandate**: Minimize spend  \n")
    msgs = [_env("founder", ["cfo"], "FOUNDER_QUERY", id="q1"), _env("cfo", ["ciso"], "RISK_ALERT", id="m1"),
            _env("cfo", ["developers"], "COST_DENIAL", id="m2")]
    s = comms.seat(msgs, "cfo", tmp_path)
    assert s["brief"] == {"reports_to": "Founder", "mandate": "Minimize spend"}
    assert [m["id"] for m in s["said"]] == ["m1"] and s["heard_count"] == 1
    assert {p["id"] for p in s["peers"]} == {"ciso", "founder"}
    assert [w["thread_id"] for w in s["awaiting"]] == ["q1"]
    with pytest.raises(KeyError):
        comms.seat(msgs, "workflow_economist")


def test_send_endpoint_refuses_agents_below_the_c_level(monkeypatch, tmp_path):
    import founder_dashboard_server as server
    monkeypatch.setattr(server, "INBOX_DIR", tmp_path)
    client = server.app.test_client()
    assert client.post("/api/comms/send", json={"text": "hi"}).get_json()["envelope"]["receivers"] == ["orchestrator"]
    assert client.post("/api/comms/send", json={"text": "hi", "receivers": ["council"]}).status_code == 200
    r = client.post("/api/comms/send", json={"text": "hi", "receivers": ["workflow_economist"]})
    assert r.status_code == 400 and "off the table" in r.get_json()["error"]
    assert len(list(tmp_path.glob("*.json"))) == 2


def test_ops_feed_stays_in_the_founders_scope():
    msgs = [
        _env("founder", ["council"], "FOUNDER_QUERY", id="q1", ts="2026-12-31T09:00:00Z"),
        _env("workflow_economist", ["coo"], "ECONOMIST_CONSULT_RESPONSE", id="e1"),
        _env("lead_dev", ["qa"], "TASK_REQUEST", id="t1", task="private chatter"),
        _env("maestro", ["qa_verifier"], "PIZZA_COMPLETED", id="p1", pizza_name="auth", status="done",
             ts="2026-12-31T09:30:00Z"),
    ]
    feed = comms.ops_feed(msgs)
    assert [m["type"] for m in feed] == ["PIZZA_COMPLETED", "FOUNDER_QUERY"]
    assert feed[0]["pizza_name"] == "auth" and feed[0]["body"] == "done"   # facts only, no free text

