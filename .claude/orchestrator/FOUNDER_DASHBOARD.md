# Founder Control Center — Dashboard Documentation

## Overview

The Founder Dashboard is a real-time governance and execution monitoring interface split into **3 distinct views**:

1. **Left: BoringDAO Governance** — Organizational metrics, budget authority, compliance
2. **Middle: Protocol Conversation** — Real-time communication log showing all inter-agent messages
3. **Right: PizzaForge Execution** — Bake execution, optimization metrics, Ninja Turtle capacity

The dashboard runs on `http://localhost:8000` and refreshes every 5 seconds.

---

## Panel 1: BoringDAO Governance (Left Column)

**Purpose**: Monitor organizational health, financial authority, and compliance status.

### Components

#### 💰 CFO Authority
- **Budget Status**: Daily token budget (current / limit)
- **Progress Bar**: Visual representation of budget spend (68% = 68K/100K tokens)
- **Alerts**: Number of pending cost overruns requiring approval
- **Metrics**:
  - Budget used: `${daily_budget.used}` tokens
  - Budget limit: `${daily_budget.limit}` tokens
  - Current pct: `${daily_budget.pct}`%

#### 🔒 CISO Authority
- **Security Alerts**: Number of pending security issues
- **Compliance Status**: Passing | Warning | Critical
- **Role**: Enforces security veto over technical decisions

#### ⚖️ CRO Authority
- **Risk Flags**: Number of escalated risk items
- **Governance Status**: Compliance level (Passing | At Risk)
- **Role**: Enforces risk veto over high-exposure decisions

### System Metrics
- **SLA Compliance**: % of tasks meeting Service Level Agreements
- **Success Rate**: % of bakes completing successfully
- **Cost/Bake (avg)**: Average token cost per completed bake
- **ML Confidence**: Confidence level of ML predictions

### Project Tracking
Embedded from `.claude/memory/pm_project_tracking.md`:
- Open Issues (P0/P1/P2)
- In Progress tasks
- Done items with completion dates

### Escalations
Real-time escalations from governance enforcement:
- Budget exceeded alerts
- Security violations
- Risk threshold breached

---

## Panel 2: Protocol Conversation (Middle Column)

**Purpose**: Show the complete communication protocol between BoringDAO and PizzaForge.

### Message Types

#### PIZZA_REQUEST
- **Flow**: Founder → Maestro
- **Meaning**: New bake requested
- **Body**: Task description, budget, time limit, quality target

#### COST_ESTIMATE_REQUEST
- **Flow**: Maestro → CFO
- **Meaning**: Asking CFO to approve estimated token spend
- **Data**: Estimated tokens, task complexity

#### COST_APPROVAL / COST_DENIAL
- **Flow**: CFO → Maestro
- **Meaning**: Budget decision
- **Data**: Approved tokens, spread analysis, reason

#### PIZZA_STATUS
- **Flow**: Maestro → Founder
- **Meaning**: Real-time update on executing bake
- **Data**: Pizza ID, status (baking/completed), cost, time elapsed

#### PIZZA_COMPLETED
- **Flow**: Maestro → Founder
- **Meaning**: Bake finished successfully
- **Data**: Final cost, time taken, quality score, success probability

#### PIZZA_ALERT / BUDGET_ALERT
- **Flow**: Governance agents → Founder
- **Meaning**: Escalation requiring override
- **Data**: Type (security/risk/budget), severity, reason

#### FOUNDER_MESSAGE
- **Flow**: Founder → System
- **Meaning**: Manual override or approval
- **Data**: Decision, reason, override scope

### Message Log View

Each message shows:
- **From → To**: Sender and receiver
- **Type Badge**: Message type (color-coded)
- **Body**: Short summary of content
- **Timestamp**: ISO 8601 with seconds

**Color Coding**:
- 🟢 Green: Cost approvals, successful completions
- 🔵 Blue: Status updates, routine messages
- 🔴 Red: Escalations, alerts, denied requests
- 🟡 Yellow: Pending decisions

Messages are sorted newest-first (scroll down for conversation history).

---

## Panel 3: PizzaForge Execution (Right Column)

**Purpose**: Monitor pizza baking execution and optimization metrics.

### Active Bakes

For each running or recently completed bake:
- **Pizza Name**: Task description
- **Status Badge**: `baking | completed | burnt`
- **Cost**: Estimated or actual token spend
- **Progress Bar**: % completion (0-100%)
- **Duration**: Time elapsed / estimated

### Ninja Turtles 🐢

Parallel execution capacity tracking:

```
Leonardo (Architecture)    Donatello (Backend)
  🔴 Busy                    🔴 Busy
  2 slices assigned          2 slices assigned

Raphael (QA)              Michelangelo (Frontend)
  🟢 Idle                    🟢 Idle
  0 slices                   0 slices
```

- **Utilization %**: (busy_turtles / 4) * 100
- **Specialty**: Each turtle has a skill-based role
- **Capacity**: Number of subtasks assigned

### Resource Recycling

Results of Phase 4 optimization:
- **Similar Tasks Found**: Count of historical bakes matching current task
- **Best Match Similarity**: % match (0-100%)
- **Tokens Saved**: Reused from archive (green highlight)
- **Overall Savings**: % of original budget recovered

### ML Predictions

Machine learning estimates for the current bake:
- **TTK (Time To Know)**: Estimated execution time in minutes
- **Cost (est.)**: Predicted token spend
- **Success Rate**: Probability of successful completion (%)
- **Quality (est.)**: Probability of hitting quality target (%)

### 30-Day Trends

