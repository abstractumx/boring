# Governance Enforcement System

Phase 3 of the Orchestrator implementation. Autonomous constraint enforcement for running PizzaForge bakes via CFO, CISO, and CRO veto mechanisms.

---

## Overview

The governance enforcement system monitors **PIZZA_STATUS** messages from Maestro (PizzaForge orchestrator) and enforces three constraint domains:

1. **CFO Budget Enforcement** (`cfo_budget_enforcement.py`) — Token spend limits
2. **CISO Security Enforcement** (`ciso_security_enforcement.py`) — Security approvals and sensitive file access
3. **CRO SLA/Risk Enforcement** (`cro_risk_enforcement.py`) — Time limits and quality thresholds

Each enforcement agent:
- Reads PIZZA_STATUS messages from `.claude/inbox/`
- Checks for constraint violations
- Sends **PIZZA_ALERT** (warning) for non-critical violations
- Sends **PIZZA_CANCELLED** (veto) for critical violations
- Runs every 5 minutes as part of the orchestrator polling cycle

---

## CFO Budget Enforcement

**File**: `.claude/orchestrator/cfo_budget_enforcement.py`

### Constraints

- **Warning Threshold**: 75% of approved budget consumed
- **Critical Threshold**: 100%+ of approved budget (tokens_used > approved_budget)

### Violation Detection

```python
check_budget_violation(pizza_status, approved_budget)
```

Returns: `(is_violation, severity, message)`

- **Severity "warning"**: Budget at 75%–89% spend
- **Severity "critical"**: Budget at 90%+ spend OR tokens exceeded

### Action

- **Warning**: Sends `PIZZA_ALERT` to CFO with message "Budget approaching limit: X% used"
- **Critical**: Sends `PIZZA_CANCELLED` to Maestro with reason "budget_exceeded"

### Example

```json
{
  "type": "PIZZA_CANCELLED",
  "sender": "cfo",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "reason": "budget_exceeded",
  "detail": "CFO veto: Token spend exceeded approved budget of 50000",
  "instructions": "Halt all turtles immediately. Archive in-progress work. Clean up branches."
}
```

---

## CISO Security Enforcement

**File**: `.claude/orchestrator/ciso_security_enforcement.py`

### Constraints

- **CISO Approval Required**: Before bake enters "baking" status
- **Sensitive File Changes**: .log, .secret, credentials, private_key, token, password patterns
- **Security Checklist**: dev_loop phase must have security_checklist_passed = true

### Violation Detection

```python
check_security_violation(pizza_status, security_requirements)
```

Returns: `(is_violation, severity, message)`

- **Severity "critical"**: Missing CISO approval OR quality SLA breach
- **Severity "warning"**: Sensitive files modified OR security checklist not passed

### Action

- **Warning**: Sends `PIZZA_ALERT` to CISO with category "security_violation"
- **Critical**: Sends `PIZZA_CANCELLED` to Maestro with reason "security_violation"

### Example

```json
{
  "type": "PIZZA_ALERT",
  "sender": "ciso_enforcement",
  "receiver": "ciso",
  "pizza_id": "pizza-2026-05-17-001",
  "severity": "warning",
  "category": "security_violation",
  "message": "Sensitive files modified without explicit security review: src/auth/secret.key",
  "recommended_action": "Review security findings or cancel pizza"
}
```

---

## CRO SLA/Risk Enforcement

**File**: `.claude/orchestrator/cro_risk_enforcement.py`

### Constraints

- **Max Time**: 7200 seconds (2 hours) default, configurable per pizza
- **Max Retries**: 3 failed slices before escalation
- **Quality Threshold**: 0.80 (80%) minimum quality score
- **Slow Progress**: More than 50% of max_time elapsed with no completed slices

### Violation Detection

```python
check_sla_breach(pizza_status, sla_constraints)
```

Returns: `(is_violation, severity, message)`

- **Severity "critical"**: Time exceeded OR quality < threshold OR excessive failures
- **Severity "warning"**: Time approaching (>85%) OR slow progress (>50% with no completion)

### Action

