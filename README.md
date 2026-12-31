# BoringDAO × PizzaForge

**An organization run by AI agents, with its own software house.**
BoringDAO is the governance layer: an executive council of AI agents with budget, security, risk and legal vetoes.
PizzaForge is the coding factory: it plans a feature, builds it in slices, tests it and delivers a reviewable branch.
The two talk only through typed JSON messages in a shared inbox. The Founder (a human) has the final say on everything.

> **Status: Beta 1 in progress (updated 2026-12-31).** The first stretch of the turn is built: the Founder writes from
> the console, the C-level table answers, and every model call is capped and logged. It is verified with a stand-in
> model; **the first run against the real API has not been made yet.** The rest of the turn (discussion and decision,
> hand-off to PizzaForge, a measured bake, delivery) is not built. The Solana DAO is planned for Beta 2 and is not
> started. Live status: [`PJ-TRACK/TRACKER.md`](PJ-TRACK/TRACKER.md).

![Founder console: the Round Table](docs/images/console-round-table.png)

*The Round Table after one cycle. Demo data: the replies were written by a test stand-in, not by a model.*

---

## Contents

- [How it works](#how-it-works)
- [The agent organization](#the-agent-organization)
- [Founder console](#founder-console)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Known issues](#known-issues)
- [Roadmap](#roadmap)
- [Documentation](#documentation)
- [Security](#security)
- [License](#license)

---

## How it works

The Beta 1 target is **one complete turn on one feature**: the Founder puts a question to the table; the C-level
answer and, on request, discuss; the Orchestrator DAO writes a synthesis and a proposal; the Founder approves; only
then the request goes to PizzaForge, which builds the feature, measures it and delivers a branch; the Founder
accepts or rejects.

```
Founder (console)
   │  message to the C-level table, or to the Orchestrator DAO alone
   ▼
Orchestrator DAO ──► C-level table   CEO · COO · CTO · CIO · CISO · CRO · CFO · Legal
   │                   each seat answers once, from its own role          ← built
   │                   second round on request ("Discuss")                ← Phase 2
   │                   CFO / CISO / CRO veto, Legal hold                  ← Phase 2
   │  synthesis + proposal ──► the Founder approves                       ← Phase 2
   │  PIZZA_REQUEST {approved budget, repo, goal, test command}           ← Phase 3
   ▼
Orchestrator Forge (Maestro) ─► plan ─► slices ─► dev loop (read · write · run tests) ─► merge   ← Phase 4
   │  PIZZA_STATUS … PIZZA_COMPLETED {branch, cost, tokens, quality}
   ▼
Orchestrator DAO ──► Founder: ACCEPT (merge) | REJECT (recycle) ──► cost ledger + decisions.log   ← Phase 5
```

Two rules shape everything:

- **The Founder talks to one point of contact.** The Founder writes only to the Orchestrator DAO and to the eight
  C-level seats, and reads only what the C-level say. Nothing below the C-level is shown or addressable.
- **Two orchestrators, one channel.** The Orchestrator DAO (`orchestrator`) and the Orchestrator Forge (`maestro`)
  are the only link between BoringDAO and PizzaForge. The Founder never addresses PizzaForge.

**What runs today**

| Piece | State |
|---|---|
| Founder console (React) | Runs: 5 sections, 15 tabs, live data from the API |
| Dashboard API (Flask) | Runs on `:8765` |
| Founder → table → replies | Built. Verified with a stand-in model and with the real SDK against a local stand-in server; first live run pending |
| Spend caps and cost ledger | Built: per-cycle and daily USD caps are checked before every call; real usage is logged |
| Table discussion, synthesis, Founder decision | Not built (Phase 2) |
| One channel Orchestrator DAO ⇄ Orchestrator Forge | Not built: 1 of 7 message types complies (Phase 3) |
| PizzaForge engine (`chef`, LangGraph bake graph) | Runs, but usage, quality and merge are placeholders (Phase 4) |
| Delivery: accept or reject in the console | Not built (Phase 5) |
| Rules-first governance gate | After Beta 1 |
| Solana DAO contracts | Beta 2, not started |

## The agent organization

39 agents in 6 teams, defined in [`.claude/agents/`](.claude/agents/) (one folder per agent: role, identity, prompt, communication contract).

| Team | Agents | Role |
|---|---|---|
| Founder | 1 | Human interface; final authority, can override any agent |
| Executive Council | 8 | CEO, CTO, CFO, CISO, COO, CIO, CRO, Legal: strategy, architecture, budget, security, risk, legal |
| Operations | 9 | Orchestrator DAO, PM, Lead Dev, Dev 1–3, QA, QA Verifier, Marketing |
| CISO Security Cell | 7 | Security analyst/architect, incident response, GRC, threat intel, pentest, risk & compliance |
| Workflow Economist | 5 | Cost / time / quality trade-offs, bottlenecks, forecasting, resource allocation |
| PizzaForge Kitchen | 9 | Orchestrator Forge (Maestro), specialist consultants and the dev agents that build the code |

**Rules of authority** (full text in [`.claude/markdown/ORGANIZATION.md`](.claude/markdown/ORGANIZATION.md)):

- **Founder** has final say on everything.
- **CFO** holds a financial veto on actions above the cost threshold; **CISO** a security veto; **CRO** a risk veto;
  **Legal** can place a legal hold. Only the Founder overrides them.
- **Orchestrator DAO** is the Founder's point of contact: it carries messages to the table and, once a decision is
  approved, to the Orchestrator Forge. It never overrides the Founder.

These are the rules of the organization. In code today the table answers the Founder; vetoes, holds and the
cost-consultation message (`COST_ESTIMATE_REQUEST` to the CFO) are not enforced yet (Phases 2 and 3). What is
enforced is the spend: no model call is made if it could exceed the per-cycle or the daily cap.

Nothing polls. Only the eight C-level seats and the Orchestrator DAO are called, and only when the Founder sends a
message or runs a cycle; the other agents are definitions (prompts and roles) that no process starts in Beta 1.

Messages are JSON envelopes (protocol ACP/1: `id`, `thread_id`, `in_reply_to`, `receivers`, `intent`, `priority`, `refs`)
described in [`.claude/inbox/README.md`](.claude/inbox/README.md).

## Founder console

A React dashboard for the Founder, served by Vite and backed by the Flask API.

| Section | Tabs | What it shows |
|---|---|---|
| Overview | Pulse · Workload | Today's spend against the cap, what is waiting for a cycle, the last cycle message by message, calls and spend per seat |
| Round Table | The Table · Orchestrator DAO · Executives · Decisions | The Founder's only two lines: the C-level table and the Orchestrator DAO. Threads, who still owes a reply, "Run cycle" |
| Forge | Kitchen · Journal | Pizzas (features) in PizzaForge and the per-pizza delivery journal |
| Operations | Missions · Ops Log · Usage | Task board, C-level activity feed, token usage |
| System | Command Web · DAO ⇄ Forge · Protocol Audit · Config | The organization as a 3D web with its message flows, the two-orchestrator rule against what the code does, protocol audit, `config.yaml` |

**How a message is answered.** Sending a message from the Round Table writes it to the inbox and starts one
Orchestrator DAO cycle scoped to that message. Each addressed seat is asked once; replies appear in the thread.
A seat that fails is retried alone with "Run cycle"; an FYI asks for no reply and costs nothing. Before every
model call the worst case is checked against the per-cycle and daily USD caps, and the real cost goes to the
ledger in `.claude/cost_logs/`, which is the only source the console reads for spend. Without an API key in the
API's environment, messages are queued and nothing is spent.

The header shows whether a cycle is running or the key is missing; the footer shows today's spend. The sidebar
shows this machine's CPU/RAM load and how much work it can run in parallel (see [Configuration](#configuration)).

| Overview | Command Web |
|---|---|
| ![Overview: spend, queue and the last cycle](docs/images/console-overview.png) | ![Command Web: the organization as a 3D web](docs/images/console-command-web.png) |

*Demo data, as above. The design system is "Aurea": golden-ratio layout, Ink & Brass palette, Ubuntu Sans.*

## Repository layout

```
.claude/
  agents/            one folder per agent (prompt, role, communication contract)
  orchestrator/      Orchestrator DAO cycle, inbox lifecycle, dashboard API, comms protocol, machine profile
  inbox/             shared message bus (JSON files; runtime, not committed): queued here, then processing/, then done/
  war_room/          replies of the seats to the Founder
  cost_logs/         cost ledger, one file per day (runtime, not committed)
  memory/            decisions.log (append-only) and finance notes
  config.yaml        budgets, model tiers, table settings, prices, paths, machine limits
src/
  backend/pizzaforge/kitchen/   PizzaForge engine: `chef` CLI, LangGraph bake graph, agents, model router, pricing
  backend/bridge/               DAO ⇄ PizzaForge bridge
  frontend/                     Founder console (React 18, TypeScript, Vite, Tailwind, Recharts)
scripts/stack.sh     start and stop the local stack (used by the Makefile)
Makefile             make up · console · down · status · cycle · test
tests/               pytest suite (fake model, no network, no real .claude/ writes)
docs/                architecture paper (PDF/TeX), guides, images
PJ-TRACK/            tracker (status, WIP, gaps, session log), impact assessment and the Beta plan
```

## Quick start

**Requirements:** Python 3.11+, Node.js 20+, an Anthropic API key (only for real agent calls).

```bash
# 1. Install (once)
python3.11 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
(cd src/frontend && npm install)

# 2. Secrets (never commit .env)
cp env.example .env         # then set ANTHROPIC_API_KEY

# 3. Start the API (http://127.0.0.1:8765) and the Founder console (http://localhost:5173)
make up CAP=1               # CAP=1: no model call may take today's spend over 1 USD
```

Then open http://localhost:5173, go to **Round Table**, write a question and send it. Stop with `make down`.

| Command | What it does |
|---|---|
| `make up` | Exports `.env` into its own shell and starts the API and the console in the background (logs and pid files in `.local/run/`). If they are already running, it restarts them. Says whether a key was found, never its value |
| `make up CAP=1` | Same, and refuses any model call that would take today's spend over 1 USD. `CAP` can only lower the daily cap in `config.yaml` |
| `make console` | Starts both without reading `.env`: the console works, the API has no key, messages are queued and nothing can be spent |
| `make status` | What is running |
| `make down` | Stops what `make up` or `make console` started |
| `make cycle` | One Orchestrator DAO cycle from the terminal, over every Founder message still waiting |
| `make test` | Python tests, console type-check and build. No API key needed: every test uses a fake model |

Without `.env` the stack still starts: the console works, messages are queued, and nothing is spent.
The key reaches the API only through `make up`: the API does not read `.env` by itself (Flask would, so it is
switched off in `founder_dashboard_server.serve`).
Change the ports with `BORING_API_PORT` and `BORING_WEB_PORT`.

**What one question costs.** A question to the whole table is eight calls to Claude Sonnet, estimated at 0.10 to
0.20 USD in total (an estimate: no live run has been measured yet). One cycle can never spend more than
`per_cycle_usd_cap` (1 USD) and one day never more than `daily_usd_cap` (10 USD).

**PizzaForge CLI** (`chef`, installed by step 1):

```bash
chef new <pizza>            # create a pizza (feature) to bake
chef start <pizza> --dry-run
chef status                 # all pizzas
chef inspect <pizza>        # state, slices, quality
chef health                 # engine health check
chef cancel <pizza>         # kill switch
```

`chef` is a development tool: in the target design PizzaForge takes orders only from the Orchestrator DAO.
See [`docs/CHEF_QUICKSTART.md`](docs/CHEF_QUICKSTART.md) for the full command list.

## Configuration

Everything lives in [`.claude/config.yaml`](.claude/config.yaml):

| Section | What it controls |
|---|---|
| `cost_policy` | Daily USD cap, per-cycle USD cap, per-bake token cap, legacy daily token cap, warning thresholds, CFO approval threshold |
| `model_tiers` | Which Claude model each kind of work uses (Opus for architecture/security, Sonnet for features, Haiku for routine) |
| `table` | The Round Table: model tier (Sonnet for every seat and the Orchestrator DAO), effort, reply length limit |
| `unit_costs_usd` | USD per million tokens for each model; the ledger prices real usage with these |
| `machine` | How much work runs in parallel on this computer: reserved cores/RAM, RAM per dev loop, max parallel agents |
| `paths`, `reporting` | Runtime folders and report cadence |

Token caps are a **spending** limit and do not depend on hardware (models run on Anthropic's servers).
CPU and RAM only bound concurrency; [`machine.py`](.claude/orchestrator/machine.py) turns them into limits
that the orchestrator applies and the sidebar displays.

## Known issues

- **No live run yet.** The path Founder → table → replies is tested with a fake model (90 tests) and with the real
  SDK against a local stand-in server, never against the real API.
- **The table does not discuss or decide yet.** Seats answer the Founder; they do not answer each other, and nothing
  closes a decision (G-70).
- **G-63: the two-orchestrator rule is not in the code.** Six of seven message types still cross the DAO/Forge
  boundary without going Orchestrator DAO ⇄ Orchestrator Forge.
- **The bake is not measured.** Token usage, quality and merge in PizzaForge are placeholders (G-10, G-11, G-12),
  and slices are built one after another in one worktree (G-62).
- **Older message types are not handled by default.** `TASK_REQUEST` and governance reviews run only with
  `orchestrator_runner.py --all-types`.
- **Some views still show constants.** The Forge metrics and part of the Usage tab are not live yet (G-42).
- **Many older documents describe designs that were not built** (polling daemons, a three-panel dashboard). Where
  this README, the tracker and an older document disagree, the tracker is right (G-07).

The full list, with priorities, is the gap register in [`PJ-TRACK/TRACKER.md`](PJ-TRACK/TRACKER.md).

## Roadmap

Beta 1 was cut on 2026-12-31 to one complete turn on one feature (decision D-028), in six phases:

| Phase | Goal | State |
|---|---|---|
| 0 Order | Clean repository, decisions logged, old launch agents removed | Done |
| 1 The table really answers | Inbox lifecycle, cycle on send, Sonnet for every seat, spend caps, `make up` | Built; live run pending |
| 2 The table discusses and decides | "Discuss" second round, synthesis and proposal, vetoes, Founder decision | Next |
| 3 One channel DAO ⇄ Forge | Typed messages; only the two orchestrators cross the boundary | Planned |
| 4 A real, measured bake | Sandbox repository, tool-using developer, real usage, real merge, measured quality | Planned |
| 5 Delivery | Diff, tests and cost in the console; accept or reject | Planned |
| 6 Close-out | `CLAUDE.md` rewritten on what runs, runbook, milestones re-cut | Planned |
| After Beta 1 | Rules-first governance (scans, licenses, risk tiers), parallel developers | |
| **Beta 2** | The Solana DAO (Anchor/Rust), built *with* the factory | |

The original plan (milestones M0–M6, exit criteria): [`PJ-TRACK/PROJECT_PLAN_BETA.md`](PJ-TRACK/PROJECT_PLAN_BETA.md).

## Documentation

| Document | Content |
|---|---|
| [`PJ-TRACK/TRACKER.md`](PJ-TRACK/TRACKER.md) | Live status: WIP, next steps, milestones, gap register, session log |
| [`PJ-TRACK/IMPACT_ASSESSMENT.md`](PJ-TRACK/IMPACT_ASSESSMENT.md) | Impact assessment of 2026-12-31 (in Italian): what works, what does not, and the decisions taken |
| [`PJ-TRACK/PROJECT_PLAN_BETA.md`](PJ-TRACK/PROJECT_PLAN_BETA.md) | As-is assessment, gap analysis, original Beta 1 definition and milestones |
| [`.claude/orchestrator/README.md`](.claude/orchestrator/README.md) | The Orchestrator DAO cycle: what a cycle does, the inbox lifecycle, the spend guard |
| [`.claude/orchestrator/FOUNDER_DASHBOARD.md`](.claude/orchestrator/FOUNDER_DASHBOARD.md) | Dashboard API reference |
| [`.claude/inbox/README.md`](.claude/inbox/README.md) | Message format, ACP/1, inbox lifecycle |
| [`.claude/markdown/ORGANIZATION.md`](.claude/markdown/ORGANIZATION.md) | Chain of command, roles, authority rules |
| [`.claude/memory/decisions.log`](.claude/memory/decisions.log) | Every decision, append-only (`D-0xx`) |
| [`docs/SECURITY_API_KEYS.md`](docs/SECURITY_API_KEYS.md) | Where the API key lives and how it reaches the API |
| [`docs/ARCHITECTURE_BORINGDAO_PIZZAFORGE.pdf`](docs/ARCHITECTURE_BORINGDAO_PIZZAFORGE.pdf) | Architecture paper |
| [`CLAUDE.md`](CLAUDE.md) | Guidance for Claude Code sessions working in this repo |

## Security

- Secrets live only in `.env`. Every `.env*` file is gitignored. [`env.example`](env.example) lists the variables with placeholder values.
- The API key reaches the API only through `make up`, which exports `.env` into its own shell. The API never reads
  `.env` by itself, and `make console` starts the stack with no key at all.
- The API has no login, so it answers only this machine: it listens on `127.0.0.1` and refuses requests that come
  from a page on another site or through a foreign host name.
- Every model call is bounded by a per-cycle and a daily USD cap, checked before the call.
- Tests never reach the real API: the suite replaces the client and isolates the inbox, the replies and the ledger.
- Inbox, alerts, cost logs and orchestrator reports are runtime data and are gitignored.
- More: [`docs/SECURITY_API_KEYS.md`](docs/SECURITY_API_KEYS.md).

## License

[MIT](LICENSE) © 2026 Sebastiano Sidari.
