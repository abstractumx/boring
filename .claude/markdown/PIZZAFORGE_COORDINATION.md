# PizzaForge Coordination & Workflow Integration

## Overview

**PizzaForge** is an autonomous code orchestration system that operates under the **CTO's technical direction**.
It translates Founder decisions from the Boring DAO workflow into autonomous development cycles called **bakes**.

```
DAO Workflow              PizzaForge Orchestration      Development Execution
────────────             ─────────────────────         ──────────────────
Founder ─── Decision ──► Orchestrator ─── Triggers ──► BakeGraph ──── Maestro
            (in inbox)      (watches)        Pizza         (async)    (plans)
                            (auto-creates)   Creation              ↓
                                             (worktree)      Prep/Crust/Probe/Clock
                                                             (consult)
                                                                ↓
                                                            dev_1/dev_2/dev_3
                                                            (execute slices)
                                                                ↓
                                                            Quality ≥ 0.90?
                                                           /          \
                                                         YES          NO
                                                          ↓            ↓
                                                       Commit      Retry (5 iter)
                                                          ↓            ↓
                                                       Report       Report (burnt)
                                                       Back to Founder
```

---

## The Bake Lifecycle

### Phase 1: Decision & Pizza Creation

**Trigger**: Founder approves a decision via `.claude/inbox/` (type: `DAO_DECISION`)

**Orchestrator action** (chef watch daemon, polling every 10s):
1. Reads decision from inbox
2. Extracts project_name, scope, deadline, quality_target
3. Calls `chef new <project_name>` to create a pizza (git worktree + state)
4. Initializes KitchenState with recipe from decision
5. Queues pizza for bake (writes to `pizzaforge/kitchen-state.json`)

### Phase 2: Autonomous Bake Execution

**Trigger**: Pizza ready, Orchestrator calls `chef bake <pizza_id>`

**BakeGraph orchestration** (async LangGraph StateGraph):

```
maestro_start (decompose task)
    ↓ on_bake_start hook
    ↓
prep_consultation ──────┐
crust_consultation ────┤─ 4 parallel consultants advise
probe_consultation ────┤
clock_consultation ────┘
    ↓
maestro_score (evaluate Iron Triangle)
    ↓
route: proceed? → YES (score ≥ 60) or NO (score < 60)
    ↓              ↓
spawn_devs    aar (generate report)
    ↓         ↓
dev_loop  dao_report (report back)
    ↓         ↓
merge_work    route: next_bake_assigned?
    ↓         YES    NO
    ↓         ↓      ↓
    ↓     maestro_perpetual  END
    ↓         ↓
all slices merged → master branch
```

### Phase 3: Reporting & Perpetual Flow

**On completion** (any path):
1. **After Bake Report (AAR)**: Written to `order-logs/<pizza_id>_bake_<count>.md`
2. **DAO Report**: Sent to DAOBridge.report_complete(), notifies Founder via inbox
3. **Perpetual Check**: If next_bake_assigned=True, loop back to maestro_start
4. **Burnt Recovery**: If status="burnt" and retry_count < 3, Orchestrator auto-retries after 5-min backoff

---

## The Five Consultant Agents (Maestro's Advisory Council)

Each consultant is called during the bake with the current state and task context.
They provide diagnostic input to the Maestro, who uses their insights to make the go/no-go decision.

### 1. Prep Consultant (Resource Estimation)

**Role**: Analyze task scope and resource requirements  
**Model**: Claude Haiku (fast, cost-optimized for estimation)  
**Input**: Task description, scope, complexity signals  
**Output**: Time estimate, required files, dependency analysis  
**Maps to**: Workflow Economist's Resource Allocator

**Prompt focus**:
- Decompose task into subtasks
- Estimate lines of code per subtask
- Identify dependencies
- Recommend parallelization strategy
- Flag scope creep

### 2. Crust Consultant (Architecture Review)

