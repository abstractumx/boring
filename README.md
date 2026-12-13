# BoringDAO × PizzaForge

**An organization run by AI agents, with its own software house.**
BoringDAO is the governance layer: an executive council of AI agents with budget, security, risk and legal vetoes.
PizzaForge is the coding factory: it plans a feature, builds it in slices, tests it and delivers a reviewable branch.
The two talk only through typed JSON messages in a shared inbox. The Founder (a human) has the final say on everything.

> **Status: Beta 1 in progress.** The Founder console, the agent org, the inbox protocol and the
> PizzaForge engine exist and run locally. The end-to-end "feature request → reviewed branch" loop is not finished yet.
> The Solana DAO is planned for Beta 2 and is not started. Live status: [`PJ-TRACK/TRACKER.md`](PJ-TRACK/TRACKER.md).

![Founder console: Command view](docs/images/console-command.png)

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

The Beta 1 target, in one sentence: *the Founder submits a feature request from the dashboard; governance approves it
(or escalates); PizzaForge builds it in isolated slices, runs real tests and scans, and delivers a branch with an
accurate cost report; the Founder accepts (merge) or rejects (recycle).*

```
Founder (dashboard)
   │  FEATURE_REQUEST {repo, goal, budget, priority}
   ▼
Orchestrator ──► Governance gate
   │               CFO   cost within per-bake cap and daily budget
   │               CISO  repo allowlisted, no forbidden paths or deps
   │               CRO   risk tier
   │               borderline → council (LLM) → still unsure → Founder escalation
   │  PIZZA_REQUEST (approved, budget attached)
   ▼
PizzaForge Maestro ─► plan ─► slices ─► dev loop (read · write · run tests) ─► merge ─► verify
   │  PIZZA_STATUS … PIZZA_COMPLETED {branch, cost, tokens, quality}
   ▼
Founder: ACCEPT (merge) | REJECT (recycle)  ──► cost ledger + decisions.log
```

**What runs today**