Historical analytics:
- Cost per bake (trend line)
- Recycling savings % (month-over-month)
- Success rate (7-day rolling average)
- SLA compliance (rolling metric)

---

## API Endpoints

### GET /api/health
Health check for server.

### GET /api/governance-status
BoringDAO governance metrics (CFO/CISO/CRO status).

### GET /api/protocol-messages
All communication messages from inbox:
- PIZZA_REQUEST, COST_ESTIMATE_REQUEST, COST_APPROVAL, etc.
- Returned as JSON array, newest first.

### GET /api/active-bakes
Currently running or recently completed bakes (PIZZA_STATUS messages).

### GET /api/escalations
Pending escalations requiring Founder decision.

### GET /api/boringdao-metrics
BoringDAO-specific metrics:
- Budget (used, limit, %)
- SLA compliance
- Success rate
- Agent status

### GET /api/pizzaforge-metrics
PizzaForge-specific metrics:
- Active/completed bakes
- Turtle capacity
- Recycling stats
- ML predictions

### GET /api/turtle-status
Ninja Turtle capacity and availability.

### GET /api/recycling-report
Resource recycling results (similar tasks found, tokens saved).

### GET /api/predictions/<pizza_id>
ML predictions for a specific pizza.

### GET /api/metrics
Overall system metrics (SLA, success rate, cost averages).

### POST /api/founder/decide
Record Founder decision on escalation:
```json
{
  "pizza_id": "pizza-2026-05-17-001",
  "decision": "approve",
  "reason": "High priority, within risk tolerance"
}
```

---

## Running the Dashboard

### Start the server
```bash
cd .claude/orchestrator
python3 founder_dashboard_server.py
```

Server will start on `http://localhost:8000`

### Access in browser
Open http://localhost:8000 in your web browser.

### Auto-refresh
Dashboard refreshes every 5 seconds automatically.

### Manual refresh
Press F5 or Cmd+R to force refresh.

---

## Dashboard Flow: PIZZA_REQUEST → Decision

Here's how the dashboard shows the complete flow from request to decision:

```
1. PIZZA_REQUEST arrives
   Founder → Maestro | Protocol panel: NEW_REQUEST shown

2. Maestro decomposes and estimates
   Maestro → CFO | Protocol: COST_ESTIMATE_REQUEST (68K tokens estimated)

3. CFO reviews budget
   CFO checks: daily spend 68K + estimated 68K = 136K > 100K limit
   CFO → Maestro | Protocol: COST_DENIAL (exceeds budget)

4. Maestro escalates spread to Founder
   Maestro → Founder | Protocol: ESCALATION (68K → 136K = 68K spread = 100%)
   Left panel: ALERTS shows 1 escalation pending

5. Founder sees escalation in Left panel
   - Budget showing 136% if approved
   - Escalation listed with reason
   - Founder can APPROVE, DEFER, or REJECT

6. Founder approves with override
   Founder → System | Protocol: FOUNDER_MESSAGE (OVERRIDE approved)

7. Maestro proceeds with Phase 4 optimization
   - Iron Triangle calibration
   - Ninja Turtle assignment → Right panel updates
   - Resource recycling → Tokens saved displayed
   - ML predictions → Success probability shown

8. Bake starts execution
   Right panel: ACTIVE BAKES section shows pizza with progress bar
   Protocol: PIZZA_STATUS messages appear every 30 seconds

9. Bake completes
   Protocol: PIZZA_COMPLETED message
   Right panel: Bake moves to "completed" status
   Budget updated in Left panel (actual cost vs estimate)

10. Founder reviews outcome
    Metrics updated: SLA compliance, success rate, avg cost/bake
```

---

## Layout Details

### Responsive Design
- 3-column grid with fixed width on large screens
- Panels are scrollable independently
- Timestamp updates in real-time (top center)

### Colors & Styling
- **Background**: Dark blue-gray gradient (#0f172a → #1e293b)
- **Text**: Light slate (#e2e8f0)
- **Accents**: Blue (#60a5fa) and Purple (#a78bfa)
- **Status**: Green (#34d399), Red (#f87171), Yellow (#fbbf24)

### Scrolling
Each panel scrolls independently:
- **Left**: DAO metrics + escalations + project tracking
- **Middle**: Message log (grows as messages arrive)
- **Right**: Active bakes, turtles, recycling, predictions, trends

---

## Troubleshooting

### Dashboard not loading
- Check Flask server is running: `python3 founder_dashboard_server.py`
- Check port 8000 is accessible: `curl http://localhost:8000`
- Verify `.claude/inbox/` and `.claude/alerts/` directories exist

### No messages in protocol panel
- No messages have been sent yet
- Check `.claude/inbox/` for JSON files
- Messages need valid `type` field matching allowed types

### Budget bar stuck at 0%
- Check `daily_budget` metric is being returned from API
- Verify governance status endpoint: `curl http://localhost:8000/api/governance-status`

### Turtle capacity not updating
- Bakes not yet started (turtles idle by default)
- Assign tasks to activate turtles
- Check turtle status endpoint returns valid data

---

## Files

- **HTML UI**: `.claude/orchestrator/founder_dashboard.html` (653 lines)
- **Flask Backend**: `.claude/orchestrator/founder_dashboard_server.py` (251 lines)
- **Launch Config**: `~/Library/LaunchAgents/com.boringdao.orchestrator.plist`

---

## Next Steps

1. **Live data**: Connect API endpoints to real orchestrator state (currently mock)
2. **Message persistence**: Store protocol messages in database for audit trail
3. **Alerts**: Add sound/browser notifications for escalations
4. **Reporting**: Generate daily Founder reports (already in template)
5. **Mobile**: Add responsive design for mobile viewing
