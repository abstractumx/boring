# 🍕 PizzaForge — Multi-Agent Autonomous Coding System

A pizza-themed, LangGraph-powered autonomous coding system that integrates with the **Boring DAO Workflow Economist**. When the Economist approves a development cycle, PizzaForge auto-detects it, spawns dedicated AI developer agents, and delivers working code.

---

## Quick Start

```bash
# Install
pip install -e .

# View all commands
chef --help

# Create a new pizza (project worktree)
chef new my-feature

# Check status
chef status

# Run a bake (development cycle)
chef bake my-feature

# Watch for Economist signals (daemon mode)
chef watch

# See what happened
cat order-logs/my-feature_bake_001.md
```

---

## Architecture

### The Kitchen (Orchestration)

- **Maestro** (Head Chef): Orchestrates each bake, consults specialists, scores Iron Triangle tradeoffs
- **Prep**: Tracks token budget, resource constraints
- **Crust**: Guards quality (≥0.90 threshold), test coverage
- **Probe**: Detects bottlenecks and blocking issues
- **Clock**: Forecasts bake duration and token cost
- **Dev**: Autonomous developer agent — writes code in agentic loop (read → plan → write → test → commit)

### The Pizzas (Workspaces)

Each project is a **Pizza** — a git worktree with its own branch. Multiple Dev agents can work in parallel on different modules within the same pizza.

### The Slices (Work)

Each subtask is a **Slice** — a module or feature that one Dev agent tackles. Slices are merged into the main pizza branch after baking.

### Integration Layer

PizzaForge bridges **Boring DAO's inbox** (`/.claude/inbox/`):
- **Listens for**: `ECONOMIST_TRADEOFF_DECISION` messages (with `assigned_to: "pizzaforge"`)
- **Reports back**: `ECONOMIST_CYCLE_COMPLETE` with actual vs. forecast metrics
- **Cost gates**: If budget > 5K tokens, sends `COST_ESTIMATE_REQUEST` and waits for `COST_APPROVAL`

---

## The Bake Cycle

```
1. Maestro reads the Economist's decision
   └─ Extracts task_scope, cost_limit, quality_target, max_bake_time

2. Consult the kitchen staff (in parallel)
   ├─ Prep: "How many tokens can we spend?"
   ├─ Crust: "What's the quality risk?"
   ├─ Probe: "What's blocking us?"
   └─ Clock: "How long will this take?"

3. Maestro scores Iron Triangle, picks tradeoff
   └─ Score = (Cost×0.33 + Time×0.33 + Done×0.34)

4. [CFO Gate] If tokens > 5K, request approval from Boring DAO CFO
   └─ Wait up to 5 minutes for COST_APPROVAL

5. Spawn Dev agents (N parallel agents, one per subtask)
   └─ Each Dev runs: read → plan → write → test → commit (up to 5 iterations)

6. Merge work
   └─ Git merge all dev/* branches into pizza/main (resolve conflicts)

7. Generate After Bake Report (AAR)
   └─ Markdown with: what changed, test results, quality score, tokens used

8. Report back to Economist
   └─ Write ECONOMIST_CYCLE_COMPLETE to .claude/inbox/

9. Perpetual flow check
   └─ If next bake assigned: loop to step 1; else, done.
```

---

## Multi-LLM Support

Each agent can use a different LLM provider:

```json
{
  "agents": {
    "maestro": { "provider": "anthropic", "model": "claude-sonnet-4-6" },
    "prep":    { "provider": "anthropic", "model": "claude-haiku-4-5-20251001" },
    "crust":   { "provider": "anthropic", "model": "claude-haiku-4-5-20251001" },
    "probe":   { "provider": "openai",    "model": "gpt-4o-mini" },
    "clock":   { "provider": "openai",    "model": "gpt-4o-mini" },
    "dev":     { "provider": "anthropic", "model": "claude-sonnet-4-6" }
  }
}
```

