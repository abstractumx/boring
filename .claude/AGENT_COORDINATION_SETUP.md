# Boring DAO — Agent Coordination Protocol

Master reference for how agents work together. Version: 1.0  
Maintained by: COO + Orchestrator

---

## Table of Contents

1. [Inter-Agent Communication Patterns](#inter-agent-communication-patterns)
2. [Standard Task Flow (Push + Pull Hybrid)](#standard-task-flow-push--pull-hybrid)
3. [Escalation Paths](#escalation-paths)
4. [Task Hand-Off Protocols](#task-hand-off-protocols)
5. [Reporting Cadences](#reporting-cadences)
6. [Matrix Reporting Relationships](#matrix-reporting-relationships)
7. [Conflict Resolution](#conflict-resolution)
8. [Status & Health Monitoring](#status--health-monitoring)
9. [Collaboration Patterns](#collaboration-patterns)

---

## Inter-Agent Communication Patterns

### The Inbox Message Bus (Fundamental)

All inter-agent communication flows through JSON files in `.claude/inbox/`.

**Key rules**:
- File naming: `<ISO8601_timestamp>_<sender>_<receiver>_<type>.json`
- Messages are write-once, immutable (never edit after writing)
- Each message stands alone (no threading in inbox)
- Agents poll inbox every 5 minutes
- After processing, agents may move processed messages to `outputs/processed_messages/<date>/`

**Message types**: See `.claude/inbox/README.md` for full schema (16 types total)

### Communication Topology

```
              FOUNDER
               ↑↓
    ┌──────────┼──────────┐
    ↓          ↓          ↓
   CEO         CTO        CFO        CISO     COO     CIO     CRO
    │          │          │          │        │       │       │
    ├─→ Brain  ├─→ Lead   ├─→ (cost) ├─→ SA   ├─→ O   ├─→(IT) ├─→(Risk)
    ├─→ PM     │  Dev     │  logging  ├─→ SArc│       └──────→ CISO(att)
    └─→ Mkt         QA←────────────────├─→ IR  │
                    ↑←──────────────────├─→ GRC│
                    ↑                   │      │
          ┌─────────┴───────────────────┼──────┘
          │         All agents          │
          └────→ Orchestrator ←─────────┘
                    ↓
            Task board + routing
            Cost cap enforcement
            Status monitoring
```

---

## Standard Task Flow (Push + Pull Hybrid)

### Scenario A: Push Model (Assigned by Supervisor)

**Example**: CTO assigns "implement token transfer" to Lead Dev

**Flow**:
```
1. CTO writes TASK_REQUEST to inbox
   {
     "sender": "cto",
     "receiver": "developers",
     "type": "TASK_REQUEST",
     "task_id": "TASK-042"
   }

2. Lead Dev receives message (polls or event-driven)

3. Lead Dev decides to accept or decline
   If accepting: writes TASK_CLAIM to inbox
   {
     "sender": "developers",
     "receiver": "orchestrator",
     "type": "TASK_CLAIM",
     "task_id": "TASK-042"
   }

4. Orchestrator validates claim (hook prevents duplicates)

5. Orchestrator writes TASK_CLAIM_CONFIRM
   {
     "sender": "orchestrator",
     "receiver": "developers",
     "type": "TASK_CLAIM_CONFIRM",
     "task_id": "TASK-042",
     "thread_path": ".claude/threads/TASK-042/"
   }

6. Lead Dev begins work in task's discussion thread

7. Lead Dev writes TASK_PROGRESS_UPDATE to broadcast
   (optional, but good for transparency)

8. Lead Dev hands off to QA via TASK_HANDOFF when implementation done

9. QA tests and provides feedback via thread

10. Lead Dev addresses feedback (in thread)

11. Lead Dev requests CTO review via TASK_REVIEW_REQUEST

12. CTO approves (in thread or via message)

13. Lead Dev writes TASK_COMPLETE to orchestrator
    {
      "sender": "developers",
      "receiver": "orchestrator",
      "type": "TASK_COMPLETE",
      "task_id": "TASK-042",
      "deliverables": [...],
      "actual_tokens": 4200
    }

14. Task moved to done/ and archived
```

### Scenario B: Pull Model (Idle Agent Claims from Backlog)

**Example**: QA is idle and notices TASK-043 in backlog/

**Flow**:
```
1. QA reads tasks in .claude/tasks/backlog/

2. QA finds TASK-043 (test automation framework)

3. QA writes TASK_CLAIM to inbox
   {
     "sender": "qa",
     "receiver": "orchestrator",
     "type": "TASK_CLAIM",
     "task_id": "TASK-043"
   }

4. Orchestrator validates claim (no duplicate claims)

5. Orchestrator writes TASK_CLAIM_CONFIRM

6. Task moves from backlog/ to in_progress/

7. Rest of flow same as Scenario A (steps 6-14)
```

### Scenario C: Cost Consultation (Mandatory for >5K tokens)

**Example**: Dev estimates TASK-042 will cost 6000 tokens

**Flow**:
```
1. Dev calculates task will exceed 5K token threshold

2. Dev writes COST_ESTIMATE_REQUEST to CFO
   {
     "sender": "developers",
     "receiver": "cfo",
     "type": "COST_ESTIMATE_REQUEST",
     "task_id": "TASK-042",
     "estimated_tokens": 6000
   }

3. CFO receives and evaluates (within 5 min)

4. CFO writes COST_APPROVAL or denial
   If approved:
   {
     "sender": "cfo",
     "receiver": "developers",
     "type": "COST_APPROVAL",
     "status": "approved",
     "approved_tokens": 6000
   }
   
   If denied:
   {
     "sender": "cfo",
     "receiver": "developers",
     "type": "COST_APPROVAL",
     "status": "denied",
     "alternative_suggestion": "Use Haiku for code review phase"
   }

5. Dev polls inbox for response

6. If approved: proceed with task
   If denied: apply CFO's suggestion OR escalate to Founder via alerts/

7. After completion: Dev logs actual cost to cost_logs/
```

---

## Escalation Paths

### Path 1: Budget Exceeded

**Trigger**: Daily spend reaches 100K tokens

**Flow**:
```
1. CFO detects spend ≥100% of daily cap

2. CFO writes BUDGET_ALERT to broadcast
   {
     "sender": "cfo",
     "receiver": "broadcast",
     "type": "BUDGET_ALERT",
     "severity": "hard_limit",
     "current_spend": 100500
   }

3. Orchestrator receives alert and pauses non-exempt agents
   (Exempt: orchestrator, cfo, founder_interface)

4. Paused agents cannot execute new TASK_REQUEST or TASK_CLAIM

5. Founder receives alert in daily status report (or immediately)

6. Founder either:
   - Confirms pause (wait until tomorrow for spend to reset)
   - Writes OVERRIDE to .claude/alerts/ with additional token allocation
     "OVERRIDE | founder | +20K tokens approved for critical security audit"

7. Orchestrator resumes paused agents if override received

8. Next UTC day: budget resets
```

### Path 2: Security Incident (P0/P1)

**Trigger**: Vulnerability discovered, breach, or critical threat

**Flow**:
```
1. Any agent or Security Analyst detects P0/P1 incident

2. Writes immediately to .claude/alerts/ (bypass inbox)
   INCIDENT_REPORT | <timestamp> | <agent> | P0 | SQL injection in auth endpoint

3. CISO / Incident Responder reads alert within 5 min

4. Incident Responder classifies severity (P0/P1/P2/P3)

5. If P0/P1: Incident Responder escalates to Founder within 30 min

6. CTO coordinates technical containment:
   - Isolate affected component
   - Apply patch or mitigation
   - Run test suite to verify fix

7. GRC Specialist coordinates regulatory notification if required

8. Post-incident review initiated within 24 hours

9. Decision log entry: what happened, how it was fixed, prevention
```

### Path 3: Risk Alert (High Risk Decision)

**Trigger**: Decision has risk score >15 (Likelihood × Impact)

**Flow**:
```
1. CRO identifies high-risk decision (e.g., architecture choice, compliance gap)

2. CRO calculates risk score:
   Likelihood (1-5) × Impact (1-5)
   Score >15 = unacceptable without mitigation

3. CRO writes RISK_ALERT to .claude/alerts/
   RISK_ALERT | <timestamp> | cro | risk_score_18 | 
   Compliance gap in user data retention policy

4. CEO + CISO notified (in daily status report)

5. Mitigation plan required within 24 hours
   - CRO proposes controls or process changes
   - CEO/CISO provide feedback

6. Founder approves mitigation or escalates further

7. After mitigation is implemented: CRO confirms risk reduced

8. Decision log entry: risk identified, mitigation applied
```

### Path 4: Unresponsive Agent

**Trigger**: Agent doesn't respond for >90 minutes

**Flow**:
```
1. Orchestrator monitors agent status file (.claude/status/<agent>.json)

2. At 30 min idle: Orchestrator writes STATUS_PING
   {
     "sender": "orchestrator",
     "receiver": "<agent>",
     "type": "STATUS_PING",
     "idle_minutes": 30,
     "response_deadline_minutes": 10
   }

3. Agent should respond with STATUS_PONG within 10 min:
   {
     "sender": "<agent>",
     "receiver": "orchestrator",
     "type": "STATUS_PONG",
     "status": "alive",
     "current_task": "Testing TASK-042"
   }

4. At 90 min idle with no PONG: Orchestrator writes ESCALATION to alerts/
   ESCALATION | <timestamp> | orchestrator | agent_unresponsive
   Agent: dev
   Last activity: <timestamp>
   Idle duration: 90 min
   Action required: Investigate or restart agent

5. Founder receives alert

6. Options:
   - Task is reassigned to backup agent
   - Agent is restarted (if it's a harness issue)
   - Work is paused and escalated
```

### Path 5: Agent Conflict (Two Agents Disagree)

**Trigger**: Dev and QA disagree on test coverage requirements

**Flow**:
```
1. Dev writes position to .claude/alerts/
   CONFLICT | <timestamp> | dev | qa_coverage_dispute
   QA requires 95% coverage; our design achieves 80% without refactor.
   Refactoring would delay ship by 3 days.

2. QA responds in thread (same alert file or new alert)
   COUNTER_POSITION | <timestamp> | qa | coverage_risk
   80% coverage leaves critical paths unverified.
   Request CTO arbitration.

3. CTO reads conflict in orchestrator daily report

4. CTO resolves by writing DECISION to .claude/alerts/
   DECISION | <timestamp> | cto | coverage_requirement
   Compromise: 85% coverage minimum. Dev to refactor loops A+B.
   ETA: +1 day. Approved.

5. Both agents acknowledge and proceed

6. Decision log entry by Brainstorming agent
```

---

## Task Hand-Off Protocols

### Dev → QA (Code to Testing)

**Initiator**: Lead Dev (when implementation is complete)

**Message flow**:
```
1. Dev writes TASK_HANDOFF to QA
   {
     "sender": "developers",
     "receiver": "qa",
     "type": "TASK_HANDOFF",
     "task_id": "TASK-042",
     "deliverable_path": ".claude/outputs/transfer_function.sol",
     "test_checklist": [
       "Unit tests (80+ cases)",
       "Integration tests with mock wallet",
       "Gas benchmark vs. baseline"
     ]
   }

2. QA acknowledges in thread:
   "Received implementation. Starting test suite (ETA 4h)."

3. QA executes test suite

4. QA writes findings to thread:
   - "3 edge cases found, test cases added"
   - "Gas cost 5% better than estimated"
   - Or: "Blocking issue: integer overflow in amount validation"

5. If blocking: Dev fixes and re-hands off
6. If approved: QA writes to thread "Approved for security review"
```

### QA → Security (Code to Security Review)

**Initiator**: QA (when test suite passes) or CISO (when required)

**Message flow**:
```
1. QA writes COLLABORATION_REQUEST to Security Analyst
   {
     "sender": "qa",
     "receiver": "ciso/security_analyst",
     "type": "COLLABORATION_REQUEST",
     "task_id": "TASK-042",
     "role": "Security code review"
   }

2. Security Analyst accepts:
   {
     "sender": "ciso/security_analyst",
     "receiver": "qa",
     "type": "COLLABORATION_ACCEPT",
     "message": "Security review underway (ETA 2h)"
   }

3. Security Analyst completes threat modeling and code review

4. Security Analyst writes findings to thread:
   - P0 findings: "Use safe-math for overflow checks"
   - P1 findings: "Add rate limiting to transfer endpoint"
   - No findings: "Code is secure for production"

5. CISO reviews analyst's findings

6. CISO writes SECURITY_APPROVAL or SECURITY_DENIAL to thread:
   "APPROVED with conditions: Apply P0 and P1 remediation before merge"

7. Dev applies fixes and repeats security review

8. Final approval: "APPROVED, cleared for deployment"
```

### PM → CEO (PRD to Approval)

**Initiator**: PM (when PRD is complete)

**Message flow**:
```
1. PM writes PRD to .claude/outputs/PRD_TASK-042.md

2. PM writes TASK_REVIEW_REQUEST to CEO, CFO, CISO (one per agent)
   {
     "sender": "pm",
     "receiver": "ceo",
     "type": "TASK_REVIEW_REQUEST",
     "task_id": "PRD-042",
     "deliverable_path": ".claude/outputs/PRD_TASK-042.md",
     "review_checklist": [
       "User needs addressed",
       "Success metrics defined",
       "Feasibility with current tech stack"
     ]
   }

3. CEO reads and approves (or requests changes):
   If approved in thread: "PRD approved. Ship it!"
   If denied: "Request clarification on target users (B2B vs consumer?)"

4. CFO reads Budget Impact section and approves or denies:
   If approved: "Cost estimate approved ($5K USD)"
   If denied: "Scope is too large for current sprint. Suggest MVP version."

5. CISO reads and security-reviews:
   If approved: "No security concerns. Proceed."
   If denied: "Feature requires user authentication. Add to requirements."

6. Only when all three (CEO, CFO, CISO) have approved can PM assign to Dev

7. PM writes TASK_REQUEST to Dev with the approved PRD
```

---

## Reporting Cadences

### Daily Status Report

**Producer**: Orchestrator  
**Recipient**: Founder  
**Time**: 17:00 UTC  
**File**: `.claude/orchestrator_reports/daily_<date>.md`

**Content**:
- In-progress tasks and progress percent
- Completed tasks
- Blocked tasks (and blockers)
- Cost spend (tokens and USD) vs. budget
- Any escalations or alerts
- Agent health status (idle, active, offline)
- Recommendations for next day

**Example**:
```markdown
# Boring DAO Daily Status — 2026-05-16

## Summary
- Tasks in progress: 3
- Tasks completed: 0
- Budget spent: 14,200 / 100,000 tokens (14%)
- Alerts: 0

## In Progress
| Task | Agent | Progress | ETA |
| TASK-042 | dev | 60% | 2026-05-17 |
| ...

## Blockers
None

## Agent Health
| Agent | Status | Last Activity |
| dev | active | 2026-05-16T16:45Z |
| qa | idle | 2026-05-16T14:30Z |
...
```

### Weekly Financial Report

**Producer**: CFO  
**Recipient**: Founder  
**Time**: Friday EOD UTC  
**File**: `.claude/memory/finance/weekly_<week>.md`

**Content**:
- Total tokens spent vs. budget
- Cost per agent
- Cost per task category (dev, testing, security, ops)
- Burn rate projection
- Recommendations
- Any overruns or cost anomalies

### Monthly Valuation Report

**Producer**: CFO  
**Recipient**: Founder  
**Time**: Last Friday of month  
**File**: `.claude/memory/finance/monthly_valuation_<month>.md`

**Content**:
- Total organizational cost (tokens + external)
- Cost per feature delivered
- Estimated productivity metrics (features/week, cost/feature)
- Budget efficiency (actual vs. estimated)
- Recommendations for cost optimization

### Monthly Security Posture Report

**Producer**: CISO  
**Recipient**: Founder  
**Time**: 1st of each month  
**File**: `.claude/memory/security/posture_<month>.md`

**Content**:
- Vulnerabilities discovered and fixed
- Security training completion
- Compliance status
- Threat landscape changes
- Recommendations

### Monthly IT Infrastructure Report

**Producer**: CIO  
**Recipient**: Founder  
**Time**: 1st of each month  
**File**: `.claude/memory/it/infrastructure_<month>.md`

**Content**:
- Infrastructure health and uptime %
- CISO security attestations
- Scaling recommendations
- Cost implications
- Digital transformation progress

### Quarterly Risk Assessment

**Producer**: CRO  
**Recipient**: Founder  
**Time**: 1st quarter of each quarter  
**File**: `.claude/memory/risk/assessment_Q<N>.md`

**Content**:
- Risk register (all identified risks with scores)
- Top 10 risks
- Compliance status by regulation
- Mitigation progress on previous quarter's risks
- New risks identified
- Recommendations

---

## Matrix Reporting Relationships

```
Founder (ultimate authority)
├─ CEO (quarterly goals, execution)
│  ├─ reports to: Founder
│  ├─ supervises: Brainstorming, PM, Marketing
│  └─ matrix to: CTO (feature feasibility)
├─ CTO (tech decisions, architecture)
│  ├─ reports to: Founder
│  ├─ supervises: Lead Dev
│  └─ matrix to: CISO (security review), CFO (cost), QA (testing)
├─ CFO (budget enforcement, cost approval)
│  ├─ reports to: Founder
│  └─ financial veto over: all agents (>5K tokens)
├─ CISO (security veto, threat modeling)
│  ├─ reports to: Founder (security decisions)
│  ├─ supervises: Security Analyst, Security Architect, Incident Responder, GRC Specialist
│  └─ matrix to: CIO (IT security implementation), CRO (compliance attestation)
├─ COO (operational efficiency)
│  ├─ reports to: Founder
│  ├─ supervises: Orchestrator
│  └─ does NOT override: CFO, CISO, CEO, CTO
├─ CIO (IT infrastructure strategy)
│  ├─ reports to: Founder
│  └─ matrix to: CTO (coordinate infra), CISO (security review), CRO (compliance)
└─ CRO (risk & compliance veto)
   ├─ reports to: Founder
   └─ risk veto over: strategic decisions, compliance issues
```

**Key matrix rules**:
- Operational authority flows down report lines (e.g., CEO → PM is direct authority)
- Matrix relationships are *advisory* (e.g., CTO advises CEO on feasibility)
- If matrix advice conflicts with direct authority, escalate to Founder
- Veto authority (CFO, CISO, CRO) supersedes other authority

---

## Conflict Resolution

### Priority of Authority (for disputes)

1. **Founder** — Absolute final authority
2. **CFO** (financial veto) — Can block any high-cost decision (overridable only by Founder)
3. **CISO** (security veto) — Can block any insecure decision (overridable only by Founder)
4. **CRO** (risk veto) — Can block high-risk decisions (overridable only by Founder)
5. **CTO** (technical authority) — Owns tech decisions, but respects CFO/CISO/CRO vetoes
6. **CEO** (strategic authority) — Owns business decisions, but respects CFO/CISO/CRO vetoes
7. **COO** (operational authority) — Process improvements, doesn't override above
8. **Other agents** — Propose and discuss, but don't have veto authority

### Conflict Resolution Procedure

**Example**: Dev says "Need Opus for contract review" | CFO says "Too expensive, use Sonnet"

```
1. Dev writes position to task thread (or alerts/)
   "Complexity requires Opus for safe review"

2. CFO responds
   "Sonnet is sufficient. Cost constraint applies."

3. They discuss in thread / inbox

4. If unresolved after 1 hour: escalate to CTO (next authority level)

5. CTO makes decision (or escalates to Founder if CTO also conflicts)
   "Dev is right. Risk of Sonnet missing edge cases. Approve Opus."

6. CFO defers to CTO decision

7. Task proceeds with Opus

8. If CFO disagrees with CTO: Founder makes final call
```

---

## Status & Health Monitoring

### Agent Status Files

**Location**: `.claude/status/<agent>.json`

**Schema**:
```json
{
  "agent": "developers",
  "last_active": "2026-05-16T16:45:00Z",
  "current_task": "TASK-042",
  "status": "active",
  "notes": "Implementation 60% complete"
}
```

**Status values**: `active`, `idle`, `paused` (by CFO), `offline`

### Status Update Triggers

Agents **must** update their status file:
- On task start
- Every 1 hour while in progress
- On task completion
- When responding to STATUS_PING

### Orchestrator Monitoring

Orchestrator polls status/ every 30 minutes and:
- Checks for idle agents (no update in >30 min)
- Sends STATUS_PING to idle agents
- Escalates to Founder if agent unresponsive >90 min
- Compiles health summary for daily report

---

## Collaboration Patterns

### Pattern 1: Sequential Hand-Offs

**When**: Work flows through agents in sequence (Dev → QA → Security)

**Protocol**:
1. Agent A completes work and hands off via TASK_HANDOFF message
2. Agent B accepts via COLLABORATION_ACCEPT
3. Agent B works and hands off to Agent C
4. Agent C completes and submits to Founder/CEO

**Duration**: Task stays in `in_progress/` until final approval

**Example**: "Implement → Test → Secure → Deploy"

### Pattern 2: Parallel Work

**When**: Multiple agents work simultaneously on related subtasks

**Protocol**:
1. Lead agent (usually supervisor) breaks work into subtasks
2. Assigns subtasks via individual TASK_REQUEST messages
3. Each agent claims subtask and works in parallel
4. Agents sync via thread (no blocking)
5. Lead agent integrates results and submits final deliverable

**Duration**: Faster than sequential (parallel phases)

**Example**: "Dev codes +" | QA writes tests" + "Security threat models" (all in parallel)

### Pattern 3: Escalation for Help

**When**: An agent hits a blocker and needs expertise from another domain

**Protocol**:
1. Blocked agent writes to thread: "BLOCKER: Need @CTO guidance on gas optimization"
2. CTO (or supervisor) reads and provides guidance
3. Blocked agent implements and continues
4. Notifies in thread when unblocked

**Duration**: Can be a few minutes to a few hours depending on availability

**Example**: "Dev hits gas limit → CTO suggests refactoring → Dev implements"

### Pattern 4: Cross-Discipline Review

**When**: Feature needs simultaneous review from multiple disciplines (PM/CFO/CISO)

**Protocol**:
1. PM writes PRD and requests reviews from CEO, CFO, CISO
2. Each reviewer provides independent feedback in thread
3. PM consolidates feedback
4. PM integrates changes and resubmits if needed
5. When all three approve, task proceeds

**Duration**: Typically 24-48 hours (parallel reviews)

**Example**: "PRD awaits CEO (strategy) + CFO (budget) + CISO (security)"

---

## Cost Tracking Across Teams

### Task-Level Cost Estimation

When a task is created:
- `estimated_tokens`: LLM token budget (used for CFO approval)
- `estimated_gas_sol`: Smart contract gas estimate (if applicable)

### During Execution

Agents estimate costs on every major tool use:
- Before large Bash commands: estimate tokens
- Before expensive LLM calls: estimate tokens + cost
- Actual token counts logged to cost_logs/ after each session

### At Completion

When task is marked TASK_COMPLETE:
- `actual_tokens`: Total tokens spent (from cost_logs)
- `actual_cost_usd`: Total USD equivalent
- Comparison to estimate in task file

### Reporting

CFO reconciles estimates vs. actuals:
- Weekly: "80% of tasks within ±15% of estimate"
- Monthly: "Cost per feature trending down 5%"
- Identifies cost overruns and process improvements

---

**Last updated**: 2026-05-16  
**Maintained by**: COO + Orchestrator  
**Authority**: Founder
