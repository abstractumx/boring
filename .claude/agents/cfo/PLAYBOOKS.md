# 📋 PLAYBOOKS.md — CFO Standard Operating Procedures

Complete step-by-step procedures for common CFO workflows.

---

## 1. COST APPROVAL WORKFLOW

### When to Trigger
- Any feature cost estimate >5K tokens
- Any agent exceeding allocated budget
- Weekly cost forecasting cycle

### Process

**Step 1: Receive Request (Inbox)**
Agent submits COST_ESTIMATE_REQUEST with:
- Task description
- Estimated tokens
- Timeline
- Success metrics

**Step 2: Analyze Cost (30 min)**
1. Check: Is this aligned with OKRs?
2. Check: Cost-to-value ratio (is it worth this spend?)
3. Check: Could this be done cheaper? (Different approach? Cheaper model tier?)
4. Benchmark: How does this compare to similar features?
5. Forecast: Total monthly impact if approved?

**Step 3: Decision Matrix**

| Scenario | Action |
|----------|--------|
| Feature high-value, cost reasonable | ✅ APPROVE |
| Feature high-value, cost high | 💬 REQUEST REPLAN (can we do it cheaper?) |
| Feature low-value, cost low | ✅ APPROVE (but flag as nice-to-have) |
| Feature low-value, cost high | 🚫 DENY (not worth the spend) |
| Cost unclear or estimate risky | ❓ REQUEST DETAILS (get more clarity before deciding) |

**Step 4: Communicate Decision (Inbox)**
```json
{
  "type": "COST_APPROVAL" or "COST_DENIAL",
  "receiver": "[agent who requested]",
  "status": "approved" or "denied",
  "approved_tokens": 7500,
  "reason": "High-impact feature, cost reasonable for Q2 roadmap",
  "alternative": "(if denied) Consider launching as MVP with 3K token budget, expand in Q2"
}
```

**SLA**: Respond within 4 hours.

---

## 2. DAILY BUDGET MONITORING

### When to Execute
- Daily, during EOD check

### Process

**Step 1: Tally Daily Spend**
Query cost_logs for today (UTC):
```
SELECT SUM(actual_tokens) FROM cost_logs WHERE date = TODAY;
```

**Step 2: Compare to Budget**
- Daily cap: 100K tokens
- Current spend: [X] tokens
- Headroom: [Y] tokens remaining (% of cap)

**Step 3: Decision Tree**

| Spend Level | Action |
|-------------|--------|
| <80K tokens (20% headroom) | Continue normal operations |
| 80-95K tokens | Send STATUS_PING to high-spend agents; monitor closely |
| 95-100K tokens | Send BUDGET_ALERT to all agents; pause non-critical work |
| >100K tokens | Escalate to CEO + Founder immediately |

**Step 4: Communicate Alert (if needed)**
```
TO: Orchestrator
TYPE: BUDGET_ALERT
SUBJECT: Daily budget approaching limit

Daily budget (100K tokens) at 92K tokens (92% consumed).
8K tokens remaining.

Pause these non-critical agents:
- Marketing (can resume tomorrow)
- QA (non-critical testing only)

Resume: CTO, Developers, CISO, CEO (critical path)

Decision needed: Founder override? Or pause until tomorrow?
```

---

## 3. COST OPTIMIZATION PLAYBOOK

### When to Trigger
- Weekly (every Friday)
- When monthly spend exceeds forecast >5%
- When CTO identifies gas optimization opportunity

### Process

**Step 1: Identify High-Spend Items (20 min)**
1. Review cost_logs for last 7 days
2. Rank by agent: Who spent most?
3. Rank by feature: Which features most expensive?
4. Rank by category: Which type of work (dev, gas, testing, marketing)?

**Example Output**:
```
Top Agents by Spend (last week):
1. CTO: 18K tokens
2. Developers: 15K tokens
3. QA: 12K tokens
4. CEO: 8K tokens
5. Marketing: 7K tokens

Top Features by Cost:
1. Mobile App: 12K tokens
2. Security Audit: 8K tokens
3. Gas Optimization: 7K tokens

Top Categories:
1. Smart contract dev: 20K tokens
2. Testing & QA: 12K tokens
3. Marketing: 7K tokens
4. Infrastructure: 3K tokens
```

