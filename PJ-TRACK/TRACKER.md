# Project Tracker: Boring DAO × PizzaForge → Beta 1

> Living file. Update at every **START** and **STOP** (routine in [README.md](README.md)).
> Plan and rationale: [PROJECT_PLAN_BETA.md](PROJECT_PLAN_BETA.md) · Decisions: [`decisions.log`](../.claude/memory/decisions.log)

**Last updated:** 2026-12-31 · **Current milestone:** Beta 1 plan, Phase 1 (the table really answers) · **Beta 1:** scope cut on 2026-12-31 (D-028) to **one complete turn on one feature**; the 2026-11-25 target was missed

```
Overall  [██░░░░░░░░░░░░░░░░░░]  ~12%
M0 Stabilize        [████████████████████] 100%   week 1
M1 One protocol     [░░░░░░░░░░░░░░░░░░░░]   0%   week 2
M2 Real bake engine [░░░░░░░░░░░░░░░░░░░░]   0%   weeks 3–4  ← critical path
M3 Rules governance [░░░░░░░░░░░░░░░░░░░░]   0%   weeks 4–5
M4 One dashboard    [░░░░░░░░░░░░░░░░░░░░]   0%   weeks 5–6
M5 Hardening        [░░░░░░░░░░░░░░░░░░░░]   0%   week 7
M6 Dogfood beta     [░░░░░░░░░░░░░░░░░░░░]   0%   week 8
```

---

## 1. 🔴 WIP now: exactly where we stopped

**Session 2026-12-31 (console redesign + impact assessment) stopped here:**
- **Console redesigned** (D-022 "Aurea"): golden-ratio layout, Ink & Brass palette, Ubuntu Sans. Five sections with tabs: Overview · Round Table · Forge · Operations · System. Code: `src/frontend/src/{ui,table,system}/`, `pages/OverviewPage.tsx`, `App.tsx`. Removed `Globe`, `ChatView`, `MessagesPage`, `DashboardPage`, `ArchitecturePage`.
- **Round Table** (D-021): the Founder writes to the Orchestrator DAO or to the C-level table and reads only table talk. Enforced in `comms.py` (`at_table`, `table_receivers`, `round_table`, `seat`, `ops_feed`) and the API (`/api/table*`; send endpoints answer 400 below the C-level; `GET /api/messages` scoped). Per-seat drill-down under Round Table → Executives.
- **Two orchestrators** (D-023): "Orchestrator DAO" (`orchestrator`) and "Orchestrator Forge" (`maestro`). Named in roster and console only; **the code still crosses the boundary six other ways (G-63)**.
- **Command Web** is a 3D sphere (`system/WebSphere.tsx`, model in `system/web.ts`) with seven step-by-step flows; **DAO ⇄ Forge** shows the rule against what is built, message by message.
- Verified: 61 tests, `tsc`, `vite build`, 17 views at 1440×900 and 1280×800 with no console errors, two sends from the console (test files removed). No real orchestrator cycle was run.
- **Impact assessment and question plan written**: [IMPACT_ASSESSMENT.md](IMPACT_ASSESSMENT.md). No defect from it has been fixed yet.
- **The Founder answered the question plan** (16 answers, D-024…D-028) and approved the plan below. Bake Sim removed; `.codex/` and `AGENTS.md` ignored in git.
- **Next concrete step:** Phase 1, starting with `orchestrator_runner.py` (G-59, scoped cycle) and a new `inbox.py` (lifecycle, G-60).
- Running: API on :8765, Vite on :5173 (restart Vite after editing `tailwind.config.ts`: it keeps the old theme).

**Earlier (2026-12-13, run + chat E2E + GitHub):**
- App runs: API `founder_dashboard_server.py` on **:8765** (`BORING_API_PORT`), Vite on **:5173** (proxies `/api`). All tabs load, UPLINK NOMINAL.
- **Agent Chat verified end to end with a stubbed LLM** (UI → `/api/comms/send` → inbox → real `run_orchestrator_cycle` FOUNDER_QUERY branch → war_room → `/api/comms/threads` → UI on the 4 s poll). Two turns in one thread; turn 2 context carries the thread transcript; an answered query is not re-billed. Test messages removed afterwards.
- Not yet verified with the **real** API: a full cycle would re-bill 11 `TASK_REQUEST`s (G-60), and the polling step crashes on `log_cost` (G-59).
- Fixed: venv editable install still pointed at `~/Desktop/coding/boring` after the repo move, so `kitchen` failed to import (G-61).
- **Next concrete step:** fix G-59 + G-60, then one live cycle scoped to a single test FOUNDER_QUERY.
- **Public release (2026-12-13):** MIT license, frontend deps updated (npm audit 0, Dependabot alerts fixed), `.env*` all gitignored with `env.example` as the placeholder template, personal email removed. Git history rewritten (`git filter-repo`) before going public; the repo on GitHub is now public.

