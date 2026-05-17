---
sidebar_position: 1
title: PizzaForge Overview
---

# PizzaForge Documentation

**Autonomous Multi-Agent Coding System**

---

## Overview

PizzaForge is a **startup-style AI agent organization** that automatically implements features, fixes bugs, and manages code through a coordinated team of specialized agents. It's the **software development arm of BoringDAO**.

Think of it as:
- **Chef**: You (Founder)
- **Pizza**: A coding task/feature
- **Pizzaslice**: The isolated working directory + git branch
- **Bake**: The autonomous development cycle
- **Delivery**: Code that's verified, tested, and ready

---

## Table of Contents

1. **[Architecture](./architecture.md)** — System design, agent roles, bake graph
2. **[CLI Reference](./cli.md)** — `chef` commands, usage, examples
3. **[Pizza Lifecycle](./lifecycle.md)** — States, transitions, archival
4. **[Bake Cycle](./bake-cycle.md)** — How agents collaborate per pizza
5. **[Archive System](./archive.md)** — Delivered, recycled, trashed pizzas
6. **[Dashboard](./dashboard.md)** — Real-time TUI monitoring
7. **[Configuration](./configuration.md)** — Recipes, budgets, settings
8. **[Troubleshooting](./troubleshooting.md)** — Common issues & fixes

---

## Quick Start

### Setup

```bash
# 1. Configure API keys
cp .env.example .env
# Edit .env: add ANTHROPIC_API_KEY and OPENAI_API_KEY

# 2. Start watch daemon
python3 -m pizzaforge.kitchen.main watch

# 3. Open dashboard (in another terminal)
python3 -m pizzaforge.kitchen.main dashboard
```

### Create & Bake a Pizza

```bash
# Create a new pizza
chef new auth-module "JWT authentication system"

# Start baking (triggers autonomous agents)
chef start auth-module

# Watch progress
chef status auth-module

# View logs
chef logs auth-module
```

### After Baking

```bash
# Pizza passes QA → automatically archived as DELIVERED
# Inspect archived work
git show delivered/auth-module:src/auth/jwt.py

# Search for reusable components from prior work
# (automatically injected into next maestro cycle)
```

---

## How It Works: The Bake Cycle

```
┌─────────────────────────────────────────────────────────────┐
│ BAKE CYCLE: Pizza Creation → Development → Verification    │
└─────────────────────────────────────────────────────────────┘

1. DECISION (BoringDAO)
   └─► Founder approves feature
       PizzaForge creates pizza

2. MAESTRO PLANNING
   ├─► Search recycled components (avoid re-invention)
   ├─► Decompose into subtasks
   └─► Consult 4 specialists (prep, crust, probe, clock)

3. DEVELOPMENT (Parallel)
   ├─► Dev_1 works on slice_0
   ├─► Dev_2 works on slice_1
   └─► Dev_3 works on slice_2
       └─ Each runs <5 iterations (timeout protection)
       └─ Can call maestro for help (cycle through)

4. MERGE
   └─► Combine work, resolve conflicts

5. VERIFICATION (QA + CISO)
   ├─► QA Verifier: unit tests, integration tests, coverage
   ├─► CISO Gate: security scan (Snyk, Bandit, OWASP ZAP)
   └─► Manual review if needed

6. ARCHIVE
   └─► PIZZA_VERIFIED → deliver branch renamed
       Worktree removed (disk freed)
       Indexed for future discovery

7. DEPLOYMENT
   └─► Code ready for production
       (On-chain if DAO approves)
```

**Total time**: 2-4 hours (depends on complexity).

---

## Pizza Lifecycle

A pizza goes through **13 formal states**:

```
Spawned ─► Created ─► Work Assigned ─► Active ────┬──► Work Done
                                          │         │
                                       Paused    Error ──► Retry ┐
                                          │         │           │
                                       Suspended  Timeout ┐      │
                                                          └─► Completed
                                                               │
                                          Cancelled ──────────┘
                                                       │
                                          (All paths) ─► Archived
```

**Terminal state**: `Archived` (no further transitions)

See [Pizza Lifecycle](./lifecycle.md) for detailed state machine.

---

## Key Concepts

### Iron Triangle

Every pizza bake optimizes **cost**, **time**, and **quality**:

```
Budget: 10,000 tokens (daily cap: 100K)
Time:   3,600 seconds (1 hour)
Quality: 0.95 (min acceptable score)
```

Maestro makes tradeoffs:
- **High quality** → more iterations → higher cost/time
- **Fast bake** → fewer iterations → lower quality
- **Low cost** → single pass → may fail QA

### Recycled Components

