# Orchestrator System Architecture

Complete system diagram of Boring DAO ↔ PizzaForge integration with governance enforcement.

---

## Three-Layer Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        BORING DAO                                   │
│                  (15-agent governance system)                        │
│                                                                       │
│  CEO ─── CTO ─── CFO ─── CISO ─── CRO ─── COO ─── CIO ─── PM       │
│   │       │      │       │        │      │                          │
│   └───────┴──────┴───────┴────────┴──────┴──────────────────────┐   │
│                                                                   │   │
│                  Orchestrator (daemon)                            │   │
│                  • Read requests (inbox cycle)                    │   │
│                  • Dispatch to Maestro (PIZZA_REQUEST)           │   │
│                  • Monitor resource utilization                  │   │
│                  • Enforce governance (5-min cycle)              │   │
└────────────────────────────────────┬──────────────────────────────┘
                                     │
                    PIZZA_REQUEST / PIZZA_CANCELLED
                    PIZZA_STATUS / PIZZA_ALERT
                         (JSON inbox queue)
                                     │
        ┌────────────────────────────┴────────────────────────┐
        │                                                       │
┌───────▼──────────────────────────────────────────────────────▼──┐
│                     PIZZAFORGE (Execution Engine)                │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │ Consultants  │  │   Maestro    │  │  Ninja       │            │
│  │ (Specialists)│  │  (Orchestr.) │  │  Turtles     │            │
│  │              │  │              │  │  (Developers)│            │
│  │ • Prep       │  │ • Decompose  │  │ • Leonardo   │            │
│  │ • Crust      │  │ • Score Iron │  │ • Donatello  │            │
│  │ • Probe      │  │   Triangle   │  │ • Raphael    │            │
│  │ • Clock      │  │ • Orchestr.  │  │ • Michelang. │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
│                            │                                       │
│                    ┌───────▼───────┐                              │
│                    │  BakeGraph    │                              │
│                    │  (StateGraph) │                              │
│                    │               │                              │
│                    │ 14 nodes:     │                              │
│                    │ • maestro_*   │                              │
│                    │ • prep        │                              │
│                    │ • crust       │                              │
│                    │ • spawn_devs  │                              │
│                    │ • dev_loop    │                              │
│                    │ • merge_work  │                              │
│                    │ • aar         │                              │
│                    │ • finalize    │                              │
│                    └───────────────┘                              │
└───────────────────────────────────────────────────────────────────┘
```

---

## Message Protocol (Inbox-Based)

### 1. Task Request → Pizza Request

```
Boring DAO Orchestrator
  └─ Read CEO/CTO task request
  └─ Send PIZZA_REQUEST to Maestro

PIZZA_REQUEST Schema:
{
  "type": "PIZZA_REQUEST",
  "sender": "orchestrator",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-name",
  "recipe": {
    "task_scope": "Implement X feature",
    "ingredient_budget": 50000,
    "max_bake_time": 7200,
    "quality_target": 0.93
  }
}
```

### 2. Task Execution → Pizza Status Updates

```
PizzaForge Maestro
  └─ Decompose task into slices (subtasks)
  └─ Send PIZZA_STATUS (decomposed)
  └─ Wait for consultant reports
  └─ Assign Ninja Turtles to slices
  └─ Send PIZZA_STATUS (spawn_devs)
  └─ Monitor execution
  └─ Send PIZZA_STATUS (dev_loop, periodic)

PIZZA_STATUS Schema:
{
  "type": "PIZZA_STATUS",
  "sender": "maestro",
  "receiver": "orchestrator",
  "pizza_id": "pizza-2026-05-17-001",
  "status": "decomposed" | "baking" | "done" | "burnt",
  "phase": "maestro_decomposition" | "spawn_devs" | "dev_loop" | ...,
  "progress": {
    "slices_assigned": 3,
    "slices_completed": 1,
    "slices_in_progress": 2
  },
  "active_turtles": ["leonardo", "donatello"],
  "metrics": {
    "total_tokens_used": 20000,
    "remaining_tokens": 30000,
    "current_quality_score": 0.85,
    "elapsed_seconds": 1800
  }
}
```

### 3. Constraint Enforcement (5-min cycle)

```
Orchestrator Enforcement Cycle
  ├─ CFO checks: tokens_used vs approved_budget
  │  ├─ 75%-89%: PIZZA_ALERT "approaching limit"
  │  ├─ 90%+:    PIZZA_CANCELLED "budget exceeded"
  │
  ├─ CISO checks: approval status + sensitive files
  │  ├─ !approved: PIZZA_CANCELLED "approval missing"
  │  ├─ secrets:   PIZZA_ALERT "sensitive files modified"
  │
  └─ CRO checks: elapsed_time vs max_bake_time
     ├─ 85%+ time:   PIZZA_ALERT "approaching SLA"
     ├─ 100%+ time:  PIZZA_CANCELLED "SLA exceeded"
     └─ slow progress: PIZZA_ALERT "no forward progress"