- **Warning**: Sends `PIZZA_ALERT` to CRO with category "sla_risk"
- **Critical**: Sends `PIZZA_CANCELLED` to Maestro with reason "sla_breach"

### Example

```json
{
  "type": "PIZZA_ALERT",
  "sender": "cro_enforcement",
  "receiver": "cro",
  "pizza_id": "pizza-2026-05-17-001",
  "severity": "warning",
  "category": "sla_risk",
  "message": "SLA approaching: 6120s / 7200s (85%)",
  "recommended_action": "Monitor progress or cancel pizza to prevent SLA breach"
}
```

---

## Integration with Orchestrator Scheduler

All three enforcement agents are called every 5 minutes by `scheduler.sh`:

```bash
# Enforce governance constraints on running pizzas
python3 "$SCRIPT_DIR/cfo_budget_enforcement.py" >> "$LOG_FILE" 2>&1
python3 "$SCRIPT_DIR/ciso_security_enforcement.py" >> "$LOG_FILE" 2>&1
python3 "$SCRIPT_DIR/cro_risk_enforcement.py" >> "$LOG_FILE" 2>&1
```

---

## BakeGraph Cancellation Handling

When a `PIZZA_CANCELLED` message is issued, BakeGraph detects it in the `_dev_loop` node:

```python
cancellation = get_pizza_cancellation(self.pizza_id)
if cancellation:
    state["lifecycle_state"] = "cancelled"
    state["status"] = "burnt"
    return {"cancelled": True, "reason": cancellation.get("detail")}
```

This ensures:
1. All Ninja Turtle work stops immediately
2. In-progress slices are halted
3. Bake is marked "burnt" (failed)
4. Execution flow routes to AAR (After-Bake Report)

---

## Configuration

Approved budgets and SLA constraints are configured in `enforce_budget()` and `enforce_sla()` calls:

### CFO Config

```python
approved_budgets = {
    "pizza-2026-05-17-001": 50000,
    "pizza-2026-05-17-002": 75000,
}
enforce_budget(approved_budgets)
```

### CRO Config

```python
sla_constraints = {
    "max_time_seconds": 7200,
    "max_retries": 3,
    "quality_threshold": 0.80,
}
enforce_sla(sla_constraints)
```

---

## Testing

Run the integration test suite:

```bash
python3 .claude/orchestrator/test_governance_enforcement.py
```

Output:
```
=== Testing CFO Budget Enforcement ===
✓ Created 1 CFO alerts
✓ Created 1 CFO vetoes

=== Testing CISO Security Enforcement ===
✓ Created 0 CISO alerts
✓ Created 1 CISO vetoes

=== Testing CRO SLA Enforcement ===
✓ Created 1 CRO alerts
```

---

## Message Types

### PIZZA_ALERT

Sent by enforcement agents to warn C-suite of constraint violations:

```json
{
  "type": "PIZZA_ALERT",
  "timestamp": "2026-05-17T15:30:45Z",
  "sender": "cfo_enforcement" | "ciso_enforcement" | "cro_enforcement",
  "receiver": "cfo" | "ciso" | "cro",
  "pizza_id": "pizza-2026-05-17-001",
  "severity": "warning" | "critical",
  "category": "budget_pressure" | "security_violation" | "sla_risk",
  "message": "Human-readable constraint violation description",
  "recommended_action": "Action to resolve the violation"
}
```

### PIZZA_CANCELLED

Sent by enforcement agents to veto bake execution:

```json
{
  "type": "PIZZA_CANCELLED",
  "timestamp": "2026-05-17T15:30:45Z",
  "sender": "cfo" | "ciso" | "cro",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-name",
  "reason": "budget_exceeded" | "security_violation" | "sla_breach",
  "detail": "CFO veto: Token spend exceeded approved budget of 50000",
  "instructions": "Halt all turtles immediately. Archive in-progress work. Clean up branches."
}
```

---

## Next Steps

Phase 4 (Optimization): Fine-tune Iron Triangle scoring, implement adaptive resource recycling, add ML-based time prediction.

Phase 5 (Production): End-to-end testing, load testing, production monitoring dashboards.

---

**Last updated**: 2026-05-17  
**Status**: Phase 3 Complete - Governance Enforcement Operational
