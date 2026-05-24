# Boring DAO Database Schema

Complete SQLite database schema for Boring DAO + PizzaForge system.

**Database File**: `.claude/data/boringdao.db`  
**Schema File**: `.claude/orchestrator/boringdao_db.py`

---

## Table Organization (26 Tables)

### 1. STANDUPS & DECISIONS (3 tables)

#### `standups`
Executive standup sessions with discussion topics.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | standup-2026-05-17T12-00-00 |
| topic | TEXT | "Partnership Strategy" |
| started_at | TEXT | ISO 8601 timestamp |
| ended_at | TEXT | NULL until completed |
| duration_seconds | INTEGER | 15 min max = 900 sec |
| participants | TEXT | JSON array of agent names |
| status | TEXT | active / completed |
| created_at | TEXT | Insertion timestamp |

#### `standup_messages`
Real-time discussion thread from standups.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| standup_id | TEXT | FK to standups |
| speaker | TEXT | "ceo", "cfo", etc. |
| turn | INTEGER | 1st speaking turn, 2nd turn, etc. |
| message | TEXT | What the speaker said |
| timestamp | TEXT | When the message was recorded |

#### `action_items`
TODOs extracted from standup discussions.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| standup_id | TEXT | FK to standups |
| description | TEXT | "Prepare cost analysis..." |
| owner | TEXT | Agent assigned (nullable) |
| priority | TEXT | high / medium / low |
| status | TEXT | pending / in_progress / completed |
| due_date | TEXT | ISO 8601 deadline |
| completed_at | TEXT | When finished |
| created_at | TEXT | Insertion timestamp |

#### `decisions`
Strategic decisions made by leadership.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | decision-2026-05-17-001 |
| decision_id | TEXT UNIQUE | Unique identifier |
| type | TEXT | approval / denial / override |
| requester | TEXT | Who asked |
| decider | TEXT | Who decided (cfo, ciso, cro) |
| status | TEXT | pending / approved / rejected |
| rationale | TEXT | Why this decision |
| timestamp | TEXT | When decided |
| created_at | TEXT | Insertion timestamp |

---

### 2. PIZZA WORKFLOW (3 tables)

#### `pizzas`
Core pizza (task) tracking from REQUEST through COMPLETION.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | pizza-2026-05-17-e2e-001 |
| pizza_name | TEXT | "2FA Feature" |
| task | TEXT | Full task description |
| status | TEXT | baking / completed / burnt |
| phase | TEXT | decomposed / phase4_optimization / baking |
| recipe_tokens | INTEGER | Budget from PIZZA_REQUEST |
| recipe_time_seconds | INTEGER | Max bake time |
| recipe_quality_target | REAL | 0.93 = 93% |
| created_at | TEXT | Request timestamp |
| completed_at | TEXT | Completion timestamp |
| cost_estimate | INTEGER | Estimated tokens |
| cost_actual | INTEGER | Actual tokens used |
| success | BOOLEAN | NULL / TRUE / FALSE |
| quality_score | REAL | Final quality (0.0-1.0) |

#### `pizza_status_updates`
Real-time progress during baking.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| pizza_id | TEXT | FK to pizzas |
| status | TEXT | decomposed / baking / done |
| phase | TEXT | Current phase |
| progress_percent | INTEGER | 0-100% |
| tokens_used | INTEGER | So far |
| elapsed_time_seconds | INTEGER | So far |
| timestamp | TEXT | When recorded |

#### `pizza_metrics`
Arbitrary metrics from bake execution.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| pizza_id | TEXT | FK to pizzas |
| metric_name | TEXT | "llm_calls", "cache_hits", etc. |
| metric_value | TEXT | JSON or scalar |
| timestamp | TEXT | When recorded |

---

### 3. PHASE 4 OPTIMIZATION (4 tables)

#### `phase4_optimization`
Iron Triangle calibration scores.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| pizza_id | TEXT | FK to pizzas |
| iron_triangle_score | INTEGER | 0-100 |
| cost_weight | REAL | 0.33 = 33% |
| time_weight | REAL | 0.33 = 33% |
| quality_weight | REAL | 0.34 = 34% |
| success_threshold | INTEGER | Min score to proceed |
| optimization_status | TEXT | running / complete |
| timestamp | TEXT | When calculated |