**Role**: Validate architecture and design patterns  
**Model**: Claude Haiku (fast pattern matching)  
**Input**: Task scope, codebase structure, existing patterns  
**Output**: Architecture assessment, pattern recommendations, risk flags  
**Maps to**: Workflow Economist's Quality Guardian

**Prompt focus**:
- Review existing patterns in codebase
- Recommend approach (add module, refactor, extend existing)
- Check for security implications
- Verify modularity and testability
- Flag architectural debt

### 3. Probe Consultant (Test Coverage)

**Role**: Design test strategy and identify quality risks  
**Model**: OpenAI GPT-4o-mini (strong at test scenario generation)  
**Input**: Task scope, code context, existing tests  
**Output**: Test plan, coverage targets, risk assessment  
**Maps to**: Workflow Economist's Bottleneck Diagnostician

**Prompt focus**:
- Design unit test scenarios
- Identify edge cases and error paths
- Estimate test coverage target
- Flag untestable complexity
- Recommend quality gates

### 4. Clock Consultant (Time Forecasting)

**Role**: Forecast iteration time and deadline feasibility  
**Model**: OpenAI GPT-4o-mini (good at deadline reasoning)  
**Input**: Task scope, team capacity, historical iteration data  
**Output**: Time estimate per iteration, deadline risk, iteration forecast  
**Maps to**: Workflow Economist's Workflow Forecaster

**Prompt focus**:
- Estimate dev time per slice
- Estimate iteration cycles needed
- Compare against deadline
- Flag tight deadlines early
- Recommend deadline extensions if needed

### 5. Maestro (Iron Triangle Optimizer)

**Role**: Orchestrate the bake and make final go/no-go decision  
**Model**: Claude Sonnet (strategic reasoning)  
**Input**: Task context, all consultant reports  
**Output**: Task decomposition, go/no-go decision, resource allocation  
**Maps to**: Workflow Economist's Iron Triangle decision engine

**Algorithm**:
1. Collect all consultant inputs
2. Score Iron Triangle: cost_used/cost_limit (0.33) × time_used/time_limit (0.33) × quality/throughput (0.34)
3. If score ≥ 60 and quality_target ≥ 0.90: GO (spawn_devs)
4. If score < 60: NO_GO (skip to AAR, mark as "insufficient capacity")
5. If quality_target < 0.90: NO_GO (flag to CTO)
6. Decompose task into subtasks for parallel execution

---

## The Three Dev Sub-Agents (Parallel Code Execution)

The Maestro's decomposition is handed to up to 3 parallel dev agents.
Each agent owns one code slice and runs an autonomous loop.

### Dev Agent Loop (per slice)

```
for iteration in range(max_iterations=5):
    1. Read files in slice scope
    2. Build prompt: "Complete this slice: {slice_id} {description}"
    3. Call LLM (Claude Sonnet, 4K tokens)
    4. Parse response (JSON with changes)
    5. Apply changes to files
    6. Run tests locally
    7. If tests pass AND quality ≥ target:
         commit & exit loop
       else:
         capture error, retry
    8. Iteration count++
End loop

Report: SliceResult {
  subtask_id,
  success,
  quality_score,
  files_changed,
  git_commits,
  tokens_used,
  iterations
}
```

### Parallel Execution Strategy

- **Max 3 agents in parallel**: dev_1, dev_2, dev_3
- **Remaining slices queue**: Execute sequentially after first 3 complete
- **Queue strategy**: Round-robin assignment in spawn_devs_node
- **Failure handling**: If an agent fails after 5 iterations, slice marked "failed"; Lead Developer reviews

---

## Integration with Boring DAO Workflow

### Cost & Budget

- **Prep/Crust/Probe/Clock**: ~500 tokens each (Haiku + GPT-mini) ≈ $0.002 total
- **Maestro decomposition**: ~1500 tokens (Sonnet) ≈ $0.005
- **Per-dev iteration**: ~4000 tokens (Sonnet) ≈ $0.015 per iteration
- **Max per bake**: 3 slices × 5 iterations × $0.015 = **$0.225** (well under 5K token threshold)

