# Maestro Budget Negotiation System

**Option B Implementation**: Realistic budget handling where Maestro can request higher budgets if task estimates exceed BoringDAO assignment.

---

## Overview

Instead of Maestro being locked to BoringDAO's budget, the system now allows:

1. **Maestro estimates** actual cost after consulting specialists
2. **If estimate > approved budget**: Send COST_ESTIMATE_REQUEST to CFO with spread analysis
3. **CFO decides**: Approve higher budget or deny
4. **If denied**: Escalate to Founder with clear cost breakdown (spread, overall cost)
5. **Founder overrides**: Can approve the additional tokens with authority

---

## Budget Spread Analysis

When Maestro requests budget adjustment, the system calculates **spread**:

```
Approved Budget (BoringDAO):  50,000 tokens  ($150.00)
Estimated Budget (Maestro):   75,000 tokens  ($225.00)
─────────────────────────────────────────
Spread:                       +25,000 tokens  (+50.0%, +$75.00)
```

**What the Founder sees:**
- Current approved token allocation
- What Maestro actually needs
- The gap (in tokens and USD)
- The percentage overage
- Clear cost impact in dollars

---

## Budget Negotiation Flow

### Phase 1: Maestro Consultation → Estimation

```python
Maestro reads task
  ↓
Consult specialists (Prep, Crust, Probe, Clock)
  ↓
Calculate estimated cost from reports
  ├─ If estimate ≤ approved_budget → Proceed (no negotiation)
  └─ If estimate > approved_budget → Phase 2
```

### Phase 2: Budget Request to CFO

```python
Maestro sends COST_ESTIMATE_REQUEST
{
  "type": "COST_ESTIMATE_REQUEST",
  "sender": "maestro",
  "receiver": "cfo",
  "pizza_id": "pizza-2026-05-17-001",
  "spread": {
    "approved_budget_tokens": 50000,
    "estimated_budget_tokens": 75000,
    "spread_tokens": 25000,
    "spread_pct": 50.0,
    "approved_cost_usd": 150.00,
    "estimated_cost_usd": 225.00,
    "cost_spread_usd": 75.00
  },
  "consultant_rationale": "Prep: 85%, Crust: 92%, Probe: complex_architecture, Clock: 6000s",
  "iron_triangle_score": 72.5
}
```

CFO reads and decides (COST_APPROVAL or COST_DENIAL).

### Phase 3a: CFO Approves

If CFO approves:
```json
{
  "type": "COST_APPROVAL",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "approved_tokens": 75000,
  "reason": "High priority feature, justified by specialist reports"
}
```

Maestro proceeds with 75K token budget.

### Phase 3b: CFO Denies → Escalate to Founder

If CFO denies (e.g., daily budget already tight):
```json
{
  "type": "COST_DENIAL",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "reason": "Daily budget cap approaching. Recommend deferring non-critical tasks."
}
```

Maestro escalates to Founder with full breakdown:

```json
{
  "type": "FOUNDER_ESCALATION",
  "sender": "maestro",
  "receiver": "founder",
  "category": "budget_override_needed",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-auth-2fa",
  "reason": "CFO denied budget request: Daily budget cap approaching",
  "cost_analysis": {
    "boringdao_approved": "50,000 tokens ($150.00)",
    "maestro_estimated": "75,000 tokens ($225.00)",
    "spread": "+25,000 tokens (+50.0%, +$75.00)"
  },
  "details": {
    "approved_budget_tokens": 50000,
    "estimated_budget_tokens": 75000,
    "spread_tokens": 25000,
    "spread_pct": "50.0%",
    "approved_cost_usd": "$150.00",
    "estimated_cost_usd": "$225.00",
    "cost_spread_usd": "+$75.00"
  },
  "consultant_rationale": "Task complexity requires advanced pattern matching (Prep 85%, Crust 92%)",
  "iron_triangle_score": 72.5,
  "cfo_denial_reason": "Daily budget cap approaching",
  "request": "Approve budget override or decline"
}
```

### Phase 4: Founder Overrides

Founder sees the escalation and can:

**Option A: Approve**
```json
{
  "type": "COST_APPROVAL",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "approved_tokens": 75000,
  "reason": "Override CFO decision. Feature is strategic priority."
}
```

**Option B: Decline**
```json
{
  "type": "COST_DENIAL",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "reason": "Defer to next budget cycle. Too much capital already deployed."
}
```

---

## Cost Spread Calculation

