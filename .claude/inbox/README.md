# Inbox: Shared Message Bus

All inter-agent communication flows through JSON message files in this directory.
Each message is a standalone file: `<timestamp>_<sender>_<receiver>_<type>.json`.

## Agent Chat Protocol (ACP v1)

The Founder talks to agents from the dashboard's **Comms Center → Agent Chat**.
[`comms.py`](../orchestrator/comms.py) is the only code that writes these messages; the orchestrator answers them.

| Field | Meaning |
|-------|---------|
| `protocol` | `"acp/1"` |
| `id` | Unique message id (`fq-…`). Required. |
| `thread_id` | Conversation id. The first message's own `id`; every reply keeps it. |
| `in_reply_to` | The `id` this message answers (`null` for a new thread). |
| `receivers` | Agent ids and/or groups: `council` (8 C-level + Legal), `security`, `kitchen`, `broadcast`. `receiver` is kept for old readers. |
| `intent` | `ask` · `directive` · `decision` · `escalate` · `fyi`. Each intent tells the agent what shape of answer to give. |
| `priority` | `low` · `normal` · `high` · `critical` |
| `refs` | Optional links, e.g. `{"pizza_name": "e2e-test-auth", "pizza_id": "…"}` |
| `requires_reply` | `false` only for `fyi` |

### FOUNDER_QUERY
```json
{
  "protocol": "acp/1",
  "id": "fq-20261015T171000Z-a1b2c3",
  "thread_id": "fq-20261015T171000Z-a1b2c3",
  "in_reply_to": null,
  "timestamp": "2026-10-15T17:10:00Z",
  "type": "FOUNDER_QUERY",
  "sender": "founder",
  "receiver": "council",
  "receivers": ["council"],
  "intent": "decision",
  "priority": "high",
  "query": "Do we ship pizza e2e-test-auth this week?",
  "refs": {"pizza_name": "e2e-test-auth"},
  "requires_reply": true
}
```

### AGENT_RESPONSE
Written by the orchestrator to `.claude/war_room/response_<agent>_<query id>.json`, **one per agent per query**.
If that file already exists, the agent is not called again, so a query is never billed twice.
```json
{
  "protocol": "acp/1",
  "id": "resp-fq-…-cfo",
  "thread_id": "fq-20261015T171000Z-a1b2c3",
  "in_reply_to": "fq-20261015T171000Z-a1b2c3",
  "response_to": "fq-20261015T171000Z-a1b2c3",
  "timestamp": "2026-10-15T17:12:41Z",
  "type": "AGENT_RESPONSE",
  "sender": "cfo",
  "agent": "cfo",
  "receiver": "founder",
  "content": "**Recommendation:** ship …"
}
```

Each agent receives its role prompt, the intent's instruction, the priority, the refs, and the **whole thread so far**.
Agents in a group answer in parallel and speak only for their own role.

Rules for every writer (checked live in **Comms Center → Audit**):
- Always set `id`, `sender`, and `receiver`/`receivers`.
- Timestamps are UTC ISO-8601 ending in `Z`. Never write `+00:00Z`.
- Write to a `.tmp` file, then rename it to `.json`, so readers never see a half-written message.

## Message Types & Schema

### COST_ESTIMATE_REQUEST
An agent estimates it will spend >5000 tokens and needs CFO approval.

```json
{
  "id": "req-20250515-dev-001",
  "timestamp": "2025-05-15T14:32:00Z",
  "sender": "dev",
  "receiver": "cfo",
  "type": "COST_ESTIMATE_REQUEST",
  "task": "Deploy smart contract DAO.sol",
  "estimated_tokens": {
    "input": 3000,
    "output": 4500
  },
  "estimated_cost_usd": 0.12,
  "reasoning": "Contract review, testing, deployment estimate.",
  "urgency": "normal",
  "deadline": null
}
```

### COST_APPROVAL
CFO approves the estimate (or denies it).

```json
{
  "id": "req-20250515-dev-001",
  "timestamp": "2025-05-15T14:35:00Z",
  "sender": "cfo",
  "receiver": "dev",
  "type": "COST_APPROVAL",
  "status": "approved",
  "approved_tokens": 7500,
  "reason": "High priority. Within budget.",
  "alternative_suggestion": null
}
```

Or, on denial:

