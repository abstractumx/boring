# Budget Policy & Cost Management

Owned and enforced by the **CFO Agent**.

## Budget Caps

| Period | Limit | Soft Warning | Hard Alert | Notes |
|--------|-------|--------------|------------|-------|
| UTC day | 100K tokens | 75K (75%) | 100K (100%) | All agents combined |
| Per task | 5K tokens | (automatic escalation) | Cost approval required | Triggers COST_ESTIMATE_REQUEST |

## Cost Estimation Thresholds

Any planned action estimated to consume **>5,000 tokens** must:

1. Trigger a `COST_ESTIMATE_REQUEST` to the CFO.
2. Wait for a `COST_APPROVAL` or `COST_DENIAL`.
3. Proceed only on approval (or Founder override).

This applies to:
- LLM inference calls (input + output tokens)
- Blockchain gas estimation (converted to token equivalents by Lead Dev)
- External API calls (token count estimated by agent)

## Model Tier Assignment Policy

The CFO can recommend or mandate agent downshifts per task:

| Tier | Model | Cost (approx) | Best for |
|------|-------|---------------|----------|
| Premium | claude-opus-4-7 | $15.00/$75.00 per MTok in/out | Architecture, financial modeling, security |
| Standard | claude-sonnet-4-6 | $3.00/$15.00 per MTok in/out | Feature code, PRDs, test authoring |
| Economy | claude-haiku-4-5 | $1.00/$5.00 per MTok in/out | Status pings, summaries, logging |

**Default assignments** (per `config.yaml`):
- **CEO, CTO, Brainstorming**: Standard (Sonnet) unless modeling/security needed.
- **PM, Marketing**: Standard (Sonnet) for PRDs and campaigns.
- **Dev, QA**: Standard (Sonnet) for code; Economy (Haiku) for test logging.
- **Orchestrator**: Economy (Haiku) for pings; Standard for escalations.
- **CFO**: Premium (Opus) for financial modeling; Standard for routine reporting.

The CFO may issue a **downshift directive** if budget is approaching cap:
"All agents except CFO, Orchestrator, Founder shift to Haiku for non-critical work."

## Cost Tracking & Logging

Every agent logs its actual token usage and cost to `cost_logs/agent_costs_<date>.json`
after each task completes.

**Log schema**:
```json
{
  "date": "2025-05-15",
  "agent": "dev",
  "task_id": "task-20250515-pm-001",
  "model": "claude-sonnet-4-6",
  "input_tokens": 3200,
  "output_tokens": 5100,
  "cost_usd": 0.18,
  "duration_seconds": 240,
  "cost_per_second": 0.00075,
  "notes": "Implement user auth module"
}
```

The CFO aggregates these daily, producing:
1. **Daily cost summary** (by agent, by model, by category).
2. **Cost-per-task metrics** (cost/output quality, cost per feature, cost per test).
3. **Weekly financial health report** to the Founder.

## Budget Alert Thresholds

| Threshold | Trigger | Action |
|-----------|---------|--------|
| >75% daily cap | Soft warning | CFO sends advisory to Orchestrator & Founder |
| ≥100% daily cap | Hard limit | CFO sends `BUDGET_ALERT` + pause directive to Orchestrator |
| Exemptions on pause | Orchestrator, CFO, Founder Interface | These agents continue even if cap breached |

## Overrides & Exceptions

**Founder override**: The Founder can approve spending beyond the cap by writing
an override message to `.claude/alerts/`. Example:
```
OVERRIDE | 2025-05-15T16:00:00Z | founder | budget_exceeded | Override daily cap
Reason: CEO pitch to Series A investors requires premium modeling.
Approval for additional 20K tokens: approved.
```

The Orchestrator and CFO will respect this and continue assigning work.

## Valuation Model (CFO-maintained)

The CFO maintains a simple valuation model for Boring DAO:

**Inputs**:
- Milestones completed (from `decisions.log`)
- Estimated user adoption (from Marketing)
- Comparable DAO valuations (external market data)
- Token economics (CTO-provided)

**Output**: Monthly valuation report. Example:

```
Monthly Valuation Report — May 2025
===================================
Baseline (pre-launch): $0 (not yet tradeable)

Scenario A (features on-track):
  - Governance contracts: beta launch Q2 2025
  - Estimated early adopters: 500
  - Comparable valuation: $2M–$5M (See: Uniswap at launch)

Scenario B (6-month delay):
  - Estimated impact: -30% valuation

Recommendation: Prioritize smart contract testing to avoid delay.
```

---

**Policy owner**: CFO Agent
**Last reviewed**: 2025-05-15
**Next review**: 2025-05-22 (weekly)