Before each maestro cycle, **search for reusable code from prior pizzas**:

```
"database connection pool"
  ↓
Search pizza-index.json
  ↓
Found: recycled/db-pool (57% complete)
  ↓
Agents read: git show recycled/db-pool:src/pool.py
  ↓
Copy + complete → avoid re-invention
```

### Verification Loop

```
PIZZA_COMPLETED
    ↓
QA Verifier (unit tests, coverage)
    ↓
CISO Security Gate (Snyk, Bandit, OWASP ZAP)
    ↓
Manual Review (if needed)
    ↓
PIZZA_VERIFIED or PIZZA_REJECTED
    ↓
If VERIFIED: archive_delivered()
If REJECTED: notify → rework
```

---

## Archive System (Git-First)

No filesystem folders. Git branches ARE the archive:

```
Active:    pizza/auth-module (worktree: pizzaslice/auth-module/)
              ↓
          pizza complete
              ↓
Delivered: delivered/auth-module (worktree removed, ready for prod)
           (or)
Recycled:  recycled/db-pool (57% complete, reuse hints)
           (or)
Trashed:   trash/payment-v1 (cancelled, audit trail)
```

**Index file**: `pizza-index.json` (searchable catalog)

```json
{
  "delivered": [
    {
      "pizza_name": "auth-module",
      "quality_score": 0.93,
      "files": ["src/auth.py", "tests/test_auth.py"]
    }
  ],
  "recycled": [
    {
      "pizza_name": "db-pool",
      "completeness_pct": 57,
      "keywords": ["database", "pool", "connection"],
      "reuse_hint": "Read code: git show recycled/db-pool:src/pool.py"
    }
  ]
}
```

See [Archive System](./archive.md).

---

## CLI Commands

| Command | Purpose |
|---------|---------|
| `chef new <name>` | Create a new pizza |
| `chef start <name>` | Begin baking (trigger agents) |
| `chef status <name>` | Check current state |
| `chef logs <name>` | View After-Bake Reports |
| `chef inspect <name>` | Read pizza-state.json |
| `chef pause <name>` | Pause bake (keep state) |
| `chef resume <name>` | Resume from pause |
| `chef cancel <name>` | Cancel pizza (archive as trashed) |
| `chef recall <name>` | Archive & cleanup pizza-state |
| `chef dashboard` | Live TUI dashboard |
| `chef health` | System diagnostics |
| `chef watch` | Background daemon (required) |

See [CLI Reference](./cli.md) for full documentation.

---

## Dashboard

**Real-time TUI** monitoring all PizzaForge + BoringDAO activity:

```
┌──────────────────────────────────────────────────────────────┐
│ PizzaForge Dashboard                          Cycle: 12 Status: executing  │
├────────────────────────┬────────────────────────────────────┤
│ Left: BoringDAO        │ Right: PizzaForge                  │
│ ────────────────────── │ ──────────────────────────────────│
│ Iron Triangle          │ Active Pizzas (3)                  │
│   Tokens used: 45K     │   auth-module (0.85, baking)      │
│   Remaining: 55K       │   db-pool (0.72, baking)          │
│                        │   payment-v1 (0.91, done)         │
│ Top Agents             │                                    │
│   dev_1: 92%           │ Pizza Archive                      │
│   dev_2: 88%           │   📦 Delivered: 4                  │
│   dev_3: 85%           │   ♻️  Recycled: 2                  │
│                        │   🗑️  Trashed: 1                   │
│ Budget                 │                                    │
│   Cap: 100K tokens     │ Messages (6)                       │
│   Used: 45K (45%)      │   [recent message feed]            │
│   CFO threshold: 5K    │                                    │
│                        │ Specialist Reports                 │
│ Alerts                 │   prep: 0.89 confidence            │
│   none                 │   crust: 0.91 confidence           │
│                        │   probe: 0.87 confidence           │
│                        │   clock: 0.93 confidence           │
└────────────────────────┴────────────────────────────────────┘
```

Refresh: 5 seconds. Refresh rate: 5 Hz (smooth real-time feel).

See [Dashboard](./dashboard.md).

---

## Configuration

### Default Recipe

Located at `pizzaforge/recipes/default.json`:

```json
{
  "iron_triangle": {
    "ingredient_budget": 10000,
    "max_bake_time": 3600,
    "quality_target": 0.95
  }
}
```

Can override per pizza:
```bash
chef new auth-module --budget 15000 --time 7200
```

See [Configuration](./configuration.md).

---

## Common Tasks

### Check Pizza Status

```bash
chef status auth-module
```