**Cost reporting**:
- Maestro reports estimated_tokens to DAOBridge
- Each dev agent's tokens_used added to slice_result
- Merge consolidates final cost to state["tokens_used"]
- AAR writes actual_tokens + cost_usd

### Security Review

- **Scope**: Code changes produced by dev agents
- **CISO involvement**: QA agent (reports to CTO/CISO) reviews test coverage & security risks
- **Gate**: Before merge to master, if CISO flags HIGH risk, Lead Developer escalates to CTO

### Quality Enforcement

- **Target**: ≥0.90 quality score on each slice (per recipe)
- **Enforcement**: Dev agent autonomously commits when quality_score ≥ target
- **Fallback**: After 5 iterations, slice fails; Lead Developer reviews & assigns to Senior Dev

### Perpetual Flow

- **Anti-starvation**: Maestro checks if next_bake_assigned=True (set by DAO decision cycle)
- **If True**: Loop back to maestro_start for next cycle (no cooldown)
- **If False**: Report complete, end graph

---

## State Flow: KitchenState → Final Report

### Initial State (from Founder decision)

```json
{
  "pizza_id": "auth-module-42",
  "project_name": "auth-module",
  "recipe": {
    "ingredient_budget": 50000,    // tokens
    "max_bake_time": 3600,          // seconds
    "quality_target": 0.95
  },
  "status": "preheating",
  "current_subtasks": [],
  "slice_results": [],
  "tokens_used": 0,
  "quality_score": 0.0
}
```

### After Maestro Decomposition

```json
{
  ...
  "status": "baking",
  "current_subtasks": [
    {"id": "s-0", "description": "Create auth module interface", "file_scope": ["src/auth/"]},
    {"id": "s-1", "description": "Implement OAuth2 flow", "file_scope": ["src/auth/", "src/models/"]},
    {"id": "s-2", "description": "Add refresh token logic", "file_scope": ["src/auth/"]}
  ],
  "dev_assignments": {"s-0": "dev_1", "s-1": "dev_2", "s-2": "dev_3"},
  "total_iron_triangle_score": 75
}
```

### After Dev Execution

```json
{
  ...
  "slice_results": [
    {
      "subtask_id": "s-0",
      "success": true,
      "quality_score": 0.94,
      "files_changed": ["src/auth/interface.py"],
      "git_commits": ["abc1234"],
      "tokens_used": 3200,
      "iterations": 3
    },
    ...
  ],
  "tokens_used": 9800,
  "quality_score": 0.93,
  "status": "done"
}
```

### Final AAR

```
# Bake #1 Report: auth-module

## Summary
Completed 3 subtasks. Quality: 0.93. Tokens: 9,800.

## Iron Triangle
Cost:     7,350 / 50,000  (14%)  ✓
Time:     1,847 / 3,600   (51%)  ✓
Done:     3 / 3 slices   (100%) ✓
**Score: 78/100**

## Slice Results
| Slice  | Quality | Time  | Iter | Status |
|--------|---------|-------|------|--------|
| s-0    | 0.94    | 180s  | 3    | ✓      |
| s-1    | 0.93    | 420s  | 4    | ✓      |
| s-2    | 0.92    | 210s  | 3    | ✓      |

## Blockers & Decisions
None. All slices completed within quality/time targets.

## Next Steps
- Merge slices to main branch
- QA security review
- Deploy to staging
```

---

## Autonomous Watch Daemon (chef watch)

**Purpose**: Continuously monitor for Founder decisions and auto-orchestrate bakes  
**Runs**: Continuously in background (or manually `chef watch --once`)

### Watch Loop (every 10 seconds)

