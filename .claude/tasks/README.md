# Task Board — Shared Collaboration System

Boring DAO's agents collaborate through a shared task board. This system uses a **push + pull hybrid model**:
- **Push**: Supervisors (CEO, CTO) assign tasks to specific agents via inbox `TASK_REQUEST` messages
- **Pull**: Idle agents scan the backlog and claim unclaimed tasks via `TASK_CLAIM` messages

---

## Directory Structure

### `backlog/`
Unclaimed tasks available for any agent to claim. File format:
```json
{
  "task_id": "TASK-042",
  "title": "Implement token transfer function",
  "description": "Smart contract function to transfer governance tokens with event emission.",
  "created_by": "cto",
  "created_at": "2026-05-16T10:00:00Z",
  "priority": "P1",
  "tags": ["smart-contract", "security-review-required", "solana"],
  "required_agents": ["dev"],
  "optional_collaborators": ["qa", "ciso/security_analyst"],
  "estimated_tokens": 4500,
  "estimated_gas_sol": 0.05,
  "claimed_by": null,
  "claimed_at": null,
  "status": "backlog",
  "deadline": null,
  "deliverables": [],
  "thread_path": ".claude/threads/TASK-042/"
}
```

**Key fields**:
- `task_id`: Unique identifier (TASK-001, TASK-002, etc.)
- `priority`: P0 (critical), P1 (high), P2 (normal), P3 (low)
- `required_agents`: Agents that must be involved (array)
- `optional_collaborators`: Agents that might help (array)
- `estimated_tokens`: LLM token budget for the task
- `estimated_gas_sol`: Smart contract gas estimate (if applicable)
- `thread_path`: Path to discussion thread for this task

### `in_progress/`
Tasks that have been claimed and are actively being worked on. Tasks move here via `TASK_CLAIM_CONFIRM` message from the Orchestrator.

**File state in in_progress**:
```json
{
  "...": "...",
  "claimed_by": "developers",
  "claimed_at": "2026-05-16T10:15:00Z",
  "status": "in_progress",
  "started_at": "2026-05-16T10:15:00Z"
}
```

### `review/`
Tasks awaiting peer or supervisor review before completion. Tasks move here via `TASK_REVIEW_REQUEST` message.

**Agents in review state should**:
- Document findings in the task thread
- Wait for supervisor (CTO, CEO, CFO, CISO as appropriate) to approve
- Address feedback if needed

### `done/`
Completed tasks. Tasks move here via `TASK_COMPLETE` message with deliverables linked.

**Archive format**:
```json
{
  "...": "...",
  "status": "done",
  "completed_by": "developers",
  "completed_at": "2026-05-16T14:30:00Z",
  "deliverables": [
    {
      "type": "smart-contract",
      "path": ".claude/outputs/transfer_function.sol",
      "notes": "Tested, gas optimized, security reviewed"
    }
  ],
  "actual_tokens": 4200,
  "actual_gas_sol": 0.04
}
```

---

## Task Lifecycle

```
1. Created (backlog/)
   - CTO/CEO writes task to backlog/ with created_by, priority, required_agents
   - OR manually placed by Founder

2. Claimed (in_progress/)
   - Agent sends TASK_CLAIM message to Orchestrator
   - Orchestrator validates (via validate_task_claim.sh hook) — no duplicate claims
   - Orchestrator sends TASK_CLAIM_CONFIRM and moves task to in_progress/
   - Agent updates status in task file to "in_progress"

3. In Progress
   - Agent works on task
   - Can invite collaborators via COLLABORATION_REQUEST
   - Collaborators accept via COLLABORATION_ACCEPT
   - All agents write progress updates to task thread (threads/TASK-042/)

4. Review
   - Primary agent sends TASK_REVIEW_REQUEST to supervisor
   - Task moves to review/
   - Supervisor reviews deliverables and task thread
   - If approved: supervisor sends approval message, task moves to done/
   - If changes needed: supervisor provides feedback, task returns to in_progress/

5. Done
   - Task archived in done/
   - Deliverables linked in task file
   - Actual token/gas costs recorded
```

---

## Task Claiming Protocol

### For Idle Agents (Pull Model)

1. Agent reads backlog/ directory
2. Agent selects an unclaimed task matching their skills
3. Agent writes a `TASK_CLAIM` message:
   ```json
   {
     "type": "TASK_CLAIM",
     "id": "<uuid>",
     "timestamp": "2026-05-16T10:00:00Z",
     "sender": "developers",
     "receiver": "orchestrator",
     "task_id": "TASK-042",
     "message": "Claiming token transfer task. Ready to start immediately."
   }
   ```
4. Orchestrator receives the claim and validates it (via hook — prevents duplicate claims)
5. Orchestrator sends `TASK_CLAIM_CONFIRM` to the agent
6. Task is atomically moved from backlog/ to in_progress/

### For Assigned Tasks (Push Model)

1. Supervisor (CTO, CEO) writes a `TASK_REQUEST` to the agent's inbox
2. Agent receives the task and either accepts or declines
3. If accepted, agent claims it by writing `TASK_CLAIM` message (same as above)
4. Orchestrator confirms the claim

---

## Collaboration During Execution

All multi-agent collaboration happens in the task's discussion thread: `.claude/threads/<task_id>/`

Each agent can write progress updates, ask questions, share findings, or request help:
- Files follow naming pattern: `<ISO8601_timestamp>_<agent_name>.md`
- Format: Markdown with clear sections (Problem, Solution, Next Steps, etc.)
- The Brainstorming agent summarizes threads weekly into `summary.md`

**Example thread structure**:
```
threads/TASK-042/
├── 2026-05-16T10:15:00Z_developers.md       # Dev starts task
├── 2026-05-16T10:30:00Z_qa.md               # QA joins as collaborator
├── 2026-05-16T14:00:00Z_developers.md       # Dev shares initial implementation
├── 2026-05-16T14:30:00Z_qa.md               # QA requests test clarification
├── 2026-05-16T15:00:00Z_developers.md       # Dev responds with test plan
└── summary.md                                # Weekly synthesis by Brainstorming
```

---

## Orchestrator's Role

The Orchestrator manages the task board:
- **Validates task claims** (hook prevents duplicates)
- **Routes tasks** (push model: send TASK_REQUEST to assigned agents)
- **Monitors task health** (alerts if tasks are stuck >24h)
- **Compiles task board summary** for Founder in daily reports

The Orchestrator **does not**:
- Assign priorities (CEO/CTO do)
- Block agents from claiming tasks (only validates duplicates)
- Modify task descriptions or deliverables

---

## Cost Tracking

Each task includes estimated and actual costs:

**At creation** (estimate):
- `estimated_tokens`: LLM token budget (used for CFO cost approval)
- `estimated_gas_sol`: Smart contract gas estimate (if applicable)

**At completion** (actual):
- Agents log actual token costs to `.claude/cost_logs/`
- Agents update `actual_tokens` and `actual_gas_sol` in the task file
- CFO reconciles estimates vs. actuals in weekly financial health report

---

## Reference

- **Task claiming hook**: `.claude/hooks/validate_task_claim.sh`
- **Message protocol**: `.claude/inbox/README.md` (TASK_CLAIM, TASK_CLAIM_CONFIRM, etc.)
- **Discussion threads**: `.claude/threads/README.md`
- **Orchestrator reports**: `.claude/orchestrator_reports/`
- **Board summary**: `.claude/tasks/TASK_BOARD.md` (updated daily by Orchestrator)