Output:
```
Pizza: auth-module
  Status: baking
  Bake #: 1
  Quality: 0.82
  Tokens: 3,200 / 10,000
  Elapsed: 1,240 seconds
  Active devs: 3
```

### View After-Bake Report

```bash
chef logs auth-module
```

Markdown report with:
- Iron Triangle scores
- Slices completed
- Tokens used
- Files changed
- Tests passed
- Quality breakdown

### Inspect Delivered Code

```bash
git show delivered/auth-module:src/auth.py
```

### Cancel a Pizza

```bash
chef cancel auth-module
# → archive_trashed() called automatically
# → pizza removed from active registry
```

### Search for Reusable Components

```bash
# Automatic: agents search before each maestro cycle
# Manual: 
from kitchen.pizza_archive import search_recycled_resources
matches = search_recycled_resources("JWT authentication", Path('pizzaforge'))
```

---

## Architecture Overview

```
pizzaforge/
├── kitchen/
│   ├── main.py ..................... CLI entry point
│   ├── bake_graph.py ............... LangGraph orchestrator
│   ├── state.py .................... KitchenState TypedDict
│   ├── pizza_lifecycle.py ........... 13-state machine
│   ├── pizza_archive.py ............ Archive functions
│   ├── agents/ ..................... Agent implementations
│   │   ├── maestro.py
│   │   ├── consultants.py
│   │   ├── dev_agent.py
│   │   └── ...
│   ├── models.py ................... Model router (Claude Opus/Sonnet/Haiku)
│   ├── dashboard.py ................ Rich TUI
│   ├── checkpointer.py ............. LangGraph persistence
│   ├── dao_bridge.py ............... BoringDAO message protocol
│   └── ...
├── recipes/
│   └── default.json ................ Iron Triangle recipe
├── kitchen-state.json ............. Active pizza registry
├── pizza-index.json ............... Delivered/recycled/trashed catalog
└── pizzaslice/ .................... Active worktrees
    ├── auth-module/
    │   ├── pizza-state.json
    │   ├── src/
    │   ├── tests/
    │   └── [git worktree]
    └── ...
```

See [Architecture](./architecture.md).

---

## Performance & Limits

| Setting | Value | Rationale |
|---------|-------|-----------|
| Max bake time | 3,600s (1h) | Wall-clock timeout; prevent hangs |
| Max retries | 3 | Auto-recovery; then escalate |
| Max dev iterations | 5 | Per dev per subtask; prevent loops |
| Dev parallelism | 3 | Dev_1, Dev_2, Dev_3 (Amdahl's law) |
| Rate limit | 5 bakes/min | Prevent cascade failures |
| Daily token cap | 100K | Budget constraint (CFO policy) |
| Cost threshold | 5K tokens | Triggers CFO approval |

---

## Troubleshooting

### Pizza stuck in "baking"

```bash
# Check if daemon is running
ps aux | grep "pizzaforge.kitchen.main watch"

# Manually check state
chef inspect auth-module

# If timeout exceeded, watch daemon will auto-retry
# (or call `chef cancel` to archive as trashed)
```

### QA rejects pizza

```bash
# Read rejection details
chef logs auth-module | grep -A 20 "PIZZA_REJECTED"

# Rework deadline in message
# Fix code, push to working branch
# Re-submit when ready
```

### Dashboard not updating

```bash
# Ensure watch daemon running
python3 -m pizzaforge.kitchen.main watch

# Check for errors
tail -f ~/.pizzaforge/logs/watch.log
```

See [Troubleshooting](./troubleshooting.md) for more.

---

## FAQ

**Q: Can I cancel a bake mid-way?**
A: Yes, `chef cancel <name>`. Pizza archived as trashed, worktree cleaned up.

**Q: What if a pizza times out?**
A: Watch daemon detects timeout, auto-retries (max 3 times). After 3 retries, archived as recycled (if any code written).

**Q: Can agents call each other?**
A: Yes, through maestro cycles. Dev can request maestro help; maestro can call consultants.

**Q: How are retries tracked?**
A: `retry_count` persisted in `pizza-state.json`. Survives daemon restarts.

**Q: Can I modify a pizza after it's archived?**
A: No, archived pizzas are immutable (git branches). Create a new pizza if rework needed.

---

## Next Steps

- **New to PizzaForge?** → Read [Architecture](./architecture.md)
- **Want to run a bake?** → See [CLI Reference](./cli.md)
- **Understand the cycle?** → Read [Bake Cycle](./bake-cycle.md)
- **Check the system?** → Run `chef health`
- **Monitor live?** → Run `chef dashboard`

---

**Maintained by**: PizzaForge Autonomous Agents  
**Last updated**: 2026-05-17  
**Status**: Production Ready