```json
{
  "id": "req-20250515-dev-001",
  "timestamp": "2025-05-15T14:35:00Z",
  "sender": "cfo",
  "receiver": "dev",
  "type": "COST_APPROVAL",
  "status": "denied",
  "reason": "Budget at 89%. Suggest using haiku for code review.",
  "alternative_suggestion": "Use claude-haiku-4-5 for initial review; escalate final review to Founder."
}
```

### TASK_REQUEST
Any agent asks another to do work.

```json
{
  "id": "task-20250515-pm-001",
  "timestamp": "2025-05-15T10:00:00Z",
  "sender": "pm",
  "receiver": "dev",
  "type": "TASK_REQUEST",
  "task_name": "Implement user auth module",
  "description": "OAuth2 + session tokens. PRD attached.",
  "priority": "high",
  "deadline": "2025-05-20",
  "estimated_effort_hours": 16
}
```

### TASK_COMPLETION
An agent reports work is done.

```json
{
  "id": "task-20250515-pm-001",
  "timestamp": "2025-05-17T16:00:00Z",
  "sender": "dev",
  "receiver": "pm",
  "type": "TASK_COMPLETION",
  "status": "success",
  "output_path": ".claude/outputs/auth_module_v1.md",
  "actual_effort_hours": 14,
  "actual_tokens": 6200,
  "actual_cost_usd": 0.18,
  "notes": "Completed on time. See output for code + tests."
}
```

### STATUS_PING
Orchestrator pings an idle agent to check it's alive.

```json
{
  "id": "ping-20250515-orch-001",
  "timestamp": "2025-05-15T14:30:00Z",
  "sender": "orchestrator",
  "receiver": "qa",
  "type": "STATUS_PING",
  "last_activity": "2025-05-15T13:00:00Z",
  "idle_minutes": 90,
  "response_deadline_minutes": 10
}
```

### STATUS_PONG
Agent responds to a ping.

```json
{
  "id": "ping-20250515-orch-001",
  "timestamp": "2025-05-15T14:33:00Z",
  "sender": "qa",
  "receiver": "orchestrator",
  "type": "STATUS_PONG",
  "status": "alive",
  "current_task": "Running regression tests on checkout flow",
  "next_checkpoint": "2025-05-15T15:30:00Z"
}
```

### DECISION_LOG_ENTRY
Brainstorming agent logs a decision to memory.

```json
{
  "id": "decision-20250515-001",
  "timestamp": "2025-05-15T11:00:00Z",
  "sender": "brainstorming",
  "receiver": null,
  "type": "DECISION_LOG_ENTRY",
  "decision": "Use Solana for smart contracts (vs. Ethereum) to minimize gas costs",
  "rationale": "CFO analysis: Solana gas ~0.00025 USD/tx vs. ETH ~2.50 USD/tx",
  "participants": ["cto", "cfo", "founder"],
  "priority": "strategic"
}
```

## Collaborative Task Board Messages

### TASK_CLAIM
An agent claims a task from the shared backlog.

```json
{
  "id": "claim-20260516-001",
  "timestamp": "2026-05-16T10:00:00Z",
  "sender": "developers",
  "receiver": "orchestrator",
  "type": "TASK_CLAIM",
  "task_id": "TASK-042",
  "message": "Claiming token transfer task. Ready to start immediately.",
  "priority": "normal"
}
```

### TASK_CLAIM_CONFIRM
Orchestrator confirms an agent's task claim (atomic validation prevents duplicates).

```json
{
  "id": "claim-20260516-001",
  "timestamp": "2026-05-16T10:01:00Z",
  "sender": "orchestrator",
  "receiver": "developers",
  "type": "TASK_CLAIM_CONFIRM",
  "task_id": "TASK-042",
  "status": "confirmed",
  "message": "Task TASK-042 is now yours. Discussion thread: .claude/threads/TASK-042/"
}
```

### COLLABORATION_REQUEST
An agent asks another agent to collaborate on a task.

```json
{
  "id": "collab-20260516-001",
  "timestamp": "2026-05-16T10:30:00Z",
  "sender": "developers",
  "receiver": "qa",
  "type": "COLLABORATION_REQUEST",
  "task_id": "TASK-042",
  "role": "Test suite development",
  "message": "Ready for testing. Can you begin integration tests?"
}
```

### COLLABORATION_ACCEPT
An agent accepts a collaboration request.

