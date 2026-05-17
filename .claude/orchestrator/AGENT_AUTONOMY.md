# Agent Autonomy System

This system enables your AI agents to act as an **autonomous organization** rather than just executing tasks when invoked.

## How It Works

### 1. Agent Daemons
Each critical agent (CFO, CISO, CTO, CEO, CRO) runs as a **background subprocess** that:
- Continuously polls their inbox (~every 30-60 seconds)
- Reads incoming messages (cost estimates, security reviews, escalations)
- Makes autonomous decisions based on their role and prompt
- Sends responses back to the inbox
- Updates their status for the founder dashboard

### 2. Cost-Consultation Protocol
Instead of agents spending tokens first and getting reviewed after:

1. **Agent estimates cost** of planned action
2. **Agent sends COST_ESTIMATE_REQUEST** to CFO inbox
3. **CFO daemon reads request**, analyzes budget, decides
4. **CFO sends COST_APPROVAL or COST_DENIAL** back to agent
5. **Agent waits for response**, then proceeds or finds cheaper alternative
6. **Task executes only after approval**

This prevents budget overruns and gives the CFO real governance power.

### 3. Governance Enforcement
- **CFO** approves/denies expensive actions (>5K tokens)
- **CISO** reviews security concerns before deployment
- **CEO/CTO** handle escalations from blocked agents
- **CRO** assesses risks for major decisions

All decisions are logged to the inbox and available for audit.

## Files

| File | Purpose |
|------|---------|
| `agent_daemon.py` | Main agent listener loop (runs for each agent) |
| `agent_launcher.py` | Control script to start/stop agent daemons |
| `agent_protocol.py` | Helper library for agents to request approvals |
| `orchestrator_runner.py` | Orchestrator that routes initial tasks |
| `boringdao_tasks.py` | Database layer for task tracking |

## Getting Started

### 1. Start Agent Daemons

```bash
cd .claude/orchestrator

# Start all critical agents
python agent_launcher.py --start

# Or start specific agents
python agent_launcher.py --start cfo ciso cto

# Check status
python agent_launcher.py --status

# Stop agents
python agent_launcher.py --stop-all
```

### 2. Create a Task via Inbox

Create a task file in `.claude/inbox/`:

```json
{
  "id": "task-001",
  "type": "TASK_REQUEST",
  "sender": "founder",
  "receiver": "pm",
  "task": "Write product roadmap for Q2",
  "priority": "HIGH",
  "deadline": "2025-05-20",
  "assignee": "pm"
}
```

### 3. Agents Process It

1. **Orchestrator reads inbox** → Sees task
2. **Orchestrator invokes PM** → PM executes task
3. **PM estimates cost** → 2,000 tokens, safe
4. **PM completes task** → Saves to outputs/

### 4. Expensive Task (Needs Approval)

When an agent needs to do something expensive (>5K tokens):

1. **Agent sends COST_ESTIMATE_REQUEST** to inbox
2. **CFO daemon sees request** → Polls inbox every 30s
3. **CFO decides** → Sends COST_APPROVAL or COST_DENIAL
4. **Agent waits for response** → up to 5 minutes
5. **Agent proceeds/adapts** based on approval

Example: Tech lead wants to research architecture (estimated 8,000 tokens).

```python
from agent_protocol import send_cost_estimate_request, wait_for_approval, is_approved

request_id = send_cost_estimate_request(
    sender="cto",
    task="Research Solana architecture for treasury management",
    estimated_tokens=8000,
    estimated_cost_usd=0.12
)

approval = wait_for_approval(request_id)

if is_approved(approval):
    print("✅ CFO approved, proceeding...")
else:
    print("❌ CFO denied, trying cheaper approach...")
```

## Architecture Diagram

```
┌─ FOUNDER (ultimate authority)
│
├─ ORCHESTRATOR_RUNNER (polls inbox every 5 min, routes tasks)
│
├─ AGENT DAEMON: CFO (polls inbox every 30s)
│  └─ Listens for COST_ESTIMATE_REQUEST
│  └─ Sends COST_APPROVAL or COST_DENIAL
│
├─ AGENT DAEMON: CISO (polls inbox every 30s)
│  └─ Listens for SECURITY_REVIEW
│  └─ Sends SECURITY_APPROVAL or SECURITY_REJECTION
│
├─ AGENT DAEMON: CTO (polls inbox every 45s)
│  └─ Listens for architecture questions
│  └─ Sends technical guidance/decisions
│
├─ AGENT DAEMON: CEO (polls inbox every 60s)
│  └─ Listens for escalations
│  └─ Sends strategic guidance
│
└─ AGENT DAEMON: CRO (polls inbox every 45s)
   └─ Listens for risk assessments
   └─ Sends risk decisions/mitigations

INBOX (message bus)
├─ task-001.json (TASK_REQUEST)
├─ cost-req-dev-20250517120000.json (COST_ESTIMATE_REQUEST)
├─ cost-approval-001.json (COST_APPROVAL)
└─ ...

OUTPUTS & REPORTS
├─ task_001_result.md
├─ approval_decisions.json
├─ cost_logs/
└─ decisions.log (memory)
```