```

### 4. Veto Handling

```
BakeGraph _dev_loop
  └─ For each slice:
     └─ Check get_pizza_cancellation(pizza_id)
     └─ If PIZZA_CANCELLED found:
        ├─ Halt execution
        ├─ Set status = "burnt"
        ├─ Route to AAR (after-bake report)
```

### 5. Completion Report

```
PizzaForge Maestro
  └─ All slices processed
  └─ Send PIZZA_COMPLETED to QA Verifier

PIZZA_COMPLETED Schema:
{
  "type": "PIZZA_COMPLETED",
  "sender": "maestro",
  "receiver": "qa_verifier",
  "pizza_id": "pizza-2026-05-17-001",
  "status": "delivered" | "burnt",
  "final_metrics": {
    "total_tokens_used": 45000,
    "quality_score": 0.91,
    "slices_completed": 3,
    "slices_failed": 0,
    "cost_efficiency": 0.10
  }
}
```

---

## Governance Enforcement Pipeline

### Phase 1: Budget Enforcement (CFO)

**File**: `cfo_budget_enforcement.py`

```python
1. read_pizza_status_messages()
   └─ Get all PIZZA_STATUS from inbox

2. check_budget_violation(pizza_status, approved_budget)
   ├─ tokens_used > budget → CRITICAL
   ├─ tokens_used > 90% budget → WARNING
   └─ tokens_used < 90% → OK

3. send_budget_alert() | send_pizza_cancelled()
   └─ Write to inbox
```

### Phase 2: Security Enforcement (CISO)

**File**: `ciso_security_enforcement.py`

```python
1. read_pizza_status_messages()
   └─ Get all PIZZA_STATUS from inbox

2. check_security_violation(pizza_status)
   ├─ !approvals.ciso → CRITICAL
   ├─ sensitive_files_changed → WARNING
   └─ security_checklist_passed → OK

3. send_security_alert() | send_pizza_cancelled()
   └─ Write to inbox
```

### Phase 3: SLA/Risk Enforcement (CRO)

**File**: `cro_risk_enforcement.py`

```python
1. read_pizza_status_messages()
   └─ Get all PIZZA_STATUS from inbox

2. check_sla_breach(pizza_status)
   ├─ elapsed_time > max_time → CRITICAL
   ├─ quality_score < threshold → CRITICAL
   ├─ failed_slices > max_retries → CRITICAL
   ├─ elapsed_time > 85% max_time → WARNING
   └─ no_progress_50%_time → WARNING

3. send_sla_alert() | send_pizza_cancelled()
   └─ Write to inbox
```

---

## Integration Points

### 1. Boring DAO ↔ Maestro
- **Orchestrator** reads CEO/CTO tasks (PIZZA_REQUEST)
- **Maestro** sends PIZZA_STATUS updates
- **Orchestrator** sends PIZZA_CANCELLED (veto)

### 2. Maestro ↔ Ninja Turtles
- **Maestro** decomposes task into slices (subtasks)
- **Maestro** assigns each slice to Leonardo/Donatello/Raphael/Michelangelo
- **Turtles** execute in parallel (up to 4 concurrent)
- **Turtles** report progress via state updates

### 3. BakeGraph ↔ Governance
- **BakeGraph** sends PIZZA_STATUS during execution
- **Enforcement agents** read PIZZA_STATUS
- **Enforcement agents** send PIZZA_CANCELLED if violated
- **BakeGraph** detects PIZZA_CANCELLED and halts

### 4. Orchestrator ↔ QA Verifier
- **Maestro** sends PIZZA_COMPLETED when done
- **QA Verifier** reads and validates completeness
- **QA Verifier** reports back (PIZZA_VERIFIED or PIZZA_REJECTED)

---

## Data Flow Timeline

```
Time 0:00  CEO submits task request to Orchestrator
           ↓