```json
{
  "id": "collab-20260516-001",
  "timestamp": "2026-05-16T10:32:00Z",
  "sender": "qa",
  "receiver": "developers",
  "type": "COLLABORATION_ACCEPT",
  "task_id": "TASK-042",
  "message": "Accepted. Starting test suite development. ETA 4 hours."
}
```

### TASK_PROGRESS_UPDATE
An agent shares progress on a task with the team.

```json
{
  "id": "progress-20260516-001",
  "timestamp": "2026-05-16T14:00:00Z",
  "sender": "developers",
  "receiver": "broadcast",
  "type": "TASK_PROGRESS_UPDATE",
  "task_id": "TASK-042",
  "status": "on_track",
  "progress_percent": 75,
  "blockers": [],
  "next_milestone": "Complete implementation and hand off to QA",
  "eta_completion": "2026-05-16T16:00:00Z"
}
```

### TASK_HANDOFF
An agent hands off a task (or subtask) to another agent.

```json
{
  "id": "handoff-20260516-001",
  "timestamp": "2026-05-16T16:00:00Z",
  "sender": "developers",
  "receiver": "qa",
  "type": "TASK_HANDOFF",
  "task_id": "TASK-042",
  "deliverable_path": ".claude/outputs/transfer_function.sol",
  "notes": "Implementation complete. Ready for testing. See thread for details.",
  "test_checklist": "Security review required before integration tests"
}
```

### TASK_REVIEW_REQUEST
An agent requests supervisor/peer review before marking task complete.

```json
{
  "id": "review-20260516-001",
  "timestamp": "2026-05-16T17:00:00Z",
  "sender": "developers",
  "receiver": "cto",
  "type": "TASK_REVIEW_REQUEST",
  "task_id": "TASK-042",
  "deliverable_path": ".claude/outputs/transfer_function.sol",
  "review_checklist": [
    "Code quality and gas optimization",
    "Test coverage >= 90%",
    "Security findings resolved",
    "Meets specification"
  ]
}
```

### TASK_COMPLETE
An agent marks a task complete with deliverables and final costs.

```json
{
  "id": "complete-20260516-001",
  "timestamp": "2026-05-16T18:00:00Z",
  "sender": "developers",
  "receiver": "orchestrator",
  "type": "TASK_COMPLETE",
  "task_id": "TASK-042",
  "status": "completed",
  "deliverables": [
    {
      "type": "smart-contract",
      "path": ".claude/outputs/transfer_function.sol",
      "notes": "Gas optimized, security reviewed"
    }
  ],
  "actual_tokens": 4200,
  "actual_cost_usd": 0.12,
  "notes": "Completed on schedule. See thread for collaboration summary."
}
```

### BUDGET_ALERT
CFO broadcasts when daily budget threshold is breached (soft warning at 75%, hard limit at 100%).

```json
{
  "id": "alert-20260516-001",
  "timestamp": "2026-05-16T22:00:00Z",
  "sender": "cfo",
  "receiver": "broadcast",
  "type": "BUDGET_ALERT",
  "severity": "warning",
  "current_spend": 75000,
  "daily_cap": 100000,
  "remaining": 25000,
  "action_required": "Pause non-critical tasks. Marketing and QA teams should stand by."
}
```

## Legal Messages

Owned by the Legal agent ([`.claude/agents/legal/`](../agents/legal/)). The Orchestrator routes
`LEGAL_REVIEW` → `legal`. A `LEGAL_HOLD` is enforced like a `RISK_ALERT`, and only the Founder can override it.
Legal output is AI analysis, not legal advice.

### LEGAL_REVIEW
Any agent asks Legal to clear a launch, contract, campaign or pizza delivery.

```json
{
  "id": "legal-req-20261015-001",
  "timestamp": "2026-10-15T10:00:00Z",
  "sender": "qa_verifier",
  "receiver": "legal",
  "type": "LEGAL_REVIEW",
  "subject": "pizza-042 adds 3 dependencies",
  "scope": "license",
  "artifacts": ["pyproject.toml", "THIRD_PARTY.md"],
  "flagged_by_rules": [{"package": "somelib", "license": "AGPL-3.0"}],
  "deadline": "2026-10-16T10:00:00Z"
}
```

`scope`: `license` | `ip` | `privacy` | `crypto` | `ai` | `contract` | `marketing` | `incident` | `general`.

### LEGAL_CLEARANCE
Legal approves, optionally with conditions that must be met before release.

