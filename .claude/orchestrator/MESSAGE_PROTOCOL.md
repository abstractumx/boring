# Inter-Orchestrator Message Protocol

Communication between **Boring DAO Orchestrator** and **Maestro (PizzaForge)** via `.claude/inbox/`.

## Message Types

### 1. PIZZA_REQUEST (DAO → Maestro)

**Sender:** Orchestrator (CEO, CTO, or Founder)  
**Receiver:** maestro  
**Trigger:** CEO decides to start a development task  

```json
{
  "type": "PIZZA_REQUEST",
  "timestamp": "2026-05-17T14:00:00Z",
  "sender": "ceo",
  "receiver": "maestro",
  "pizza_name": "feature-auth-module",
  "pizza_id": "pizza-2026-05-17-001",
  "project_objective": "Implement OAuth2 authentication flow",
  "task_scope": "Add JWT tokens, refresh logic, user session management",
  "deadline": "2026-05-18T23:59:59Z",
  "budget": {
    "ingredient_budget": 50000,
    "max_bake_time": 7200,
    "quality_target": 0.93
  },
  "constraints": {
    "cfo_approved": true,
    "ciso_approved": true,
    "cro_approved": true,
    "approved_tokens": 50000,
    "security_requirements": ["use_standard_jwt", "validate_signatures"],
    "risk_level": "medium"
  },
  "recycled_resources": [
    "pizza-2026-05-16-003: 60% complete token module"
  ]
}
```

### 2. PIZZA_STATUS (Maestro → DAO)

**Sender:** maestro  
**Receiver:** orchestrator  
**Frequency:** Every slice completion or every 5 minutes  
**Trigger:** Status change during baking  

```json
{
  "type": "PIZZA_STATUS",
  "timestamp": "2026-05-17T14:15:30Z",
  "sender": "maestro",
  "receiver": "orchestrator",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-auth-module",
  "status": "baking",
  "phase": "dev_loop",
  "progress": {
    "slices_assigned": 4,
    "slices_completed": 1,
    "slices_in_progress": 3
  },
  "active_turtles": ["leonardo", "donatello", "raphael"],
  "idle_turtles": ["michelangelo"],
  "metrics": {
    "total_tokens_used": 12500,
    "remaining_tokens": 37500,
    "estimated_tokens_to_complete": 25000,
    "current_quality_score": 0.89,
    "target_quality_score": 0.93,
    "elapsed_seconds": 930,
    "estimated_seconds_remaining": 2100
  },
  "primary_bottleneck": "raphael waiting on leonardo merge",
  "recommendations": [
    "Monitor token spend — trending 50% over budget",
    "Quality improving but still 0.04 below target"
  ],
  "alert": null
}
```

### 3. PIZZA_COMPLETED (Maestro → QA)

**Sender:** maestro  
**Receiver:** qa_verifier  
**Trigger:** Bake finalized successfully  

```json
{
  "type": "PIZZA_COMPLETED",
  "timestamp": "2026-05-17T15:45:00Z",
  "sender": "maestro",
  "receiver": "qa_verifier",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-auth-module",
  "status": "delivered",
  "final_metrics": {
    "total_tokens_used": 47200,
    "total_time_seconds": 5400,
    "final_quality_score": 0.94,
    "slices_completed": 4,
    "slices_failed": 0
  },
  "deliverables": {
    "git_branch": "pizza-feature-auth-module-001",
    "git_commit": "a3f8d29e2c...",
    "files_changed": 12,
    "tests_added": 8,
    "coverage_increase": "8.5%"
  },
  "archive_info": {
    "archive_location": "pizzaforge/pizza-archive/feature-auth-module-001",
    "completeness_pct": 100,
    "reusable_components": ["jwt_handler", "session_manager"]
  },
  "cost_summary": {
    "approved_budget": 50000,
    "actual_spend": 47200,
    "under_budget": 2800,
    "cost_efficiency": 0.944
  },
  "next_steps": "Move to QA verification (qa_verifier)"
}
```