#### `turtle_assignments`
Ninja Turtle parallel execution assignments.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| pizza_id | TEXT | FK to pizzas |
| turtle_name | TEXT | leonardo / donatello / raphael / michelangelo |
| specialty | TEXT | architecture / backend / qa / frontend |
| slices_assigned | INTEGER | Number of subtasks |
| status | TEXT | idle / busy / done |
| timestamp | TEXT | When assigned |

#### `resource_recycling`
Cost savings from reusing similar past tasks.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| pizza_id | TEXT | FK to pizzas |
| similar_tasks_found | INTEGER | How many matches |
| best_match_pizza_id | TEXT | pizza-2026-05-15-001 |
| best_match_similarity | REAL | 0.92 = 92% match |
| tokens_saved | INTEGER | Budget recovered |
| savings_pct | REAL | 16.0 = 16% savings |
| sources | TEXT | JSON array of pizza IDs |
| timestamp | TEXT | When calculated |

#### `ml_predictions`
Machine learning estimates for bake outcomes.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| pizza_id | TEXT | FK to pizzas |
| predicted_tokens | INTEGER | Estimated spend |
| predicted_time_seconds | INTEGER | Estimated duration |
| success_probability | REAL | 0.87 = 87% success |
| quality_achievability | REAL | 0.89 = 89% quality |
| confidence | REAL | Model confidence (0.0-1.0) |
| recommendation | TEXT | "Proceed", "High risk", etc. |
| training_data_points | INTEGER | Samples used for prediction |
| timestamp | TEXT | When predicted |

---

### 4. BUDGET & COST TRACKING (3 tables)

#### `budget_daily`
Daily token budget accounting.

| Column | Type | Notes |
|--------|------|-------|
| date | TEXT PRIMARY KEY | 2026-05-17 |
| limit_tokens | INTEGER | 100,000 = daily cap |
| used_tokens | INTEGER | Actual spend |
| pizza_count | INTEGER | Number of bakes today |
| success_rate | REAL | % successful |
| created_at | TEXT | Insertion timestamp |

#### `cost_logs`
Detailed cost tracking per agent/task.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| date | TEXT | 2026-05-17 |
| agent_name | TEXT | "ceo", "developers_lead" |
| task_id | TEXT | Unique task ID |
| pizza_id | TEXT | FK to pizzas (nullable) |
| tokens_used | INTEGER | Actual consumption |
| cost_usd | REAL | Dollar equivalent |
| model_tier | TEXT | opus / sonnet / haiku |
| notes | TEXT | Context |
| timestamp | TEXT | When logged |

#### `cost_estimates`
CFO cost approval requests & decisions.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | est-001 |
| requester | TEXT | Agent asking for approval |
| task_description | TEXT | What it's for |
| estimated_tokens | INTEGER | Requested budget |
| estimated_cost_usd | REAL | Dollar estimate |
| status | TEXT | pending / approved / denied |
| approved_tokens | INTEGER | CFO approved amount |
| spread_tokens | INTEGER | Overage requested |
| spread_pct | REAL | % over budget |
| reason | TEXT | CFO approval reason |
| timestamp | TEXT | When requested |
| created_at | TEXT | Insertion timestamp |

---

### 5. GOVERNANCE (4 tables)

#### `governance_decisions`
CFO/CISO/CRO veto decisions & approvals.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | gov-001 |
| pizza_id | TEXT | FK to pizzas (nullable) |
| decision_type | TEXT | cost_approval / security_veto / risk_flag |
| decision_maker | TEXT | "cfo", "ciso", "cro" |
| decision_value | TEXT | approved / denied / escalated |
| reason | TEXT | Why this decision |
| impact | TEXT | Consequences |
| timestamp | TEXT | When decided |

#### `budget_alerts`
Budget overrun warnings & escalations.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | alert-001 |
| date | TEXT | 2026-05-17 |
| alert_type | TEXT | budget_exceeded / threshold_warning |
| severity | TEXT | critical / warning / info |
| daily_used | INTEGER | Tokens spent |
| daily_limit | INTEGER | Token cap |
| amount_exceeded | INTEGER | Overage |
| reason | TEXT | What triggered it |
| action_taken | TEXT | Response from CFO |
| timestamp | TEXT | When triggered |

#### `security_incidents`
Security findings & vulnerabilities.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | sec-001 |
| pizza_id | TEXT | FK to pizzas (nullable) |
| incident_type | TEXT | vulnerability / audit_finding |
| severity | TEXT | critical / high / medium / low |
| description | TEXT | What went wrong |
| remediation | TEXT | How to fix |
| resolved | BOOLEAN | Fixed? |
| resolved_at | TEXT | When fixed |
| timestamp | TEXT | When found |