```json
{
  "id": "legal-clr-20261015-001",
  "timestamp": "2026-10-15T11:00:00Z",
  "sender": "legal",
  "receiver": "qa_verifier",
  "type": "LEGAL_CLEARANCE",
  "source_request": "legal-req-20261015-001",
  "conditions": ["Add Apache-2.0 NOTICE for otherlib to THIRD_PARTY.md"],
  "confidence": "High"
}
```

### LEGAL_HOLD
Legal blocks delivery for one of 4 categories only: `license`, `ip`, `sanctions`, `unlicensed_regulated_activity`.

```json
{
  "id": "legal-hold-20261015-001",
  "timestamp": "2026-10-15T11:00:00Z",
  "sender": "legal",
  "receiver": "broadcast",
  "type": "LEGAL_HOLD",
  "source_request": "legal-req-20261015-001",
  "category": "license",
  "finding": "somelib is AGPL-3.0; §13 network-use clause conflicts with closed SaaS distribution",
  "remediation": "Replace with MIT-licensed alternative, or relicense the service under AGPL",
  "override": "founder_only"
}
```

### LEGAL_OPINION
Advisory memo, usually to the CRO for risk scoring. It is non-blocking.

```json
{
  "id": "legal-op-20261015-001",
  "timestamp": "2026-10-15T12:00:00Z",
  "sender": "legal",
  "receiver": "cro",
  "type": "LEGAL_OPINION",
  "topic": "Governance token classification",
  "findings": [{"finding": "...", "source": "MiCA Art. 4 (EU)", "confidence": "Medium", "remediation": "..."}],
  "needs_human_counsel": true,
  "disclaimer": "AI analysis, not legal advice."
}
```

## Workflow Economist Messages

### ECONOMIST_CONSULT_REQUEST
Workflow Economist queries a specialist sub-agent for analysis.

```json
{
  "id": "consult-20260516-001",
  "timestamp": "2026-05-16T10:00:00Z",
  "sender": "workflow_economist",
  "receiver": "resource_allocator",
  "type": "ECONOMIST_CONSULT_REQUEST",
  "cycle_id": "CYCLE-042",
  "query": "What is your current capacity, constraint, and recommendation regarding Time/Cost/Done?",
  "current_state": {
    "cost": 45000,
    "time": 1800,
    "done": { "units": 5, "quality": 0.92 }
  },
  "context": "Dev at 85% utilization, QA idle at 40%. Bottleneck: Dev capacity.",
  "response_deadline_seconds": 300
}
```

### ECONOMIST_CONSULT_RESPONSE
Specialist sub-agent responds with analysis and recommendation.

```json
{
  "id": "consult-20260516-001",
  "timestamp": "2026-05-16T10:03:00Z",
  "sender": "resource_allocator",
  "receiver": "workflow_economist",
  "type": "ECONOMIST_CONSULT_RESPONSE",
  "cycle_id": "CYCLE-042",
  "analysis": "Dev at 85% capacity, QA idle at 40%, total org utilization 65%",
  "constraints": [
    "QA skills not directly applicable to Dev implementation",
    "Cross-training would take 2 hours"
  ],
  "recommendation": "Allocate 1 idle QA agent to code review to free Dev capacity",
  "estimated_impact": {
    "cost_delta": "+5%",
    "time_delta": "-30%",
    "done_delta": "Throughput stable, quality improved +3%"
  },
  "confidence": 0.85,
  "questions": [
    "Can QA do code review on unfamiliar codebase?"
  ]
}
```

### ECONOMIST_TRADEOFF_DECISION
Workflow Economist announces the chosen tradeoff decision.

```json
{
  "id": "decision-20260516-001",
  "timestamp": "2026-05-16T10:15:00Z",
  "sender": "workflow_economist",
  "receiver": "broadcast",
  "type": "ECONOMIST_TRADEOFF_DECISION",
  "cycle_id": "CYCLE-042",
  "chosen_tradeoff": "Increase Cost by 15% to reduce Time by 40% while maintaining quality at 0.95",
  "iron_triangle_score": 82,
  "rationale": "Dev bottleneck; allocate 1 extra QA agent for code review. Cost increase within CFO budget.",
  "next_cycle_params": {
    "cost_limit": 50000,
    "time_deadline": 1800,
    "task_scope": "Process 12 units with quality ≥92%",
    "assigned_to": "Dev + QA pool"
  },
  "perpetual_flow_check": {
    "next_task_status": "pre-assigned",
    "estimated_wait": 0
  }
}
```

