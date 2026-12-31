#!/usr/bin/env python3
"""
Orchestrator DAO runner: one cycle over the inbox, through the Anthropic SDK.

A cycle is started by the Founder console (scoped to one message when it is sent, or over
everything queued with "Run cycle") or from the command line. A cycle:

- takes queued messages one at a time (inbox/ -> processing/ -> done/) and never the same one twice;
- answers the Founder's messages (FOUNDER_QUERY), once per addressed seat, on the table model;
- checks both spend caps before every model call and logs the real usage after it;
- writes what happened to status/cycle_state.json, which the console reads.

Older task and governance messages are handled only when asked for (--all-types).
"""

import json
import math
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional

try:
    import anthropic
    from anthropic import Anthropic
except ImportError:
    print("❌ Anthropic SDK not installed. Install with: pip install anthropic")
    sys.exit(1)

try:
    from boringdao_tasks import create_task, log_execution
except ImportError:
    print("⚠️  Database module not available, continuing without DB logging")
    create_task = None

from kitchen.pricing import UnknownModelError, cost_from_usage, cost_usd
import comms
import inbox
import machine

# Paths (REPO_ROOT is the .claude directory)
REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / "agents"
INBOX_DIR = REPO_ROOT / "inbox"
WAR_ROOM_DIR = REPO_ROOT / "war_room"
LOGS_DIR = REPO_ROOT / "logs"
COST_LOGS_DIR = REPO_ROOT / "cost_logs"
CONFIG_FILE = REPO_ROOT / "config.yaml"
STATE_FILE = REPO_ROOT / "status" / "cycle_state.json"
REPORTS_DIR = REPO_ROOT / "orchestrator_reports"

LOGS_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOGS_DIR / "orchestrator.log"

LEGACY_TYPES = {"TASK_REQUEST", "COST_ESTIMATE_REQUEST", "SECURITY_REVIEW", "RISK_ASSESSMENT", "LEGAL_REVIEW"}
OUTCOMES_KEPT = 200

_ledger_lock = threading.Lock()
_client_lock = threading.Lock()
_client = None


