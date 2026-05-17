# 🚀 Agent Startup Guide

This guide walks you through starting the 24/7 autonomous agent system for Boring DAO.

## Prerequisites

Ensure you have:

1. ✅ `.env` configured with Anthropic API key
2. ✅ Python 3.8+ installed
3. ✅ Flask running (if using dashboard): `python3 founder_dashboard_server.py`
4. ✅ Orchestrator ready (runs on 5-min cycle via cron)

## Phase 1: Start Dashboard (Optional but Recommended)

The Founder Dashboard provides real-time monitoring of agent activity.

```bash
cd .claude
python3 founder_dashboard_server.py
```

Then open: **http://localhost:8000**

You should see:
- 📊 Organization Chart (all 5 agents and COO, Orchestrator)
- 📈 Activity feed (task executions)
- 💬 War Room (for direct agent queries)

## Phase 2: Start the 5 Agent Daemons

Open a new terminal and run:

```bash
cd .claude/orchestrator
python3 agent_launcher.py start
```

This starts:
- ✅ CEO daemon (60s poll interval)
- ✅ CTO daemon (60s poll interval)
- ✅ CFO daemon (60s poll interval)
- ✅ CISO daemon (60s poll interval)
- ✅ CRO daemon (60s poll interval)

You'll see output:
```
[2025-05-17 22:30:00] 🚀 Starting 5 agents with 60s poll interval...
[2025-05-17 22:30:00]   📍 Starting CEO daemon...
[2025-05-17 22:30:00]   ✅ CEO daemon started (PID: 1234)
[2025-05-17 22:30:00]   📍 Starting CTO daemon...
[2025-05-17 22:30:00]   ✅ CTO daemon started (PID: 1235)
... (CRO also starts)
[2025-05-17 22:30:05] ✅ All 5 agents started
[2025-05-17 22:30:05] 📋 PIDs saved to ~/.claude_agents/agent_pids.json
```

PIDs are saved for later reference. Now the agents are polling continuously.

## Phase 3: Create Work for Agents

Agents work by:
1. **Discovering work** based on their goals (financial health, code quality, etc.)
2. **Responding to tasks** in `.claude/inbox/`
3. **Communicating with peers** via `.claude/agent_comms/`

To trigger work, create a task in the inbox:

### Example 1: Ask CEO for Strategic Guidance

Create `.claude/inbox/task_001.json`:

```json
{
  "id": "task_001",
  "type": "FOUNDER_QUERY",
  "receiver": "ceo",
  "query": "What are our top 3 strategic risks right now?",
  "priority": "HIGH",
  "timestamp": "2025-05-17T22:30:00Z"
}
```

### Example 2: Request CTO Code Review

Create `.claude/inbox/task_002.json`:

```json
{
  "id": "task_002",
  "type": "TASK_REQUEST",
  "assignee": "cto",
  "task": "Review the new contract architecture for gas optimization",
  "priority": "MEDIUM",
  "timestamp": "2025-05-17T22:30:00Z"
}
```

### Example 3: CFO Budget Check

Create `.claude/inbox/task_003.json`:

```json
{
  "id": "task_003",
  "type": "COST_ESTIMATE_REQUEST",
  "receiver": "cfo",
  "task": "Deploy new feature (estimated 8K tokens)",
  "estimated_tokens": 8000,
  "timestamp": "2025-05-17T22:30:00Z"
}
```

## Phase 4: Monitor Agent Activity

### Real-Time Logs

Watch all agents:
```bash
tail -f .claude/logs/agent_*.log
```

Or a single agent:
```bash
tail -f .claude/logs/agent_ceo.log
```

### Dashboard Updates

Refresh your browser at **http://localhost:8000** to see:
- Agents processing tasks
- Work discovery results
- Cost tracking
- Communication history

### Status Files

Each agent updates its status every cycle:

```bash
cat .claude/status/ceo_status.json
cat .claude/status/cto_status.json
cat .claude/status/cfo_status.json
```

Example output:

```json
{
  "agent": "ceo",
  "status": "WORKING",
  "current_work": "Reviewing financial health",
  "activity": "Processing escalation from CFO",
  "timestamp": "2025-05-17T22:31:00Z",
  "poll_interval": 60
}
```