Time 0:01  Orchestrator creates PIZZA_REQUEST, sends to Maestro
           ↓
Time 0:05  Maestro reads PIZZA_REQUEST, starts decomposition
           ↓
Time 0:10  Maestro consults specialists (Prep, Crust, Probe, Clock)
           ↓
Time 0:15  Maestro scores Iron Triangle, sends PIZZA_STATUS (decomposed)
           ↓
Time 0:20  Orchestrator reads PIZZA_STATUS, enforces constraints
           ├─ CFO: checks budget → OK
           ├─ CISO: checks approval → OK
           └─ CRO: checks time estimate → OK
           ↓
Time 0:25  Maestro assigns Ninja Turtles, sends PIZZA_STATUS (spawn_devs)
           ↓
Time 0:30  Ninja Turtles start slices in parallel
           Maestro sends PIZZA_STATUS (dev_loop)
           ↓
Time 2:00  Orchestrator enforces constraints again
           ├─ CFO: checks budget → WARNING (75%)
           ├─ CISO: checks sensitive files → OK
           └─ CRO: checks time → OK
           ↓
Time 3:00  Maestro finishes all slices
           Sends PIZZA_STATUS (done)
           ↓
Time 3:05  Orchestrator reads PIZZA_STATUS
           ├─ CFO: checks budget → OK (finalized)
           ├─ CISO: checks security → OK
           └─ CRO: checks time → OK
           ↓
Time 3:10  Maestro sends PIZZA_COMPLETED to QA
           ↓
Time 3:15  QA Verifier reads PIZZA_COMPLETED, validates
           ↓
Time 3:20  QA sends PIZZA_VERIFIED back to Orchestrator
           ↓
Time 3:25  Boring DAO reports completion to CEO
```

---

## Key Metrics

### Iron Triangle Scoring
```
Cost Score = (1 - tokens_used/budget) * 100
Time Score = (1 - elapsed_time/max_time) * 100
Done Score = slices_completed/total_slices * quality_score * 100

Total Score = (Cost + Time + Done) / 3
Threshold = 60/100 (must score ≥60 to proceed)
```

### Constraint Thresholds
```
CFO:  75% (warning), 100% (critical)
CISO: approval_required, sensitive_file_check
CRO:  85% time (warning), 100% time (critical)
     quality 0.80 (critical), slow progress (warning)
```

---

## Files and Responsibilities

| Component | File | Responsibility |
|-----------|------|-----------------|
| **Boring DAO** | `.claude/agents/orchestrator/` | Task dispatch, resource monitoring, governance decision |
| **Maestro** | `pizzaforge/kitchen/agents/maestro.py` | Task decomposition, specialist consultation, Iron Triangle scoring |
| **BakeGraph** | `pizzaforge/kitchen/bake_graph.py` | Workflow orchestration, node execution, status reporting |
| **Ninja Turtles** | `pizzaforge/kitchen/agents/dev.py` | Parallel slice execution, code implementation |
| **CFO Enforcement** | `.claude/orchestrator/cfo_budget_enforcement.py` | Budget monitoring, token spend validation |
| **CISO Enforcement** | `.claude/orchestrator/ciso_security_enforcement.py` | Security approval, sensitive file protection |
| **CRO Enforcement** | `.claude/orchestrator/cro_risk_enforcement.py` | SLA monitoring, time/quality validation |
| **Message Bridge** | `pizzaforge/kitchen/orchestrator_bridge.py` | PIZZA_* message I/O |
| **Inbox Queue** | `.claude/inbox/` | Asynchronous message bus (JSON files) |
| **Orchestrator Daemon** | `.claude/orchestrator/daemon.py` | Launchd integration, polling cycles |
| **Scheduler** | `.claude/orchestrator/scheduler.sh` | 5-minute polling, agent invocation |

---

## Status: Phase 3 Complete ✓

All governance enforcement components implemented and tested.

**Next**: Phase 4 - Optimization (Iron Triangle tuning, resource recycling, ML predictions)

---

Last updated: 2026-05-17
