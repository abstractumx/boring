# Option B: Realistic Budget Negotiation — Implementation Summary

**Decision**: Maestro has autonomous budget negotiation authority. When estimated costs exceed BoringDAO assignment, Maestro can request higher budget from CFO and escalate to Founder if denied.

---

## Why Option B?

**Option A (locked budget)**: Maestro works within BoringDAO's fixed budget
- Pro: Predictable costs, CFO has full control
- Con: Maestro scores "proceed=false" if task needs more tokens (unrealistic)

**Option B (negotiable budget)**: Maestro requests budget adjustment if estimates exceed approved
- Pro: Realistic cost estimates, transparent negotiation, Founder has final say
- Con: Adds complexity (3-way negotiation: Maestro ↔ CFO ↔ Founder)

**Selected**: Option B — More realistic for production system.

---

## Architecture Changes

### 1. New Module: `maestro_budget_negotiation.py`

**Functions**:
- `calculate_cost_spread()` — Calculate token/cost overage with percentage
- `send_cost_estimate_request()` — Send COST_ESTIMATE_REQUEST to CFO with spread analysis
- `read_cost_approval()` — Check if CFO approved/denied the request
- `escalate_to_founder()` — Send FOUNDER_ESCALATION when CFO denies
- `maestro_request_budget_adjustment()` — Main orchestration function

**Key Logic**:
```python
if estimated_cost <= approved_budget:
    return {"budget_approved": True}  # No negotiation needed

else:
    send_cost_estimate_request(...)  # Request CFO approval
    approval = read_cost_approval()
    
    if approval["type"] == "COST_APPROVAL":
        return {"budget_approved": True}
    else:
        escalate_to_founder(...)  # CFO denied → escalate
        return {"budget_approved": False, "escalated_to_founder": True}
```

### 2. Modified: `maestro.py`

**Changes**:
- Import `maestro_request_budget_adjustment`
- Modified `_maestro_score_and_decide()` to call budget negotiation
- After Iron Triangle scoring, request budget adjustment if needed
- Return budget status in response: `budget_approved`, `budget_spread_tokens`, `budget_spread_pct`

**New Flow**:
```
1. Consult specialists
2. Estimate cost
3. Score Iron Triangle
4. Check budget (NEW)
   ├─ If within → proceed
   └─ If over → request CFO approval
5. Proceed only if budget approved AND Iron Triangle ≥ 60
```

### 3. Message Types

#### COST_ESTIMATE_REQUEST (Maestro → CFO)

```json
{
  "type": "COST_ESTIMATE_REQUEST",
  "sender": "maestro",
  "receiver": "cfo",
  "pizza_id": "pizza-2026-05-17-001",
  "status": "budget_negotiation",
  "spread": {
    "approved_budget_tokens": 50000,
    "estimated_budget_tokens": 75000,
    "spread_tokens": 25000,
    "spread_pct": 50.0,
    "approved_cost_usd": 150.00,
    "estimated_cost_usd": 225.00,
    "cost_spread_usd": 75.00
  },
  "details": { /* human-readable version */ },
  "consultant_rationale": "Prep: 85%, Crust: 92%, Probe: complex_crypto, Clock: 6000s",
  "iron_triangle_score": 72.5,
  "recommended_action": "Approve additional tokens or deny and return to Founder"
}
```

#### FOUNDER_ESCALATION (Maestro → Founder when CFO denies)

```json
{
  "type": "FOUNDER_ESCALATION",
  "sender": "maestro",
  "receiver": "founder",
  "category": "budget_override_needed",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-name",
  "reason": "CFO denied budget request: Daily budget cap approaching",
  "cost_analysis": {
    "boringdao_approved": "50,000 tokens ($150.00)",
    "maestro_estimated": "75,000 tokens ($225.00)",
    "spread": "+25,000 tokens (+50.0%, +$75.00)"
  },
  "details": { /* breakdown of all costs */ },
  "cfo_denial_reason": "Daily budget cap approaching (85K/100K used)",
  "request": "Approve budget override or decline"
}
```

---

## Budget Spread Calculation

The system calculates **spread** (difference between approved and estimated):

```python
def calculate_cost_spread(approved_budget, estimated_cost, model_rate=0.003):
    spread_tokens = estimated_cost - approved_budget
    spread_pct = (spread_tokens / approved_budget * 100)
    
    approved_cost_usd = approved_budget * model_rate
    estimated_cost_usd = estimated_cost * model_rate
    cost_spread_usd = estimated_cost_usd - approved_cost_usd
    
    return {
        "spread_tokens": spread_tokens,
        "spread_pct": spread_pct,
        "cost_spread_usd": cost_spread_usd
    }
```

### Example Spread Analysis

**Scenario**: Build 2FA authentication

```
BoringDAO Assignment:  50,000 tokens ($150.00)
Maestro Estimates:     75,000 tokens ($225.00)
───────────────────────────────────────────
Spread:               +25,000 tokens (+50.0%, +$75.00)

CFO Budget Limit: 100K daily
Current Usage:    85K
Available:        15K

CFO Reaction: "Can't approve +25K when only 15K available"
Action: COST_DENIAL → Escalate to Founder
```