**Earlier (2026-10-15, Comms Center):** Globe, Agent Chat (ACP v1), Journal, Audit; `comms.py` + `/api/comms/*`, `/api/journal`; G-53…G-55 fixed; 42 tests.

**Earlier (2026-09-30):** M0 code complete, 27 tests; awaiting F-1.

---

## 2. ⏭ Next up (max 3)

Beta 1 plan (D-028), six phases: **0** order · **1** the table really answers · **2** the table discusses and decides · **3** one channel DAO ⇄ Forge · **4** a real, measured bake · **5** delivery (accept / reject) · **6** close-out (CLAUDE.md, runbook).

1. **Phase 1**: fix G-59; inbox lifecycle `inbox/ → processing/ → done/` and archive of the legacy messages (G-60, G-19); cycle scoped to the message just sent, started by the API on send (D-024); Sonnet for every seat, model IDs from `config.yaml`; spend guard on the ledger; live status instead of the May state files; `make up`. Then the live test, capped at 1 USD (D-026).
2. **Phase 2**: "Discuss" second round, Orchestrator DAO synthesis and proposal, verdict lines for veto holders, Founder decision (D-025).
3. **Phase 3**: single bridge module where only `orchestrator` and `maestro` cross the boundary (D-027, G-63…G-67).

---

## 3. ⛔ Blocked / Founder actions