### ECONOMIST_CYCLE_COMPLETE
Workflow Economist reports cycle completion with results.

```json
{
  "id": "complete-20260516-001",
  "timestamp": "2026-05-16T11:00:00Z",
  "sender": "workflow_economist",
  "receiver": "broadcast",
  "type": "ECONOMIST_CYCLE_COMPLETE",
  "cycle_id": "CYCLE-042",
  "cycle_duration_seconds": 3600,
  "iron_triangle_results": {
    "cost_actual": 47500,
    "cost_estimated": 50000,
    "time_actual": 2100,
    "time_estimated": 1800,
    "done_actual": 10,
    "done_estimated": 12,
    "quality_actual": 0.93,
    "quality_estimated": 0.95
  },
  "forecast_accuracy": {
    "cost_error_pct": 5.0,
    "time_error_pct": 16.7,
    "done_error_pct": 16.7
  },
  "lessons_learned": [
    "QA agent took longer to integrate than expected",
    "Quality held stable at 0.93; better than predicted"
  ]
}
```

### ECONOMIST_ESCALATION
Workflow Economist escalates Iron Triangle conflict to Founder (impossible to satisfy).

```json
{
  "id": "escalation-20260516-001",
  "timestamp": "2026-05-16T11:30:00Z",
  "sender": "workflow_economist",
  "receiver": "founder",
  "type": "ECONOMIST_ESCALATION",
  "escalation_type": "iron_triangle_unsatisfiable",
  "cycle_id": "CYCLE-042",
  "current_state": {
    "cost": 100000,
    "time": 7200,
    "done": { "units": 8, "quality": 0.92 }
  },
  "target_state": {
    "cost": 80000,
    "time": 3600,
    "done": { "units": 12, "quality": 0.95 }
  },
  "constraint_violated": "Time target (3600s) impossible with cost constraint (80K tokens). Would require 150K tokens.",
  "alternatives_attempted": [
    "Reduce scope to 6 units → insufficient for business goal",
    "Increase cost to 150K → exceeds CFO budget",
    "Extend time to 7200s → misses deadline"
  ],
  "recommendation": "Founder decision required: (A) Increase budget to 150K, (B) Relax time deadline to 2 hours, (C) Reduce task scope to 6 units"
}
```

## File Naming Convention

```
<ISO8601_timestamp>_<sender>_<receiver>_<type>.json
```

Example: `20250515T143200Z_dev_cfo_COST_ESTIMATE_REQUEST.json`

For broadcasts (no single receiver), use `broadcast`:
`20250515T143200Z_cfo_broadcast_BUDGET_ALERT.json`

## Processing Rules

1. **Delivery**: Messages are write-once. Once written, their content does not change.
2. **Lifecycle** (code: `orchestrator/inbox.py`): a message file moves through three folders, by atomic rename.

   | Folder | State | Meaning |
   |---|---|---|
   | `inbox/` | queued | Waiting for an Orchestrator DAO cycle |
   | `inbox/processing/` | processing | Claimed by the cycle that is running |
   | `inbox/done/` | done | Handled. Still shown in its thread; never handled twice (idempotent by `id`) |
   | `inbox/archive/` | archived | Kept on disk, never loaded on the bus |

   A message whose seat failed goes back to `inbox/` and only the seats that still owe a reply are asked
   again. A cycle that was interrupted leaves files in `processing/`; the next cycle queues them again.
3. **Cycles**: nothing polls. A cycle starts when the Founder sends a message (scoped to that message), from
   "Run cycle" in the console, or from `make cycle`. One cycle runs at a time (`inbox/.cycle.lock`).
4. **Broadcasting**: For org-wide announcements, sender sends one file with
   receiver = `broadcast`. All agents should process it.

## Cost Consultation Protocol

The **mandatory** workflow when an agent estimates a high-cost action:

1. Agent writes a `COST_ESTIMATE_REQUEST` to `inbox/`.
2. CFO polls and reads it.
3. CFO writes a `COST_APPROVAL` (approved/denied) back.
4. Agent polls and reads the response.
5. If approved: proceed. If denied: apply the CFO's suggestion or escalate to
   Founder via `alerts/`.

This **blocks** the action until CFO responds. Typical CFO response time: <5 min.