def log(message: str):
    """Log to file and stdout."""
    line = f"[{datetime.now(timezone.utc).isoformat()}] {message}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def _write_json(path: Path, data) -> None:
    """Atomic write: a reader never sees a half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    os.replace(tmp, path)


# ── Configuration ─────────────────────────────────────────────────────────────

def load_cfg() -> dict:
    try:
        import yaml
        return yaml.safe_load(CONFIG_FILE.read_text()) or {}
    except Exception:
        return {}


def tier_model(tier: str) -> str:
    """Model ID of a tier, from config.yaml -> model_tiers. Model IDs are never written in code."""
    model = ((load_cfg().get("model_tiers") or {}).get(tier) or {}).get("model")
    if not model:
        raise RuntimeError(f"config.yaml: model_tiers.{tier}.model is not set")
    return model


def table_settings() -> dict:
    """How a seat answers the Founder: config.yaml -> table (D-026: Sonnet for every seat)."""
    table = load_cfg().get("table") or {}
    return {
        "model": tier_model(table.get("model_tier", "standard")),
        "effort": table.get("effort", "low"),
        "max_output_tokens": int(table.get("max_output_tokens", 4000)),
    }


def caps() -> dict:
    """Spend caps in USD. BORING_DAILY_USD_CAP can only lower the daily cap, never raise it."""
    policy = load_cfg().get("cost_policy") or {}
    daily = float(policy.get("daily_usd_cap", 10.0))
    override = os.environ.get("BORING_DAILY_USD_CAP")
    if override:
        try:
            daily = min(daily, float(override))
        except ValueError:
            daily = 0.0  # unreadable cap: spend nothing rather than guess
    return {"daily_usd": daily, "cycle_usd": float(policy.get("per_cycle_usd_cap", 1.0))}


def machine_agent_cap() -> int:
    """Parallel agent calls this machine supports right now (machine.limits -> agents_now)."""
    try:
        return machine.profile(load_cfg())["limits"]["agents_now"]
    except Exception as e:  # never block a cycle on a probe failure
        log(f"⚠️  machine profile unavailable ({e}); using {machine.DEFAULTS['max_parallel_agents']}")
        return machine.DEFAULTS["max_parallel_agents"]


# ── Client ────────────────────────────────────────────────────────────────────

def has_credentials() -> bool:
    """True when this process can reach the API. The key comes from the environment (make up)."""
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def get_client():
    global _client
    with _client_lock:
        if _client is None:
            _client = Anthropic(timeout=90.0, max_retries=1)
        return _client


# ── Cost ledger and spend guard ───────────────────────────────────────────────

def _ledger_file(day: Optional[str] = None) -> Path:
    return COST_LOGS_DIR / f"agent_costs_{day or datetime.now(timezone.utc).strftime('%Y-%m-%d')}.json"


def ledger_today() -> List[dict]:
    try:
        entries = json.loads(_ledger_file().read_text())
    except Exception:
        return []
    return entries if isinstance(entries, list) else [entries]


def spent_today() -> float:
    """USD already spent today (UTC), from the ledger: the single source of truth for cost."""
    return sum(float(e.get("cost_usd") or 0) for e in ledger_today())


def log_cost(agent: str, task_id: str, model: str, usage) -> float:
    """Log the exact cost of one API call (from response.usage) to cost_logs."""
    cost = cost_from_usage(model, usage)
    tokens = usage.input_tokens + usage.output_tokens
    now = datetime.now(timezone.utc)
    entry = {
        "timestamp": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "agent": agent,
        "task_id": task_id,
        "model": model,
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cache_read_input_tokens": getattr(usage, "cache_read_input_tokens", 0) or 0,
        "cache_creation_input_tokens": getattr(usage, "cache_creation_input_tokens", 0) or 0,
        "actual_tokens": tokens,
        "actual_cost_usd": round(cost, 6),
        "cost_usd": round(cost, 6),
    }
    with _ledger_lock:  # seats answer in parallel: one writer at a time
        entries = ledger_today()
        entries.append(entry)
        _write_json(_ledger_file(), entries)
    log(f"   Cost logged: {cost:.6f} USD ({tokens} tokens, {agent})")
    return cost


class BudgetRefused(Exception):
    """A model call would take the cycle or the day over its cap."""


class SpendGuard:
    """Checked before every model call. Counts today's ledger, this cycle's real spend and the
    worst case of the calls still in flight, so parallel seats cannot overshoot a cap together."""

    def __init__(self, daily_cap: float, cycle_cap: float, spent_before: float):
        self.daily_cap, self.cycle_cap, self.before = daily_cap, cycle_cap, spent_before
        self.spent = 0.0      # real cost of this cycle's finished calls
        self.reserved = 0.0   # worst case of calls in flight
        self.calls = 0
        self._lock = threading.Lock()

    def reserve(self, usd: float) -> None:
        with self._lock:
            cycle = self.spent + self.reserved + usd
            if cycle > self.cycle_cap:
                raise BudgetRefused(f"this call could take the cycle to ${cycle:.2f}, over its "
                                    f"${self.cycle_cap:.2f} cap")
            if self.before + cycle > self.daily_cap:
                raise BudgetRefused(f"this call could take today to ${self.before + cycle:.2f}, over the "
                                    f"${self.daily_cap:.2f} daily cap")
            self.reserved += usd

    def settle(self, reserved: float, actual: float, called: bool = True) -> None:
        with self._lock:
            self.reserved = max(0.0, self.reserved - reserved)
            self.spent += actual
            self.calls += 1 if called else 0


def new_guard() -> SpendGuard:
    c = caps()
    return SpendGuard(c["daily_usd"], c["cycle_usd"], spent_today())


def estimate_tokens(text: str) -> int:
    """Rough input size before a call (about 3 characters per token, on the safe side).
    Only the guard uses it; real cost always comes from response.usage."""
    return math.ceil(len(text) / 3)


# ── Asking one agent ──────────────────────────────────────────────────────────

@dataclass
class Reply:
    agent: str
    text: str = ""
    error: Optional[str] = None      # why there is no reply; the message stays queued and can be retried
    final: bool = False              # the outcome will not change on retry (the model declined)
    stop_reason: Optional[str] = None
    cost_usd: float = 0.0
    tokens: int = 0


def load_prompt(agent_name: str) -> Optional[str]:
    """The agent's system prompt (prompt.md), without its YAML front matter."""
    prompt_file = AGENTS_DIR / agent_name / "prompt.md"
    if not prompt_file.exists():
        # Sub-agents live under their lead (ciso/security_analyst, workflow_economist/quality_guardian, ...)
        prompt_file = next(AGENTS_DIR.glob(f"*/{agent_name}/prompt.md"), prompt_file)
    if not prompt_file.exists():
        return None
    text = prompt_file.read_text()
    if text.startswith("---"):
        # Front matter configures another runtime (tools, model, budget). None of it is true here.
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    return text.strip()


