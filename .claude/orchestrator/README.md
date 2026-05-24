# Orchestrator — Autonomous Agent System

This directory contains the autonomous agent daemons and orchestration infrastructure that powers the 24/7 Boring DAO agent organization.

## Components

### Core Daemons (Agent-Specific)

- **ceo_daemon.py** — CEO agent (strategic leadership, financial health, team direction)
- **cto_daemon.py** — CTO agent (technical architecture, code quality, performance)
- **cfo_daemon.py** — CFO agent (budget approval, cost monitoring, financial veto)
- **ciso_daemon.py** — CISO agent (security review, vulnerability assessment, incident response)
- **cro_daemon.py** — CRO agent (risk assessment, compliance, governance)

Each daemon:
- Runs continuously as a background process
- Polls its inbox every N seconds (configurable, default 60s)
- Identifies work based on its goals vs. current project state (work discovery)
- Responds to direct messages from peer agents
- Updates its status file for dashboard monitoring

### Infrastructure

- **agent_daemon_base.py** — Base class for all agent daemons
- **agent_goals.py** — Agent goals/responsibilities system
- **work_discovery.py** — Work identification engine (how agents find their own tasks)
- **agent_launcher.py** — Controller to start/stop all 5 agents
- **orchestrator_runner.py** — Task router (polls inbox, routes to agents, manages approvals)

## Quick Start

### Start All Agents

```bash
cd .claude/orchestrator
python3 agent_launcher.py start
```

This will:
- Start all 5 agent daemons in the background
- Log PIDs to ~/.claude_agents/agent_pids.json
- Each agent begins polling for work immediately

### Check Agent Status

```bash
python3 agent_launcher.py status
```

Output shows which agents are running and their PIDs.

### Stop All Agents

```bash
python3 agent_launcher.py stop
```

Sends SIGTERM to all agents and clears the PID file.

### Restart All Agents

```bash
python3 agent_launcher.py restart
```

Stops and restarts all agents (useful after config changes).

## How Agents Work

### Polling Loop (per agent)

Each agent runs this cycle:

```
1. Check for incoming messages (.claude/agent_comms/)
2. Respond to messages
3. Discover work based on its goals and project state
4. Update status file (.claude/status/)
5. Sleep for poll_interval seconds
6. Repeat
```

### Work Discovery

Agents don't wait for tasks — they find their own:

- **CEO**: Monitors financial health (budget warnings), backlog growth, completion rate
- **CTO**: Identifies tech debt, code quality issues, performance bottlenecks
- **CFO**: Tracks token burn rate, cost trends, budget alerts
- **CISO**: Checks for security issues, reviews deployments, incident detection
- **CRO**: Assesses emerging risks, compliance issues, regulatory changes

See `work_discovery.py` for the logic.

### Inter-Agent Communication

Agents communicate directly via JSON message files:

```
.claude/agent_comms/msg-{sender}-to-{receiver}-{timestamp}.json
```

Example message from CEO to CFO asking for cost guidance:

```json
{
  "id": "msg-ceo-to-cfo-1234567890",
  "sender": "ceo",
  "receiver": "cfo",
  "type": "REQUEST",
  "action": "get_budget_status",
  "timestamp": "2025-05-17T22:00:00Z",
  "payload": {
    "daily_budget": 100000
  }
}
```

CFO responds by creating:

```
.claude/agent_comms/msg-ceo-to-cfo-1234567890-resp.json
```

### Logging

Each agent logs to:

```
.claude/logs/agent_{agent_id}.log
```

View a single agent's activity:

```bash
tail -f .claude/logs/agent_ceo.log
```

Watch all agents:

```bash
tail -f .claude/logs/agent_*.log
```

## Configuration

### Poll Interval

Default is 60 seconds. To customize:

```bash
python3 agent_launcher.py start 30  # 30-second poll interval
```

### Agent-Specific Config

Each agent's behavior is defined by:

1. **Goals** (`.claude/agents/{agent}/goals.md`)
   - Primary objectives
   - Continuous work responsibilities
   - Decision authority

