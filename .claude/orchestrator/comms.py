"""
Comms Center: one read model over the message bus, for the Founder dashboard and the orchestrator.

- ROSTER / TEAMS        who exists on the bus (DAO org + PizzaForge kitchen)
- MESSAGE_TYPES         the protocol registry (family + who owns it)
- load_messages()       inbox/*.json + war_room/*.json → normalized ACP envelopes
- threads() / flows()   conversation view and globe-animation view of the same envelopes
- round_table() / seat() the Founder's scope: Orchestrator line + C-level table, nothing below it
- audit()               live protocol review: what's undocumented, unvalidated, unanswered, mis-wired
- journal()             per-pizza timeline: ordered → baked (per slice) → delivered / recycled / burnt
- build_founder_query() the one place a Founder chat message is written (ACP v1 envelope)

Pure functions over directories, so tests can point them at tmp_path.
"""

from __future__ import annotations

import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import inbox

PROTOCOL = "acp/1"

# ── Roster ────────────────────────────────────────────────────────────────────

TEAMS: Dict[str, Dict[str, str]] = {
    "founder":   {"label": "Founder",            "side": "dao"},
    "council":   {"label": "Executive Council",  "side": "dao"},
    "ops":       {"label": "Operations",         "side": "dao"},
    "security":  {"label": "CISO Security Cell", "side": "dao"},
    "economist": {"label": "Workflow Economist", "side": "dao"},
    "kitchen":   {"label": "PizzaForge Kitchen", "side": "forge"},
}

# id, display name, team, title, veto
_ROSTER_ROWS = [
    ("founder", "Founder", "founder", "Ultimate authority", ""),
    ("ceo", "CEO", "council", "Strategy & goals", ""),
    ("cto", "CTO", "council", "Architecture, tech roadmap", ""),
    ("cfo", "CFO", "council", "Budget & cost approvals", "financial"),
    ("ciso", "CISO", "council", "Security", "security"),
    ("cro", "CRO", "council", "Risk & compliance", "risk"),
    ("coo", "COO", "council", "Operations strategy", ""),
    ("cio", "CIO", "council", "IT infrastructure", ""),
    ("legal", "Legal", "council", "General Counsel", "legal hold"),
    ("orchestrator", "Orchestrator DAO", "ops", "Founder's point of contact; routing & enforcement", ""),
    ("pm", "PM", "ops", "PRDs & specs", ""),
    ("developers", "Lead Dev", "ops", "Implementation lead", ""),
    ("dev_1", "Dev 1", "ops", "Developer", ""),
    ("dev_2", "Dev 2", "ops", "Developer", ""),
    ("dev_3", "Dev 3", "ops", "Developer", ""),
    ("qa", "QA", "ops", "Testing", ""),
    ("qa_verifier", "QA Verifier", "ops", "Delivery gate", ""),
    ("marketing", "Marketing", "ops", "Campaigns", ""),
    ("security_analyst", "Sec Analyst", "security", "Vuln assessment", ""),
    ("security_architect", "Sec Architect", "security", "Threat modeling", ""),
    ("incident_responder", "Incident Resp.", "security", "Incident response", ""),
    ("grc_specialist", "GRC", "security", "Governance & audit", ""),
    ("security_risk_compliance", "Risk & Compl.", "security", "Risk scoring", ""),
    ("threat_intelligence_monitoring", "Threat Intel", "security", "CVE & supply chain", ""),
    ("vuln_management_pentest", "Pentest", "security", "Exploit verification", ""),
    ("workflow_economist", "Economist", "economist", "Iron Triangle", ""),
    ("bottleneck_diagnostician", "Bottleneck", "economist", "Delay analysis", ""),
    ("quality_guardian", "Quality Grd.", "economist", "Quality metrics", ""),
    ("resource_allocator", "Allocator", "economist", "Capacity", ""),
    ("workflow_forecaster", "Forecaster", "economist", "Outcome forecasts", ""),
    ("maestro", "Orchestrator Forge", "kitchen", "Maestro: PizzaForge's point of contact", ""),
    ("prep", "Prep", "kitchen", "Token budget", ""),
    ("crust", "Crust", "kitchen", "Quality guardian", ""),
    ("probe", "Probe", "kitchen", "Bottleneck scout", ""),
    ("clock", "Clock", "kitchen", "Schedule", ""),
    ("leonardo", "Leonardo", "kitchen", "Dev turtle", ""),
    ("donatello", "Donatello", "kitchen", "Dev turtle", ""),
    ("raphael", "Raphael", "kitchen", "Dev turtle", ""),
    ("michelangelo", "Michelangelo", "kitchen", "Dev turtle", ""),
]

COUNCIL = ["ceo", "cto", "cfo", "ciso", "cro", "coo", "cio", "legal"]

# Group addresses a message may use instead of one agent.
GROUPS = {
    "council": COUNCIL,
    "broadcast": [r[0] for r in _ROSTER_ROWS if r[0] != "founder"],
    "kitchen": [r[0] for r in _ROSTER_ROWS if r[2] == "kitchen"],
    "security": ["ciso"] + [r[0] for r in _ROSTER_ROWS if r[2] == "security"],
}