#### `risk_assessments`
CRO risk evaluations.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | risk-001 |
| pizza_id | TEXT | FK to pizzas (nullable) |
| risk_type | TEXT | execution / compliance / market |
| severity | TEXT | high / medium / low |
| probability | REAL | 0.75 = 75% likely |
| impact_score | INTEGER | 1-10 |
| mitigation | TEXT | How to reduce |
| status | TEXT | open / mitigated / accepted |
| timestamp | TEXT | When assessed |

---

### 6. AGENT ACTIVITY & SESSIONS (3 tables)

#### `agent_sessions`
Individual agent work sessions.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | session-uuid |
| agent_name | TEXT | "ceo", "developers_lead" |
| agent_role | TEXT | "Strategy & Goals" |
| model_tier | TEXT | opus / sonnet / haiku |
| session_type | TEXT | standup / task / ping |
| status | TEXT | active / completed |
| started_at | TEXT | Session start |
| ended_at | TEXT | Session end |
| duration_seconds | INTEGER | How long it ran |
| tokens_used | INTEGER | Consumption |
| cost_usd | REAL | Dollar cost |
| created_at | TEXT | Insertion timestamp |

#### `agent_status`
Current status of all agents.

| Column | Type | Notes |
|--------|------|-------|
| agent_name | TEXT PRIMARY KEY | "ceo" |
| last_activity | TEXT | Last activity timestamp |
| status | TEXT | idle / active |
| current_task | TEXT | What it's doing now |
| model_tier | TEXT | opus / sonnet / haiku |
| tokens_used_today | INTEGER | Daily consumption |
| sessions_today | INTEGER | Count |
| updated_at | TEXT | Last update |

#### `agent_relationships`
Organizational hierarchy & communication.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PRIMARY KEY | Auto-increment |
| agent_name | TEXT | "ceo" |
| reports_to | TEXT | "founder" |
| supervises | TEXT | JSON array of agent names |
| peer_agents | TEXT | JSON array of peers |
| created_at | TEXT | Insertion timestamp |

---

### 7. PROTOCOL MESSAGES (2 tables)

#### `protocol_messages`
All inter-agent communication (inbox messages).

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | msg-uuid |
| message_type | TEXT | PIZZA_REQUEST / COST_ESTIMATE_REQUEST / PIZZA_COMPLETED |
| sender | TEXT | From agent/system |
| receiver | TEXT | To agent/system |
| pizza_id | TEXT | FK to pizzas (nullable) |
| subject | TEXT | Brief summary |
| body | TEXT | Full content |
| data | JSON | Additional fields |
| timestamp | TEXT | When sent |

#### `escalations`
Escalation messages requiring urgent attention.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | esc-001 |
| pizza_id | TEXT | FK to pizzas (nullable) |
| escalation_type | TEXT | budget_exceeded / security_issue / risk_flag |
| severity | TEXT | critical / high / medium / low |
| from_agent | TEXT | Who escalated |
| to_agent | TEXT | To whom (usually founder) |
| subject | TEXT | Brief summary |
| reason | TEXT | Why escalated |
| status | TEXT | pending / resolved |
| resolved_at | TEXT | When addressed |
| timestamp | TEXT | When escalated |

---

### 8. PROJECT TRACKING (2 tables)

#### `project_items`
Tasks, issues, and work items.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | TASK-042 |
| item_type | TEXT | task / issue / epic |
| title | TEXT | "Implement Phase 4" |
| description | TEXT | Full details |
| status | TEXT | pending / in_progress / done |
| priority | TEXT | p0 / p1 / p2 |
| owner | TEXT | Agent assigned |
| started_at | TEXT | Work start |
| completed_at | TEXT | Work end |
| created_at | TEXT | Created date |
| updated_at | TEXT | Last change |

#### `project_milestones`
Milestone tracking & completion.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PRIMARY KEY | milestone-001 |
| name | TEXT | "Phase 3 Complete" |
| target_date | TEXT | ISO 8601 deadline |
| status | TEXT | pending / in_progress / done |
| items_completed | INTEGER | Tasks done |
| items_total | INTEGER | Total tasks |
| created_at | TEXT | Insertion timestamp |

---

### 9. ORGANIZATION STRUCTURE (2 tables)

#### `agents`
Agent configuration & metadata.