```python
while True:
    # 1. Poll inbox for new DAO decisions
    decisions = dao_bridge.poll_for_decision()  # type: DAO_DECISION
    
    # 2. For each decision:
    for decision in decisions:
        # Auto-create pizza
        pizza = create_pizza(decision['project_name'], decision)
        
        # Auto-bake
        state = bake_graph.invoke(initial_state)
        
        # Auto-report
        if state['status'] == 'burnt' and retry_count < 3:
            retry_count++
            sleep(5 * 60)  # 5-minute backoff
            continue  # Retry
        else:
            report_complete(state)
    
    # 3. Check for burnt pizzas
    kitchen = load_kitchen_state()
    for pizza in kitchen.values():
        if pizza['status'] == 'burnt' and pizza.get('auto_retry_count', 0) < 3:
            # Auto-recover
            pizza['auto_retry_count']++
            sleep(5 * 60)  # Backoff
            bake(pizza_id)
    
    sleep(10)  # Poll interval
```

---

## Metrics & Monitoring

### Per-Bake Metrics (in state)

- **tokens_used**: Total LLM tokens consumed (all agents)
- **quality_score**: Average quality score across slices (0.0–1.0)
- **total_iron_triangle_score**: Weighted score (0–100)
- **elapsed_seconds**: Wall-clock time from start to finish
- **bake_count**: Iteration number (for perpetual flow)

### Dashboard Visualization

**Left column (DAO)**: Cycle status, Iron Triangle, agent utilization, budget  
**Right column (PizzaForge)**: Active pizzas, specialist confidence, bake progress, tasks

### Reporting

- **Per-bake AAR**: `order-logs/<pizza_id>_bake_<count>.md`
- **Daily dashboard**: Shows active/completed/burnt pizzas
- **Weekly efficiency**: Maestro reports to Workflow Economist for tradeoff decisions

---

## Troubleshooting & Escalation

### Pizza Burnt (status="burnt")

**Causes**:
- Iron Triangle score < 60 (insufficient capacity)
- Quality score < 0.90 (quality gate failed)
- Dev agent failed after 5 iterations
- Test suite failed persistently

**Resolution**:
1. Read AAR for root cause
2. If capacity issue: CTO/Founder adjust scope or deadline
3. If quality issue: Lead Dev reviews code, escalates to CTO
4. If iteration limit: Slice marked failed; Lead Dev assigns to manual review
5. Auto-retry fires automatically (up to 3 times)

### Dev Agent Stuck (iterations >= 5)

**Escalation chain**:
1. Slice marked "failed" in SliceResult
2. Merge step computes avg_quality with failed slice
3. If avg_quality < 0.90, state.status = "quality_failure"
4. AAR flags to Founder
5. Lead Dev manually reviews & fixes

### High Token Usage (> 5K for single bake)

**Auto-approval gate**:
- If predicted_tokens ≤ 5000: BakeGraph auto-approves (no CFO pause)
- If predicted_tokens > 5000: DAOBridge writes COST_ESTIMATE_REQUEST to CFO
- CFO responds with COST_APPROVAL or COST_DENIAL
- On denial: Founder escalates or narrows scope

---

## Commands

```bash
# Create new pizza
chef new auth-module --project-dir /path/to/repo

# Start an existing pizza
chef start auth-module

# Manual bake (usually auto-triggered by watch)
chef bake auth-module

# Monitor watch daemon
chef watch --once  # Single poll
chef watch          # Continuous

# View pizza status
chef status auth-module
chef logs auth-module

# Inspect state
chef inspect auth-module --state

# Submit a decision to inbox (from Founder)
chef decide auth-module --scope "Implement OAuth2" --cost 4000 --deadline 3600 --quality 0.95

# Send message to agents
chef msg maestro "What's blocking auth-module?"

# View dashboard
chef dashboard
```

---

## See Also

- [ORGANIZATION.md](ORGANIZATION.md) — Agent matrix & hierarchy
- [kitchen/bake_graph.py](../pizzaforge/kitchen/bake_graph.py) — BakeGraph orchestration
- [kitchen/main.py](../pizzaforge/kitchen/main.py) — CLI commands
- [kitchen/dashboard.py](../pizzaforge/kitchen/dashboard.py) — Live TUI dashboard