# Names seen on the bus or in docs that mean a roster agent.
ALIASES = {
    "dev": "developers", "lead_dev": "developers", "developer": "developers",
    "founder_interface": "founder", "all": "broadcast", "dao": "orchestrator",
    "pizzaforge": "maestro", "boring_dao": "orchestrator", "economist": "workflow_economist",
    "qa-verifier": "qa_verifier", "workflow-economist": "workflow_economist",
}

KNOWN_IDS = {r[0] for r in _ROSTER_ROWS}


def canonical(name: Optional[str]) -> str:
    n = (name or "").strip().lower().replace(" ", "_")
    return ALIASES.get(n, n)


def roster(agents_dir: Optional[Path] = None) -> List[dict]:
    """Roster with `chat`=True when the agent has a prompt the orchestrator can load."""
    prompts = {p.parent.name for p in agents_dir.glob("**/prompt.md")} if agents_dir and agents_dir.exists() else set()
    out = []
    for aid, name, team, title, veto in _ROSTER_ROWS:
        out.append({
            "id": aid, "name": name, "team": team, "title": title, "veto": veto or None,
            "side": TEAMS[team]["side"], "chat": aid in prompts,
        })
    return out


def expand(receiver: str) -> List[str]:
    r = canonical(receiver)
    return list(GROUPS.get(r, [r]))


# ── Protocol registry ─────────────────────────────────────────────────────────

FAMILIES = ["chat", "governance", "task", "pizza", "escalation", "economist", "health", "legal"]

MESSAGE_TYPES: Dict[str, str] = {
    # chat
    "FOUNDER_QUERY": "chat", "FOUNDER_MESSAGE": "chat", "AGENT_RESPONSE": "chat", "FEATURE_REQUEST": "chat",
    # governance
    "COST_ESTIMATE_REQUEST": "governance", "COST_APPROVAL": "governance", "COST_DENIAL": "governance",
    "BUDGET_ALERT": "governance", "SECURITY_REVIEW": "governance", "SECURITY_APPROVAL": "governance",
    "SECURITY_DENIAL": "governance", "RISK_ASSESSMENT": "governance", "RISK_ALERT": "governance",
    "GOVERNANCE_DECISION": "governance", "APPROVAL_REQUEST": "governance", "APPROVAL_DECISION": "governance",
    "PAUSE_DIRECTIVE": "governance", "RESUME_DIRECTIVE": "governance", "DECISION_LOG_ENTRY": "governance",
    # legal
    "LEGAL_REVIEW": "legal", "LEGAL_CLEARANCE": "legal", "LEGAL_HOLD": "legal", "LEGAL_OPINION": "legal",
    # task board
    "TASK_REQUEST": "task", "TASK_CLAIM": "task", "TASK_CLAIM_CONFIRM": "task", "TASK_COMPLETION": "task",
    "TASK_PROGRESS_UPDATE": "task", "TASK_HANDOFF": "task", "TASK_REVIEW_REQUEST": "task", "TASK_COMPLETE": "task",
    "COLLABORATION_REQUEST": "task", "COLLABORATION_ACCEPT": "task",
    # pizza (DAO ↔ PizzaForge)
    "PIZZA_REQUEST": "pizza", "PIZZA_STATUS": "pizza", "PIZZA_COMPLETED": "pizza", "PIZZA_VERIFIED": "pizza",
    "PIZZA_REJECTED": "pizza", "PIZZA_CANCELLED": "pizza", "PIZZA_ALERT": "pizza",
    # escalation
    "ESCALATION": "escalation", "ESCALATION_RESPONSE": "escalation", "FOUNDER_ESCALATION": "escalation",
    "ECONOMIST_ESCALATION": "escalation",
    # economist
    "ECONOMIST_CONSULT_REQUEST": "economist", "ECONOMIST_CONSULT_RESPONSE": "economist",
    "ECONOMIST_TRADEOFF_DECISION": "economist", "ECONOMIST_CYCLE_COMPLETE": "economist",
    # health
    "STATUS_PING": "health", "STATUS_PONG": "health",
}

# Retired by the Beta-1 plan (PROJECT_PLAN_BETA §3.1); still flagged if they appear.
RETIRED_TYPES = {"ECONOMIST_TRADEOFF_DECISION"}

INTENTS = ["ask", "directive", "decision", "escalate", "fyi"]
PRIORITIES = ["low", "normal", "high", "critical"]

_BODY_FIELDS = ("query", "message", "body", "content", "task", "task_name", "description",
                "finding", "reason", "action_required", "recommendation", "chosen_tradeoff",
                "subject", "status")


def family(msg_type: str) -> str:
    return MESSAGE_TYPES.get(msg_type, "other")


# ── Time ──────────────────────────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_ts(raw) -> tuple[Optional[datetime], bool]:
    """Return (utc datetime, was_well_formed). Accepts the malformed '+00:00Z' the old code wrote."""
    if not raw or not isinstance(raw, str):
        return None, False
    s = raw.strip()
    well_formed = True
    if re.search(r"[+-]\d\d:\d\dZ$", s):
        s, well_formed = s[:-1], False
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None, False
    if dt.tzinfo is None:
        dt, well_formed = dt.replace(tzinfo=timezone.utc), False
    return dt.astimezone(timezone.utc), well_formed


def _iso(dt: Optional[datetime]) -> Optional[str]:
    return dt.isoformat(timespec="seconds").replace("+00:00", "Z") if dt else None


