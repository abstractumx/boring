---
sidebar_position: 2
title: Architecture & Design
---

# PizzaForge Architecture

**Autonomous Multi-Agent Coding System**

---

## System Overview

PizzaForge is a **self-contained multi-agent development organization** that:

1. **Receives decisions** from BoringDAO
2. **Plans work** (maestro decomposes into subtasks)
3. **Develops in parallel** (3 dev agents, isolated worktrees)
4. **Merges & tests** (integration, coverage, security)
5. **Delivers verified code** (QA approval + CISO security gate)

Architecture: **LangGraph StateGraph** orchestrating 6 agent types + decision cycles.

---

## Core Components

### 1. LangGraph Orchestration (`kitchen/bake_graph.py`)

**StateGraph**: Formal workflow for a single pizza bake.

```python
graph = StateGraph(KitchenState)

# Nodes
├─ maestro_start ......... Plan & decompose
├─ prep ................. Prep specialist consultation
├─ crust ................ Crust specialist consultation  
├─ probe ................ Probe specialist consultation
├─ clock ................ Clock specialist consultation
├─ maestro_score ........ Iron Triangle scoring
├─ spawn_devs ........... Assign subtasks → dev agents
├─ dev_loop ............. Parallel dev work (up to 5 iterations)
├─ merge_work ........... Combine slices
├─ aar .................. After-Bake Report
├─ dao_report ........... Report back to BoringDAO
├─ finalize_bake ........ Set final status
└─ maestro_perpetual .... Check for next bake

# Edges
START → maestro_start → prep → crust → probe → clock → maestro_score
                                                           ↓
                                                    [conditional route]
                                                           ↓
                                                    spawn_devs → dev_loop
                                                           ↓
                                                    merge_work → aar
                                                           ↓
                                                    dao_report → finalize_bake
                                                           ↓
                                                    [conditional route]
                                                           ↓
                                                    maestro_perpetual → END
```

**Checkpoints**: State saved after every node (LangGraph SqliteSaver).

---

### 2. KitchenState (`kitchen/state.py`)

**TypedDict** containing complete pizza bake state:

```python
class KitchenState(TypedDict):
    # Identity
    pizza_id: str              # "Pizza+abc123def"
    project_name: str
    pizza_dir: str             # Absolute path to pizzaslice/<name>/
    bake_count: int            # Current attempt (1, 2, 3...)
    
    # Iron Triangle recipe
    recipe: RecipeDict         # Budget, time, quality targets
    
    # Current state
    status: str                # "preheating" | "baking" | "done" | "burnt"
    lifecycle_state: str       # 13-state machine (spawned → archived)
    current_subtasks: list     # Tasks being worked on
    slice_results: list        # Results from dev agents
    
    # Metrics
    tokens_used: int
    elapsed_seconds: float
    quality_score: float
    wait_to_work_ratio: float
    primary_bottleneck: str
    
    # Reports from specialists
    prep_report: dict          # Prep specialist recommendation
    crust_report: dict         # Crust specialist recommendation
    probe_report: dict         # Probe specialist recommendation
    clock_report: dict         # Clock specialist recommendation
    
    # Recycled components context
    recycled_context: str      # Markdown: prior work + reuse hints
    
    # Timestamps
    bake_start_timestamp: float
    retry_count: int
    
    # LangGraph
    messages: list             # Conversation history
```

**Persistence**: Saved via LangGraph SqliteSaver after every node.

---

### 3. Pizza Lifecycle State Machine (`kitchen/pizza_lifecycle.py`)

**13 formal states** with validated transitions:

```
Spawned (pizza dir created)
  ↓
Created (pizza-state.json written)
  ↓
Work Assigned (watch daemon calls start())
  ↓
Active (bake graph running)
  ├─ Paused (user paused via chef pause)
  ├─ Suspended (system paused, quota/resource)
  ├─ Error (exception in graph)
  ├─ Work Done (all slices succeeded)
  └─ Timeout (exceeded max_bake_time)
      ↓
  Retry (auto-retry or manual, max 3 times)
      ↓
  Completed (QA verified)
      ↓
  Archived (terminal state, immutable)
```

**Transitions table**: `TRANSITIONS[source] → set[valid_targets]`

**Validation**: `transition()` raises ValueError on invalid moves.

---

### 4. Agent Types

#### A. Maestro Agent

**Role**: Planner, consultant coordinator, work distributor

**Responsibilities**:
1. Decompose pizza into 1-3 subtasks (slices)
2. Search recycled components (avoid re-invention)
3. Consult 4 specialists (prep, crust, probe, clock)
4. Score iron triangle (cost, time, quality tradeoff)
5. Assign subtasks to dev agents
6. Support dev agents during iterations (called as fallback)

**Model**: Claude Opus (best reasoning)

**Inputs**: Recipe + project objective

**Outputs**: Subtasks list + specialist reports + iron triangle score

---

#### B. Specialist Agents (4x)

**Prep**: Pre-implementation analysis (scope, dependencies, risks)