def live_state(bus: List[dict], guard: Optional[SpendGuard]) -> str:
    """Facts the Orchestrator DAO may speak from: open threads, who owes a reply, today's spend."""
    threads = comms.table_threads(bus)
    open_threads = [t for t in threads if t["state"] != "closed"]
    lines = ["\nLIVE STATE (from the message bus and the cost ledger; you know nothing else about today):",
             f"- Seats at the table: {', '.join(s.upper() for s in comms.TABLE_SEATS)}",
             f"- Threads with the Founder: {len(threads)}, of which {len(open_threads)} still owed a reply"]
    for t in open_threads[:8]:
        lines.append(f"  · \"{t['subject'][:80]}\": reply owed by {', '.join(t['awaiting'])}")
    c = caps()
    spent = (guard.before + guard.spent) if guard else spent_today()
    lines.append(f"- Spent today: ${spent:.4f} of the ${c['daily_usd']:.2f} daily cap; "
                 f"one cycle may spend at most ${c['cycle_usd']:.2f}")
    lines.append("- PizzaForge is reached only by you, through the Orchestrator Forge. Nothing is being built "
                 "unless a thread above says so.")
    return "\n".join(lines) + "\n"


def build_messages(agent_id: str, task_type: str, task: Dict, prompt: str, extra: str = "") -> tuple:
    """(system, user) for one call."""
    if task_type == "FOUNDER_QUERY":
        user = (f"MESSAGE FROM THE FOUNDER (id {task.get('id', 'unknown')}):\n"
                f"{comms.task_text(task)}\n{comms.chat_context(task)}{extra}")
        return prompt + comms.CHAT_RULES, user
    user = f"""
TASK TYPE: {task_type}
TASK ID: {task.get('id', 'unknown')}
PRIORITY: {task.get('priority', 'MEDIUM')}
DEADLINE: {task.get('deadline', 'TBD')}

TASK DESCRIPTION:
{comms.task_text(task) or 'No description'}
{extra}
YOUR ROLE: Execute this task according to your expertise.
OUTPUT: Provide detailed analysis, recommendations, or deliverable. You have no tools in this call.
"""
    return prompt, user


