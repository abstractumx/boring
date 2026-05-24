# Boring DAO — 24/7 Agent Setup Guide

**Last Updated**: 2026-05-17  
**Status**: ✅ Ready for Production

---

## Quick Start (5 minutes)

### **1. Install Dependencies**
```bash
pip install anthropic flask flask-cors
```

### **2. Set API Key**
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-from-console.anthropic.com"
```

### **3. Start Dashboard**
```bash
cd /Users/ss777/Desktop/template-setup
python3 .claude/orchestrator/founder_dashboard_server.py &
```

Open browser: **http://localhost:8000**

### **4. Start Orchestrator Daemon**
```bash
python3 .claude/orchestrator/daemon.py install
```

### **5. Verify Everything Running**
```bash
# Check daemon status
python3 .claude/orchestrator/daemon.py status

# Watch logs
tail -f .claude/logs/orchestrator.log
```

---

## What's Running Now

| Component | Status | Purpose |
|-----------|--------|---------|
| **Founder Dashboard** | 🟢 Running | Real-time system monitoring on port 8000 |
| **Orchestrator Daemon** | 🟢 Running | Polls inbox every 5 min, routes tasks |
| **System Status Footer** | 🟢 Active | Shows Orchestrator, API, DB, budget, agents |
| **Cost Tracking** | 🟢 Active | Logs every token spent to cost_logs/ |
| **Governance Enforcement** | 🟢 Active | CFO/CISO/CRO constraints enforced |

---

## How Agents Work (24/7)

```
Every 5 minutes (via launchd):
  ┌─ scheduler.sh runs
  │  ├─ Checks which cycles are due
  │  ├─ Runs governance enforcement (CFO/CISO/CRO)
  │  └─ Calls orchestrator_runner.py
  │
  └─ orchestrator_runner.py
     ├─ Uses Anthropic SDK (Python)
     ├─ Reads Orchestrator prompt
     ├─ Polls inbox for tasks
     ├─ Routes to appropriate agents
     └─ Logs costs to cost_logs/
```

**Polling Cycles**:
- **Every 5 min**: Inbox polling (accept new tasks)
- **Every 30 min** (at :00, :30): Agent health check ping
- **Daily at 17:00 UTC**: Generate daily status report

---

## Sending Tasks to Agents

Create a JSON file in `.claude/inbox/`:

```bash
cat > .claude/inbox/task_001.json <<EOF
{
  "id": "task-001",
  "timestamp": "2026-05-17T21:00:00Z",
  "sender": "founder",
  "receiver": "orchestrator",
  "type": "TASK_REQUEST",
  "task": "Review CEO roadmap and provide CTO technical feasibility assessment"
}
EOF
```

The Orchestrator will pick it up in the next 5-minute cycle and route it to the appropriate agent.

---

## Monitoring System Health

### **Dashboard (Web UI)**
Open http://localhost:8000 → Footer shows:
- ✅ Orchestrator daemon status
- ✅ API health
- ✅ Database connection
- ✅ Daily budget remaining
- ✅ Pending tasks
- ✅ Recent alerts
- ✅ Active agents

### **Logs (Terminal)**
```bash
tail -f .claude/logs/orchestrator.log
```

Shows every 5 minutes:
```
[2026-05-17T21:00:00Z] scheduler: inbox=true ping=false daily_report=false
[2026-05-17T21:00:05Z] 📞 Invoking Orchestrator agent via Anthropic SDK...
[2026-05-17T21:00:10Z] ✅ Orchestrator completed. Tokens used: 1,245
```

### **Cost Tracking**
```bash
cat .claude/cost_logs/agent_costs_2026-05-17.json | jq .
```

---

## Troubleshooting

### **Daemon not running**
```bash
# Check status
python3 .claude/orchestrator/daemon.py status

# Restart
python3 .claude/orchestrator/daemon.py uninstall
python3 .claude/orchestrator/daemon.py install
```

### **API key missing**
```bash
# Check if set
echo $ANTHROPIC_API_KEY

# If empty, set it
export ANTHROPIC_API_KEY="sk-ant-..."
```

### **Dashboard not responding**
```bash
# Check if running
curl http://localhost:8000/api/health

# Restart
pkill -f founder_dashboard_server.py
python3 .claude/orchestrator/founder_dashboard_server.py &
```

### **Agents not executing**
Check logs:
```bash
tail -50 .claude/logs/orchestrator.log
```

Common issues:
- API key not set → `export ANTHROPIC_API_KEY=...`
- SDK not installed → `pip install anthropic`
- orchestrator_runner.py missing → File should be at `.claude/orchestrator/orchestrator_runner.py`

---

## System Architecture

```
┌─────────────────────────────────────────┐
│        Founder Dashboard (Web)          │
│  http://localhost:8000 (Flask server)   │
│  ├─ System Status Footer                │
│  ├─ Organization Chart                  │
│  ├─ Task Management                     │
│  ├─ War Room (Council Standup)          │
│  └─ Project Tracking                    │
└─────────────────────────────────────────┘
            ↑                  ↑
            │                  │
    Real-time updates  API endpoints
    (5-sec polling)   (/api/*)
            │                  │
┌─────────────────────────────────────────┐
│       Orchestrator Daemon (Python)      │
│     Runs every 5 minutes via launchd    │
│  ├─ Polls .claude/inbox/ for tasks      │
│  ├─ Routes to appropriate agents        │
│  ├─ Enforces governance (CFO/CISO/CRO) │
│  ├─ Logs costs to cost_logs/            │
│  └─ Updates dashboard via API           │
└─────────────────────────────────────────┘
            ↑
            │
    Calls Anthropic SDK
    (claude-haiku for routine ops)
            │
        ┌───┴──────────────┬────────────────┐
        │                  │                │
   Orchestrator       Agents              Database
   (routes tasks)  (execute work)      (boringdao.db)
```

---

## Files You Need to Know

| File | Purpose |
|------|---------|
| `.claude/orchestrator/daemon.py` | Install/uninstall launchd daemon |
| `.claude/orchestrator/scheduler.sh` | Called every 5 min by launchd |
| `.claude/orchestrator/orchestrator_runner.py` | Main agent invocation (uses Anthropic SDK) |
| `.claude/orchestrator/founder_dashboard_server.py` | Flask backend for web dashboard |
| `.claude/orchestrator/founder_dashboard.html` | Web UI (React-like) |
| `.claude/inbox/` | Task queue (drop JSON files here) |
| `.claude/cost_logs/` | Token spend logs (auto-generated) |
| `.claude/logs/orchestrator.log` | System logs |
| `.claude/data/boringdao.db` | SQLite database |

---

## Next Steps

1. ✅ Dashboard running on port 8000
2. ✅ Daemon installed and running every 5 min
3. ✅ Create your first task in `.claude/inbox/`
4. ✅ Watch Orchestrator pick it up and route to agents
5. ✅ View results in dashboard

**Happy automating! 🚀**
