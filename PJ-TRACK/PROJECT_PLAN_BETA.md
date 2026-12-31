# Boring DAO × PizzaForge: As-Is Assessment & Beta Project Plan

**Date**: 2026-09-29 (rev. 2026-09-30) · **Owner**: Founder (Sebastiano) · **Status**: Approved, in execution
**Live progress**: [TRACKER.md](TRACKER.md)

> **Note, 2026-12-31.** Beta 1 was cut to **one complete turn on one feature** (decision D-028) and is now run in
> six phases, listed in [TRACKER.md §2](TRACKER.md) and in the [README roadmap](../README.md#roadmap). The
> eight-week schedule below was not met. This document stays as the original assessment and plan: the gap
> descriptions (G-01…G-52) and the milestone definitions M0–M6 are still the reference; the milestones will be
> re-cut on the new scope in Phase 6. See also [IMPACT_ASSESSMENT.md](IMPACT_ASSESSMENT.md).
**Baseline**: `master` @ `7ff5199` ("sprint 3", 2026-05-24) + uncommitted WIP

---

## 0. Executive summary

After 3 sprints the project has a **large amount of scaffolding and very little working end-to-end flow**.

- The **organization layer** (the `.claude/` directory) is over-built: 200+ agent persona files, 12 LLM-polling daemons, ~40 summary markdown files, and three overlapping message protocols. It consumed most of the effort so far.
- The **PizzaForge engine** (`src/backend/pizzaforge`) has the right shape (a LangGraph bake graph: Maestro → consultants → Dev loop → merge → AAR → DAO report), but its core is stubbed. Token usage is never counted, "quality" is the LLM grading itself, merging is a no-op, and parallel devs share one directory.
- The **governance layer** works mechanically: CFO, CISO and CRO each review via an LLM call, costing about 10K tokens per task. Two things undermine it: the USD cost math is **1000× too low**, and the ledgers it relies on (`cost_logs/`, `alerts/`, `orchestrator_reports/`) **don't exist on disk**.
- The **frontend** (React/Vite, 7 pages) type-checks and builds. The Flask server still serves its own inline HTML page, though, not the React build.
- The **Solana DAO protocol** (the product described in `CLAUDE.md`) is **0% built**: there is no Rust or Anchor code, and no `cargo`, `anchor` or `solana` toolchain is installed.
- **Nothing is running.** Both launchd jobs point to the old path `~/Desktop/template-setup`, and the `chef` CLI is broken in the current venv.

**Beta decisions (Founder, 2026-09-29):**

| # | Decision |
|---|----------|
| D-012 | **Beta 1 = PizzaForge coding factory + BoringDAO governance loop.** The Solana DAO becomes Beta 2, built *using* the factory. |
| D-013 | **Beta audience = Founder only (dogfood)**, local on the Mac. No multi-user auth or hosting. |
| D-014 | **Governance = rules first, LLM on escalation.** Deterministic CFO/CISO/CRO checks; the LLM council is called only for borderline or high-cost items. |
| D-015 | **Capacity = part-time, 6–8 weeks** to Beta 1. |

---

## 1. As-is inventory

### 1.1 What exists

| Area | Location | Size | State |
|------|----------|------|-------|
| Agent personas | `.claude/agents/**` | ~210 files | Written; 2 empty (`cto/COMMUNICATION.md`, `cto/DECISION.log`). `brainstorming/` was deleted in sprint 3, but `CLAUDE.md` still names it as the memory keeper. |
| Org docs | `.claude/markdown/`, `.claude/orchestrator/*.md`, `docs/` | ~40 docs | Heavy overlap ("SYSTEM_COMPLETE", "DELIVERY_SUMMARY", "IMPLEMENTATION_SUMMARY" …). `docs/BORINGDAO/README.md` links 5 pages that don't exist. `CLAUDE.md` links `.claude/ORGANIZATION.md`, which lives at `.claude/markdown/ORGANIZATION.md`. |
| Orchestrator | `.claude/orchestrator/*.py` | ~7.5K LOC | `orchestrator_runner.py` calls the Anthropic SDK; it ran council approvals on 2026-05-17. There are 12 per-agent `*_daemon.py` files plus 6 `pizzaforge_*_daemon.py` files. |
| Governance enforcement | `cfo_budget_enforcement.py`, `ciso_security_enforcement.py`, `cro_risk_enforcement.py` | ~540 LOC | Exists; has one test file. |
| Local DB | `.claude/orchestrator/boringdao_db.py`, `src/data/boringdao.db` | 650 LOC | SQLite with only `standups`/`action_items` tables. The DB file is committed to git. |
| PizzaForge engine | `src/backend/pizzaforge/kitchen/` | ~6.5K LOC | Imports cleanly (dry-run). See the gaps in §2.2. |
| Phase 4 "optimizers" | `maestro_bake_predictor.py`, `ninja_turtle_assignment_optimizer.py`, `maestro_resource_recycler.py`, `maestro_iron_triangle_calibration.py` | ~1K LOC | Premature: they "optimize" on test data, with no real bake history behind them. |
| Bridges | `src/backend/bridge/bridge.py` **and** `kitchen/dao_bridge/bridge.py` | 2 implementations | Duplicated. They speak different message types. |
| Dashboards | Flask `founder_dashboard_server.py` (inline HTML), `kitchen/dashboard.py` (1,150 LOC), React app `src/frontend` | 3 UIs | The React app builds (`tsc` clean, `vite build` OK) but isn't served by Flask. |
| Delivered output | `pizzaslice/e2e-test-auth` | 3 files, ~26 LOC | A toy JWT stub. It is the only "delivered" pizza. |
| Tests | `test/test_e2e_dashboard.py`, two `test_*.py` in the codebase | 3 files | The e2e "test" is a script that writes JSON into the inbox; it asserts nothing. `pytest` isn't installed in the venv, and `pyproject` points `testpaths` at a missing `tests/` directory. |
| Solana/Anchor | — | 0 | Not started. The CTO analysis in `.claude/outputs/task-parallel-*` sketches SPL Governance, Squads and Anchor. |

### 1.2 What runs today (verified 2026-09-29)

| Check | Result |
|-------|--------|
| `import bake_graph` / `kitchen.main` (dry-run, from repo root) | ✅ OK |
| `.venv/bin/chef --help` | ❌ Looks for `.venv/.venv/bin/activate`, then fails with `No module named 'src'` |
| venv Python | ❌ 3.9.6 (Xcode system Python, LibreSSL). `pyproject` requires ≥ 3.10. |
| `pytest` | ❌ Not installed |
| Frontend `tsc --noEmit` + `vite build` | ✅ OK (single 500 kB+ chunk warning) |
| launchd `com.boringdao.orchestrator` | ❌ Not loaded. Points to `~/Desktop/template-setup/...`, and the error log shows repeated `scheduler.sh: Operation not permitted`. |
| launchd `com.pizzaforge.chef` | ❌ Not loaded. Points to `/opt/homebrew/bin/chef`. |
| Last orchestrator activity | 2026-05-17 (≈4.5 months ago) |
| `.claude/cost_logs/`, `alerts/`, `orchestrator_reports/` | ❌ Directories don't exist (gitignored and never recreated), so the CFO has no ledger |

---

## 2. Gap analysis

Severity: **P0** blocks the beta, **P1** is needed for the beta to be trustworthy, **P2** is cleanup that can come after the beta.

### 2.1 Environment and repo hygiene

| ID | Gap | Evidence | Sev |
|----|-----|----------|-----|
| G-01 | Project moved; hardcoded absolute paths are stale | `kitchen-state.json` and both launchd plists reference `~/Desktop/template-setup` | P0 |
| G-02 | Wrong Python runtime | venv is 3.9.6; `pyproject` says ≥ 3.10 | P0 |
| G-03 | `chef` entry point broken | Package declares `kitchen.*`, but the code imports `src.backend.pizzaforge.kitchen.*`; the wrapper script has a bad path | P0 |
| G-04 | `.venv` and the SQLite DB are committed | 11 `.venv/*` files and `src/data/boringdao.db` are tracked | P1 |
| G-05 | Stale model IDs | `claude-opus-4-7` and `claude-sonnet-4-6` appear in `config.yaml`, the recipe and the runner. Current IDs: `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-4-5-20251001`. | P1 |
| G-06 | Two LLM providers for no clear gain | Probe and Clock use OpenAI `gpt-4o-mini`, which means a second key, a second SDK and a second billing account | P2 |
| G-07 | Documentation sprawl and broken links | ~40 overlapping summaries; broken links in `CLAUDE.md` and `docs/BORINGDAO/README.md` | P2 |

### 2.2 PizzaForge engine (the core of the beta)

| ID | Gap | Evidence | Sev |
|----|-----|----------|-----|
| G-10 | **Token usage never measured** | `dev_loop_node` returns `tokens_used = 0` on every path; `ModelRouter.call` discards usage metadata | P0 |
| G-11 | **Quality is self-reported** | `quality_score = plan_data.get("quality_score", 0.8)` means the LLM grades itself | P0 |
| G-12 | **Merge is a stub** | `merge_work_node` only aggregates numbers ("last-write-wins for now"); no git merge happens | P0 |
| G-13 | **Parallel devs share one directory** | Every slice writes to the same `pizza_dir`; there is no per-slice worktree or branch | P0 |
| G-14 | Fragile LLM I/O | Raw `json.loads(response)` with no structured output or tool use; one malformed reply burns an iteration | P0 |
| G-15 | Dev sees 500 chars per file | `{k: v[:500] ...}` context truncation, so edits are blind | P1 |
| G-16 | No write sandbox | `apply_file_changes` accepts any path, including `../`, so the model can write outside the pizza | P1 (security) |
| G-17 | Test runner assumptions | Hardcoded `pytest`, a 30 s timeout, and only stderr lines containing "error" are fed back | P1 |
| G-18 | Three competing trigger protocols | `TASK_REQUEST` → `dispatch_to_maestro`, `PIZZA_REQUEST` (bridge), `ECONOMIST_TRADEOFF_DECISION` (`chef decide`) | P0 |
| G-19 | Inbox is a flat folder with no lifecycle | Messages are never moved to processed; readers rescan every file every time; writes aren't atomic | P1 |
| G-20 | Premature optimization layer | Phase 4 predictor, turtle optimizer and recycler run on test data inside the Maestro decision path | P2 (freeze) |

### 2.3 Governance and cost

| ID | Gap | Evidence | Sev |
|----|-----|----------|-----|
| G-30 | **USD cost 1000× too low** | `orchestrator_runner.py:380-390` stores rates per 1K tokens (`0.003`) but divides by 1M. Example log line: `3859 tokens → 0.000025 USD`. | P0 |
| G-31 | Governance overhead exceeds useful work | Each task triggers 3 LLM reviews (~10K tokens, ~35 s) against a 100K/day cap | P0 (→ D-014) |
| G-32 | No cost ledger on disk | `cost_logs/` doesn't exist, so budget checks see zero spend | P0 |
| G-33 | Token split is guessed | Cost assumes 70/30 input/output instead of reading `usage.input_tokens` and `usage.output_tokens` | P1 |
| G-34 | The CISO gate doesn't scan code | No secret scan or SAST (`bandit`/`semgrep`) runs on delivered pizzas | P1 |
| G-35 | Daily cap is unrealistic | Beta bakes will cost 30–150K tokens each (§6), so 100K/day allows about one bake | P1 (Founder to reset) |

### 2.4 Founder interface

| ID | Gap | Evidence | Sev |
|----|-----|----------|-----|
| G-40 | Three dashboards | Flask inline HTML, `kitchen/dashboard.py` and the React SPA | P1 |
| G-41 | No approve/deliver actions in the UI | The UI can post a free-text message, but has no *Submit feature*, *Approve / Deny escalation*, or *Accept / Reject delivery* | P0 |
| G-42 | Some endpoints read mock or stale state | PM tracking ISSUE-003 | P1 |

### 2.5 Org layer

| ID | Gap | Evidence | Sev |
|----|-----|----------|-----|
| G-50 | 18 daemons for 1 golden path | 12 exec/ops daemons plus 6 PizzaForge daemons; most only heartbeat or poll | P1 (freeze) |
| G-51 | Task board is empty | `TASK_BOARD.md` shows 0 across all columns, so real work isn't tracked there | P2 |
| G-52 | Council output isn't actionable | 11 "comprehensive analysis" tasks produced about 1,400 lines of essays with no follow-up tickets | P2 |

---

## 3. Target: definition of Beta 1

> **From the dashboard, the Founder submits a feature request for a target repo. BoringDAO governance approves it automatically (or escalates). PizzaForge plans it, builds it in parallel isolated slices, runs real tests and security scans, and delivers a reviewable branch with an accurate cost report. The Founder accepts it (merge) or rejects it (recycle).**

### 3.1 Golden path (one protocol)

```
Founder (Dashboard)
   │  FEATURE_REQUEST {repo, goal, budget_tokens, priority}
   ▼
Orchestrator ──► Governance Gate (rules)
   │               ├─ CFO rule: est_cost ≤ per-bake cap AND ≤ remaining daily budget
   │               ├─ CISO rule: repo allowlisted, no forbidden paths or deps
   │               └─ CRO rule: risk tier from (scope, touches-secrets, prod?)
   │               └─ borderline? → LLM council (1 call, Opus) → still unsure? → Founder ESCALATION
   │  PIZZA_REQUEST (approved, budget attached)
   ▼
PizzaForge Maestro ─► plan (structured output) ─► slices
   │   per slice: git worktree + branch  dev/<pizza>/<slice>
   │   Dev loop: tool-use (read_file, write_file, run_tests) inside sandbox
   │   hard stop at budget
   ▼
Merge (real git) ─► Verify: tests + lint + bandit/secret scan → measured quality
   │  PIZZA_STATUS (streaming) … PIZZA_COMPLETED {branch, cost_usd, tokens, quality, AAR}
   ▼
Dashboard ─► Founder: ACCEPT (merge → delivered/) | REJECT (→ recycled/)
   │  PIZZA_VERIFIED / PIZZA_REJECTED
   ▼
Cost ledger + decisions.log updated
```

Message types in the beta: `FEATURE_REQUEST`, `GOVERNANCE_DECISION`, `ESCALATION`, `PIZZA_REQUEST`, `PIZZA_STATUS`, `PIZZA_COMPLETED`, `PIZZA_VERIFIED`, `PIZZA_REJECTED`, `PIZZA_CANCELLED`. **Retire** `TASK_REQUEST→maestro` and `ECONOMIST_TRADEOFF_DECISION`.

### 3.2 Beta 1 exit criteria (all must hold)

1. **One-command start**: `make up` (or `chef up`) starts the orchestrator, the PizzaForge watcher and the dashboard from this repo path. It survives a restart and resumes via the LangGraph checkpoint.
2. **5 real dogfood features** baked end-to-end on a real target repo, with **≥ 3 accepted** without manual code edits.
3. **Measured quality**: acceptance requires tests passing, lint clean, and zero high-severity bandit or secret findings. No self-reported scores.
4. **Cost accuracy**: bake cost in USD is within **±10%** of the Anthropic Console for the same period.
5. **Governance**: ≥ 80% of requests are decided by rules with **0 LLM tokens**. Every escalation is visible and actionable in the dashboard.
6. **Safety**: no file write outside the slice worktree (covered by a test); the kill switch cancels a running bake within 10 s.
7. **CI green**: `pytest` passes on the engine, the bridge and governance, with a fake LLM, in < 60 s.

### 3.3 Out of scope for Beta 1

Multi-user auth, hosting, billing, the Solana contracts, marketing, Phase 4 ML optimizers, the Workflow Economist cycles, per-agent C-suite daemons, the OpenAI provider.

---

## 4. Project pipeline: milestones

Part-time pace, about 8–10 h/week. Each milestone ends with a demo and a `decisions.log` entry.

```
Wk:   1      2      3      4      5      6      7      8
M0 ██████
M1        ██████
M2               ████████████████
M3                             ██████████
M4                                    ██████████
M5                                                ██████
M6                                                     ████
```

### M0: Stabilize and clean up (week 1)
*Goal: the repo runs from its current path on a supported Python with a real test harness.*

- [ ] Create a Python 3.11+ venv with Homebrew Python; stop tracking the venv (`git rm -r --cached .venv`) and remove the tracked `src/data/boringdao.db`.
- [ ] Fix packaging: make `src/backend` an importable package (or convert all imports to package-relative), so that `pip install -e .` gives a working `chef`. Delete the custom `.venv/bin/chef` shim.
- [ ] Replace absolute paths with a single `BORING_ROOT` (from env, or discovered from the repo root). Regenerate `kitchen-state.json`.
- [ ] Unload and delete the stale launchd plists; decide on process management (§M5).
- [ ] Recreate `cost_logs/`, `alerts/` and `orchestrator_reports/` at startup (`mkdir -p`).
- [ ] **Fix G-30**: one `pricing.py` that reads `config.yaml` (per-MTok rates) and real `usage` fields. Add a unit test.
- [ ] Update model IDs to `claude-opus-5-5`, `claude-sonnet-5-5` and `claude-haiku-4-5-20251001` in one place (`config.yaml`), with everything else reading from it.
- [ ] Add dev deps (`pytest`, `ruff`) and a `tests/` directory; add a `FakeRouter` that returns canned structured responses.
- [ ] Freeze the premature parts: disable the Phase 4 optimizers in the Maestro path (keep the code, add a feature flag) and stop the 18 daemons.

**Exit:** `chef --help` works, `pytest` runs (even with few tests), and there are no references to `template-setup`.

### M1: One protocol, one bridge (week 2)
*Goal: a single, validated message bus.*

- [ ] Merge `src/backend/bridge/bridge.py` and `kitchen/dao_bridge/bridge.py` into **one** `bridge` module.
- [ ] Define the 9 beta message types as Pydantic models, and validate on read and write (reuse `validate_inbox_message.sh` rules).
- [ ] Inbox lifecycle: `inbox/new/` → `inbox/processing/` → `inbox/done/` with atomic `rename`; add idempotency by `id`.
- [ ] Remove the `TASK_REQUEST→maestro` and `ECONOMIST_TRADEOFF_DECISION` triggers.
- [ ] Convert `test/test_e2e_dashboard.py` into a real pytest test that asserts on the message flow.

**Exit:** a `FEATURE_REQUEST` dropped in the inbox yields a `PIZZA_REQUEST` (with governance stubbed to approve), in a test.

### M2: A real bake engine (weeks 3–4), the critical path
*Goal: PizzaForge produces real, isolated, tested code with accurate token accounting.*

- [ ] **G-10**: `ModelRouter.call` returns `(content, usage)`, and every node adds its usage to `state["tokens_used"]` and `state["cost_usd"]`. Consider the Anthropic SDK directly instead of LangChain wrappers for exact usage metadata.
- [ ] **G-14**: switch the Maestro plan and Dev actions to tool use or structured outputs (`write_file`, `read_file`, `run_tests`, `finish`). No raw `json.loads` on free text.
- [ ] **G-13**: one `git worktree` plus branch `dev/<pizza>/<slice>` per slice; slices run concurrently up to `max_parallel_agents`.
- [ ] **G-12**: real merge into `pizza/<name>`. On conflict, run one "resolver" Dev pass, or mark the slice failed and move on.
- [ ] **G-15**: full-file reads on demand through a `read_file` tool, instead of truncated dumps.
- [ ] **G-16**: path sandbox (resolve the path, then assert it is inside the worktree), plus a denylist (`.env`, `.git/`, `~`). Add a unit test with a `../` attack.
- [ ] **G-17**: configurable test command per target repo, a 120 s timeout, and the tail of stdout+stderr fed back to the model.
- [ ] **G-11**: measured quality = tests pass (gate) + lint score + coverage delta. Remove self-scoring.
- [ ] Budget hard stop: abort the bake when `tokens_used ≥ approved_tokens`, then write a partial AAR.
- [ ] Pick **one dogfood target repo** (see open question Q1) and bake 2 small features on it.

**Exit:** a live bake (not dry-run) on the target repo produces a branch with passing tests, and its reported cost matches the Console within ±10%.

### M3: Rules-first governance (weeks 4–5)
*Goal: D-014 implemented.*

- [ ] **CFO rules**: per-bake cap, daily cap and running spend from the ledger. Auto-approve when under threshold, and escalate when `est > cap` or `remaining < est`.
- [ ] **CISO rules (pre-bake)**: repo and path allowlist, and no requests touching secrets or CI config without escalation. **(Post-bake)**: `bandit` + `gitleaks`/`detect-secrets` + `pip-audit`/`npm audit` on the delivered diff, where high severity blocks.
- [ ] **CRO rules**: a risk tier (low/med/high) from scope size, touched areas and dependency changes. High tier means escalation to the Founder.
- [ ] **LLM council only on borderline cases**: one consolidated Opus call with all three lenses (instead of three calls), capped at 3K tokens.
- [ ] Write every decision to the ledger and to `decisions.log` (automatic, append-only).
- [ ] Founder resets the daily cap to reflect real bake sizes (see §6).

**Exit:** ≥ 80% of test requests are decided with 0 LLM tokens, and escalations show up in `alerts/` and in the API.

### M4: One Founder dashboard (weeks 5–6)
*Goal: a single control surface.*

- [ ] Flask serves the React `dist/` build at `/`. Retire the inline `DASHBOARD_HTML` and keep `kitchen/dashboard.py` only if it's used as a terminal UI.
- [ ] New actions: **Submit feature**, **Approve / Deny escalation**, **Accept / Reject delivery** (with a diff view and the AAR), and **Cancel bake**.
- [ ] Live data only: remove mocks (ISSUE-003), and read bake state from the checkpointer and ledger.
- [ ] Cost panel: today's spend against the cap, cost per bake, and a model mix.
- [ ] Code-split the bundle to clear the 500 kB warning.

**Exit:** the whole golden path can be driven from the browser without touching the terminal.

### M5: Hardening and verification (week 7)
- [ ] End-to-end pytest with `FakeRouter`: the full golden path, plus reject, cancel, budget-exceeded and escalation paths.
- [ ] Crash and restart test: kill mid-bake, restart, and confirm it resumes from the checkpoint.
- [ ] Process management: a `Makefile` with `up`, `down`, `logs` and `test`, plus one launchd plist (or `honcho`/Procfile) that uses repo-relative paths.
- [ ] Docs consolidation: this plan, one `ARCHITECTURE.md`, one `RUNBOOK.md`. Move the ~40 summaries to `docs/archive/`, and fix the broken `CLAUDE.md` links.
- [ ] Update `CLAUDE.md` to reflect Beta 1 reality (the factory first, Solana as Beta 2).

### M6: Beta 1 dogfood run (week 8)
- [ ] Bake 5 real features on the target repo.
- [ ] Record per-feature cost, time, accepted/rejected status and manual-fix count.
- [ ] Retro: tune recipe defaults and governance thresholds, then decide go/no-go for Beta 2.
- [ ] Tag `v0.1.0-beta1`.

---

## 5. Beta 2 preview: the Solana DAO protocol (after Beta 1)

The factory builds it, with the Founder reviewing each pizza. Build it in this order:

1. Toolchain: Rust, Solana CLI, Anchor 0.30+, a local validator. Add a PizzaForge recipe for `anchor test`.
2. Reuse, don't write: an **SPL Governance** (Realms) instance plus **Squads v4** multisig for the treasury, as the CTO analysis recommends.
3. Custom Anchor program only where needed (e.g. the treasury policy that the AI agents propose into).
4. `BORING` SPL token and a devnet deployment with a timelocked proposal flow.
5. A bridge from agent decisions to on-chain *proposals* (never direct treasury execution).
6. An external audit before mainnet. This is a hard CISO/CRO gate, and the Founder signs off.

---

## 6. Budget reality check

| Item | Estimate |
|------|----------|
| Small feature bake (2–3 slices, Sonnet dev, ≤ 3 iterations) | 40–120K tokens → roughly $0.40–$1.50 |
| Governance, rules path | 0 tokens |
| Governance, escalation (1 Opus call) | ≤ 3K tokens |
| Dogfood phase (M2–M6, ~25 bakes including failures) | ~2–3M tokens → roughly $25–$60 |

The 100K tokens/day cap (D-002) allows **about one bake per day**. Recommendation: switch the primary cap to **USD/day** (e.g. $10/day) with a per-bake cap of 120K tokens (D-018), since USD is what actually matters and model mix changes the token-to-dollar ratio. Decided: D-018.

---

## 7. Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Dev agent output quality too low to be accepted | Med | High | Start with small, well-tested target features; tool-use loop with full file reads; measured gates. |
| Scope creep back into org-layer building | High | High | Freeze the org layer until Beta 1. Any new agent or daemon needs a Founder decision. |
| Cost surprises | Med | Med | Real usage accounting (M2) plus a hard stop per bake plus a daily USD cap. |
| Model writes outside the sandbox or leaks secrets | Low | High | Path sandbox with a test, a `.env` denylist, a secret scan before delivery, keys never passed in prompts. |
| Part-time context loss between sessions | High | Med | Each milestone ends with a demo, a `decisions.log` entry and an updated checklist in this file. |

---

## 8. Founder answers (2026-09-30)

| Q | Answer | Decision |
|---|--------|----------|
| Q1 — Dogfood target repo | **A new sandbox repo** (`pizza-sandbox`, created in M2). This repo is baked only in M6. | D-016 |
| Q2 — Keep LangGraph? | **Yes, for the graph and checkpoints.** Nodes call the Anthropic SDK directly for exact `usage`. | D-017 |
| Q3 — Budget unit | **Per-bake hard cap = 120K tokens.** Daily cap in USD (default $10/day, editable in `config.yaml`). | D-018 |
| Q4 — Org layer after beta | **No polling daemons.** Executive agents run on demand as Claude Code subagents (`.claude/agents`). | D-019 |

## 9. Immediate next actions (this week)

1. ~~Answer Q1–Q4~~ — done 2026-09-30 (§8).
2. Run M0 (about 1 week part-time). Suggested first commits:
   - `chore: new py3.11 venv, untrack .venv and sqlite db`
   - `fix: packaging + chef entry point, remove absolute paths`
   - `fix(cost): per-MTok pricing from real usage (was 1000x low)`
   - `chore: update model ids, freeze phase4 + daemons behind flags`
   - `test: pytest harness + FakeRouter`
3. Commit the uncommitted WIP first: the `founder_dashboard_server.py` changes, the `src/frontend/` app and the docs, so that M0 starts from a clean tree.