| Column | Type | Notes |
|--------|------|-------|
| name | TEXT PRIMARY KEY | "ceo" |
| role | TEXT | "Strategy & Goals" |
| team | TEXT | "Executive" |
| model_tier | TEXT | opus / sonnet / haiku |
| status | TEXT | active / inactive |
| direct_reports | TEXT | JSON array of agent names |
| reports_to | TEXT | "founder" |
| specialty | TEXT | Expertise area |
| created_at | TEXT | Insertion timestamp |

#### `teams`
Team groupings & leadership.

| Column | Type | Notes |
|--------|------|-------|
| name | TEXT PRIMARY KEY | "Executive" |
| leader | TEXT | Agent name |
| member_count | INTEGER | # of agents |
| focus_area | TEXT | What they do |
| created_at | TEXT | Insertion timestamp |

---

## API Usage Examples

### Insert a pizza
```python
from boringdao_db import insert_record

insert_record('pizzas', {
    'id': 'pizza-2026-05-17-001',
    'pizza_name': '2FA Feature',
    'task': 'Implement two-factor auth',
    'status': 'baking',
    'phase': 'phase4_optimization',
    'recipe_tokens': 50000,
    'recipe_time_seconds': 7200,
    'recipe_quality_target': 0.93,
    'created_at': '2026-05-17T12:00:00Z'
})
```

### Query pizzas by status
```python
from boringdao_db import query_records

baking_pizzas = query_records('pizzas', "status = 'baking'")
```

### Update a pizza
```python
from boringdao_db import update_record

update_record('pizzas', {
    'status': 'completed',
    'cost_actual': 37800,
    'quality_score': 0.91,
    'completed_at': '2026-05-17T13:45:00Z'
}, "id = 'pizza-2026-05-17-001'")
```

### Log costs
```python
from boringdao_db import insert_record

insert_record('cost_logs', {
    'date': '2026-05-17',
    'agent_name': 'developers_lead',
    'pizza_id': 'pizza-2026-05-17-001',
    'tokens_used': 37800,
    'cost_usd': 18.90,
    'model_tier': 'sonnet',
    'timestamp': '2026-05-17T13:45:00Z'
})
```

---

## Views (Recommended)

While SQLite doesn't have perfect support for complex views, consider these logical groupings:

### Active Bakes
```sql
SELECT * FROM pizzas WHERE status IN ('decomposed', 'baking') ORDER BY created_at DESC;
```

### Daily Budget Report
```sql
SELECT date, limit_tokens, used_tokens, pizza_count, success_rate 
FROM budget_daily ORDER BY date DESC LIMIT 7;
```

### Agent Activity
```sql
SELECT agent_name, COUNT(*) as sessions, SUM(tokens_used) as total_tokens
FROM agent_sessions WHERE DATE(started_at) = '2026-05-17'
GROUP BY agent_name;
```

### Governance Decisions
```sql
SELECT * FROM governance_decisions 
WHERE DATE(timestamp) = '2026-05-17' 
ORDER BY timestamp DESC;
```

---

## Indices (Performance)

Consider adding indices for frequent queries:

```sql
CREATE INDEX IF NOT EXISTS idx_pizzas_status ON pizzas(status);
CREATE INDEX IF NOT EXISTS idx_pizzas_created ON pizzas(created_at);
CREATE INDEX IF NOT EXISTS idx_standups_status ON standups(status);
CREATE INDEX IF NOT EXISTS idx_cost_logs_date ON cost_logs(date);
CREATE INDEX IF NOT EXISTS idx_agents_status ON agent_status(status);
```

---

## Maintenance

### Backup
```bash
cp .claude/data/boringdao.db .claude/data/boringdao.db.backup
```

### Archive Old Records
```python
# Move old pizzas to archive table
DELETE FROM pizzas WHERE DATE(completed_at) < '2026-04-17';
```

### Reset for Testing
```bash
rm .claude/data/boringdao.db
python3 .claude/orchestrator/boringdao_db.py
```

---

## Summary

**Total Tables**: 26  
**Total Columns**: 200+  
**Primary Coverage**:
- ✅ Executive standups & decisions
- ✅ Complete pizza workflow
- ✅ Phase 4 optimization metrics
- ✅ Budget & cost tracking
- ✅ Governance (CFO/CISO/CRO)
- ✅ Agent sessions & activity
- ✅ Protocol messages
- ✅ Project tracking
- ✅ Organization structure

All data persists to SQLite for audit, reporting, and historical analysis.