2. **Prompt** (`.claude/agents/{agent}/prompt.md`)
   - System instructions
   - Role description
   - Decision guidelines

3. **Work Discovery Logic** (in `work_discovery.py`)
   - Agent-specific discovery method
   - Triggers for each agent type

## Monitoring

### Dashboard

The Founder Dashboard at `http://localhost:8000` displays:

- **Organization Chart** — All agents and their status
- **Agent Status** — What each agent is currently doing
- **War Room** — Direct messaging with council agents
- **Task Activity** — Real-time task execution and approvals

### Cost Logs

Agents log their token consumption to:

```
.claude/cost_logs/agent_costs_{date}.json
```

CFO monitors these for budget compliance.

### Status Files

Current state of each agent:

```
.claude/status/{agent_id}_status.json
```

Example:

```json
{
  "agent": "ceo",
  "status": "READY",
  "current_work": "Reviewing financial health",
  "activity": "Waiting for work",
  "timestamp": "2025-05-17T22:30:00Z"
}
```

## Troubleshooting

### Agent Won't Start

Check that required modules exist:

```bash
ls .claude/orchestrator/{agent_daemon_base,agent_goals,work_discovery}.py
```

### Agent Not Responding

Check its log:

```bash
tail -20 .claude/logs/agent_ceo.log
```

### Messages Not Being Delivered

Verify message file permissions:

```bash
ls -la .claude/agent_comms/
```

Ensure the receiving agent's daemon is running.

### High CPU Usage

Check poll_interval. If agents are too aggressive:

```bash
python3 agent_launcher.py stop
python3 agent_launcher.py start 120  # Slower polling (120s)
```

## Integration with Orchestrator Runner

The `orchestrator_runner.py` script (invoked by cron every 5 minutes) handles:

- Inbox polling for incoming tasks
- Task routing to appropriate agents
- Council approval coordination (CFO, CISO, CRO in parallel)
- Result saving and reporting

Agent daemons operate independently between Orchestrator cycles, enabling true asynchronous work.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    FOUNDER DASHBOARD                         │
│           (localhost:8000 — real-time monitoring)            │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
    .claude/        .claude/      .claude/
    status/        agent_comms/   cost_logs/
    (R/O by)       (msg exchange)  (logs)
    dashboard      (direct P2P)
        │              │              │
    ┌───▼──────────────▼──────────────▼────┐
    │   ORCHESTRATOR RUNNER (5-min cycle)  │
    │   - Inbox polling                    │
    │   - Task routing                     │
    │   - Parallel approvals (CFO/CISO/CRO)│
    │   - Result logging                   │
    └───────────┬──────────────────────────┘
                │
    ┌───────────▼────────────┬────────────┬────────────┬────────────┐
    │                        │            │            │            │
┌───▼────┐  ┌──────┐  ┌──────▼──┐  ┌──────▼──┐  ┌──────▼──┐
│ CEO    │  │ CTO  │  │ CFO    │  │ CISO   │  │ CRO    │
│Daemon  │  │Daemon│  │ Daemon │  │ Daemon │  │ Daemon │
│(60s)   │  │(60s) │  │(60s)   │  │(60s)   │  │(60s)   │
│        │  │      │  │        │  │        │  │        │
│        │  │      │  │        │  │        │  │        │
│Goals   │  │Goals │  │ Goals  │  │Goals   │  │Goals   │
│Discover│  │Discover│ │Discover│ │Discover│ │Discover│
│Comm    │  │Comm   │  │Comm    │  │Comm    │  │Comm    │
└────────┘  └──────┘  └────────┘  └────────┘  └────────┘
     │         │         │          │           │
     └─────────┴─────────┴──────────┴───────────┘
              Direct P2P Messaging
```

## Next Steps

1. **Run agents**: `python3 agent_launcher.py start`
2. **Monitor**: Check `http://localhost:8000` dashboard
3. **Create tasks**: Add JSON files to `.claude/inbox/`
4. **Watch work flow**: Agents will discover and process tasks autonomously
5. **Review decisions**: Check `.claude/memory/decisions.log`

---

**Last updated**: 2025-05-17  
**Maintained by**: Orchestrator/Agents System
