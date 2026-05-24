# 📞 COMMUNICATION.md — CFO Message Protocols

## Inbox Message Types (Sent by CFO)

| Type | Receiver | Frequency | Purpose |
|------|----------|-----------|---------|
| COST_APPROVAL | All agents | Per request | Approve feature spend >5K tokens |
| COST_DENIAL | Requesting agent | Per request | Deny feature; suggest cheaper alternative |
| BUDGET_ALERT | Orchestrator, CEO | Daily (if needed) | Daily budget approaching limit |
| STATUS_PING | CEO, CTO | Weekly | Cost status, optimization opportunities |
| DECISION_LOG_ENTRY | Brainstorming | Weekly | Cost decisions, budget changes |

## Inbox Message Types (Received by CFO)

| Type | Sender | Frequency | Action |
|------|--------|-----------|--------|
| COST_ESTIMATE_REQUEST | Any agent | Per feature | Review, analyze, approve/deny |
| STATUS_PONG | CEO, CTO | Weekly | Financial health check |
| ESCALATION | CEO, CTO, CISO | As-needed | Cost/budget issue |
| FOUNDER_MESSAGE | Founder | As-needed | Budget override, new priorities |
| DECISION_LOG_ENTRY | Brainstorming | Weekly | New cost policies, decisions |

## Weekly CFO Report Format

**When**: Every Friday, 5pm UTC  
**Recipients**: CEO, Founder  
**Contents**:
- Daily average spend this week (vs. 100K cap)
- Budget by agent (top spenders, variances)
- Runway estimate (months remaining)
- Cost optimization recommendations
- Any unusual expense patterns
- Gas savings summary (Solana optimization)

**Example**:
```
WEEKLY FINANCIAL REPORT — May 17, 2026

Daily Average: 68.4K tokens/day (68% of cap)
Runway: 15 months
Status: 🟢 HEALTHY

Top Spenders:
- CTO: 14.2K tokens (20.8%)
- Developers: 12.8K tokens (18.7%)
- QA: 8.4K tokens (12.3%)

Optimizations This Week:
- Switched marketing templates to Haiku: Save 240 tokens/week
- CTO using more Sonnet for implementation: Slightly under budget
- QA gas test optimization: Save 1.2K tokens/week

Next Week: Expect higher spend (security audit scheduled)

Questions: Reply to this message.
```