def ask(agent_id: str, task_type: str, task: Dict, guard: SpendGuard, *, model: Optional[str] = None,
        extra: str = "") -> Reply:
    """One model call for one agent: guard, call, ledger. Never raises; a failure is in Reply.error."""
    task_id = task.get("id", "task")
    prompt = load_prompt(agent_id)
    if not prompt:
        return Reply(agent_id, error="no prompt.md for this agent", final=True)
    if _client is None and not has_credentials():
        return Reply(agent_id, error="no API key in this process: start the stack with `make up`")
    try:
        settings = table_settings()
        model = model or settings["model"]
        system, user = build_messages(agent_id, task_type, task, prompt, extra)
        worst_case = cost_usd(model, estimate_tokens(system + user), settings["max_output_tokens"])
    except (RuntimeError, UnknownModelError) as e:
        return Reply(agent_id, error=f"configuration: {e}")
    try:
        guard.reserve(worst_case)
    except BudgetRefused as e:
        log(f"  ⛔ {agent_id}: {e}")
        return Reply(agent_id, error=f"spend cap: {e}")

    log(f"  📞 Asking {agent_id} about {task_id} ({model}, effort {settings['effort']})...")
    start = datetime.now(timezone.utc)
    try:
        response = get_client().messages.create(
            model=model,
            max_tokens=settings["max_output_tokens"],
            system=system,
            output_config={"effort": settings["effort"]},
            messages=[{"role": "user", "content": user}],
        )
    except anthropic.AuthenticationError:
        error = "the API rejected the key"
    except anthropic.PermissionDeniedError:
        error = "the API key may not use this model"
    except anthropic.NotFoundError:
        error = f"the API does not know the model '{model}'"
    except anthropic.RateLimitError:
        error = "rate limited by the API; try again in a minute"
    except anthropic.APIStatusError as e:
        error = f"API error {e.status_code}: {str(getattr(e, 'message', '') or '')[:200]}".rstrip(": ")
    except anthropic.APIConnectionError:
        error = "could not reach the API"
    except Exception as e:  # a fake or broken client: still never take the cycle down
        error = f"{type(e).__name__}: {e}"
    else:
        error = None
    if error:
        guard.settle(worst_case, 0.0, called=False)
        log(f"  ❌ {agent_id}: {error}")
        return Reply(agent_id, error=error)

    # The call is paid for from here on: record it before anything else can fail.
    try:
        cost = log_cost(agent_id, task_id, model, response.usage)
    except Exception as e:
        cost = worst_case  # count the worst case rather than nothing
        log(f"  ⚠️  could not write the ledger for {agent_id}: {e}")
    guard.settle(worst_case, cost)

    tokens = response.usage.input_tokens + response.usage.output_tokens
    elapsed = (datetime.now(timezone.utc) - start).total_seconds()
    stop = getattr(response, "stop_reason", None)
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    reply = Reply(agent_id, text=text, stop_reason=stop, cost_usd=cost, tokens=tokens)
    if stop == "refusal":
        details = getattr(response, "stop_details", None)
        category = getattr(details, "category", None)
        reply.text, reply.final = "", True
        reply.error = "the model declined to answer" + (f" (category: {category})" if category else "")
    elif not text:
        reply.error = f"empty reply (stop reason: {stop})"
    elif stop == "max_tokens":
        reply.text += "\n\n_(Cut off at the reply limit.)_"
    log(f"  {'✅' if not reply.error else '❌'} {agent_id.upper()}: {tokens} tokens, ${cost:.4f}, {elapsed:.1f}s"
        + (f" · {reply.error}" if reply.error else ""))
    return reply


def ask_many(agents: List[str], task_type: str, task: Dict, guard: SpendGuard, extras: Optional[Dict[str, str]] = None
             ) -> List[Reply]:
    """Ask several agents at once, capped by this machine's live headroom (config.yaml -> machine)."""
    if not agents:
        return []
    extras = extras or {}
    if len(agents) == 1:
        return [ask(agents[0], task_type, task, guard, extra=extras.get(agents[0], ""))]
    workers = max(1, min(len(agents), machine_agent_cap()))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda a: ask(a, task_type, task, guard, extra=extras.get(a, "")), agents))


def invoke_agent(agent_id: str, task_type: str, task_data: Dict, guard: SpendGuard, model: Optional[str] = None
                 ) -> Optional[str]:
    """Older call shape (task and governance handlers): the reply text, or None."""
    start = datetime.now(timezone.utc)
    reply = ask(agent_id, task_type, task_data, guard, model=model)
    if reply.error:
        return None
    if create_task:
        log_execution(task_id=task_data.get("id", "unknown"), agent_id=agent_id, tokens=reply.tokens,
                      duration=(datetime.now(timezone.utc) - start).total_seconds(),
                      model=model or table_settings()["model"], cost_usd=reply.cost_usd,
                      output=reply.text[:1000], status="COMPLETED")
    return reply.text


