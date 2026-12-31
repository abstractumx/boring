# Orchestrator DAO

The Orchestrator DAO is the Founder's single point of contact. This folder holds the code that carries a
Founder message to the C-level table, asks each seat once, files the replies and accounts for every cent.

**Updated 2026-12-31.** This page replaces the May 2026 description of polling daemons, which were never part of
Beta 1 (decision D-019). The daemon files are still in the folder; see [Older files](#older-files-in-this-folder).

## What runs

| File | What it does |
|---|---|
| [`orchestrator_runner.py`](orchestrator_runner.py) | One cycle over the inbox: who owes a reply, the model calls, the spend guard, the ledger, the cycle state |
| [`inbox.py`](inbox.py) | Inbox lifecycle: `inbox/` → `processing/` → `done/`, atomic moves, one cycle at a time |
| [`comms.py`](comms.py) | Message protocol (ACP/1), roster, threads, the Founder's scope (Orchestrator DAO + C-level), who owes a reply |
| [`founder_dashboard_server.py`](founder_dashboard_server.py) | The API behind the Founder console ([reference](FOUNDER_DASHBOARD.md)) |
| [`machine.py`](machine.py) | This computer's CPU/RAM turned into limits on parallel work |

Nothing polls. A cycle starts in one of three ways:

1. **On send.** `POST /api/comms/send` writes the Founder's message and starts a cycle scoped to that message.
2. **"Run cycle"** in the console (`POST /api/cycle/run`): every Founder message still waiting.
3. **`make cycle`** from a terminal: the same, without the console.

## What one cycle does

1. Takes the cycle lock (`inbox/.cycle.lock`). A second cycle started meanwhile is refused.
2. Puts back in the queue any file an interrupted cycle left in `inbox/processing/`.
3. Walks the queued messages, oldest first. For each `FOUNDER_QUERY`:
   - works out **who still owes a reply**: the addressed seats, minus those that already answered. If the Founder
     wrote again later in the same thread to a seat, the later message covers the earlier one. An FYI owes nothing;
   - if nobody owes anything, moves the message to `done/` without a call;
   - if the message is outside the cycle's scope, leaves it queued;
   - otherwise claims it (`processing/`), asks the owing seats in parallel, and files each reply in
     `war_room/response_<seat>_<message id>.json`.
4. A seat that failed for a reason worth retrying (spend cap, API error, no key) sends the message back to the
   queue; the next cycle asks only that seat. A refusal by the model is filed once as a note and not retried.
5. Writes the report to `status/cycle_state.json` (what the console shows) and a line per step to
   `logs/orchestrator.log`.

Only `council` (the eight seats), single seats and `orchestrator` can be addressed by the Founder (D-021).
Older message types (`TASK_REQUEST`, governance reviews) are handled only with `--all-types`.

## What a seat receives

- **System prompt:** the seat's own `agents/<seat>/prompt.md`, followed by the table rules in `comms.CHAT_RULES`:
  answer in the language of the Founder's latest message; no tools are available, so no tool calls and no action
  described as done; nothing invented; plain markdown, about 250 words.
- **User turn:** the Founder's message, its intent and priority, who else was asked, and the thread so far.
- The Orchestrator DAO also receives a `LIVE STATE` block with facts from the bus and the ledger (what is waiting,
  what was spent), so that it reports instead of guessing.

Model, effort and reply limit come from `config.yaml → table` (Claude Sonnet for every seat and for the
Orchestrator DAO). The request carries `model`, `max_tokens`, `system`, `messages` and
`output_config.effort`; no sampling or thinking parameters.

## Spend guard

Before every call the worst case (estimated input plus the full reply limit, priced from
`config.yaml → unit_costs_usd`) is reserved against two caps:

| Cap | Where | Default |
|---|---|---|
| Per cycle | `cost_policy.per_cycle_usd_cap` | 1.00 USD |
| Per day | `cost_policy.daily_usd_cap`, lowered (never raised) by `BORING_DAILY_USD_CAP` (`make up CAP=1`) | 10.00 USD |

If the reservation does not fit, the call is not made and the seat is reported as "spend cap". After a call the
real cost, from the `usage` the API returns, is written to `cost_logs/agent_costs_<date>.json` before anything
else can fail. That ledger is the only source the console reads for spend.

## The API key

The process must have `ANTHROPIC_API_KEY` in its environment. It gets there only through `make up`, which exports
`.env` into its own shell. The API never reads `.env` by itself (`serve()` passes `load_dotenv=False`), and
`make console` starts the stack with no key. Without a key a message is queued, "Run cycle" answers 409, and
nothing is spent.

## Commands

```bash
make up CAP=1        # API + console with the key from .env; today's spend may not pass 1 USD
make console         # API + console without a key: nothing can be spent
make cycle           # one cycle from the terminal, over every Founder message still waiting
make down

# The runner directly (the key must already be in the environment):
.venv/bin/python .claude/orchestrator/orchestrator_runner.py --only <message id> [<message id> …]
.venv/bin/python .claude/orchestrator/orchestrator_runner.py --all-types      # also older message types
.venv/bin/python .claude/orchestrator/orchestrator_runner.py --daily-report   # writes orchestrator_reports/daily_<date>.md
```

## Where things are written

| Path (under `.claude/`) | Content |
|---|---|
| `inbox/`, `inbox/processing/`, `inbox/done/`, `inbox/archive/` | Messages by state ([inbox README](../inbox/README.md)) |
| `war_room/response_<seat>_<id>.json` | Replies of the seats |
| `cost_logs/agent_costs_<date>.json` | Cost ledger |
| `status/cycle_state.json` | Last cycle report and the outcome of each message |
| `logs/orchestrator.log` | Cycle log |

All of these are runtime data and are not committed.

## Tests

`tests/test_inbox.py`, `tests/test_cycle.py`, `tests/test_comms.py`. Every test runs on temporary folders with a
fake client: none touches the real inbox, the real ledger or the real API.

## Older files in this folder

Kept for reference, not started by anything in Beta 1:

- `*_daemon.py`, `agent_daemon_base.py`, `agent_launcher.py`, `daemon.py`, `work_discovery.py`, `agent_goals.py`:
  per-agent polling daemons (D-019: no polling daemons).
- `scheduler.sh`, `dispatch_to_maestro.py`, `cfo_budget_enforcement.py`, `ciso_security_enforcement.py`,
  `cro_risk_enforcement.py`: the hand-off to PizzaForge and the vetoes, called only from `scheduler.sh` and not
  from a cycle (gap G-64). Phase 3 replaces them with one channel between the two orchestrators.
- `AGENT_AUTONOMY.md`, `SYSTEM_ARCHITECTURE.md`, `SYSTEM_COMPLETE.md`, `OPTION_B_SUMMARY.md`, `PHASE3_SUMMARY.md`,
  `MESSAGE_PROTOCOL.md`, `GOVERNANCE_ENFORCEMENT.md`, `BUDGET_NEGOTIATION_IMPLEMENTATION.md`: design notes from
  May 2026. Where they disagree with this page or with [`PJ-TRACK/TRACKER.md`](../../PJ-TRACK/TRACKER.md), the
  tracker is right.