**What Founder Sees**:
```
Budget Request Escalated
├─ BoringDAO assigned: 50,000 tokens ($150.00)
├─ Maestro estimated: 75,000 tokens ($225.00)
├─ Spread: +25,000 tokens (+50%, +$75.00)
├─ Reason: CFO denied (daily budget tight)
├─ Consultant work: Prep 85%, Crust 92%, Probe complex
├─ Iron Triangle score: 72.5/100 (solid)
└─ Decision: Approve $75 overage or defer to next cycle?
```

---

## Three-Actor Negotiation

### Maestro's Role
1. **Honest estimates**: Reports actual cost (not padded or conservative)
2. **Transparency**: Explains specialist confidence levels
3. **Escalation**: Automatically escalates if CFO denies (no manual step)
4. **Compliance**: Respects both CFO and Founder decisions

### CFO's Role
1. **Gatekeeper**: Reviews against daily budget cap
2. **Decision**: Can approve if budget allows, deny if tight
3. **Communication**: Explains reason in COST_DENIAL
4. **Escalation**: CFO denial → automatic escalation to Founder

### Founder's Role
1. **Final authority**: Can override CFO decisions
2. **Strategic judgment**: Decides task importance vs. cost
3. **Budget control**: Approves additional spend with full visibility
4. **Clarity**: Sees exact spread, overall cost, and impact

---

## Files Modified/Created

| File | Change |
|------|--------|
| `maestro_budget_negotiation.py` | NEW — Budget negotiation logic |
| `maestro.py` | Modified — Calls budget negotiation after consultation |
| `test_budget_negotiation.py` | NEW — Test suite for spread calculation and message formats |
| `BUDGET_NEGOTIATION.md` | NEW — Complete documentation with examples |

---

## Testing Results

All tests passing:
- ✓ Cost spread calculation (50%, 100%, within budget, custom rates)
- ✓ COST_ESTIMATE_REQUEST format
- ✓ FOUNDER_ESCALATION format with cost breakdown
- ✓ Edge cases (zero budget, tiny budget, large numbers)

**Example Output**:
```
=== Testing Cost Spread Calculation ===
✓ 50% overage: +25,000 tokens (+$75.00)
✓ 100% overage: +50,000 tokens (+$150.00)
✓ Within budget: -10,000 tokens (-20%)
✓ Custom rate ($0.001): +25,000 tokens (+$25.00)

=== Testing COST_ESTIMATE_REQUEST Format ===
✓ Request format valid
  Approved: 50,000 tokens
  Estimated: 75,000 tokens
  Spread: +25,000 tokens (+50.0%)

=== Testing FOUNDER_ESCALATION Format ===
✓ Escalation format valid
  Reason: Daily budget cap approaching (85K/100K used)
  Spread: +75,000 tokens (+150.0%, +$225.00)
```

---

## Negotiation Timeline

```
T=0:00  BoringDAO submits task with 50K budget
        ↓
T=0:05  Maestro consults specialists
        ↓
T=0:10  Maestro estimates 75K (exceeds approved)
        ↓
T=0:15  Maestro sends COST_ESTIMATE_REQUEST to CFO
        • Spread: +25K tokens (+50%, +$75)
        • Consultant rationale included
        ↓
T=0:20  CFO reads request
        • Daily budget only 15K available
        • Sends COST_DENIAL
        ↓
T=0:21  Maestro auto-escalates to Founder
        • Full cost breakdown
        • Spread: +$75 ($150 → $225)
        • Reason: CFO budget constraint
        ↓
T=0:25  Founder reads escalation
        • Sees exact spread and cost impact
        • Decides: "Feature is critical, approve +$75"
        ↓
T=0:26  Founder sends COST_APPROVAL (override)
        ↓
T=0:30  Maestro proceeds with 75K budget
        ↓
T=2:30  Bake completes, tokens_used = 72K
        • Under estimate, within BoringDAO + Founder approval
```

---

## Key Benefits

1. **Realistic Cost Estimation**: Maestro reports actual needs, not artificial budget
2. **Transparent Negotiation**: Every actor sees exact spread and cost impact
3. **Clear Escalation**: CFO denial → automatic Founder notification
4. **Founder Visibility**: Budget decisions show $USD impact (not just tokens)
5. **Distributed Authority**:
   - CFO controls daily budget cap
   - Founder can override for strategic priorities
   - Maestro estimates honestly

---

## Integration with Phase 3 Governance

Budget negotiation works alongside governance enforcement:

```
1. Maestro requests budget (Option B)
   ├─ CFO approves → proceed
   ├─ CFO denies → escalate to Founder
   └─ Founder overrides with authority

2. During bake, CFO enforces budget
   ├─ Monitor token spend
   ├─ Send PIZZA_ALERT at 75%
   └─ Send PIZZA_CANCELLED if exceeded

3. Founder can still veto at any time
   └─ Send PIZZA_CANCELLED → bake halts
```

---

## Status: Option B ✓ Implemented

Maestro now has realistic budget negotiation:
- ✓ Estimates actual cost after consultation
- ✓ Requests higher budget from CFO if needed
- ✓ Escalates to Founder with clear cost spread analysis
- ✓ Founder can approve or decline
- ✓ All decisions visible in tokens AND USD

---

**Next**: Integrate budget negotiation into full bake workflow and test end-to-end.

---

Last updated: 2026-05-17