# ── Cycle state (read by the console) ─────────────────────────────────────────

def read_state() -> dict:
    try:
        state = json.loads(STATE_FILE.read_text())
    except Exception:
        return {}
    return state if isinstance(state, dict) else {}


def save_state(report: dict) -> None:
    """Write the cycle report, keeping the last outcome of every message across cycles."""
    outcomes = {**(read_state().get("outcomes") or {}), **report["messages"]}
    if len(outcomes) > OUTCOMES_KEPT:
        outcomes = dict(list(outcomes.items())[-OUTCOMES_KEPT:])
    _write_json(STATE_FILE, {**report, "outcomes": outcomes})


# ── Founder messages ──────────────────────────────────────────────────────────

def _file_reply(task_id: str, thread_id: str, reply: Reply) -> None:
    body = reply.text if not reply.error else f"_No reply: {reply.error}._"
    env = {
        "protocol": comms.PROTOCOL,
        "id": f"resp-{task_id}-{reply.agent}",
        "thread_id": thread_id,
        "in_reply_to": task_id,
        "response_to": task_id,
        "timestamp": comms.now_iso(),
        "type": "AGENT_RESPONSE",
        "agent": reply.agent,
        "sender": reply.agent,
        "receiver": "founder",
        "content": body,
    }
    if reply.error:
        env["status"] = "declined"
    _write_json(WAR_ROOM_DIR / f"response_{reply.agent}_{task_id}.json", env)


def handle_founder_query(path: Path, raw: Dict, guard: SpendGuard, report: dict, answer: bool) -> None:
    """Answer one Founder message, once per seat that still owes a reply (D-021, D-024)."""
    mid = raw.get("id")
    outcome = {"type": "FOUNDER_QUERY", "at": comms.now_iso(), "answered": [], "failed": {}, "state": "done"}
    if not mid or not comms.task_text(raw):
        inbox.done(INBOX_DIR, path)  # nothing to answer, or nothing to track it by
        report["messages"][mid or f"file:{path.name}"] = {**outcome, "note": "no id or no text"}
        return

    bus = comms.load_messages(INBOX_DIR, WAR_ROOM_DIR)
    me = next((m for m in bus if m["id"] == mid and m["source"] == f"inbox/{path.name}"), None)
    if me is None:
        report["left"] += 1
        return
    items = [m for m in bus if m["thread_id"] == me["thread_id"]]
    owed = comms.owes(items, me)
    if not owed:
        # Everyone answered, or the Founder wrote again in the thread: the later message carries it.
        inbox.done(INBOX_DIR, path)
        report["messages"][mid] = {**outcome, "note": "nothing owed"}
        return
    if not answer:
        report["left"] += 1
        return  # outside this cycle's scope: stays queued

    claimed = inbox.claim(INBOX_DIR, path)
    if claimed is None:
        return  # taken by someone else

    seats = [a for a in owed if a in comms.TABLE]
    for a in owed:
        if a not in comms.TABLE:  # the Founder's messages stop at the table (D-021)
            outcome["failed"][a] = "below the C-level: not asked"
    earlier = [m for m in items if comms._order(m) < comms._order(me)]
    task = {**raw, "thread_transcript": comms.thread_transcript(earlier, me["thread_id"])}
    extras = {"orchestrator": live_state(bus, guard)} if "orchestrator" in seats else {}
    log(f"  💬 FOUNDER_QUERY {mid} → {', '.join(seats) or 'nobody at the table'}")

    retry = False
    for reply in ask_many(seats, "FOUNDER_QUERY", task, guard, extras):
        if reply.error and not reply.final:
            outcome["failed"][reply.agent] = reply.error
            retry = True
            continue
        _file_reply(mid, me["thread_id"], reply)  # a final refusal is filed as a note, never re-billed
        if reply.error:
            outcome["failed"][reply.agent] = reply.error
        else:
            outcome["answered"].append(reply.agent)

    if retry:
        inbox.release(INBOX_DIR, claimed)
        outcome["state"] = "queued"
    else:
        inbox.done(INBOX_DIR, claimed)
    report["messages"][mid] = outcome
    log(f"  ✅ {len(outcome['answered'])}/{len(seats)} seat(s) answered {mid}"
        + (f"; not answered: {', '.join(outcome['failed'])}" if outcome["failed"] else ""))