Configure via:
- Environment: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`
- Recipe file: `recipes/default.json`
- CLI flag: `chef bake <name> --recipe custom-recipe.json`

---

## Project Structure

```
pizzaforge/
├── chef                      # CLI entry point (auto-generated from pyproject.toml)
├── kitchen/
│   ├── state.py             # KitchenState TypedDict (all bake state)
│   ├── checkpointer.py      # LangGraph SqliteSaver wrapper
│   ├── agents/              # Specialist agents
│   │   ├── maestro.py       # Head Chef node
│   │   ├── prep.py          # Resource consultant
│   │   ├── crust.py         # Quality guardian
│   │   ├── probe.py         # Bottleneck scout
│   │   ├── clock.py         # Forecaster
│   │   └── dev.py           # Developer (agentic loop)
│   ├── models/
│   │   └── router.py        # Unified multi-LLM caller
│   ├── dao_bridge/
│   │   └── bridge.py        # Boring DAO inbox integration
│   ├── tools.py             # File I/O, git, test runner
│   ├── utils.py             # Iron Triangle scoring, AAR formatting
│   ├── bake_graph.py        # LangGraph StateGraph definition
│   └── main.py              # Typer CLI commands
├── recipes/
│   └── default.json         # Default Iron Triangle recipe
├── order-logs/              # After Bake Reports (markdown)
├── pizzaslice/              # Git worktrees live here
├── pyproject.toml           # Package config + CLI entry point
├── requirements.txt
├── .env.example
└── kitchen-state.json       # Active pizza registry
```

---

## CLI Reference

### `chef new <name>`
Create a new pizza (git worktree + initialize state).

```bash
chef new feature-auth
# Creates pizzaslice/feature-auth/ with its own git branch
```

### `chef status`
Table view of all pizzas and their bake status.

```bash
chef status
# Output:
# NAME           BAKES  STATUS      QUALITY  TOKENS   % PROGRESS
# feature-auth   1      done        0.95     14200    100%
# api-endpoints  2      baking      0.88     8500     45%
```

### `chef bake <name> [--recipe RECIPE]`
Run one bake cycle. Synchronous — waits until done.

```bash
chef bake feature-auth
chef bake api-endpoints --recipe fast-bake.json
```

### `chef recall <name>`
Remove a pizza worktree (archives to order-logs/).

```bash
chef recall feature-auth  # Cleans up pizzaslice/feature-auth/
```

### `chef logs <name>`
Show all After Bake Reports for a pizza.

```bash
chef logs feature-auth
# Outputs all order-logs/feature-auth_bake_*.md
```

### `chef watch [--once] [--dry-run]`
Daemon mode: poll DAO inbox every 60s for ECONOMIST_TRADEOFF_DECISION, auto-trigger bakes.

```bash
chef watch              # Runs forever
chef watch --once       # Single poll cycle
chef watch --dry-run    # Dry-run (no LLM calls)
```

### `chef inspect <name>`
Debug: show LangGraph checkpoint state.

```bash
chef inspect feature-auth
# Outputs full KitchenState JSON
```

---

## Iron Triangle

Every bake optimizes the Iron Triangle:

- **Cost (C)**: Token budget (from Economist's decision)
- **Time (T)**: Bake latency (target: max_bake_time from recipe)
- **Done (D)**: Quality × Throughput (target: quality ≥0.90, units completed)

**Scoring formula** (from Boring DAO):
```
Score = (Cost_Score × 0.33) + (Time_Score × 0.33) + (Done_Score × 0.34)
Range: 0–100 (higher is better)
```

If budget threatened, Maestro requests CFO approval. If Iron Triangle unsatisfiable, writes escalation to `.claude/alerts/`.

---

## Integration with Boring DAO

### Incoming: ECONOMIST_TRADEOFF_DECISION

```json
{
  "type": "ECONOMIST_TRADEOFF_DECISION",
  "cycle_id": "CYCLE-042",
  "assigned_to": "pizzaforge",
  "task_scope": "Build authentication module with JWT tokens",
  "next_cycle_params": {
    "cost_limit": 45000,
    "time_deadline": 3600,
    "quality_target": 0.92
  },
  "perpetual_flow_check": {
    "next_task_status": "pre-assigned",
    "estimated_wait": 0
  }
}
```

### Outgoing: ECONOMIST_CYCLE_COMPLETE

```json
{
  "type": "ECONOMIST_CYCLE_COMPLETE",
  "cycle_id": "CYCLE-042",
  "pizza_name": "feature-auth",
  "bake_count": 1,
  "actual_metrics": {
    "cost_actual": 41200,
    "cost_estimated": 45000,
    "time_actual": 2100,
    "time_estimated": 3600,
    "done_actual": 1,
    "quality_actual": 0.94
  },
  "forecast_accuracy": {
    "cost_error_pct": 8.4,
    "time_error_pct": 41.7,
    "quality_error_pct": 2.1
  },
  "lessons_learned": [
    "Dev agents were 40% faster than estimated",
    "Quality exceeded target (0.94 vs 0.92)",
    "Token cost ~8% under budget"
  ],
  "next_bake_assigned": false
}
```

---

## Agentic Dev Loop

The **Dev** agent runs an autonomous coding loop for each subtask:

```python
for iteration in range(1, 6):  # Up to 5 iterations per subtask
    # Read current code context
    code_context = read_files(pizza_dir, subtask.file_scope)
    
    # Plan changes
    plan = await router.call(
        "dev",
        system="You are an expert developer...",
        messages=build_messages(subtask, code_context, prev_errors)
    )
    
    # Apply changes
    apply_file_changes(pizza_dir, plan.file_changes)
    
    # Test
    test_result = run_tests(pizza_dir)
    
    # Commit
    git_commit(pizza_dir, f"dev/{subtask.id} iter-{iteration}: {plan.summary}")
    
    # Check if done
    if test_result.passed and plan.quality_score >= recipe["quality_target"]:
        break
    
    # Otherwise, loop (with errors for next iteration)
    prev_errors = test_result.errors
