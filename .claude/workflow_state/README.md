# Workflow State — Iron Triangle Management

**Purpose**: Central shared state repository for the Workflow Economist and specialist sub-agents.

**Maintainer**: Workflow Economist  
**Last Updated**: 2026-05-16

---

## Overview

This directory contains the **Iron Triangle** state — Cost, Time, Done (quality + throughput) — that governs all Boring DAO workflow optimization.

The Workflow Economist reads, analyzes, and updates these files every cycle (~1 hour) to make optimal resource allocation decisions.

---

## Files

### `current_cycle.json`

**Purpose**: Live state of the current optimization cycle.

**Updated**: Every cycle (~1 hour)  
**Read by**: Workflow Economist, all 4 specialist sub-agents, Orchestrator  
**Written by**: Workflow Economist (end of cycle)

**Schema**:
```json
{
  "schema_version": "1.0",
  "cycle_id": "CYCLE-001",
  "timestamp_updated": "ISO8601",
  "status": "cold_start|running|consulting|decided|complete",
  "iron_triangle": {
    "cost": {
      "current": { "tokens_used": 0, "estimated_usd": 0.0 },
      "budget": { "cycle_limit": null, "daily_remaining": 100000 },
      "target": { "max_cost_usd": null, "efficiency_target": null }
    },
    "time": {
      "current": { "cycle_start": "ISO8601", "elapsed_seconds": 0 },
      "target": { "deadline": null, "max_latency_seconds": null },
      "wait_to_work_ratio": 0.0
    },
    "done": {
      "current": { "units_processed": 0, "quality_score": null },
      "target": { "throughput": 1, "quality_threshold": 0.90 },
      "task_scope": "Process 1 unit of work"
    }
  },
  "resource_utilization": {},
  "bottlenecks": { "primary": null, "secondary": [] },
  "slas": {
    "max_wait_pct": 0.20,
    "min_quality_score": 0.90,
    "max_cycle_latency_seconds": 3600,
    "anti_starvation_max_wait_pct": 0.20
  },
  "last_consultations": [],
  "perpetual_flow": {
    "next_task_status": "not_assigned",
    "next_assigned_to": null,
    "estimated_wait_seconds": null
  }
}
```

**Key Fields**:
- `cycle_id`: Unique identifier (CYCLE-001, CYCLE-002, etc.)
- `status`: Current phase (running = executing work; consulting = gathering specialist input; decided = made tradeoff decision; complete = cycle finished)
- `iron_triangle`: The 3-dimensional constraint state
- `wait_to_work_ratio`: How long tasks wait before getting work (target <10%, hard limit 20%)
- `perpetual_flow`: Next task assignment status (should always be pre-assigned)

---

### `resource_utilization.json`

**Purpose**: Per-agent capacity snapshot. Tracks utilization % for all 18 agents.

**Updated**: Every cycle (end of cycle)  
**Read by**: Resource Allocator, Workflow Economist, Bottleneck Diagnostician  
**Written by**: Workflow Economist (based on agent status data)

**Schema**:
```json
{
  "schema_version": "1.0",
  "timestamp": "ISO8601",
  "cycle_id": "CYCLE-NNN",
  "summary": {
    "total_agents": 18,
    "average_utilization_pct": 68,
    "idle_agents": 2,
    "at_capacity_agents": 1,
    "green_status": true
  },
  "agents": [
    {
      "agent_name": "Developer",
      "utilization_pct": 85,
      "status": "high_capacity|normal|idle",
      "last_activity": "ISO8601",
      "current_task": "string or null",
      "capacity_note": "human-readable note"
    }
  ],
  "wait_to_work_ratio": 0.12,
  "wait_to_work_target": 0.10,
  "wait_to_work_hard_limit": 0.20,
  "status": "HEALTHY|CAUTION|CRITICAL",
  "recommendations": [
    "Human-readable recommendations for next cycle"
  ]
}
```

**Key Metrics**:
- `utilization_pct`: % of time agent was actively working this cycle
  - **Sweet spot**: 70–85% (optimal productivity)
  - **Idle**: <60% (wasting capacity)
  - **Bottleneck**: >85% (approaching burnout)
- `wait_to_work_ratio`: % of cycle time tasks spent waiting for work
  - **Target**: <10%
  - **Hard limit**: <20% (SLA violation if exceeded)
- `status`: HEALTHY (no issues), CAUTION (approaching limits), CRITICAL (SLA violated)

---

### `cycles/` Directory

**Purpose**: Historical archive of completed cycles.

**Files**: `CYCLE-001.json`, `CYCLE-002.json`, etc.

**Updated**: Once per cycle (at end of cycle)  
**Read by**: Workflow Forecaster (for trend analysis), Workflow Economist (for historical context)  
**Written by**: Workflow Economist (one file per cycle)