**Crust**: Code structure & architecture (how to build)

**Probe**: Testing & validation strategy (how to verify)

**Clock**: Time estimation & scheduling (realistic durations)

**Model**: Claude Sonnet (fast, good balance)

**Inputs**: Subtask details + prior consultation results

**Outputs**: `SpecialistReport` (analysis, recommendation, confidence)

---

#### C. Dev Agents (up to 3x parallel)

**Dev_1, Dev_2, Dev_3**: Code implementation

**Responsibilities**:
1. Receive subtask assignment
2. Work in isolated git worktree (`pizzaslice/<name>/`)
3. Implement code (create files, write logic, tests)
4. Run tests locally
5. Commit changes to git branch `pizza/<name>`
6. Report results + quality score

**Loop**: Up to 5 iterations per dev per subtask:
- Try implementation
- Run tests
- If failing, ask maestro for help
- Maestro consults specialists again
- Dev tries new approach
- Repeat until passing or max iterations reached

**Model**: Claude Sonnet (fast iteration)

**Isolation**: Each dev has own git worktree; no conflicts during development.

---

#### D. QA Verifier Agent

**Role**: Verify pizza before CISO security gate

**Responsibilities**:
1. Run unit tests (pytest)
2. Run integration tests
3. Check code coverage
4. Verify git commits are clean
5. Report test results + coverage to CISO

**Triggers**: After dev_loop completes (merge_work succeeded)

**Output**: PIZZA_COMPLETED message (or PIZZA_REJECTED if tests fail)

---

#### E. CISO Security Gate (3 sub-agents)

**Security Analyst**:
- Static analysis (Snyk for deps, Bandit for Python code)
- Vulnerability scanning
- Code review for injection risks, auth/authz flaws

**Security Architect**:
- Threat modeling
- Architecture review
- Secure design pattern validation

**Incident Responder**:
- If vulnerabilities found, coordinate remediation
- Track incident history

**Trigger**: After QA approves (PIZZA_COMPLETED received)

**Output**: PIZZA_VERIFIED (if secure) or PIZZA_REJECTED (if vulns found)

---

#### F. Orchestrator Agent

**Role**: Task scheduler, deadline enforcement, CFO/CISO directive compliance

**Responsibilities**:
1. Poll inbox for BoringDAO decisions
2. Create pizzas on demand
3. Enforce rate limits (5 bakes/min)
4. Monitor timeouts (auto-retry or escalate)
5. Enforce CFO budget caps
6. Enforce CISO security gate
7. Report status to Founder

**Runs**: Daemon loop (`chef watch`)

---

## Data Flow

```
┌─────────────────────────────────────────────────────────────┐
│ DECISION CYCLE: BoringDAO → PizzaForge → Verification       │
└─────────────────────────────────────────────────────────────┘

1. BoringDAO Decision
   └─► `.claude/inbox/decision.json`
       {
         "type": "NEW_BAKE",
         "project_name": "Auth Module",
         "recipe": { "budget": 10K, "time": 3600, "quality": 0.95 }
       }

2. Orchestrator picks up decision
   └─► Creates pizza
       • Register in kitchen-state.json
       • Create pizzaslice/<name>/ directory
       • Call BakeGraph.invoke(initial_state)

3. maestro_start Node
   ├─► Search recycled_components (pizza-index.json)
   └─► Inject recycled_context into state

4. Consultation Cycle (Parallel)
   ├─► prep_node → SpecialistReport (prep)
   ├─► crust_node → SpecialistReport (crust)
   ├─► probe_node → SpecialistReport (probe)
   └─► clock_node → SpecialistReport (clock)

5. maestro_score Node
   └─► Aggregate specialist reports
       Score iron triangle
       Decide: proceed or abort?

6. spawn_devs Node
   ├─► Create 1-3 subtasks
   ├─► Assign to dev_1, dev_2, dev_3
   └─► Update state with assignments

7. dev_loop Node (Parallel)
   └─► For each subtask:
       • dev_N implements
       • Runs tests
       • Commits to git
       • Reports slice_result

8. merge_work Node
   └─► Combine dev results
       Resolve conflicts
       Ensure git history clean

9. aar Node
   └─► Generate After-Bake Report (markdown)
       Write to order-logs/<pizza_id>_bake_<n>.md

10. dao_report Node
    └─► Send BakeReport back to BoringDAO
        {
          "pizza_id": "...",
          "status": "done" | "burnt",
          "tokens_used": 4200,
          "quality_score": 0.91
        }

11. finalize_bake Node
    └─► Set lifecycle to "work_done" (success)
        or "error" (failure)

12. Verification Loop (Async)
    ├─► QA Verifier gets PIZZA_COMPLETED
    ├─► Runs tests + coverage checks
    ├─► CISO Security Gate
    │   └─► Run Snyk, Bandit, OWASP ZAP
    │   └─► If critical vulns: PIZZA_REJECTED
    │   └─► If secure: PIZZA_VERIFIED
    └─► Archive (git-first)
        └─► archive_delivered() if VERIFIED
            (or archive_recycled/trashed on failure)

13. Archive System
    └─► Rename branch (pizza/X → delivered/X)
        Remove worktree
        Update pizza-index.json
        Remove from kitchen-state.json
```

