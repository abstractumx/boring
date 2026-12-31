"""Inbox lifecycle (G-60, G-19): queued -> processing -> done, one cycle at a time."""

import json

import pytest

import comms
import inbox


def _put(folder, name, **raw):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(json.dumps({"id": name, "type": "FOUNDER_QUERY", "sender": "founder",
                                "receivers": ["cfo"], "timestamp": "2026-12-31T10:00:00Z", "query": "x", **raw}))
    return path


def test_a_message_is_claimed_once_and_ends_in_done(tmp_path):
    path = _put(tmp_path, "a.json")
    claimed = inbox.claim(tmp_path, path)
    assert claimed == tmp_path / "processing" / "a.json" and not path.exists()
    assert inbox.claim(tmp_path, path) is None          # a second cycle finds nothing to take
    finished = inbox.done(tmp_path, claimed)
    assert finished == tmp_path / "done" / "a.json"
    assert inbox.done_ids(tmp_path) == {"a.json"}
    assert inbox.entries(tmp_path) == [] and inbox.entries(tmp_path, inbox.PROCESSING) == []


def test_release_and_recover_put_a_message_back_in_the_queue(tmp_path):
    a = inbox.claim(tmp_path, _put(tmp_path, "a.json"))
    assert inbox.release(tmp_path, a) == tmp_path / "a.json"
    inbox.claim(tmp_path, tmp_path / "a.json")
    inbox.claim(tmp_path, _put(tmp_path, "b.json"))
    assert inbox.recover(tmp_path) == 2                  # what a crashed cycle left behind
    assert [p.name for p, _ in inbox.entries(tmp_path)] == ["a.json", "b.json"]


def test_entries_are_oldest_first_and_skip_unreadable_files(tmp_path):
    _put(tmp_path, "late.json", timestamp="2026-12-31T12:00:00Z")
    _put(tmp_path, "early.json", timestamp="2026-12-31T09:00:00Z")
    (tmp_path / "broken.json").write_text("{not json")
    (tmp_path / "README.md").write_text("docs")
    assert [p.name for p, _ in inbox.entries(tmp_path)] == ["early.json", "late.json"]


def test_same_file_name_twice_keeps_both(tmp_path):
    inbox.done(tmp_path, _put(tmp_path, "a.json"))
    second = inbox.done(tmp_path, _put(tmp_path, "a.json"))
    assert second.name == "a.1.json" and len(list((tmp_path / "done").glob("*.json"))) == 2


def test_only_one_cycle_holds_the_lock(tmp_path):
    with inbox.cycle_lock(tmp_path):
        with pytest.raises(inbox.CycleBusy):
            with inbox.cycle_lock(tmp_path):
                pass
    with inbox.cycle_lock(tmp_path):                     # free again once the first holder is done
        pass


def test_bus_shows_the_three_live_states_and_never_the_archive(tmp_path):
    _put(tmp_path, "queued.json")
    inbox.claim(tmp_path, _put(tmp_path, "taken.json"))
    inbox.done(tmp_path, _put(tmp_path, "closed.json"))
    inbox.archive(tmp_path, _put(tmp_path, "old.json"))
    states = {m["id"]: m["state"] for m in comms.load_messages(tmp_path)}
    assert states == {"queued.json": "queued", "taken.json": "processing", "closed.json": "done"}
    assert (tmp_path / "archive" / "old.json").exists()


def test_owes_counts_answers_later_messages_and_fyi():
    def msg(mid, sender, receivers, ts, **kw):
        return comms.normalize({"id": mid, "type": "FOUNDER_QUERY" if sender == "founder" else "AGENT_RESPONSE",
                                "sender": sender, "receivers": receivers, "timestamp": ts, "thread_id": "t",
                                "body": "x", **kw}, f"inbox/{mid}.json", "queued")
    q1 = msg("q1", "founder", ["cfo", "cro"], "2026-12-31T09:00:00Z")
    r1 = msg("r1", "cfo", ["founder"], "2026-12-31T09:01:00Z", in_reply_to="q1")
    assert comms.owes([q1, r1], q1) == ["cro"]
    # The Founder writes again to CRO in the same thread: CRO answers the later message only.
    q2 = msg("q2", "founder", ["cro"], "2026-12-31T09:05:00Z")
    assert comms.owes([q1, r1, q2], q1) == [] and comms.owes([q1, r1, q2], q2) == ["cro"]
    fyi = msg("q3", "founder", ["council"], "2026-12-31T09:06:00Z", requires_reply=False)
    assert comms.owes([fyi], fyi) == []
    # A closed message owes nothing in the thread view, whoever stayed silent.
    closed = {**q1, "state": "done"}
    thread = comms._thread("t", [closed])
    assert thread["awaiting"] == [] and thread["state"] == "closed"
    assert comms._thread("t", [q1, r1])["state"] == "queued"