**Schema** (one cycle archive):
```json
{
  "cycle_id": "CYCLE-NNN",
  "timestamp_start": "ISO8601",
  "timestamp_end": "ISO8601",
  "duration_seconds": 3600,
  "status": "complete",
  "initial_iron_triangle": { "...": "..." },
  "final_iron_triangle": { "...": "..." },
  "negotiation": {
    "round_1": {
      "economist_proposal": "...",
      "specialist_responses": [ { "agent": "...", "position": "accept|counter|reject" } ]
    },
    "round_2": { "...": "..." },
    "final_decision": "...",
    "rationale": "Chose proposal X due to Iron Triangle score 85/100; conservative on cost"
  },
  "consultations_completed": [
    { "agent": "Resource Allocator", "timestamp": "ISO8601", "confidence": 0.85 }
  ],
  "actual_metrics": {
    "cost_actual": 49000,
    "cost_estimated": 50000,
    "time_actual": 3200,
    "time_estimated": 3600,
    "done_actual": 9,
    "done_estimated": 8,
    "quality_actual": 0.92,
    "quality_estimated": 0.93
  },
  "forecast_accuracy": {
    "cost_error_pct": 2.0,
    "time_error_pct": 11.1,
    "done_error_pct": 11.1,
    "quality_error_pct": 1.0
  },
  "lessons_learned": [
    "Resource Allocator forecast was accurate (cost ±2%)",
    "Workflow Forecaster overestimated time benefit from QA reallocation (-11%)"
  ]
}
```

**Purpose of archives**:
- **Trend analysis**: Workflow Forecaster uses historical data to improve future forecasts
- **Learning loop**: Identify what tradeoffs worked well, which didn't
- **Accountability**: Audit trail of all decisions and their outcomes
- **Decision log**: Part of permanent org record (like git commit history)

---

## Interaction Model

### Workflow Economist (orchestrator)

1. **Start of cycle**: Read `current_cycle.json`
2. **Mid-cycle**: Read `resource_utilization.json` for current state
3. **Consult phase**: Query specialist sub-agents
4. **Decision phase**: Write final decision to `current_cycle.json` + create new `CYCLE-N.json` archive
5. **Next cycle**: Repeat

### Specialist Sub-Agents (consultants)

1. **Receive query**: ECONOMIST_CONSULT_REQUEST message
2. **Analyze**: Read relevant state files (see agent role for which files)
3. **Respond**: JSON with analysis + recommendation
4. **Iterate**: If Economist proposes counter, re-analyze

### Orchestrator (executor)

1. **Read decision**: Check `current_cycle.json` for next task assignment
2. **Execute**: Schedule work per allocation
3. **Update status**: Update `.claude/status/` with agent activity

---

## Key Metrics & SLAs

| Metric | Target | Hard Limit | Consequence |
|--------|--------|-----------|------------|
| Wait-to-Work Ratio | <10% | <20% | If exceeded, escalate to Founder |
| Quality Score | ≥0.95 | ≥0.90 | If <0.90, auto-reject any tradeoff |
| Utilization (avg) | 70–85% | <60% or >85% | Rebalance in next cycle |
| Dev utilization | 70–85% | >85% = bottleneck risk | Flag Resource Allocator |
| Cycle latency | <3600s | <7200s | If exceeded, investigate delays |

---

## Workflow Economist Cycle (Typical 1-Hour Cycle)

```
T+0:00   → Economist reads current_cycle.json; diagnoses prior cycle
T+0:10   → Economist queries 2-4 specialist sub-agents (Resource Allocator, Quality Guardian, etc.)
T+5:00   → Specialists respond with analysis + recommendations
T+5:05   → Economist proposes tradeoff (Round 1)
T+8:00   → Specialists respond with position (accept/counter/reject)
T+8:05   → Economist negotiates (Round 2, if needed)
T+11:00  → Economists decides on final tradeoff
T+15:00  → Economist writes decision to:
             - current_cycle.json (update next_cycle_params)
             - cycles/CYCLE-N.json (create archive)
             - Orchestrator (via inbox: ECONOMIST_TRADEOFF_DECISION)
T+15:05  → Orchestrator reads decision; assigns tasks for next cycle
T+60:00  → End of cycle; repeat for CYCLE-N+1
```

---

## Anti-Starvation Rules

**Rule**: No task may wait longer than 20% of its allowed cycle time for work.

**Enforcement**:
- Workflow Economist monitors wait-to-work ratio in `current_cycle.json`
- If ratio exceeds 20%, escalate to Founder: "Perpetual flow failed; tasks starving"
- Pre-assignment required: Next task must be assigned to idle resource **before** current cycle ends

---

## Cold Start (CYCLE-001)

**Budget**: Unlimited (gather baseline data)  
**Task**: "Process 1 unit of work"  
**Scope**: Establish baseline Iron Triangle metrics  
**Action**: Consult all 4 sub-agents for initial health check

---

## Files You Should NOT Edit Manually

- `current_cycle.json` — Only Workflow Economist edits
- `resource_utilization.json` — Only Workflow Economist edits
- `cycles/*.json` — Only Workflow Economist creates/writes

**Exception**: Founder can directly edit if Workflow Economist is malfunctioning.

---

## Contact

**Questions about workflow state?** → Contact Workflow Economist  
**Questions about specialist assessments?** → Contact specific sub-agent  
**Escalations (Iron Triangle impossible)** → Contact Founder

---

**Last updated**: 2026-05-16  
**Maintained by**: Workflow Economist  
**Authority**: CEO (sets Iron Triangle targets), Founder (overrides)