# ── Older task and governance messages (only with --all-types) ────────────────

def handle_legacy(path: Path, task: Dict, guard: SpendGuard, report: dict) -> None:
    task_type, task_id = task.get("type"), task.get("id", "unknown")
    claimed = inbox.claim(INBOX_DIR, path)
    if claimed is None:
        return
    outcome = {"type": task_type, "at": comms.now_iso(), "answered": [], "failed": {}, "state": "done"}
    now = datetime.now(timezone.utc).isoformat()

    if task_type == "TASK_REQUEST":
        assignee = task.get("assignee", "pm")
        response = invoke_agent(assignee, task_type, task, guard)
        if response:
            outcome["answered"].append(assignee)
            out = REPO_ROOT / "outputs" / f"{task_id}_result.md"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(f"# Task Result: {task.get('task', 'Unknown')}\n\n**Task ID:** {task_id}\n"
                           f"**Assigned to:** {assignee}\n**Timestamp:** {now}\n\n## Output\n\n{response}")
            log(f"  ✅ Task result saved to outputs/{task_id}_result.md")
            if task.get("requires_approval"):
                council = ["cfo", "ciso", "cro"]
                replies = ask_many(council, "APPROVAL_REQUEST", task | {"content": response[:800]}, guard)
                reviews = {r.agent: (r.text or None) for r in replies}
                # A decision record, not a message: it goes to outputs/, never back into the inbox (G-56).
                _write_json(REPO_ROOT / "outputs" / f"approval_{task_id}.json", {
                    "id": f"approve-{task_id}", "type": "APPROVAL_DECISION", "timestamp": comms.now_iso(),
                    "source_task": task_id, "reviews": reviews,
                    "status": "APPROVED" if all(reviews.values()) else "NEEDS_REVISION"})
        else:
            outcome["failed"][assignee] = "no reply"
    else:
        agent = {"COST_ESTIMATE_REQUEST": "cfo", "SECURITY_REVIEW": "ciso", "RISK_ASSESSMENT": "cro",
                 "LEGAL_REVIEW": "legal"}[task_type]
        response = invoke_agent(agent, task_type, task, guard)
        if response:
            outcome["answered"].append(agent)
            _write_json(REPO_ROOT / "alerts" / f"{task_type.lower()}_{task_id}.json", {
                "type": task_type, "source_task": task.get("source_task", task_id), "reviewed_by": agent,
                "decision": response[:200], "timestamp": comms.now_iso()})
        else:
            outcome["failed"][agent] = "no reply"

    if outcome["failed"]:
        inbox.release(INBOX_DIR, claimed)
        outcome["state"] = "queued"
    else:
        inbox.done(INBOX_DIR, claimed)
    report["messages"][task_id] = outcome


def daily_report(guard: SpendGuard) -> None:
    """Daily status for the Founder, written from live facts by the economy model."""
    bus = comms.load_messages(INBOX_DIR, WAR_ROOM_DIR)
    task = {"id": f"daily-report-{datetime.now(timezone.utc).strftime('%Y%m%d')}", "priority": "normal",
            "task": "Write today's status report for the Founder: one page of markdown, facts only."}
    reply = ask("orchestrator", "DAILY_REPORT", task, guard, model=tier_model("economy"),
                extra=live_state(bus, guard))
    if reply.error:
        log(f"❌ Daily report not written: {reply.error}")
        return
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORTS_DIR / f"daily_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.md"
    out.write_text(reply.text + "\n")
    log(f"✅ Daily report written to {out.name}")