```

On completion, writes a **SliceResult** back to `KitchenState`.

---

## Persistent Checkpointing

All bakes are checkpointed via **LangGraph's SqliteSaver**:

```bash
oven_checkpoints.db
├── BAKE-001 (pizza: feature-auth)
├── BAKE-002 (pizza: api-endpoints)
└── ...
```

Supports:
- **Resume**: If a bake is interrupted (e.g., API rate limit), resume from checkpoint
- **Debug**: Inspect intermediate states for troubleshooting
- **Audit**: Full history of every node's execution

---

## Configuration

### `.env`
```bash
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
```

### `recipes/default.json`
```json
{
  "iron_triangle": {
    "ingredient_budget": 50000,
    "max_bake_time": 3600,
    "quality_target": 0.90
  },
  "agents": {
    "maestro": { "provider": "anthropic", "model": "claude-sonnet-4-6" },
    ...
  },
  "dev_max_iterations": 5,
  "parallelism": 2
}
```

### CLI overrides
```bash
chef bake my-pizza --recipe custom-recipe.json --dry-run
```

---

## Examples

### Example 1: Simple Feature
```bash
chef new feature-payments
chef bake feature-payments
# Dev writes payment processor code
# Maestro scores: Cost 8K tokens, Time 25 min, Quality 0.95
# Reports: ECONOMIST_CYCLE_COMPLETE
cat order-logs/feature-payments_bake_001.md
```

### Example 2: Multi-Module Project
```bash
chef new auth-system
# Recipe defines 3 subtasks: backend API, frontend UI, database schema
# chef bake spawns 3 Dev agents in parallel
# Each writes to dev/api, dev/ui, dev/db branches
# Merge step combines all branches
chef status  # Shows progress for each slice
cat order-logs/auth-system_bake_001.md  # See merged results
```

### Example 3: Daemon Mode (Fully Autonomous)
```bash
# Boring DAO Economist writes ECONOMIST_TRADEOFF_DECISION to inbox
# chef watch runs in background, polls every 60s
chef watch
# When decision arrives:
# 1. Creates pizza-abc123/
# 2. Runs full bake cycle
# 3. Reports ECONOMIST_CYCLE_COMPLETE
# 4. Waits for next decision
# (No human interaction needed)
```

---

## Testing

```bash
# Smoke test (dry-run, no LLM calls)
PIZZAFORGE_DRY_RUN=1 chef new test
PIZZAFORGE_DRY_RUN=1 chef bake test

# Watch for test signals
PIZZAFORGE_DRY_RUN=1 chef watch --once

# Inspect state
chef inspect test
```

---

## Troubleshooting

### `chef` command not found
```bash
cd pizzaforge/
pip install -e .
```

### Worktree already exists
```bash
git worktree remove pizzaslice/my-pizza
chef new my-pizza  # fresh
```

### Cost gate blocking
```bash
# Maestro sent COST_ESTIMATE_REQUEST to CFO
# Manually approve in .claude/inbox/:
# Write COST_APPROVAL message
# chef watch will resume
```

### Dev agent stuck in loop
```bash
# Check iteration limit (default: 5)
# Override in recipe: "dev_max_iterations": 10
# Or inspect last error:
chef inspect my-pizza  # see dev.error_trace
```

---

## Architecture Diagram

```
Boring DAO Economist
        ↓ (ECONOMIST_TRADEOFF_DECISION)
        ↓
    chef watch (daemon)
        ↓
   create pizza (git worktree)
        ↓
    bake_graph (LangGraph)
        ├─ Maestro (orchestrator)
        ├─ Prep + Crust + Probe + Clock (consultants, parallel)
        ├─ Dev×N (parallel coding, each in own git branch)
        ├─ Merge (combine all dev branches)
        ├─ AAR (After Bake Report)
        └─ Report (ECONOMIST_CYCLE_COMPLETE)
        ↓
Boring DAO Economist reads report
    (loops if perpetual_flow.next_bake_assigned)
```

---

## License

MIT — PizzaForge is part of the Boring DAO.

---

**Made with 🍕 and LangGraph**

For more info, see `kitchen-state.json` for active pizzas or `order-logs/` for bake history.