---

## Git-First Organization

No filesystem folders. Git branches ARE the archive:

```
Repository Structure:
├─ main ................... Production-ready code
├─ develop ................ Development staging
├─ pizza/auth-module ...... Active bake (worktree: pizzaslice/auth-module/)
├─ pizza/db-pool .......... Active bake (worktree: pizzaslice/db-pool/)
├─ delivered/auth-module .. Completed, production-ready
├─ delivered/payment-v1 ... Completed, production-ready
├─ recycled/db-pool ....... Partial work (57% complete), reusable
├─ recycled/cache-layer ..  Partial work (42% complete), reusable
├─ trash/payment-v0 ....... Cancelled, audit trail only
└─ trash/legacy-auth ...... Cancelled, audit trail only
```

**Index file** (`pizza-index.json`): Searchable catalog of delivered + recycled

```json
{
  "delivered": [
    { "pizza_name": "auth-module", "quality": 0.93, "files": [...] },
    { "pizza_name": "payment-v1", "quality": 0.91, "files": [...] }
  ],
  "recycled": [
    { "pizza_name": "db-pool", "completeness_pct": 57, "keywords": [...] },
    { "pizza_name": "cache-layer", "completeness_pct": 42, "keywords": [...] }
  ],
  "trashed": [
    { "pizza_name": "payment-v0", "reason": "cancelled" },
    { "pizza_name": "legacy-auth", "reason": "cancelled" }
  ]
}
```

**Agents read recycled code** via: `git show recycled/db-pool:src/pool.py`

---

## Persistence & Checkpointing

**SqliteSaver** (LangGraph built-in):
- Location: `~/.pizzaforge/checkpoints/oven_checkpoints.db`
- Saves after every node execution
- Enables resume on crash
- Tracks all state transitions

**pizza-state.json** (in pizzaslice directory):
- Per-pizza persistent state
- Readable by watch daemon
- Used for timeout detection
- Persisted after every update

---

## Rate Limiting & Throttling

**Why**: Prevent cascade failures, manage resource usage

**Rules**:
- Max 5 bakes per minute (enforced by Orchestrator)
- Max 3 retries per pizza (auto-escalate after 3rd failure)
- Max 5 dev iterations per subtask (per dev agent)
- Wall-clock timeout: max_bake_time per recipe (default 3600s)

**Enforcement**:
- Orchestrator.RateLimiter class
- Watch daemon monitors timestamps
- Auto-retry on transient failures
- Escalate on permanent failure

---

## Error Handling

**Strategy**: Fail fast, retry aggressively, escalate to Founder

```
Dev iteration fails
  ↓
Retry loop (up to 5 times per dev)
  ↓
If still failing, call maestro for help
  ↓
Maestro consults specialists again
  ↓
If maestro can't help, mark slice_result as failed
  ↓
finalize_bake detects failure
  → Sets status="burnt", lifecycle="error"
  ↓
Watch daemon detects burnt pizza
  → Auto-retry (max 3 times)
  ↓
After 3 retries, archive as recycled (if any code written)
  ↓
Founder notified via escalation
```

---

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| maestro planning | 30-60s | Decompose + consult specialists |
| dev work per slice | 2-10 min | 1-5 iterations, tests included |
| merge | 30-60s | Combine slices, resolve conflicts |
| QA verification | 1-3 min | Tests + coverage analysis |
| CISO security gate | 2-5 min | Snyk + Bandit + manual review |
| Total per pizza | 2-4 hours | Typical successful bake |

---

## Scalability

**Limitations** (by design):

- **Dev parallelism**: Max 3 (dev_1, dev_2, dev_3)
  - Rationale: Amdahl's law; diminishing returns beyond 3
  - Can scale horizontally if needed (add dev_4, dev_5...)

- **Pizza queue**: Unlimited
  - Processed sequentially by Orchestrator
  - Rate-limited to 5/minute (prevent overload)

- **Specialist concurrency**: 4 (prep, crust, probe, clock)
  - Can run in parallel (all consult simultaneously)

---

## Security Properties

**Isolation**: Each pizza in own git worktree → no crosstalk

**Audit trail**: All commits logged to git history + pizza-state.json

**Approval gates**:
- QA Verifier (tests must pass)
- CISO Security Gate (vulnerabilities must be fixed)
- Founder final approval (can override)

**Immutability**: Archived pizzas (git branches) never change

---

## Next Steps

- **Understand the flow?** → Read [Bake Cycle](./bake-cycle.md)
- **Want to run a pizza?** → See [CLI Reference](./cli.md)
- **Learn archive system?** → Check [Archive System](./archive.md)
- **Configure?** → Read [Configuration](./configuration.md)

---

**Maintained by**: PizzaForge Autonomous Development  
**Last updated**: 2026-05-17