## Autonomy Features

### Cost Governance
- Agents can't exceed budget without CFO approval
- CFO sees all spending in real-time
- Budget alerts trigger automatically
- Cheap actions (Haiku) bypass approval; expensive (Opus) need it

### Security Reviews
- Security-critical decisions trigger CISO review
- Agents wait for approval before deploying
- Rejections are logged for audit trail
- Fast-track approvals for known-safe patterns

### Escalation & Guidance
- Agents can escalate blockers to supervisors
- Supervisors respond autonomously (no human needed)
- Decisions are logged and traceable
- Founder can override any decision

### Status Tracking
- Each agent updates `.claude/status/{agent}_status.json`
- Dashboard reads these files in real-time
- Founder sees who's working on what
- Dead agents are detected and can be auto-restarted

## Monitoring

### Via Status Files
```bash
# See what CFO is doing right now
cat .claude/status/cfo_status.json

# See what CISO is doing
cat .claude/status/ciso_status.json
```

### Via Logs
```bash
# Watch CFO log in real-time
tail -f .claude/logs/agent_cfo.log

# See all agent activity
ls -la .claude/logs/agent_*.log
```

### Via Founder Dashboard
Open `founder_dashboard.html` in a browser. It reads:
- Agent status files
- Inbox for pending approvals
- Cost logs for spending
- Decision log for history

## Example: Full Autonomous Cycle

**Scenario**: Lead Developer needs to implement a feature requiring 8,500 tokens (expensive).

**Timeline:**
- **T0:00** Founder posts: `task-implement-feature.json` to inbox
- **T0:05** Orchestrator wakes up, sees task, invokes Lead Dev
- **T0:06** Lead Dev estimates cost: 8,500 tokens = $0.127
- **T0:07** Lead Dev sends COST_ESTIMATE_REQUEST to CFO inbox
- **T0:30** CFO daemon wakes up, sees cost request
- **T0:31** CFO analyzes budget (daily: 100K tokens, spent so far: 45K)
- **T0:32** CFO approves (within budget, high priority)
- **T0:33** Lead Dev sees approval, proceeds
- **T5:00** Lead Dev completes, logs 8,200 actual tokens, saves result
- **T5:01** Orchestrator reads result, invokes QA for review
- **T5:30** QA completes security/quality checks, approves
- **T6:00** Task marked COMPLETED in database
- **T6:01** Founder dashboard shows task done, final cost $0.123

No human intervention needed after the task was posted. Pure autonomous execution.

## Agent Goals & Responsibilities

Each agent has a dedicated `GOALS.md` that defines:
- **Primary Objectives** — What they're responsible for
- **Continuous Work** — Work they initiate independently
- **Decision Authority** — What they can decide vs. escalate
- **Success Metrics** — How to measure if they're succeeding

### CEO Goals
```markdown
# CEO Goals

## Primary Objectives
1. Company viability (runway, burn rate)
2. Strategic vision execution
3. Team and culture building

## Continuous Work
- Monitor CFO financial health (weekly)
- Review CTO velocity (bi-weekly)
- Spot strategic risks and opportunities
- Guide critical decisions

## Decision Authority
- Final strategic decisions
- Major pivots and directions
- CFO/CISO/CRO can veto but CEO initiates
```

### CTO Goals
```markdown
# CTO Goals

## Primary Objectives
1. Technical architecture excellence
2. Performance and security
3. Developer productivity

## Continuous Work
- Monitor code quality metrics
- Identify optimization opportunities
- Assess tech debt impact
- Plan infrastructure improvements
```

### CFO Goals
```markdown
# CFO Goals

## Primary Objectives
1. Company financial viability
2. Budget optimization
3. Cost-benefit analysis

## Continuous Work
- Monitor daily burn rate
- Track token spend by agent
- Alert on budget threshold breaches
- Identify cost-saving opportunities
```

## Direct Agent Communication (No Orchestrator)

**Problem:** Agent A → Orchestrator → Agent B (5 min delay, inefficient)

**Solution:** Agent A ↔ Agent B (Direct, immediate)

### Communication Format

File: `.claude/agent_comms/[timestamp]_[sender]_to_[receiver].json`