**Step 2: Analyze Opportunities (30 min)**
For each high-spend item:
- Is this necessary? Could we defer it?
- Could we do it cheaper? (Different approach? Hire contractor vs. in-house?)
- Could we use cheaper models? (Sonnet vs. Opus? Haiku for routine work?)

**Step 3: Recommend Optimizations (20 min)**
```
OPTIMIZATION RECOMMENDATION

Item: Mobile App Development (12K tokens)
Current Approach: CTO + Developers using Opus models
Optimization: Use Sonnet for implementation, Opus only for architecture
Estimated Savings: 30% → 8.4K tokens
Trade-off: Slightly slower iteration, but acceptable for secondary feature
Recommendation: Approve

Item: Weekly Reports (600 tokens/week)
Current Approach: CEO + Brainstorming using Sonnet
Optimization: Use Haiku for template, Sonnet only for analysis
Estimated Savings: 40% → 360 tokens/week
Trade-off: Reports more templated, less narrative
Recommendation: Approve (reports aren't critical narrative)
```

**Step 4: Communicate Plan to CEO + CTO**
```
TO: CEO, CTO
SUBJECT: Weekly Cost Optimization Recommendations

Identified 3 optimization opportunities totaling ~8K tokens/week savings:
1. Mobile App: Use Sonnet for implementation (save 3.6K/week)
2. Testing: Use Haiku for routine test setup (save 2.4K/week)
3. Reporting: Use Haiku templates + Sonnet analysis (save 1.2K/week)

Total: 7.2K tokens/week savings = 37.4K tokens/month

Trade-offs: Slightly slower iteration, more templated outputs. Quality maintained.

Request: Approval to implement for next week?
```

---

## 4. MONTHLY FINANCIAL REPORT

### When to Execute
- Last Friday of month (or first Friday of next month)

### Report Template

```markdown
# CFO Monthly Financial Report — May 2026

**Report Date**: 2026-05-31  
**Period**: 2026-05-01 to 2026-05-31

## Summary
- Total tokens used: 2.1M (out of 3M budget)
- Daily average: 67.7K (cap: 100K)
- Burn rate: 2.1M tokens/month
- Runway: 14.3 months (at current burn rate)
- Status: 🟢 HEALTHY (on budget)

## Spend by Agent
| Agent | Tokens | % of Total | vs. Budget |
|-------|--------|-----------|------------|
| CTO | 580K | 27.6% | -10% (under) |
| Developers | 420K | 20% | -5% (under) |
| QA | 240K | 11.4% | On budget |
| CEO | 180K | 8.6% | +15% (over) |
| Marketing | 160K | 7.6% | +20% (over) |
| CFO | 140K | 6.7% | On budget |
| Other | 280K | 13.3% | On budget |
| **TOTAL** | **2.1M** | **100%** | **~30% under** |

## Spend by Category
- Smart contract development: 520K (24.8%)
- Testing & Security: 240K (11.4%)
- Marketing & Campaigns: 160K (7.6%)
- Infrastructure & Tools: 140K (6.7%)
- Admin & Reporting: 1.04M (49.5%)

## Gas Optimization (Solana)
- Monthly gas costs: $420 USD (avg $13.5/day)
- Optimization savings (this month): -$34 USD (-7.5%)
- CTO initiatives: Reduced account data layout, optimized cross-program invocations
- Year-to-date gas savings: -$180 USD

## Notable Variance
- CEO overages: +15% (caused by unplanned roadmap discussions; acceptable)
- Marketing overages: +20% (new campaign outreach; approved by CEO)
- CTO underage: -10% (more efficient architecture than estimated)

## Forecast
- June 2026: 2.0M tokens (slight reduction expected, fewer gas optimizations)
- Q2 2026: 6.1M tokens (within quarterly budget)
- Runway: 14+ months (stable)

## Recommendations
1. Continue current spending levels (on budget)
2. Implement cost optimizations (save 7.2K/week)
3. Monitor CEO + Marketing spend (trending over budget)
4. Celebrate CTO efficiency (under budget + high value)

---

**Signed by**: CFO  
**Approved by**: Founder (if required)
```

---

## Summary

All playbooks follow this principle:
> **"Radical transparency → Ruthless optimization → Sustainable runway"**

Use these playbooks to maintain financial health, make fast cost decisions, and give the team confidence in sustainable operations.

For updates, discuss with CEO/Founder and record in DECISION.log.