# ── Envelopes ─────────────────────────────────────────────────────────────────

def _read(path: Path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def _body(msg: dict) -> str:
    for key in _BODY_FIELDS:
        v = msg.get(key)
        if isinstance(v, str) and v.strip():
            return v
    return ""


def normalize(raw: dict, source: str, state: Optional[str] = None) -> dict:
    """Any bus message → ACP envelope (raw kept under `raw`). `state` is the inbox lifecycle state."""
    mtype = raw.get("type") or "UNKNOWN"
    ts, ts_ok = parse_ts(raw.get("timestamp"))
    sender = canonical(raw.get("sender") or raw.get("agent") or raw.get("from"))
    if mtype == "AGENT_RESPONSE" and not (raw.get("receiver") or raw.get("receivers")):
        receivers = ["founder"]
    else:
        rec = (raw.get("receivers") or raw.get("receiver") or raw.get("to") or raw.get("recipient")
               or raw.get("assignee") or "")
        receivers = [canonical(r) for r in (rec if isinstance(rec, list) else [rec])] if rec else []
    msg_id = raw.get("id")
    reply_to = raw.get("in_reply_to") or raw.get("response_to") or raw.get("source_request")
    refs = {k: raw[k] for k in ("pizza_id", "pizza_name", "task_id", "cycle_id") if raw.get(k)}
    if isinstance(raw.get("refs"), dict):
        refs.update(raw["refs"])
    return {
        "id": msg_id or f"anon:{source}",
        "has_id": bool(msg_id),
        "thread_id": raw.get("thread_id") or reply_to or msg_id or f"anon:{source}",
        "in_reply_to": reply_to,
        "timestamp": _iso(ts),
        "ts_ok": ts_ok,
        "sender": sender or "?",
        "receivers": receivers,
        "type": mtype,
        "family": family(mtype),
        "intent": raw.get("intent"),
        "priority": raw.get("priority"),
        "body": _body(raw),
        "refs": refs,
        "protocol": raw.get("protocol"),
        "source": source,
        "state": state,
        "raw": raw,
    }


def load_messages(inbox_dir: Path, war_room_dir: Optional[Path] = None) -> List[dict]:
    """The bus: the inbox in its three live states (queued, processing, done) plus the war-room replies.
    inbox/archive/ is history set aside and is never loaded."""
    folders = [(inbox_dir / sub if sub else inbox_dir, f"inbox/{sub}/" if sub else "inbox/", state)
               for sub, state in inbox.STATES.items()] if inbox_dir else []
    folders.append((war_room_dir, "war_room/", None))
    msgs = []
    for d, tag, state in folders:
        if not d or not d.exists():
            continue
        for f in d.glob("*.json"):
            raw = _read(f)
            if isinstance(raw, dict):
                msgs.append(normalize(raw, f"{tag}{f.name}", state))
    # War-room replies point at the query id; give them the query's thread.
    by_id = {m["id"]: m for m in msgs}
    for m in msgs:
        parent = by_id.get(m["in_reply_to"] or "")
        if parent:
            m["thread_id"] = parent["thread_id"]
    msgs.sort(key=lambda m: m["timestamp"] or "")
    return msgs


def public(m: dict) -> dict:
    return {k: v for k, v in m.items() if k != "raw"}


# ── Chat threads ──────────────────────────────────────────────────────────────

def answered_by(war_room_dir: Path, query_id: str) -> set:
    """Agents that already answered `query_id` (orchestrator idempotency)."""
    done = set()
    if war_room_dir and war_room_dir.exists():
        for f in war_room_dir.glob("response_*.json"):
            raw = _read(f)
            if isinstance(raw, dict) and raw.get("response_to") == query_id:
                done.add(canonical(raw.get("agent")))
    return done


def _order(m: dict) -> tuple:
    return (m["timestamp"] or "", m["id"])


def owes(items: List[dict], m: dict) -> List[str]:
    """Who still owes a reply to Founder message `m`, given every message of its thread.

    Its addressees, minus those who answered it, minus those the Founder addresses again later in the
    same thread: their reply to the later message covers this one, so nobody answers twice in a row.
    A message sent for information (requires_reply false) is owed nothing."""
    if (m.get("raw") or {}).get("requires_reply") is False:
        return []
    targets = [a for r in m["receivers"] for a in expand(r) if a != "founder"]
    answered = {x["sender"] for x in items if x["in_reply_to"] == m["id"] and x["sender"] != "founder"}
    later = {a for x in items if x["sender"] == "founder" and _order(x) > _order(m)
             for r in x["receivers"] for a in expand(r)}
    return [a for a in dict.fromkeys(targets) if a not in answered and a not in later]


def _thread(tid: str, items: List[dict]) -> dict:
    items.sort(key=_order)
    root = items[0]
    expected, replied, awaiting = set(), set(), set()
    open_ids, running = [], False
    for m in items:
        if m["sender"] == "founder":
            for r in m["receivers"]:
                expected.update(expand(r))
            # A message in done/ is closed: whoever did not answer it no longer owes a reply.
            owed = owes(items, m) if m.get("state") != "done" else []
            if owed:
                awaiting.update(owed)
                open_ids.append(m["id"])
                running = running or m.get("state") == "processing"
        else:
            replied.add(m["sender"])
    participants = sorted(({m["sender"] for m in items} | expected) - {"founder", "?"})
    return {
        "thread_id": tid,
        "subject": (root["body"] or root["type"]).strip().splitlines()[0][:120] if (root["body"] or root["type"]) else tid,
        "started": root["timestamp"],
        "updated": items[-1]["timestamp"],
        "participants": participants,
        "awaiting": sorted(awaiting),
        "answered": sorted(replied & expected) if expected else sorted(replied),
        # running: a cycle holds an open message · queued: waiting for a cycle · closed: nothing owed
        "state": "running" if running else "queued" if open_ids else "closed",
        "open_ids": open_ids,
        "priority": next((m["priority"] for m in items if m["priority"]), None),
        "intent": root["intent"],
        "messages": [public(m) for m in items],
    }


def threads(msgs: List[dict]) -> List[dict]:
    groups: Dict[str, List[dict]] = {}
    for m in msgs:
        if m["family"] in ("chat", "escalation") or m["sender"] == "founder" or "founder" in m["receivers"]:
            groups.setdefault(m["thread_id"], []).append(m)
    out = [_thread(tid, items) for tid, items in groups.items()]
    out.sort(key=lambda t: t["updated"] or "", reverse=True)
    return out


# ── Round table (the Founder's scope) ─────────────────────────────────────────
# The Founder speaks to the Orchestrator DAO and reads what the C-level say to each other.
# Anything said by, or only to, an agent below the C-level stays off this view (D-021).
# PizzaForge is reached only by the Orchestrator DAO, through the Orchestrator Forge (Maestro) (D-023).

TABLE_SEATS = ["ceo", "coo", "cto", "cio", "ciso", "cro", "cfo", "legal"]
TABLE = {"founder", "orchestrator", *TABLE_SEATS}
TABLE_ADDRESSES = {"orchestrator", "council", *TABLE_SEATS}  # what the Founder may address


def at_table(m: dict) -> bool:
    """A table member speaking to at least one other table member."""
    if m["sender"] not in TABLE:
        return False
    targets = {a for r in m["receivers"] for a in expand(r)}
    return bool((targets & TABLE) - {m["sender"]})


def table_receivers(receivers: Iterable[str]) -> List[str]:
    """Receivers of a Founder message, checked against the table. Raises ValueError outside it."""
    recs = [canonical(r) for r in receivers if r] or ["orchestrator"]
    outside = [r for r in recs if r not in TABLE_ADDRESSES]
    if outside:
        raise ValueError(f"off the table: {', '.join(outside)}. The Founder speaks to the Orchestrator DAO "
                         "and the C-level only.")
    return recs


def _channel(thread: dict) -> str:
    """'orchestrator' for the Founder's direct line, 'table' when a C-level seat is involved."""
    people = {m["sender"] for m in thread["messages"]}
    for m in thread["messages"]:
        for r in m["receivers"]:
            people.update(expand(r))
    return "table" if people & set(TABLE_SEATS) else "orchestrator"


def table_threads(msgs: List[dict]) -> List[dict]:
    groups: Dict[str, List[dict]] = {}
    for m in msgs:
        if at_table(m):
            groups.setdefault(m["thread_id"], []).append(m)
    out = []
    for tid, items in groups.items():
        t = _thread(tid, items)
        t["awaiting"] = [a for a in t["awaiting"] if a in TABLE]
        t["participants"] = [p for p in t["participants"] if p in TABLE]
        t["channel"] = _channel(t)
        out.append(t)
    out.sort(key=lambda t: t["updated"] or "", reverse=True)
    return out


_BRIEF_RE = re.compile(r"^\*\*(Title|Reports to|Authority|Mandate)\*\*:\s*(.+?)\s*$", re.M)


def seat_brief(agents_dir: Optional[Path], seat_id: str) -> Dict[str, str]:
    """Title / Reports to / Authority / Mandate from the agent's role.md header."""
    path = agents_dir / seat_id / "role.md" if agents_dir else None
    if not path or not path.exists():
        return {}
    head = path.read_text()[:2000]
    return {k.lower().replace(" ", "_"): v.replace("**", "") for k, v in _BRIEF_RE.findall(head)}


def _roster_row(agent_id: str) -> dict:
    for aid, name, _team, title, veto in _ROSTER_ROWS:
        if aid == agent_id:
            return {"id": aid, "name": name, "title": title, "veto": veto or None}
    raise KeyError(agent_id)


def ops_feed(msgs: List[dict], limit: int = 50) -> List[dict]:
    """Operations feed in the Founder's scope (D-021): table talk, plus pizza bridge events reduced
    to their facts (type, pizza, status). Nothing else said below the C-level is returned."""
    out = []
    for m in msgs:
        if not m["source"].startswith("inbox/"):
            continue
        table = at_table(m)
        if not (table or m["family"] == "pizza"):
            continue
        raw = m["raw"]
        out.append({
            "type": m["type"], "sender": m["sender"], "receiver": ", ".join(m["receivers"]),
            "timestamp": m["timestamp"] or "", "pizza_name": raw.get("pizza_name"),
            "body": m["body"] if table else str(raw.get("status") or raw.get("pizza_name") or ""),
        })
    out.sort(key=lambda x: x["timestamp"], reverse=True)
    return out[:limit]


def round_table(msgs: List[dict], agents_dir: Optional[Path] = None) -> dict:
    """Everything the Founder's messaging view shows: seats, threads by channel, and what was left out."""
    ths = table_threads(msgs)
    shown = [m for m in msgs if at_table(m)]
    prompts = {p.parent.name for p in agents_dir.glob("*/prompt.md")} if agents_dir and agents_dir.exists() else set()

    def member(agent_id: str) -> dict:
        said = [m for m in shown if m["sender"] == agent_id]
        return {
            **_roster_row(agent_id),
            "chat": agent_id in prompts,
            "said": len(said),
            "last_spoke": said[-1]["timestamp"] if said else None,
            "awaiting": sum(agent_id in t["awaiting"] for t in ths),
        }

    return {
        "seats": [member(s) for s in TABLE_SEATS],
        "orchestrator": member("orchestrator"),
        "threads": ths,
        "shown_messages": len(shown),
        "off_table_messages": len(msgs) - len(shown),
    }


def seat(msgs: List[dict], seat_id: str, agents_dir: Optional[Path] = None, limit: int = 60) -> dict:
    """One C-level seat, drilled down: mandate, what it said and heard at the table, who it talks to."""
    sid = canonical(seat_id)
    if sid not in TABLE_SEATS and sid != "orchestrator":
        raise KeyError(seat_id)
    shown = [m for m in msgs if at_table(m)]
    said = [m for m in shown if m["sender"] == sid]
    heard = [m for m in shown if m["sender"] != sid and sid in {a for r in m["receivers"] for a in expand(r)}]
    peers: Dict[str, int] = {}
    for m in said:
        for a in {a for r in m["receivers"] for a in expand(r)} & TABLE - {sid}:
            peers[a] = peers.get(a, 0) + 1
    for m in heard:
        peers[m["sender"]] = peers.get(m["sender"], 0) + 1
    waiting = [{"thread_id": t["thread_id"], "subject": t["subject"], "since": t["updated"]}
               for t in table_threads(msgs) if sid in t["awaiting"]]
    return {
        **_roster_row(sid),
        "brief": seat_brief(agents_dir, sid),
        "said": [public(m) for m in said[-limit:]][::-1],
        "heard": [public(m) for m in heard[-limit:]][::-1],
        "said_count": len(said),
        "heard_count": len(heard),
        "awaiting": waiting,
        "peers": [{"id": a, "count": n} for a, n in sorted(peers.items(), key=lambda kv: -kv[1])],
    }


def thread_transcript(msgs: List[dict], thread_id: str, limit_chars: int = 6000) -> str:
    """Prior turns of a thread as plain text, newest last; used as agent context."""
    lines = []
    for m in msgs:
        if m["thread_id"] != thread_id:
            continue
        who = m["sender"].upper()
        to = ",".join(m["receivers"]) or "-"
        lines.append(f"[{m['timestamp']}] {who} → {to} ({m['type']}): {m['body']}")
    text = "\n".join(lines)
    return text[-limit_chars:]


def task_text(task: dict) -> str:
    """The human text of a task/query, whichever field the writer used (task, query, message, body)."""
    for key in ("task", "query", "message", "body", "description"):
        v = task.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


_INTENT_GUIDE = {
    "ask": "Answer the Founder's question directly, from your role's point of view.",
    "directive": "This is an instruction. Confirm what you will do, by when, and any blocker.",
    "decision": "The Founder needs a decision. Give a recommendation, the options, and the cost/risk of each.",
    "escalate": "This is an escalation. State severity, impact, and the immediate action you recommend.",
    "fyi": "For your information. Acknowledge briefly and flag only what changes your plans.",
}


# Appended to the seat's system prompt for every Founder message (D-025, G-69).
CHAT_RULES = """

## How this conversation works

- You are answering the Founder through the Orchestrator DAO's message bus. Your reply is filed exactly as written.
- Write in the language of the Founder's latest message.
- You have no tools in this conversation: you cannot read or write files, send messages, run commands or look
  anything up. Do not write tool calls, and do not describe an action as done. If something has to be done or
  checked, say what it is and who should do it.
- Speak from your role and from what is in this conversation. If you do not know something, say so. Do not invent
  figures, statuses or file contents.
- Plain markdown. Lead with the answer. At most about 250 words unless the Founder asks for more.
"""


def chat_context(task: dict) -> str:
    """Extra prompt block for ACP chat messages: intent, priority, refs and thread history."""
    if task.get("type") != "FOUNDER_QUERY":
        return ""
    intent = task.get("intent") or "ask"
    parts = [f"\nINTENT: {intent} — {_INTENT_GUIDE.get(intent, '')}",
             f"PRIORITY: {task.get('priority') or 'normal'}"]
    if task.get("refs"):
        parts.append(f"REFERENCES: {json.dumps(task['refs'])}")
    receivers = task.get("receivers") or [task.get("receiver")]
    if len(receivers) > 1 or receivers[0] in GROUPS:
        parts.append(f"AUDIENCE: sent to {', '.join(r for r in receivers if r)}; other agents answer in parallel, "
                     "so speak only for your own role.")
    if task.get("thread_transcript"):
        parts.append("THREAD SO FAR (oldest first):\n" + task["thread_transcript"])
    parts.append("REPLY FORMAT: plain markdown, lead with the answer, at most ~250 words unless asked for more.\n")
    return "\n".join(parts)


def build_founder_query(text: str, receivers: Iterable[str], intent: str = "ask", priority: str = "normal",
                        thread_id: Optional[str] = None, in_reply_to: Optional[str] = None,
                        refs: Optional[dict] = None) -> dict:
    recs = [canonical(r) for r in receivers if r] or ["council"]
    unknown = [r for r in recs if r not in KNOWN_IDS and r not in GROUPS]
    if unknown:
        raise ValueError(f"unknown receiver(s): {', '.join(unknown)}")
    if intent not in INTENTS:
        raise ValueError(f"intent must be one of {INTENTS}")
    if priority not in PRIORITIES:
        raise ValueError(f"priority must be one of {PRIORITIES}")
    stamp = now_iso()
    mid = f"fq-{stamp.replace(':', '').replace('-', '')}-{secrets.token_hex(3)}"
    return {
        "protocol": PROTOCOL,
        "id": mid,
        "thread_id": thread_id or mid,
        "in_reply_to": in_reply_to,
        "timestamp": stamp,
        "type": "FOUNDER_QUERY",
        "sender": "founder",
        "receiver": recs[0] if len(recs) == 1 else "multi",
        "receivers": recs,
        "intent": intent,
        "priority": priority,
        "query": text,
        "refs": refs or {},
        "requires_reply": intent != "fyi",
    }


def founder_query_filename(env: dict) -> str:
    ts = env["timestamp"].replace(":", "").replace("-", "")
    return f"{ts}_founder_{env['receiver']}_FOUNDER_QUERY_{env['id'][-6:]}.json"


# ── Globe flows ───────────────────────────────────────────────────────────────

def flows(msgs: List[dict], limit: int = 400) -> dict:
    edges: Dict[tuple, dict] = {}
    events = []
    for m in msgs:
        if m["sender"] == "?" or not m["receivers"]:
            continue  # unroutable: reported by audit(), not drawn
        targets = []
        for r in m["receivers"]:
            targets.extend(expand(r))
        targets = [t for t in targets if t != m["sender"]]
        for t in targets:
            e = edges.setdefault((m["sender"], t), {"from": m["sender"], "to": t, "count": 0, "families": {}})
            e["count"] += 1
            e["families"][m["family"]] = e["families"].get(m["family"], 0) + 1
        events.append({"id": m["id"], "ts": m["timestamp"], "from": m["sender"], "to": targets,
                       "type": m["type"], "family": m["family"], "body": m["body"][:140]})
    return {"edges": list(edges.values()), "events": events[-limit:]}


# ── Audit ─────────────────────────────────────────────────────────────────────

_TYPE_RE = re.compile(r"^[A-Z][A-Z0-9_]{3,}$")


def documented_types(readme: Path) -> set:
    if not readme.exists():
        return set()
    return set(re.findall(r"^###\s+([A-Z][A-Z0-9_]+)\s*$", readme.read_text(), re.M))


def validator_types(hook: Path) -> set:
    if not hook.exists():
        return set()
    m = re.search(r"ALLOWED_TYPES=\(([^)]*)\)", hook.read_text())
    return set(re.findall(r'"([A-Z_]+)"', m.group(1))) if m else set()


def communication_contracts(agents_dir: Path) -> Dict[str, Dict[str, set]]:
    """agent → {'sends': {...}, 'receives': {...}} parsed from COMMUNICATION.md tables."""
    out: Dict[str, Dict[str, set]] = {}
    if not agents_dir.exists():
        return out
    for f in agents_dir.glob("*/COMMUNICATION.md"):
        side, c = None, {"sends": set(), "receives": set()}
        for line in f.read_text().splitlines():
            if line.startswith("#"):
                low = line.lower()
                side = "sends" if "sent" in low else "receives" if "receiv" in low else side
            elif line.startswith("|") and side:
                cell = line.strip("|").split("|")[0].strip()
                if _TYPE_RE.match(cell) and cell != "TYPE":
                    c[side].add(cell)
        out[f.parent.name] = c
    return out


def audit(msgs: List[dict], agents_dir: Path, inbox_readme: Path, validator_hook: Path,
          now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    findings: List[dict] = []

    def add(sev, area, title, detail, fix, items=None):
        findings.append({"severity": sev, "area": area, "title": title, "detail": detail,
                         "fix": fix, "items": sorted(items or [])[:40]})

    documented = documented_types(inbox_readme)
    allowed = validator_types(validator_hook)
    contracts = communication_contracts(agents_dir)
    seen: Dict[str, int] = {}
    for m in msgs:
        seen[m["type"]] = seen.get(m["type"], 0) + 1

    # Envelope hygiene
    no_id = [m["source"] for m in msgs if not m["has_id"]]
    if no_id:
        add("high", "envelope", f"{len(no_id)} message(s) without an `id`",
            "Without an id a message can't be threaded, acknowledged or de-duplicated.",
            "Every writer must set `id`; build_founder_query() does.", no_id)
    unaddressed = [m["source"] for m in msgs if m["sender"] == "?" or not m["receivers"]]
    if unaddressed:
        add("high", "envelope", f"{len(unaddressed)} message(s) missing a sender or receiver",
            "The orchestrator can't tell who asked or who should act, so the message is invisible to routing.",
            "Always set `sender` and `receiver` (or `receivers`); the validator requires both.", unaddressed)
    bad_ts = [m["source"] for m in msgs if not m["ts_ok"]]
    if bad_ts:
        add("medium", "envelope", f"{len(bad_ts)} message(s) with a malformed or naive timestamp",
            "Seen: '+00:00Z' (offset and Z together) and timestamps without a timezone.",
            "Write `datetime.now(timezone.utc).isoformat()` or comms.now_iso(); never append 'Z' to an aware time.", bad_ts)
    unknown_agents = sorted({a for m in msgs for a in [m["sender"], *m["receivers"]]
                             if a and a not in KNOWN_IDS and a not in GROUPS and a not in ("?", "multi")})
    if unknown_agents:
        add("medium", "routing", "Messages addressed to agents that are not on the roster",
            "These names don't resolve to an agent folder, so nothing will ever pick them up.",
            "Use roster ids (see /api/comms/roster) or add an alias in comms.ALIASES.", unknown_agents)
    empty_q = [m["source"] for m in msgs if m["type"] == "FOUNDER_QUERY" and not m["body"]]
    if empty_q:
        add("high", "chat", f"{len(empty_q)} Founder quer(ies) with no readable text",
            "The agent receives 'No description' and answers a blank question.",
            "Put the text in `query` (ACP v1).", empty_q)

    # Unanswered chat
    by_thread: Dict[str, List[dict]] = {}
    for m in msgs:
        by_thread.setdefault(m["thread_id"], []).append(m)
    stale = []
    for m in msgs:
        if m["type"] != "FOUNDER_QUERY" or m["raw"].get("requires_reply") is False:
            continue
        expected = {a for r in m["receivers"] for a in expand(r)}
        replied = {x["sender"] for x in by_thread.get(m["thread_id"], []) if x["sender"] != "founder"}
        ts, _ = parse_ts(m["timestamp"])
        if expected - replied and ts and (now - ts).total_seconds() > 3600:
            stale.append(f"{m['id']} → waiting on {', '.join(sorted(expected - replied))}")
    if stale:
        add("medium", "chat", f"{len(stale)} Founder quer(ies) unanswered for more than 1 hour",
            "Replies only arrive when the orchestrator runs an inbox cycle.",
            "Run `python .claude/orchestrator/orchestrator_runner.py --inbox-cycle`.", stale)

    # Registry coverage
    in_use = set(seen)
    for c in contracts.values():
        in_use |= c["sends"] | c["receives"]
    undocumented = {t for t in in_use if t not in documented}
    if undocumented:
        add("medium", "protocol", f"{len(undocumented)} message type(s) used but not documented in inbox/README.md",
            "Agents and code use these types, but there's no schema for them, so each writer invents its own fields.",
            "Add a schema section per type to .claude/inbox/README.md (or retire the type).", undocumented)
    unvalidated = {t for t in in_use if allowed and t not in allowed}
    if unvalidated:
        add("high", "protocol", f"{len(unvalidated)} type(s) rejected by the inbox validator hook",
            "validate_inbox_message.sh would block these if it ran (it reads $CLAUDE_TOOL_INPUT_FILE_PATH, "
            "which Claude Code doesn't set, so today it silently passes everything — G-09b).",
            "Generate the allow-list from comms.MESSAGE_TYPES and read the hook payload from stdin.", unvalidated)
    retired = {t for t in seen if t in RETIRED_TYPES}
    if retired:
        add("low", "protocol", "Retired message types still on the bus", "Beta-1 plan §3.1 retires these.",
            "Stop emitting them; route through PIZZA_* instead.", retired)

    # Contracts between agents
    sends = {t for c in contracts.values() for t in c["sends"]}
    receives = {t for c in contracts.values() for t in c["receives"]}
    orphan_in = {t for t in receives - sends if t not in ("FOUNDER_MESSAGE", "FOUNDER_QUERY")}
    if orphan_in:
        add("medium", "contracts", "Types an agent expects to receive that no agent declares sending",
            "A COMMUNICATION.md lists these under 'Received', but no COMMUNICATION.md lists them under 'Sent'. "
            "Often it's a naming mismatch (e.g. SECURITY_INCIDENT vs INCIDENT_ALERT).",
            "Align the names, or add the sender's row.", orphan_in)
    orphan_out = {t for t in sends - receives}
    if orphan_out:
        add("low", "contracts", "Types an agent sends that no agent declares receiving",
            "Messages of these types land in the inbox with no declared consumer.",
            "Add the receiver's row to its COMMUNICATION.md.", orphan_out)
    top_level = {p.name for p in agents_dir.iterdir() if p.is_dir()} if agents_dir.exists() else set()
    missing_comm = sorted(a for a in top_level if a not in contracts)
    empty_comm = sorted(a for a, c in contracts.items() if not c["sends"] and not c["receives"])
    if missing_comm or empty_comm:
        add("medium", "contracts", "Agents without a usable COMMUNICATION.md",
            "Without it, nobody knows what this agent sends or expects.",
            "Write a Sent/Received table for each.",
            [f"{a} (missing)" for a in missing_comm] + [f"{a} (empty)" for a in empty_comm])
    if not (agents_dir / "founder_interface").exists():
        add("low", "roster", "`founder_interface` agent folder is missing",
            "CLAUDE.md links .claude/agents/founder_interface/, which doesn't exist.",
            "Either create it or point CLAUDE.md at the dashboard Comms Center.")

    registry = []
    for t in sorted(set(MESSAGE_TYPES) | in_use):
        registry.append({
            "type": t, "family": family(t), "seen": seen.get(t, 0),
            "documented": t in documented, "validated": t in allowed,
            "senders": sorted(a for a, c in contracts.items() if t in c["sends"]),
            "receivers": sorted(a for a, c in contracts.items() if t in c["receives"]),
            "retired": t in RETIRED_TYPES,
        })
    order = {"high": 0, "medium": 1, "low": 2}
    findings.sort(key=lambda f: order[f["severity"]])
    return {
        "generated": _iso(now),
        "summary": {s: sum(f["severity"] == s for f in findings) for s in order},
        "message_count": len(msgs),
        "findings": findings,
        "registry": registry,
    }


# ── Journal ───────────────────────────────────────────────────────────────────

def journal(pizzaforge_dir: Path, msgs: Optional[List[dict]] = None) -> List[dict]:
    """One timeline per pizza. Events marked approx=True have no timestamp of their own in the state."""
    kitchen = _read(pizzaforge_dir / "kitchen-state.json") or {}
    index = _read(pizzaforge_dir / "pizza-index.json") or {}
    slice_root = pizzaforge_dir / "pizzaslice"
    names = set(kitchen) | ({p.name for p in slice_root.iterdir() if p.is_dir()} if slice_root.exists() else set())
    archived = {}
    for outcome in ("delivered", "recycled", "trashed"):
        for entry in index.get(outcome, []) or []:
            archived[entry.get("pizza_name")] = (outcome, entry)

    pizzas = []
    for name in sorted(names):
        meta = kitchen.get(name, {})
        state = _read(slice_root / name / "pizza-state.json") or {}
        recipe = state.get("recipe") or {}
        pid = state.get("pizza_id") or meta.get("pizza_id")
        created, _ = parse_ts(meta.get("created_at"))
        updated, _ = parse_ts(state.get("last_updated"))
        events = []

        def ev(ts, kind, title, detail="", approx=False, **metrics):
            events.append({"ts": _iso(ts), "kind": kind, "title": title, "detail": detail,
                           "approx": approx, "metrics": metrics})

        ev(created or updated, "ordered", "Pizza ordered",
           recipe.get("project_objective") or recipe.get("task_scope") or "",
           approx=created is None, budget=recipe.get("ingredient_budget"),
           quality_target=recipe.get("quality_target"))
        for i, b in enumerate(state.get("bake_history") or []):
            bts, _ = parse_ts(b.get("timestamp") or b.get("completed_at"))
            ev(bts or updated, "bake", f"Bake #{b.get('bake_count', i + 1)}", b.get("summary", ""),
               approx=bts is None, quality=b.get("quality_score"), tokens=b.get("tokens_used"))
        for s in state.get("slice_results") or []:
            ok = s.get("success")
            ev(updated, "slice" if ok else "slice_failed",
               f"Slice {s.get('subtask_id', '?')} {'baked' if ok else 'failed'}",
               ", ".join(s.get("files_changed") or []), approx=True,
               quality=s.get("quality_score"), tokens=s.get("tokens_used"),
               iterations=s.get("iterations"), commits=s.get("git_commits"))
        for m in msgs or []:
            r = m["refs"]
            if (pid and r.get("pizza_id") == pid) or r.get("pizza_name") == name:
                ev(parse_ts(m["timestamp"])[0], "message", m["type"], m["body"][:200],
                   sender=m["sender"], receivers=m["receivers"])
        status = state.get("status") or "unknown"
        outcome, entry = archived.get(name, (None, None))
        if outcome == "delivered":
            ts, _ = parse_ts(entry.get("delivered_at"))
            ev(ts, "delivered", "Delivered to BoringDAO", entry.get("branch", ""),
               quality=entry.get("quality_score"), tokens=entry.get("tokens_used"), files=entry.get("files"))
        elif outcome in ("recycled", "trashed"):
            ts, _ = parse_ts(entry.get("archived_at"))
            ev(ts, outcome, "Recycled" if outcome == "recycled" else "Trashed",
               entry.get("reuse_hint") or entry.get("reason", ""),
               quality=entry.get("quality_achieved"), completeness=entry.get("completeness_pct"))
        elif status == "burnt":
            ev(updated, "burnt", "Burnt",
               f"lifecycle: {state['lifecycle_state']}" if state.get("lifecycle_state") else "",
               retries=state.get("retry_count"))
        elif status == "done":
            ev(updated, "baked", "Baked, awaiting verification", "", quality=state.get("quality_score"))
        events.sort(key=lambda e: e["ts"] or "")
        pizzas.append({
            "name": name, "pizza_id": pid, "project": state.get("project_name") or meta.get("project_name") or name,
            "status": outcome or status, "lifecycle": state.get("lifecycle_state"),
            "bake_count": state.get("bake_count") or meta.get("bake_count") or 0,
            "quality": state.get("quality_score"), "quality_target": recipe.get("quality_target"),
            "tokens": state.get("tokens_used"), "budget": recipe.get("ingredient_budget"),
            "started": _iso(created), "updated": _iso(updated), "events": events,
        })
    pizzas.sort(key=lambda p: p["updated"] or p["started"] or "", reverse=True)
    return pizzas