| # | Action | Why | Status |
|---|--------|-----|--------|
| F-1 | Approve committing (Claude never commits without an explicit OK) | Freeze M0 as a checkpoint | ✅ 12-13 (Founder asked to publish to GitHub) |
| F-2 | Unload and delete the stale launch agents: `launchctl unload ~/Library/LaunchAgents/com.{boringdao.orchestrator,pizzaforge.chef}.plist && rm ~/Library/LaunchAgents/com.{boringdao.orchestrator,pizzaforge.chef}.plist` | They point to `~/Desktop/template-setup`. **They are loaded** (checked 12-13): the orchestrator one fails every 300 s because its script is gone. M5 replaces them with `make up`. | ✅ 12-31 (unloaded and deleted by Claude on the Founder's OK) |
| F-3 | Optional: `rmdir ~/.claude/inbox ~/.claude/alerts` | Empty folders the old PizzaForge created in your **global** Claude config dir (G-08) | ⏳ open |
| F-4 | Optional: delete the old py3.9 venv backup in the session scratchpad | Kept only as a safety net | ⏳ open |
| F-5 | Answer the questions in [IMPACT_ASSESSMENT.md §3.2](IMPACT_ASSESSMENT.md) | They decide who starts a cycle, how the table decides, and how strict the two-orchestrator rule is | ✅ 12-31 (D-024…D-028) |
| F-6 | Approve committing the 12-31 work (console, D-021…D-023, assessment) | Nothing since 12-13 was committed | ✅ 12-31 (commit and push approved for this work; later phases ask again) |
| F-7 | Start the stack yourself with `make up` for the live test | Only your shell exports `.env`; Claude never reads it (D-026) | ⏳ waits for Phase 1 |
| F-8 | Approve a budget for the first real bake | Not authorized yet; an estimate comes after the dry runs (Phase 4) | ⏳ waits for Phase 4 |

---

## 4. Milestones checklist

### M0: Stabilize (week 1): 100%
- [x] Python 3.11 venv (`/opt/homebrew/bin/python3.11`); stopped tracking `.venv/` and `src/data/boringdao.db`; `.gitignore` updated
- [x] One root `pyproject.toml` (`pip install -e '.[dev]'`); imports `src.backend.pizzaforge.kitchen.*` → `kitchen.*`, `bridge.*`; `chef` entry point works from any cwd
- [x] `kitchen/paths.py`: repo root via `$BORING_ROOT` or auto-detect. Fixed `bridge.py`, `maestro_budget_negotiation.py`, `DAOBridge`, `chef health/decide/standup/cancel/dashboard`, the archive/report paths, and the SQLite path
- [x] `kitchen-state.json` and `pizza-state.json` store relative paths; `.env.example` fixed
- [x] Runtime dirs (`cost_logs/`, `alerts/`, `orchestrator_reports/`, `pizza-archive/`) created at `chef` start
- [x] **G-30** cost fix: `kitchen/pricing.py` (per-MTok rates from `config.yaml`, real `usage` including cache tokens); orchestrator `log_cost` rewritten; `estimate_usd()` for pre-call estimates
- [x] **G-25** Maestro CFO spread was 1000× **too high** ($0.003/token) and is now fixed
- [x] Model IDs → `claude-opus-5-5` / `claude-sonnet-5-5` / `claude-haiku-4-5-20251001` (config, router, recipe, orchestrator, hook). OpenAI removed from the defaults.
- [x] 5.5 models: no `temperature` sent (it would return HTTP 400); router returns text when content is thinking+text blocks; orchestrator reads text blocks, not `content[0]`; `max_tokens` 2000 → 16000 for thinking models
- [x] D-018 in `config.yaml`: `per_bake_token_cap: 120000`, `daily_usd_cap: 10.00`; `chef new/start` read it
- [x] Phase 4 optimizers frozen (the `recipe.phase4_optimization` flag defaults to off)
- [x] Claude Code hooks re-pointed to `$CLAUDE_PROJECT_DIR`; cost-log hook approves the current models
- [x] `tests/` with `FakeRouter` and an autouse fixture that isolates inbox/alerts; 27 tests (pricing, paths, router, maestro, CLI, orchestrator cost log, budget negotiation)
- [x] Commit (F-1, 12-13)
- [x] Stale launch agents removed (F-2, 12-31)

### M1: One protocol, one bridge (week 2): 0%
- [ ] Merge `src/backend/bridge/bridge.py` and `kitchen/dao_bridge/bridge.py` into one module
- [ ] Define the 9 message types as Pydantic models: `FEATURE_REQUEST`, `GOVERNANCE_DECISION`, `ESCALATION`, `PIZZA_REQUEST`, `PIZZA_STATUS`, `PIZZA_COMPLETED`, `PIZZA_VERIFIED`, `PIZZA_REJECTED`, `PIZZA_CANCELLED`
- [ ] Inbox lifecycle `new/ → processing/ → done/` (atomic rename, idempotent by `id`)
- [ ] Remove the `TASK_REQUEST→maestro` and `ECONOMIST_TRADEOFF_DECISION` triggers
- [ ] Rewrite the inbox hook to read stdin JSON (G-09b), or replace it with in-code validation
- [ ] `test/test_e2e_dashboard.py` → real pytest test; `FEATURE_REQUEST → PIZZA_REQUEST` in a test

### M2: Real bake engine (weeks 3–4): 0%
- [ ] Create the **`pizza-sandbox`** target repo (D-016); worktrees come from it, not from this repo (G-29)
- [ ] Router calls the Anthropic SDK directly inside LangGraph nodes and returns `(text, usage)` (D-017, G-10)
- [ ] Tool use for Maestro and Dev (`read_file`, `write_file`, `run_tests`, `finish`), with no raw `json.loads` (G-14)
- [ ] One worktree and branch per slice; real merge (G-12, G-13)
- [ ] Path sandbox with a `../` attack test (G-16); configurable test command and timeout (G-17)
- [ ] Measured quality (tests + lint), no self-scoring (G-11)
- [ ] Hard stop at 120K tokens with a partial AAR (D-018)
- [ ] `SqliteSaver` checkpointer instead of `MemorySaver` (G-21); recipe file actually loaded (G-22)
- [ ] 2 live bakes on `pizza-sandbox` with cost within ±10% of the Console

### M3: Rules-first governance (weeks 4–5): 0%
- [ ] CFO rules: per-bake cap, daily USD cap, spend from the ledger
- [ ] CISO rules: pre-bake allowlist; post-bake `bandit` + secret scan + dependency audit
- [ ] CRO risk tier; high tier → Founder escalation
- [ ] Legal rules (D-020): deterministic dependency-license allowlist (`pip-licenses` / `license-checker`) in the post-bake gate; unknown/copyleft → `LEGAL_REVIEW`; `LEGAL_HOLD` enforced like `RISK_ALERT`
- [ ] One consolidated LLM call (Opus 5.5, ≤ 3K tokens) only for borderline cases
- [ ] Port `.claude/orchestrator/test_governance_enforcement.py` into `tests/` (it writes to the real inbox, G-28)

### M4: One dashboard (weeks 5–6): 0%
- [ ] Flask serves the React `dist/`; retire the inline HTML
- [ ] Buttons for Submit feature, Approve/Deny, Accept/Reject (diff + AAR) and Cancel
- [ ] Live data only; cost panel; code-split the bundle
- [x] (2026-10-15, out of plan, Founder request) Military HUD redesign of the React console + new **Architecture** page (agent web around the orchestrator, DAO ⇄ Forge wiring) and **Bake Sim** page (dino-style run through `bake_graph.py`; also shown when the uplink is lost). Uncommitted.
- [x] (2026-10-15, Founder request) **Comms Center**: Globe / Agent Chat (ACP v1) / Journal / Audit on live `/api/comms/*` + `/api/journal` data. Uncommitted.
- [x] (2026-12-31, Founder request) **Aurea redesign** (D-022), **Round Table** scoped to the Orchestrator DAO + C-level with a per-seat drill-down (D-021), **Command Web** as a 3D sphere with flows, **DAO ⇄ Forge** rule-vs-built view (D-023). Replaces the HUD theme, Globe, Agent Chat and Architecture page. Uncommitted.

### M5: Hardening (week 7): 0%
- [ ] E2E pytest (golden path + reject/cancel/budget/escalation); crash-and-resume test
- [ ] `Makefile` with `up`/`down`/`test`/`logs`; one launch agent with repo-relative paths
- [ ] Docs: `ARCHITECTURE.md` + `RUNBOOK.md`, archive ~40 old summaries, fix `CLAUDE.md`

### M6: Dogfood beta (week 8): 0%
- [ ] 5 real features baked, ≥ 3 accepted without manual edits
- [ ] Record per-feature metrics; retro; tag `v0.1.0-beta1`; go/no-go for Beta 2 (Solana)

---

## 5. Gap register

Full descriptions of G-01…G-52 are in [PROJECT_PLAN_BETA.md §2](PROJECT_PLAN_BETA.md). This table tracks status and adds gaps found later.

| ID | Gap | Sev | Status | Milestone |
|----|-----|-----|--------|-----------|
| G-01 | Stale absolute paths (`template-setup`) | P0 | ✅ fixed 09-30 | M0 |
| G-02 | Python 3.9 venv | P0 | ✅ fixed 09-30 | M0 |
| G-03 | `chef` entry point broken | P0 | ✅ fixed 09-30 | M0 |
| G-04 | `.venv` and SQLite DB tracked in git | P1 | ✅ untracked (commit pending) | M0 |
| G-05 | Stale model IDs | P1 | ✅ fixed 09-30 | M0 |
| G-06 | OpenAI provider | P2 | ✅ removed from defaults (code path remains) | M0 |
| **G-08** | **PizzaForge polled `~/.claude/inbox` or `src/.claude`; the DAO wrote `.claude/inbox`, so they never connected** | P0 | ✅ fixed 09-30 (found today) | M0 |
| **G-09** | Claude Code hooks pointed to `template-setup` | P1 | ✅ fixed 09-30 (found today) | M0 |
| G-09b | Hooks read `$CLAUDE_TOOL_INPUT_*` env vars, but Claude Code sends hook input as stdin JSON, so the validators never fire | P2 | 🔲 open | M1 |
| G-10 | Token usage never measured in bakes | P0 | 🔲 open | M2 |
| G-11 | Self-reported quality | P0 | 🔲 open | M2 |
| G-12 | Merge is a stub | P0 | 🔲 open | M2 |
| G-13 | Parallel devs share one directory | P0 | 🔲 open | M2 |
| G-14 | Raw `json.loads` of LLM text | P0 | 🔲 open | M2 |
| G-15 | 500-char file context | P1 | 🔲 open | M2 |
| G-16 | No write sandbox | P1 | 🔲 open | M2 |
| G-17 | Test runner assumptions | P1 | 🔲 open | M2 |
| G-18 | Three trigger protocols | P0 | 🔲 open | M1 |
| G-19 | Inbox has no lifecycle or atomicity | P1 | 🔲 open | M1 |
| G-20 | Premature Phase 4 optimizers | P2 | ✅ frozen behind a flag | M0 |
| **G-21** | Checkpointer is an in-memory `MemorySaver`, so no resume after a crash | P1 | 🔲 open (found today) | M2 |
| **G-22** | `recipes/default.json` is never read (router and recipe hardcoded) | P1 | 🔲 open (found today) | M2 |
| **G-23** | Orchestrator read `content[0].text`, which breaks on thinking blocks | P0 | ✅ fixed 09-30 (found today) | M0 |
| **G-24** | `temperature=0.7` returns HTTP 400 on 5.5 models | P0 | ✅ fixed 09-30 (found today) | M0 |
| **G-25** | Maestro CFO spread priced $3,000/MTok (1000× high) | P0 | ✅ fixed 09-30 (found today) | M0 |
| **G-26** | Budget test wrote into the real inbox and alerts | P1 | ✅ fixed 09-30 (autouse isolation fixture) | M0 |
| G-27 | `log_session_end.sh` writes one status file per stop (70+ files) | P2 | ◐ gitignored; make it rotate | M5 |
| **G-28** | `test_governance_enforcement.py` writes to a cwd-relative `.claude/inbox` | P1 | 🔲 open (found today) | M3 |
| **G-29** | Pizzas are git worktrees of *this* repo; D-016 needs the sandbox repo | P0 | 🔲 open (found today) | M2 |
| G-30 | Orchestrator USD 1000× too low | P0 | ✅ fixed 09-30 | M0 |
| G-31 | Governance overhead (3 LLM reviews per task) | P0 | 🔲 open → D-014 | M3 |
| G-32 | No cost ledger on disk | P0 | ◐ dir auto-created; ledger in M3 | M3 |
| G-33 | Token split guessed (70/30) | P1 | ✅ real usage logged | M0 |
| G-34 | No code scanning in the CISO gate | P1 | 🔲 open | M3 |
| G-35 | Unrealistic daily cap | P1 | ✅ D-018 | M0 |
| G-40 | Three dashboards | P1 | 🔲 open | M4 |
| G-41 | No approve/deliver actions in the UI | P0 | 🔲 open | M4 |
| G-42 | Mock/stale endpoints. 12-31: `/api/governance` and `/api/pizzaforge` return constants; header and Overview read state files last written in May; `UsagePage.tsx` hard-codes "Cache hit rate 99.8%" | P1 | 🔲 open | M4 |
| G-50 | 18 daemons | P1 | ✅ D-019 (not started; code kept) | M0 |
| G-53 | Founder chat text never reached agents (`body`/`message` vs `task`/`query`): every War Room reply answered "No description" | P0 | ✅ fixed 10-15 (`comms.task_text`) | M1 |
| G-54 | `FOUNDER_QUERY` re-invoked every orchestrator cycle (no processed state) → repeated council spend | P0 | ✅ fixed 10-15 (idempotent per agent via war_room) | M1 |
| G-55 | War Room replies never shown in the dashboard; no threads, ids or reply-to | P1 | ✅ fixed 10-15 (ACP v1 + Agent Chat) | M4 |
| G-56 | 21 legacy inbox messages missing sender/receiver; 37 malformed timestamps (`+00:00Z`, naive) | P1 | 🔲 open (shown in Audit; writers outside comms.py not yet fixed) | M1 |
| G-57 | 31 message types not in the validator allow-list and 29 undocumented; 15 types declared "received" with no declared sender | P1 | 🔲 open (see Comms → Audit) | M1 |
| G-58 | No `COMMUNICATION.md` for developers, marketing, orchestrator, pm, qa, qa_verifier, workflow_economist; `founder_interface/` folder missing | P2 | 🟡 cto filled 10-15; rest open | M1 |
| G-59 | `orchestrator_runner.py:354`: polling step calls `log_cost(tokens=…)` without `usage` → `TypeError` after the paid Haiku call; every cycle returns False and the poll cost is never logged | P0 | 🔲 open (found 12-13) | M1 |
| G-60 | `TASK_REQUEST` and governance messages have no processed state: each cycle re-runs all 11 inbox `TASK_REQUEST`s (1 Opus + 3 Sonnet council each ≈ 44 calls) | P0 | 🔲 open (found 12-13; same class as G-54) | M1 |
| G-61 | Repo moved `~/Desktop/coding/boring` → `~/Developer/coding/boring`; venv editable install and script shebangs still pointed at the old path → `import kitchen` failed | P1 | ✅ fixed 12-13 (`python -m pip install --no-deps --no-build-isolation -e .`); `.venv/bin/pip` shebang still old, use `python -m pip`. Happened again 12-31 after the move to `~/Developer/boring`; same fix | M0 |
| G-62 | PizzaForge dev loops run **sequentially** in one worktree (`bake_graph._dev_loop`); "max 4 parallel turtles" in `spawn_devs_node` is only name assignment. Real parallelism needs one worktree per slice, bounded by `machine.limits()["dev_loops_now"]` | P1 | 🔲 open (found 12-13) | M2 |
| G-63 | D-023 is not in the code: 6 of 7 message types cross the DAO/Forge boundary without going orchestrator to orchestrator (`PIZZA_REQUEST` ceo/cto → maestro; `PIZZA_CANCELLED` cfo/ciso/cro → maestro; `PIZZA_ALERT` maestro → cfo; `PIZZA_COMPLETED` maestro → qa_verifier; `COST_ESTIMATE_REQUEST` pizzaforge → cfo; verify/reject consumed by file name). Only `PIZZA_STATUS` complies | P0 | 🔲 open (found 12-31) | M1 |
| G-64 | Nothing starts a cycle (D-019), and `dispatch_to_maestro.py` plus the three `*_enforcement.py` are called only from `scheduler.sh:58-63`, never from `orchestrator_runner.py`: a manual cycle neither hands work to PizzaForge nor applies a veto | P0 | 🔲 open (found 12-31) | M1 |
| G-65 | `PIZZA_COMPLETED` has two writers with different names: `bridge/bridge.py:112-113` (maestro → `qa_verifier`) and `kitchen/main.py:71-72` (pizzaforge → `qa-verifier`) | P1 | 🔲 open (found 12-31) | M1 |
| G-66 | PizzaForge takes orders outside the channel: `chef cancel` writes `PIZZA_CANCELLED` signed `cancelled_by: founder` with no receiver (`kitchen/main.py:811-820`); `poll_for_message` consumes files by name without checking the receiver | P1 | 🔲 open (found 12-31) | M1 |
| G-67 | `cfo_gate` in `bake_graph.py` has no incoming edge (router goes score → `spawn_devs` or `aar`): the cost consultation never runs in a bake | P1 | 🔲 open (seen 10-15, registered 12-31) | M2 |
| G-68 | The iron-triangle score that decides whether to bake is computed from constants (`bake_graph.py:172-174`: 60% of the cost cap, 70% of the time cap, 95% of the quality target), whatever the consultants report | P0 | 🔲 open (found 12-31) | M2 |
| G-69 | A CFO reply in the war room contains invented `<tool_call>` text (`response_cfo_msg-2026-05-17T20-02-13.json`): the model has no tools but its prompt implies them | P2 | 🔲 open (found 12-31) | M1 |
| G-70 | C-level never speak to each other and nobody closes a decision: all 23 table messages are Founder → seat or seat → Founder | P1 | 🔲 open (found 12-31; questions F6, F7) | M3 |
| G-07, G-51, G-52 | Docs sprawl, empty task board, essay-only council output. 12-31: `CLAUDE.md` still says 16 agents, a 17:00 UTC daily report, a Brainstorming agent and a blocking 5K rule, none of which exist in code | P2 | 🔲 open | M5 |

---

## 6. 💡 Brainstorming / parking lot

Ideas and questions, **not commitments**. Promote an item to a milestone only with a Founder decision.

- **Prompt caching for the Dev loop** (M2): the system prompt and tool definitions are identical across iterations, so caching them could cut input cost substantially. Measure with `usage.cache_read_input_tokens`.
- **Task budgets** (API beta `task-budgets-2026-03-13`) let the Dev agent *pace itself* against the 120K cap instead of just being cut off. Evaluate in M2.
- **Cheaper consultants:** Prep, Crust, Probe and Clock could be plain Python heuristics (no LLM) for Beta 1, which would save four Haiku calls per bake. Decide in M2.
- **Executive agents as Claude Code subagents** (D-019): the CFO, CISO and CRO prompts in `.claude/agents/*` are already usable as on-demand subagents for design reviews. That's no code, just a documentation note in M5.
- **Beta 2 (Solana):** reuse SPL Governance (Realms) + Squads v4; the factory builds it, and agent decisions become on-chain *proposals*, never direct treasury execution.
- **Open question:** should `pizza-sandbox` be a Python repo (fast `pytest`) or TypeScript (matches the dashboard)? Proposal: Python first.

---

## 7. Decisions this project phase

| ID | Date | Decision |
|----|------|----------|
| D-012 | 2026-09-29 | Beta 1 = factory + governance loop; Solana = Beta 2 |
| D-013 | 2026-09-29 | Beta audience = Founder only (dogfood) |
| D-014 | 2026-09-29 | Rules-first governance, LLM only on escalation |
| D-015 | 2026-09-29 | Part-time, 6–8 weeks, M0–M6 |
| D-016 | 2026-09-30 | Dogfood target = new `pizza-sandbox` repo |
| D-017 | 2026-09-30 | Keep LangGraph; Anthropic SDK inside nodes |
| D-018 | 2026-09-30 | Per-bake cap 120K tokens; daily cap in USD ($10) |
| D-019 | 2026-09-30 | No polling daemons; executives as on-demand subagents |
| D-020 | 2026-10-15 | Add Legal agent (Legal Counsel): matrix to CRO, narrow legal hold, Founder-only override |
| D-021 | 2026-12-31 | Founder messaging scope = Orchestrator DAO + C-level round table; nothing below the C-level is shown or addressable |
| D-022 | 2026-12-31 | Console design system "Aurea": golden ratio, Ink & Brass, Ubuntu Sans; five sections with tabs |
| D-023 | 2026-12-31 | Two orchestrators, one channel: Orchestrator DAO ⇄ Orchestrator Forge; the Founder never addresses PizzaForge |
| D-024 | 2026-12-31 | The cycle starts on send, scoped to that message; "Run cycle" for the rest; no daemon |
| D-025 | 2026-12-31 | Table protocol: second round on request, Orchestrator DAO synthesis, Founder approval before any handoff; replies in the Founder's language |
| D-026 | 2026-12-31 | Anthropic API pay per use; key only via a Founder-started stack; Sonnet for every seat; first live test ≤ 1 USD; ledger is the cost source of truth |
| D-027 | 2026-12-31 | D-023 without exceptions (vetoes, alerts, verification); `chef` is a development tool |
| D-028 | 2026-12-31 | Beta 1 scope cut to one complete turn on one feature; `pizza-sandbox` in Python; Bake Sim removed |

---

## 8. Session log (newest first)

| Date | Event | Summary | Commits |
|------|-------|---------|---------|
| 2026-12-31 | STOP | Question plan answered by the Founder (16 answers → D-024…D-028) and Beta 1 plan approved (six phases, §2). Phase 0: Bake Sim removed, Codex files ignored in git, commits pushed, stale launch agents removed (F-2). | see `git log` |
| 2026-12-31 | STOP | Console redesign (Founder request): Aurea design system (D-022), Round Table scoped to Orchestrator DAO + C-level with per-seat drill-down (D-021, enforced in `comms.py` and the API, including the Ops Log feed), Command Web as a 3D sphere with seven flows, DAO ⇄ Forge rule-vs-built page, two orchestrators named (D-023). Fixed `comms.normalize` (replies with `receivers` were attributed to the Founder) and the stale editable install (G-61 again). Impact assessment + 15-question plan in `IMPACT_ASSESSMENT.md`; new gaps G-63…G-70. 61 tests, `tsc`, build and a 17-view Playwright pass at two sizes green. No real cycle run. | none (uncommitted, F-6) |
| 2026-12-31 | START | Founder: launch the dashboard; restructure the whole console with a new brand identity on the golden ratio, tabs, a C-level round table and drill-down; then an impact assessment and a question plan. | — |
| 2026-12-13 | STOP | Public release prep (Founder request): `npm update` + axios ^1.22.0, vite ^6.4.6, postcss ^8.5.35 → npm audit 0, all 43 Dependabot alerts at or above their fixed versions; tsc, build and a 12-view Playwright pass green. MIT `LICENSE` (© 2026 Sebastiano Sidari), declared in pyproject (setuptools ≥77) and package.json. `.env.example` files untracked (kept on disk), `.gitignore` ignores every `.env*`, new placeholder-only `env.example`; README quick start exports `.env` to the shell (API and `chef` do not load it). Founder email → `founder@example.com` in 8 files; old `/Users/...` paths → `/path/to/boring`. History rewritten with `git filter-repo` (old env templates purged, email replaced, author email → GitHub noreply); backup bundle taken first. Old Dependabot PR refs kept the old history reachable, so the old private repo was renamed and the rewritten history pushed to a fresh public `abstractumx/boring`. 49 tests green. | `fix(deps)`, `chore`, `docs`, `docs(tracker)` |
| 2026-12-13 | STOP | Machine profile (Founder request): sidebar "Daily cap / CFO gate" box replaced by a live Machine panel (M2 Max 8P+4E, 32 GB; CPU/RAM load; parallel agents; dev loops now/max). New `.claude/orchestrator/machine.py` (stdlib), `GET /api/machine`, `config.yaml → machine:` tunables; orchestrator council fan-out capped by `agents_now`; status-bar token cap read from `cost_policy.daily_token_cap`. Token budget unchanged (spending, not hardware). 49 tests green. | none (uncommitted) |
| 2026-12-13 | STOP | UI restyle (Founder request): black + gold command theme, IBM Plex type (min 12px, body 14px), no grid/scanlines/glow/blink; `slate`→warm neutrals, `indigo`→gold, `yellow`→orange (warnings ≠ accent); validated categorical palettes for teams/families/pies; status colors for status charts; Architecture SVG labels enlarged, radar sweep removed; offline banner without the mini-game. `tsc` + `vite build` green. | none (uncommitted) |
| 2026-12-13 | STOP | Ran the app (API :8765, Vite :5173). Agent Chat E2E with stubbed LLM: 2 turns in one thread, transcript passed, no re-billing; test messages removed. Found G-59, G-60; fixed G-61 (venv path). F-2: launch agents are loaded. Committed the Comms Center WIP (F-1). Created private GitHub repo `abstractumx/boring` (remote `origin`); push waits on the Founder checking `.env.example`. | `feat(comms)`, `docs(tracker)` |
| 2026-10-15 | STOP | Comms Center review + build: `comms.py` (roster, ACP v1, threads, flows, audit, journal), 7 new API routes, orchestrator chat fixes (G-53/54/55, sub-agent prompts load, valid timestamps), React Globe/Chat/Journal/Audit, ACP docs in inbox README, CTO COMMUNICATION.md, 15 new tests (42 green). | none (awaiting F-1) |
| 2026-10-15 | STOP | Legal agent added (D-020): `.claude/agents/legal/` (14 files, `legal-agent` subagent), `LEGAL_*` messages in inbox README, orchestrator routes `LEGAL_REVIEW` → legal and adds it to council broadcast (×8), goals/discovery/utilization/dashboards/frontend updated; CLAUDE.md, ORGANIZATION.md, AGENT_INDEX, BORINGDAO docs, verification doc (Legal Clearance Gate) updated. Fixed broken `.claude/ORGANIZATION.md` link in CLAUDE.md. No daemon (D-019). | none |
| 2026-10-15 | STOP | Frontend: HUD theme (Tailwind slate/indigo remap), new App shell, `ArchitecturePage`, `BakeSimPage`, `BakeRunner`. `tsc` + `vite build` green. Found: `cfo_gate` node is unreachable in `bake_graph.py` (router goes score → spawn_devs). Dev server runs on :5174; :8000 is taken by another project, so the API is offline. | none |
| 2026-09-30 | STOP | M0 code complete: py3.11, packaging, paths (found and fixed the split inbox G-08), pricing (G-30 and G-25), model IDs + 5.5 API fixes (G-23, G-24), hooks, Phase 4 frozen, 27 tests green. PJ-TRACK created; D-016…019 logged. | none (awaiting F-1) |
| 2026-09-30 | START | Founder answered Q1–Q4. Goal: create PJ-TRACK, execute M0. | — |
| 2026-09-29 | STOP | Full as-is analysis, gap register, Beta 1 plan (M0–M6); D-012…015 logged. | none |