```json
{
  "id": "msg-ceo-to-cfo-001",
  "sender": "ceo",
  "receiver": "cfo",
  "type": "REQUEST",
  "action": "get_budget_status",
  "timestamp": "2026-05-17T21:00:00Z",
  "priority": "HIGH",
  "payload": {
    "query": "What's our current burn rate?",
    "context": "CEO monitoring financial health"
  }
}
```

**Response:**

```json
{
  "id": "msg-ceo-to-cfo-001-resp",
  "sender": "cfo",
  "receiver": "ceo",
  "type": "RESPONSE",
  "status": "OK",
  "timestamp": "2026-05-17T21:00:02Z",
  "payload": {
    "burn_rate": "100K tokens/day",
    "runway_days": 30,
    "budget_status": "CRITICAL",
    "recommendation": "Reduce non-critical work immediately"
  }
}
```

### Agent Communication Rules

1. **Synchronous** — Agent waits up to 30s for response
2. **Immediate** — Responses prioritized (every 10s check)
3. **Logged** — All messages saved for audit
4. **Priority-based** — HIGH messages get 2s response time

## Work Discovery

### How Agents Find Work to Do

**CEO wakes up, asks:**
- "What's the current DAO state?"
- "Are we on track for deadlinesTokens/costs?"
- "Any blockers or escalations?"
- "Are other agents executing their goals?"

**CTO wakes up, asks:**
- "What's our code quality trending?"
- "Are there optimization opportunities?"
- "Is tech debt growing?"
- "Any security issues flagged by CISO?"

**CFO wakes up, asks:**
- "What's today's burn rate?"
- "Are we approaching daily budget limit?"
- "Any cost-saving opportunities?"
- "Which agents are spending the most?"

### Self-Initiated Task Examples

```
CEO Discovers: "Our runway is 30 days. That's critical."
Action: Create task "Cost reduction initiative" → Assign to CFO/CRO
Result: CFO/CRO immediately begin identifying cuts

CTO Discovers: "Technical debt score rising 5% per week"
Action: Create task "Tech debt remediation plan" → Assign to Dev team
Result: Developers begin planning debt paydown

CISO Discovers: "3 security issues in recent code"
Action: Create task "Security patch" → Assign to CTO
Result: CTO immediately prioritizes fixes
```

## Continuous Progress (Real Momentum)

### OLD Timeline (Reactive)
```
12:00:00 Problem occurs
12:05:00 Orchestrator polls
12:05:30 Agent invoked
12:06:30 Agent responds
12:11:30 Next cycle
Total delay: 6-11 minutes
```

### NEW Timeline (Proactive)
```
12:00:00 Agent daemon detects problem
12:00:01 Agent creates task/message
12:00:02 Agent communicates with peers
12:00:30 Coordination complete
Total delay: 30 seconds
```

### Continuous Progress Checklist

- ✅ Agents work between 5-min Orchestrator cycles
- ✅ Agents identify their own work to do
- ✅ Agents communicate directly with peers
- ✅ Agents coordinate without human intervention
- ✅ Progress is visible in real-time (not batch updates)
- ✅ Problems are detected and addressed immediately

## Implementation Roadmap

### Phase 1: Agent Daemon Base (Now)
```
1. Create agent_daemon_base.py
   - Polling loop (every 30s)
   - Goal loading from GOALS.md
   - Message bus monitoring
   - Status file updates

2. Create agent_goals.py
   - Parse GOALS.md files
   - Define work discovery rules
   - Track success metrics

3. Create agent_comms.py
   - Send/receive messages
   - Wait for responses (timeout 30s)
   - Log all communication
```

### Phase 2: Agent Daemons
```
1. CEO Daemon
2. CTO Daemon
3. CFO Daemon
4. CISO Daemon
5. CRO Daemon
```

### Phase 3: Work Discovery
```
1. work_discovery.py
   - Analyze DAO state
   - Identify gaps/blockers
   - Generate task ideas

2. task_generator.py
   - Create tasks for discovered work
   - Set priorities and owners
   - Log reasoning
```

### Phase 4: Integration
```
1. Orchestrator coordination
   - 5-min sync point
   - Handle conflicts
   - Global decisions

2. Dashboard updates
   - Real-time agent status
   - Work discovery logs
   - Communication patterns
```

## Next Steps

1. ✅ Review this document
2. Create `agent_daemon_base.py` (base class for all agents)
3. Create `agent_goals.md` for each agent (define responsibilities)
4. Create `agent_comms.py` (messaging system)
5. Launch one agent daemon and test
6. Expand to all agents
7. Monitor via dashboard

---

**Updated**: 2026-05-17  
**Autonomy Status**: Agents are now self-governing  
**Authority**: Founder can override any decision  
**Vision**: True autonomous organization, not just task automation