### 4. PIZZA_CANCELLED (DAO → Maestro)

**Sender:** Orchestrator (CFO, CISO, CRO, or Founder)  
**Receiver:** maestro  
**Trigger:** Budget breached, security issue, or executive decision  

```json
{
  "type": "PIZZA_CANCELLED",
  "timestamp": "2026-05-17T14:30:00Z",
  "sender": "cfo",
  "receiver": "maestro",
  "pizza_id": "pizza-2026-05-17-001",
  "pizza_name": "feature-auth-module",
  "reason": "budget_exceeded",
  "detail": "Pizza projected to exceed approved budget by 15% (5,000 tokens). Cancelling per CFO authority.",
  "instructions": "Halt all turtles immediately. Archive in-progress work. Clean up branches."
}
```

### 5. PIZZA_ALERT (Maestro → DAO)

**Sender:** maestro  
**Receiver:** orchestrator (CFO/CISO/CRO escalation)  
**Trigger:** Constraint violation or critical issue  

```json
{
  "type": "PIZZA_ALERT",
  "timestamp": "2026-05-17T14:20:00Z",
  "sender": "maestro",
  "receiver": "cfo",
  "pizza_id": "pizza-2026-05-17-001",
  "severity": "warning",
  "category": "budget_pressure",
  "message": "Token spend trending 40% over projected. May exceed approved budget.",
  "recommended_action": "Reduce scope or approve additional tokens",
  "current_state": {
    "approved_tokens": 50000,
    "used_so_far": 20000,
    "projected_final": 57000,
    "confidence": 0.85
  }
}
```

## Control Flow

### Starting a Pizza (Bake)

```
1. CEO sends PIZZA_REQUEST to Maestro
   ├─ CFO approves budget
   ├─ CISO approves security
   ├─ CRO approves risk
   └─ Orchestrator routes to Maestro

2. Maestro receives PIZZA_REQUEST
   ├─ Decomposes into slices
   ├─ Consults specialists (Prep, Crust, Probe, Clock)
   └─ Assigns slices to Ninja Turtles (Leonardo, Donatello, Raphael, Michelangelo)

3. Turtles work in parallel
   └─ Report progress via PIZZA_STATUS every slice or every 5 min

4. Maestro monitors Iron Triangle
   ├─ If budget at risk: send PIZZA_ALERT to CFO
   ├─ If quality failing: escalate to CISO
   └─ If timeline critical: notify CRO

5. Bake completes
   └─ Send PIZZA_COMPLETED to qa_verifier
```

### Cancelling a Pizza

```
1. CFO detects budget breach
   └─ Sends PIZZA_CANCELLED to Maestro

2. Maestro receives cancellation
   ├─ Stops all turtles
   ├─ Archives in-progress slices
   ├─ Cleans up branches
   └─ Reports cancellation status back to DAO
```

## File Locations

- **Messages written by Orchestrator**: `.claude/inbox/YYYY-MM-DDTHH:MM:SSZ_ceo_msg_maestro.json`
- **Messages written by Maestro**: `.claude/inbox/YYYY-MM-DDTHH:MM:SSZ_maestro_msg_orchestrator.json`
- **Validated by**: `.claude/hooks/validate_inbox_message.sh`

## Allowed Message Types

The inbox validator must allow:
- `PIZZA_REQUEST`
- `PIZZA_STATUS`
- `PIZZA_COMPLETED`
- `PIZZA_CANCELLED`
- `PIZZA_ALERT`
- `PIZZA_VERIFIED` (from qa_verifier)
- `PIZZA_REJECTED` (from qa_verifier)

---

**Authority Chain:**
- **Founder** can override any decision
- **CFO** approves budgets > 5,000 tokens
- **CISO** approves security constraints
- **CRO** approves risk levels
- **Maestro** executes within approved constraints
