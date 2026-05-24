# Workflow Economist — Negotiation Protocol

Version 1.0 | Maintained by: Workflow Economist + COO

---

## Three-Phase Negotiation Framework

### Phase 1: Consultation (Economist → Specialist Sub-Agents)

**Objective**: Gather domain-specific analysis from all relevant specialists

**Process**:
1. Economist broadcasts current Iron Triangle state
2. Economist poses standardized query: "What is your current capacity, constraint, and recommendation regarding Time/Cost/Done?"
3. Each specialist provides analysis + recommendation + estimated_impact in JSON format

**Timing**: Max 5 minutes per response (300-second deadline)

**Participants**: Min 1-2 specialists per cycle (typically: Resource Allocator + Quality Guardian)

---

### Phase 2: Proposal & Counter (Negotiation Rounds)

**Objective**: Converge on best tradeoff through iterative proposal refinement

**Format**:
```json
Economist proposes:
{
  "proposal_id": 1,
  "tradeoff": "Increase Cost 15% to reduce Time 40%",
  "impact": {
    "cost_delta": "+15%",
    "time_delta": "-40%",
    "done_delta": "Throughput +1 unit, Quality stable at 0.95"
  },
  "rationale": "Dev bottleneck; allocate 1 extra resource"
}

Specialist responds:
{
  "position": "accept|counter|reject",
  "counter_proposal": "Accept with modification: Cost +12% (partial allocation)",
  "reasoning": "Partial allocation may be sufficient; test with +12% first"
}
```

**Scoring**: Each proposal scored on Iron Triangle
```
Score = (Cost_Score × 0.33) + (Time_Score × 0.33) + (Done_Score × 0.34)
Range: 0-100 (higher is better)
```

**Convergence Criteria**:
- Proposals within 5 points = sufficient alignment
- Unanimous agreement = preferred
- >75 score on weighted Iron Triangle = acceptable

**Round Limit**: Max 3 rounds (total time: ~15 minutes)

---

### Phase 3: Final Decision

**Objective**: Commit to a tradeoff and communicate it

**Decision Rules**:
1. **Best Score Wins**: Pick highest-scoring proposal
2. **Tie Breaker**: If 2+ proposals within 5 points, pick lowest cost option
3. **Rationale**: Document why chosen proposal beats alternatives

**Output**: Standard Economist cycle JSON with decision + rationale

**Communication**: Write ECONOMIST_TRADEOFF_DECISION to `.claude/inbox/`

---

## Deadlock Resolution (When Negotiations Stall)

**Trigger**: No convergence after 3 rounds

**Resolution Steps** (in order):

### Step 1: Time-Box (Max 3 rounds already applied)
If 3 rounds completed without consensus, proceed to Step 2.

### Step 2: Conservative Baseline
**Fall back to**: Minimal change option with lowest risk
- Keep current allocation (no rebalancing)
- Maintain status quo Iron Triangle ratio
- Rationale: "Insufficient data for aggressive tradeoff; maintaining current state"

**This is not a perfect solution, but it's safe and allows for learning in next cycle**

### Step 3: Escalate to Founder (If Critical Path)
**When to escalate**:
- Iron Triangle cannot be satisfied within constraints (all options fail)
- CFO budget is too tight for any meaningful optimization
- Security or risk constraints block all proposed solutions

**Escalation Format** (write to `.claude/alerts/`):
```
ECONOMIST_ESCALATION | <timestamp> | workflow_economist | iron_triangle_unsatisfiable

Current Iron Triangle: Cost 100K tokens, Time 4h, Done 5 units @ 0.92 quality
Target Iron Triangle: Cost 80K tokens, Time 2h, Done 8 units @ 0.95 quality
Constraint: CFO budget cap = 100K tokens/day (hard limit)

Problem: Time target (2h) impossible with cost constraint (80K). Would require 150K tokens.
Recommendation: Either increase budget, relax time deadline, or reduce task scope.

Awaiting Founder decision.
```

---

## Anti-Deadlock Scoring

When specialists disagree on >2 rounds, use quantitative scoring to break tie:

```
Iron Triangle Alignment Score (0-100):

Cost Dimension:
  - Specialist proposes +20% cost → Score_cost = 60/100 (moderate increase)
  - Economist proposed +15% → Specialist counter +12%
  - Midpoint = +13.5% → Score = 70/100

Time Dimension:
  - Specialist proposes -50% time → Score_time = 85/100 (aggressive)
  - Economist proposed -40% → Specialist counter -35%
  - Midpoint = -37.5% → Score = 80/100

Done Dimension:
  - Specialist concerned about quality (0.92 → 0.88) → Score_done = 60/100
  - Economist maintains quality → Score = 95/100

Final Score = (70 × 0.33) + (80 × 0.33) + (95 × 0.34) = 81.6/100 → Acceptable
```

**Tiebreaker**: When scores are equal, lowest cost option wins (conservative resource use)

---

## Escalation Rules

### When to Escalate to Founder

1. **Iron Triangle Impossible**: All proposed solutions fail Iron Triangle constraints
2. **CFO Veto Triggered**: CFO denies cost request; no acceptable solution without override
3. **CISO Veto Triggered**: Security constraint blocks all proposals
4. **CRO Veto Triggered**: Risk assessment fails; mitigation not feasible
5. **Critical Conflict**: Specialists fundamentally disagree on core constraint

### Escalation JSON Format

```json
{
  "escalation_type": "iron_triangle_unsatisfiable | cfo_veto_block | critical_conflict",
  "current_state": { "cost": 0, "time": 0, "done": 0 },
  "target_state": { "cost": 0, "time": 0, "done": 0 },
  "constraint_violated": "Budget cap exceeded by 50K tokens",
  "problem_statement": "Time target impossible within cost constraint",
  "alternatives_attempted": [
    "Reduce scope to 3 units → insufficient for business goal",
    "Increase cost to 150K → exceeds CFO budget",
    "Extend time to 6h → misses deadline"
  ],
  "recommendation": "Founder decision required: (A) Increase budget, (B) Relax deadline, (C) Reduce scope",
  "deadline": "2026-05-17T08:00:00Z"
}
```

---

## Sub-Agent Consultation Format

**Economist Query** (standard template):

```json
{
  "from": "workflow_economist",
  "cycle_id": "CYCLE-042",
  "to": "Resource Allocator",
  "current_state": {
    "cost": 45000,
    "time": 7200,
    "done": { "units": 8, "quality": 0.92 }
  },
  "query": "What is your current capacity, constraint, and recommendation regarding Time/Cost/Done?",
  "context": "Dev team reporting 85% utilization; QA idle at 40%. Bottleneck: Dev capacity.",
  "response_deadline_seconds": 300
}
```

**Specialist Response** (standard format):

```json
{
  "agent": "Resource Allocator",
  "cycle_id": "CYCLE-042",
  "analysis": "Dev at 85% capacity, QA idle, total org utilization 65%. Bottleneck is clear.",
  "constraints": [
    "QA skills not directly applicable to Dev tasks",
    "Cross-training would take 2 hours"
  ],
  "recommendation": "Allocate 1 QA agent to code review (frees Dev time for implementation)",
  "estimated_impact": {
    "cost_delta": "+5% (extra QA hours)",
    "time_delta": "-30% (parallel code review)",
    "done_delta": "Throughput stable; quality improved (+3%)"
  },
  "confidence": 0.85,
  "questions": [
    "Can QA do code review on unfamiliar codebase?",
    "Is cross-training time included in cycle?"
  ]
}
```

---

## SLAs

| Phase | SLA | Enforcement |
|---|---|---|
| Consultation Response | <5 minutes | Remind sub-agent if timeout |
| Proposal + Counter | <3 min per round | Time-box after 3 rounds |
| Final Decision | <30 min after consulting | Escalate if delayed |
| Escalation Response | <1 hour (P0) | Founder must respond |

---

## Decision Log

Every negotiation is logged in `.claude/workflow_state/cycles/CYCLE-N.json`:

```json
{
  "cycle_id": "CYCLE-042",
  "negotiation": {
    "round_1": {
      "economist_proposal": "...",
      "specialist_responses": [ { "agent": "...", "position": "..." } ]
    },
    "round_2": { "...": "..." },
    "final_decision": "...",
    "rationale": "Chose proposal 1 due to 85/100 Iron Triangle score; conservative on cost"
  }
}
```

This log allows learning: "What tradeoffs worked? Which proposals failed? Why?"

---

**Last updated**: 2026-05-16  
**Maintained by**: Workflow Economist  
**Authority**: CEO (approves scope), CFO (budget veto)