## Phase 5: Agent Control

### Check Agent Status

```bash
python3 .claude/orchestrator/agent_launcher.py status
```

Output:
```
📊 Agent Daemon Status
==================================================
  ✅ CEO    (PID: 1234) - RUNNING
  ✅ CTO    (PID: 1235) - RUNNING
  ✅ CFO    (PID: 1236) - RUNNING
  ✅ CISO   (PID: 1237) - RUNNING
  ✅ CRO    (PID: 1238) - RUNNING
==================================================
Timestamp: 2025-05-17T22:31:00Z
```

### Adjust Poll Interval

If agents are too aggressive (high CPU), restart with slower polling:

```bash
python3 .claude/orchestrator/agent_launcher.py stop
sleep 2
python3 .claude/orchestrator/agent_launcher.py start 120  # 120 seconds
```

### Stop Agents

```bash
python3 .claude/orchestrator/agent_launcher.py stop
```

Sends SIGTERM to all agents and cleans up.

### Restart Agents

```bash
python3 .claude/orchestrator/agent_launcher.py restart
```

## Expected Behavior

Once running, agents will autonomously:

### CEO
- Monitor financial metrics (every 60s)
- Alert on budget crisis (remaining < 30K tokens)
- Alert on high backlog (> 5 pending tasks)
- Report team velocity to Founder

### CTO
- Check code quality
- Identify tech debt
- Request architecture reviews from peer agents
- Report performance issues

### CFO
- Track daily token burn rate
- Monitor spending per agent
- Approve expensive operations (>5K tokens)
- Alert on budget breaches

### CISO
- Monitor for security issues
- Review deployments
- Respond to vulnerability reports
- Escalate critical incidents

### CRO
- Assess emerging risks
- Monitor regulatory changes
- Check compliance
- Escalate critical risks to CEO/Founder

## Troubleshooting

### Agents Not Responding

1. Check they're running:
   ```bash
   python3 .claude/orchestrator/agent_launcher.py status
   ```

2. Check logs:
   ```bash
   tail -20 .claude/logs/agent_ceo.log
   ```

3. Verify message delivery:
   ```bash
   ls .claude/agent_comms/
   ```

### Dashboard Shows "undefined"

- Restart Flask server: `python3 founder_dashboard_server.py`
- Clear browser cache (Ctrl+Shift+Delete)
- Refresh page

### High CPU Usage

- Increase poll_interval: `agent_launcher.py start 180` (3 minutes)
- Check for infinite loops in agent logs
- Limit concurrent work (modify work_discovery.py)

### API Key Issues

- Verify `.env` has `ANTHROPIC_API_KEY=sk-...`
- Check API key is valid: https://console.anthropic.com/
- Ensure .env is not in `.gitignore` exclusion

## What Happens Next

1. **Day 1**: Agents polling, responding to manual tasks, logging costs
2. **Day 2-3**: Work discovery kicks in, agents autonomously identify and execute tasks
3. **Week 1**: Patterns emerge in agent decisions, CFO refines budget policy
4. **Week 2+**: Full autonomous operation with Founder oversight via dashboard

## Key Files to Monitor

| File | Purpose | Check |
|------|---------|-------|
| `.claude/logs/agent_*.log` | Agent activity | `tail -f` |
| `.claude/status/*.json` | Current state | `cat` |
| `.claude/inbox/` | Incoming tasks | Add JSON files |
| `.claude/agent_comms/` | P2P messages | Check timestamps |
| `.claude/cost_logs/` | Token usage | Review spending |
| `http://localhost:8000` | Dashboard | Real-time UI |

## Questions?

- **How do agents find work?** → See `work_discovery.py`
- **How do they talk to each other?** → See `agent_daemon_base.py` send_message()
- **How are costs tracked?** → See `.claude/cost_logs/`
- **How does the Founder override?** → Create `.claude/alerts/OVERRIDE_*.json`

---

**Status**: 🚀 Ready to launch  
**Estimated startup time**: < 2 minutes  
**Once running**: 24/7 autonomous operation