| Piece | State |
|---|---|
| Founder console (React) | Runs: 9 views, live data from the API |
| Dashboard API (Flask) | Runs on `:8765` |
| Agent chat (Founder → agents, threaded) | Works end to end; verified with a stubbed model |
| Orchestrator inbox cycle | Runs, but read [Known issues](#known-issues) before a real cycle |
| PizzaForge engine (`chef`, LangGraph bake graph) | Runs; slices are built one at a time, not yet in parallel worktrees |
| Rules-first governance gate | Planned (M3) |
| Solana DAO contracts | Beta 2, not started |

## The agent organization

39 agents in 6 teams, defined in [`.claude/agents/`](.claude/agents/) (one folder per agent: role, identity, prompt, communication contract).

| Team | Agents | Role |
|---|---|---|
| Founder | 1 | Human interface; final authority, can override any agent |
| Executive Council | 8 | CEO, CTO, CFO, CISO, COO, CIO, CRO, Legal: strategy, architecture, budget, security, risk, legal |
| Operations | 9 | Orchestrator, PM, Lead Dev, Dev 1–3, QA, QA Verifier, Marketing |
| CISO Security Cell | 7 | Security analyst/architect, incident response, GRC, threat intel, pentest, risk & compliance |
| Workflow Economist | 5 | Cost / time / quality trade-offs, bottlenecks, forecasting, resource allocation |
| PizzaForge Kitchen | 9 | Maestro, specialist consultants and the dev agents that build the code |

**Rules of authority** (full text in [`.claude/markdown/ORGANIZATION.md`](.claude/markdown/ORGANIZATION.md)):

- **Founder** has final say on everything.
- **CFO** holds a financial veto on actions above the cost threshold; **CISO** a security veto; **CRO** a risk veto;
  **Legal** can place a legal hold. Only the Founder overrides them.
- **Orchestrator** routes the inbox every 5 minutes and enforces those vetoes; it never overrides the Founder.
- Any action estimated above the token threshold needs a `COST_ESTIMATE_REQUEST` to the CFO first.

Messages are JSON envelopes (protocol ACP/1: `id`, `thread_id`, `in_reply_to`, `receivers`, `intent`, `priority`, `refs`)
described in [`.claude/inbox/README.md`](.claude/inbox/README.md).

## Founder console

A React dashboard for the Founder, served by Vite and backed by the Flask API.

| View | What it shows |
|---|---|
| Command | Iron triangle (cost · time · quality), agent utilization, budget gauge, orchestrator health |
| Architecture | The agent web around the orchestrator, and the DAO ⇄ Forge wiring |
| Bake Sim | A simulated walk through every node of the bake graph |
| Forge | Pizzas (features) in PizzaForge, specialist reports, active bake |
| Ops Log | Sessions, tokens per session, recent inbox activity |
| Missions | Kanban of tasks |
| Comms | Message globe, threaded agent chat, per-pizza delivery journal, live protocol audit |
| Logistics | Token usage, model mix, cache hit rate, bake status |
| Config | `config.yaml`, model tiers |

The sidebar shows this machine's CPU/RAM load and how much work it can run in parallel (see [Configuration](#configuration)).

| Architecture | Comms |
|---|---|
| ![Architecture view](docs/images/console-architecture.png) | ![Comms globe](docs/images/console-comms-globe.png) |

## Repository layout

```
.claude/
  agents/            one folder per agent (prompt, role, communication contract)
  orchestrator/      orchestrator cycle, dashboard API, comms protocol, governance enforcement, machine profile
  inbox/             shared message bus (JSON files; runtime, not committed)
  war_room/          agent replies to Founder queries
  memory/            decisions.log (append-only) and finance notes
  config.yaml        budgets, model tiers, paths, machine limits
src/
  backend/pizzaforge/kitchen/   PizzaForge engine: `chef` CLI, LangGraph bake graph, agents, model router, pricing
  backend/bridge/               DAO ⇄ PizzaForge bridge
  frontend/                     Founder console (React 18, TypeScript, Vite, Tailwind, Recharts)
tests/               pytest suite (fake LLM, no network, no real .claude/ writes)
docs/                architecture paper (PDF/TeX), guides, images
PJ-TRACK/            tracker (status, WIP, gaps, session log) and the Beta plan
```

## Quick start

**Requirements:** Python 3.11+, Node.js 20+, an Anthropic API key (only for real agent calls).

```bash
# 1. Python environment
python3.11 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'

# 2. Secrets (never commit .env)
cp env.example .env         # then set ANTHROPIC_API_KEY
set -a; source .env; set +a  # export it to this shell

# 3. Dashboard API  → http://127.0.0.1:8765
.venv/bin/python .claude/orchestrator/founder_dashboard_server.py

# 4. Founder console → http://127.0.0.1:5173  (proxies /api to the API)
cd src/frontend && npm install && npm run dev
```

Change the API port with `BORING_API_PORT` (Vite reads the same variable for its proxy).

**Tests** (no API key needed; every test uses a fake model):

```bash
.venv/bin/python -m pytest -q
cd src/frontend && npx tsc --noEmit && npx vite build
```

**PizzaForge CLI** (`chef`, installed by step 1):

```bash
chef new <pizza>            # create a pizza (feature) to bake
chef start <pizza> --dry-run
chef status                 # all pizzas
chef inspect <pizza>        # state, slices, quality
chef health                 # engine health check
chef cancel <pizza>         # kill switch
```

See [`docs/CHEF_QUICKSTART.md`](docs/CHEF_QUICKSTART.md) for the full command list.

## Configuration

Everything lives in [`.claude/config.yaml`](.claude/config.yaml):

| Section | What it controls |
|---|---|
| `cost_policy` | Daily USD cap, per-bake token cap, legacy daily token cap, warning thresholds, CFO approval threshold |
| `model_tiers` | Which Claude model each kind of work uses (Opus for architecture/security, Sonnet for features, Haiku for routine) |
| `machine` | How much work runs in parallel on this computer: reserved cores/RAM, RAM per dev loop, max parallel agents |
| `paths`, `reporting` | Runtime folders and report cadence |

Token caps are a **spending** limit and do not depend on hardware (models run on Anthropic's servers).
CPU and RAM only bound concurrency; [`machine.py`](.claude/orchestrator/machine.py) turns them into limits
that the orchestrator applies and the sidebar displays.

## Known issues

Read these before running a **real** orchestrator cycle (`.claude/orchestrator/orchestrator_runner.py`), which calls the paid API:

- **G-60 — repeated spend.** `TASK_REQUEST` and governance messages have no processed state, so every cycle re-runs
  every open task (with the current inbox: about 44 model calls per cycle). Fix planned with the inbox lifecycle
  `new/ → processing/ → done/` (M1).
- **G-59 — polling step crash.** The cycle's final polling call logs its cost with the wrong arguments, so every cycle
  reports failure and that cost is not recorded.
- **G-62 — no parallel dev loops yet.** PizzaForge builds slices one after another in one worktree.

The full list, with priorities, is the gap register in [`PJ-TRACK/TRACKER.md`](PJ-TRACK/TRACKER.md).

## Roadmap

| Milestone | Goal |
|---|---|
| M0 Stabilize | Clean environment, one `pyproject`, repo-relative paths, real cost accounting |
| M1 One protocol | One bridge module, typed messages, inbox lifecycle with atomic moves |
| M2 Real bake engine | Worktree per slice, tool-using dev agents, real tests, parallel dev loops |
| M3 Rules-first governance | CFO/CISO/CRO decided by rules with zero LLM tokens in ≥ 80% of cases |
| M4 One dashboard | A single Founder console with accept/reject and escalations |
| M5 Hardening | One-command start, kill switch, verification |
| M6 Dogfood beta | 5 real features baked on a real repo, ≥ 3 accepted without manual edits |
| **Beta 2** | The Solana DAO (Anchor/Rust), built *with* the factory |

Exit criteria for Beta 1 and the milestone checklists: [`PJ-TRACK/PROJECT_PLAN_BETA.md`](PJ-TRACK/PROJECT_PLAN_BETA.md).

## Documentation

| Document | Content |
|---|---|
| [`PJ-TRACK/TRACKER.md`](PJ-TRACK/TRACKER.md) | Live status: WIP, next steps, milestones, gap register, session log |
| [`PJ-TRACK/PROJECT_PLAN_BETA.md`](PJ-TRACK/PROJECT_PLAN_BETA.md) | As-is assessment, gap analysis, Beta 1 definition and milestones |
| [`docs/ARCHITECTURE_BORINGDAO_PIZZAFORGE.pdf`](docs/ARCHITECTURE_BORINGDAO_PIZZAFORGE.pdf) | Architecture paper |
| [`.claude/markdown/ORGANIZATION.md`](.claude/markdown/ORGANIZATION.md) | Chain of command, roles, authority rules |
| [`.claude/inbox/README.md`](.claude/inbox/README.md) | Message format, ACP/1, cost-consultation protocol |
| [`.claude/memory/decisions.log`](.claude/memory/decisions.log) | Every decision, append-only (`D-0xx`) |
| [`CLAUDE.md`](CLAUDE.md) | Guidance for Claude Code sessions working in this repo |

## Security

- Secrets live only in `.env`. Every `.env*` file is gitignored. [`env.example`](env.example) lists the variables with placeholder values.
- The test suite forces a fake API key, so tests can never spend money.
- Inbox, alerts, cost logs and orchestrator reports are runtime data and are gitignored.
- More: [`docs/SECURITY_API_KEYS.md`](docs/SECURITY_API_KEYS.md).

## License

[MIT](LICENSE) © 2026 Sebastiano Sidari.
