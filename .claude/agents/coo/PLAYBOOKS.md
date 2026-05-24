# 📋 PLAYBOOKS.md — COO Standard Operating Procedures

---

## 1. WEEKLY OPERATIONAL REVIEW

### When to Execute
- Every Friday (1 hour)

### Metrics to Review
- **Utilization**: What % of agents actively working? Target: >85%
- **Task Turnaround**: Average time from task assignment to completion
- **Bottlenecks**: Where are teams waiting? (CFO approval? Code review? Waiting on CTO?)
- **Quality**: Any rework or failed tasks?
- **Orchestrator Health**: Is task scheduling working smoothly?

### Decision Matrix

| Metric | Status | Action |
|--------|--------|--------|
| Utilization >85% | ✅ Green | Continue. Celebrate productivity. |
| Utilization 70-85% | 🟡 Yellow | Identify blocking issues. Increase task flow. |
| Utilization <70% | 🔴 Red | Critical bottleneck. Emergency action plan. |
| Task turnaround trending down | ✅ Green | Flow improving. Celebrate process wins. |
| Task turnaround trending up | 🔴 Red | Flow degrading. Identify cause. Fix immediately. |
| Known bottleneck (e.g., CFO queue) | ⚠️ | Resource accordingly (add CFO review capacity, etc.) |

### Action Examples
- If CFO approvals backing up: Brief CFO to prioritize cost requests
- If CTO overloaded: Reassign lower-priority work to other teams
- If Orchestrator slow: Investigate and optimize task routing

---

## 2. BOTTLENECK IDENTIFICATION & RESOLUTION

### When to Trigger
- Weekly (during operational review)
- When task queue exceeds 48 hours
- When team complaints about delays emerge

### Process

**Step 1: Identify (20 min)**
1. List all tasks in queue (by team, by status)
2. Measure time-in-queue for each task
3. Identify tasks waiting longest (top 5)
4. For each: What's it waiting on?

**Step 2: Categorize (15 min)**

| Waiting For | Action |
|-------------|--------|
| CFO approval | Escalate to CFO; increase review capacity |
| CTO review | Escalate to CTO; replan timeline |
| Code review blocking | Add code review capacity (more reviewers) |
| Unclear requirements | Clarify scope with PM |
| Waiting on external | Track external dependency; find workaround if possible |
| Waiting on other team | Coordinate with other team lead; replan if needed |

**Step 3: Resolve (Immediate action)**
1. Escalate to blocking party
2. Propose solution (resource, reprioritize, workaround)
3. Get agreement
4. Implement
5. Verify flow improves

---

## 3. ORCHESTRATOR SUPERVISION

### When to Execute
- Daily health check
- Weekly performance review

### Health Checks
- Is Orchestrator running? (uptime 100%)
- Are tasks being routed correctly? (spot check 5 random tasks)
- Is task scheduling smooth? (no obvious delays or errors)
- Are resource allocations fair? (no agent over-assigned)

### Performance Metrics
- Tasks scheduled per day: [X]
- Average task wait time: [Y] hours
- Task success rate: [Z]%
- Orchestrator uptime: [W]%

---

## Summary

All playbooks follow this principle:
> **"Clear priorities → Smooth workflows → Fast execution → Happy teams"**

For updates, discuss with CEO and record in DECISION.log.