```python
def calculate_cost_spread(
    approved_budget: int,
    estimated_cost: int,
    model_rate: float = 0.003,
) -> Dict[str, Any]:
    
    spread_tokens = estimated_cost - approved_budget
    spread_pct = (spread_tokens / approved_budget * 100)
    
    approved_cost_usd = approved_budget * model_rate
    estimated_cost_usd = estimated_cost * model_rate
    cost_spread_usd = estimated_cost_usd - approved_cost_usd
    
    return {
        "spread_tokens": spread_tokens,
        "spread_pct": spread_pct,
        "cost_spread_usd": cost_spread_usd,
    }
```

**Example**:
- Approved: 50,000 tokens × $0.003 = **$150.00**
- Estimated: 75,000 tokens × $0.003 = **$225.00**
- Spread: 25,000 tokens = **$75.00 additional cost** (**50% overage**)

---

## Maestro's Role in Negotiation

1. **Honesty**: Maestro reports actual estimates (not artificially low)
2. **Transparency**: Explains consultant rationale for each cost estimate
3. **Escalation**: Automatically escalates to Founder if CFO denies
4. **Documentation**: Provides clear spread analysis so decision-makers can judge

---

## CFO's Role in Negotiation

1. **Gate Keeper**: Reviews budget requests against daily cap
2. **Decision**: Can approve if daily budget allows, deny if tight
3. **Communication**: Explains reason in COST_DENIAL (e.g., "approaching daily cap")
4. **Escalation**: CFO denial automatically escalates to Founder (no manual step needed)

---

## Founder's Role in Negotiation

1. **Final Authority**: Can override CFO decisions
2. **Strategic Judgment**: Decides if feature importance justifies cost
3. **Budget Control**: Can approve additional spend or defer to next cycle
4. **Visibility**: Receives clear cost breakdown (spread + overall impact)

---

## Example: Real Budget Negotiation

### Scenario: Building 2FA Authentication Feature

**BoringDAO Assignment**:
```
Feature: Implement two-factor authentication
Budget: 50,000 tokens
Time: 2 hours
Quality target: 0.95
```

**Maestro Consultation** (Specialists Report):
```
Prep: 85% confidence (good patterns available)
Crust: 92% confidence (solid architecture)
Probe: Complex cryptography required (bottleneck)
Clock: Estimated 95 min (1,500 tokens per min = 1,425 tokens per slice × 60 slices = ~7,500 tokens per pass)
       Multiple passes needed: 5 passes = 37,500 tokens
       Plus integration work: ~15,000 tokens
       Plus testing: ~22,500 tokens
       Total estimate: 75,000 tokens
```

**Maestro Sends COST_ESTIMATE_REQUEST**:
```
Approved: 50,000 tokens ($150.00)
Estimated: 75,000 tokens ($225.00)
Spread: +25,000 tokens (+50%, +$75.00)
Rationale: "Complex cryptography (Probe), 5 implementation passes needed"
```

**CFO Response** (Day already at 85K/100K budget):
```
COST_DENIAL: "Daily budget cap approaching (85/100K used). 
             Recommend deferring non-critical tasks or splitting feature."
```

**Maestro Escalates to Founder**:
```
FOUNDER_ESCALATION:
  BoringDAO approved: $150 (50K tokens)
  Maestro estimated:  $225 (75K tokens)
  Spread: +$75 (+50%)
  Reason: CFO denied (daily budget tight)
  Consultant rationale: Complex crypto requires 5 passes + testing
  Iron Triangle: 72.5/100 (solid)
  Decision needed: Approve $75 overage or defer to next cycle
```

**Founder Response** (2FA is security-critical):
```
COST_APPROVAL: "Override CFO. 2FA is critical security priority.
               Approved: 75,000 tokens. Proceed immediately."
```

**Result**: Maestro gets 75K token budget and proceeds with bake.

---

## Files Involved

| File | Role |
|------|------|
| `maestro_budget_negotiation.py` | Budget negotiation logic (request, escalate) |
| `maestro.py` | Calls budget negotiation after consultation |
| `orchestrator_bridge.py` | Sends messages to inbox |
| `.claude/inbox/` | Message queue (COST_ESTIMATE_REQUEST, COST_APPROVAL, COST_DENIAL) |
| `.claude/alerts/` | Founder escalations (FOUNDER_ESCALATION) |

---

## Status: Option B Implemented ✓

Maestro now has realistic budget negotiation:
- ✓ Estimates actual cost after consultation
- ✓ Requests higher budget if needed
- ✓ Clear spread analysis (tokens + USD)
- ✓ CFO can approve or deny
- ✓ Founder overrides with visibility into cost impact
- ✓ Transparent cost breakdown at every step

---

**Next**: Integrate into full bake workflow and test with real task scenarios.

---

Last updated: 2026-05-17