# ── The cycle ─────────────────────────────────────────────────────────────────

def run_orchestrator_cycle(inbox_cycle: bool = True, ping_cycle: bool = False, daily_report_cycle: bool = False,
                           only_ids: Optional[Iterable[str]] = None, all_types: bool = False) -> dict:
    """Run one cycle and return its report. `only_ids` limits model calls to those messages."""
    scope = sorted(set(only_ids)) if only_ids is not None else None
    report = {"ok": True, "running": True, "pid": os.getpid(), "started": comms.now_iso(), "finished": None,
              "scope": scope, "messages": {}, "left": 0, "calls": 0, "spent_usd": 0.0,
              "spent_today_usd": 0.0, "error": None}
    try:
        with inbox.cycle_lock(INBOX_DIR):
            log("=" * 70)
            log(f"🔄 ORCHESTRATOR DAO CYCLE START scope={scope or 'everything queued'}")
            guard = new_guard()
            save_state(report)
            try:
                recovered = inbox.recover(INBOX_DIR)
                if recovered:
                    log(f"  ♻️  {recovered} message(s) left in processing/ by an interrupted cycle are queued again")
                if inbox_cycle:
                    closed = inbox.done_ids(INBOX_DIR)
                    for path, raw in inbox.entries(INBOX_DIR):
                        mid, mtype = raw.get("id"), raw.get("type")
                        in_scope = scope is None or mid in scope
                        if mid and mid in closed:
                            inbox.done(INBOX_DIR, path)  # same id already handled: never twice
                        elif mtype == "FOUNDER_QUERY":
                            handle_founder_query(path, raw, guard, report, answer=in_scope)
                        elif all_types and in_scope and mtype in LEGACY_TYPES:
                            handle_legacy(path, raw, guard, report)
                        else:
                            report["left"] += 1
                if ping_cycle:
                    log("  ping cycle: no agent daemon runs in Beta 1, nothing to ping")
                if daily_report_cycle:
                    daily_report(guard)
            except Exception as e:
                report["ok"], report["error"] = False, f"{type(e).__name__}: {e}"
                log(f"❌ Cycle failed: {report['error']}")
            finally:
                report.update(running=False, finished=comms.now_iso(), calls=guard.calls,
                              spent_usd=round(guard.spent, 6), spent_today_usd=round(spent_today(), 6))
                save_state(report)
                log(f"🏁 CYCLE END: {guard.calls} call(s), ${guard.spent:.4f} spent, {report['left']} message(s) left")
    except inbox.CycleBusy as e:
        report.update(ok=False, running=False, finished=comms.now_iso(), error=str(e))
    return report


def main():
    """Command-line entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Orchestrator DAO runner: one cycle over the inbox")
    parser.add_argument("--inbox-cycle", action="store_true", default=True, help="Handle queued messages (default)")
    parser.add_argument("--only", nargs="+", metavar="ID", help="Limit model calls to these message ids")
    parser.add_argument("--all-types", action="store_true",
                        help="Also handle older TASK_REQUEST and governance review messages")
    parser.add_argument("--ping-cycle", action="store_true", help="Agent ping cycle (no-op in Beta 1)")
    parser.add_argument("--daily-report", action="store_true", help="Write the daily report")
    args = parser.parse_args()

    try:
        report = run_orchestrator_cycle(inbox_cycle=args.inbox_cycle, ping_cycle=args.ping_cycle,
                                        daily_report_cycle=args.daily_report, only_ids=args.only,
                                        all_types=args.all_types)
        if report["error"]:
            log(f"❌ {report['error']}")
        sys.exit(0 if report["ok"] else 1)
    except KeyboardInterrupt:
        log("⚠️  Orchestrator interrupted by user")
        sys.exit(130)


if __name__ == "__main__":
    main()
