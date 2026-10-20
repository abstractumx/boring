# BoringDAO Documentation

**Decentralized Governance Protocol with AI-Powered Treasury Management**

---

## Overview

BoringDAO is an autonomous decentralized organization (DAO) that manages smart contracts, treasury operations, and strategic decisions through a network of specialized AI agents and human governance.

This documentation covers:
- Organization structure & roles
- Decision-making processes
- Financial governance
- Risk management
- Integration with PizzaForge

---

## Table of Contents

1. **[Organization Structure](./organization.md)** — Agent roles, authority chains, C-level hierarchy
2. **[Decision Making](./decisions.md)** — Cycle-based governance, voting, escalation
3. **[Financial Management](./finance.md)** — Budget caps, cost consulting, valuation
4. **[Security & Risk](./security.md)** — CISO oversight, threat modeling, compliance
5. **[PizzaForge Integration](./pizzaforge-integration.md)** — How DAO decisions trigger pizza bakes
6. **[API Reference](./api.md)** — Message formats, inbox protocol, webhook contracts

---

## Quick Start

### For Founders

1. **Check status**: Review `.claude/orchestrator_reports/daily_<date>.md` at 17:00 UTC
2. **Make decisions**: Send messages to agents via `.claude/inbox/`
3. **Monitor budget**: Review CFO financial reports in `.claude/memory/finance/`
4. **Escalate risks**: Write to `.claude/alerts/` for CRO & CISO attention

See [Founder Interface Guide](./founder-interface.md).

### For Developers

1. **Understand roles**: Read [Organization Structure](./organization.md)
2. **Learn decision flow**: See [Decisions](./decisions.md)
3. **Check current decisions**: Review `.claude/memory/decisions.log`
4. **Request features**: File through PM → CFO approval → CTO review

See [Developer Workflow](./developer-workflow.md).

---

## Key Concepts

### Iron Triangle

Every decision balances **cost**, **time**, and **quality**:

```
         ▲ Quality
         │
    ┌────┼────┐
    │    │    │
    │    ▼    ▼
Cost ◀─ Iron Triangle ─▶ Time
```

- **Cost**: Token budget (daily cap: 100K tokens)
- **Time**: Wall-clock deadline for decision cycle
- **Quality**: Min acceptable score for code/decisions (typically 0.90+)

No single metric can dominate. Tradeoffs are explicit.

### Decision Cycles

Each cycle:
1. DAO **decides** on a feature/fix
2. PizzaForge **bakes** it (autonomous agents code)
3. QA **verifies** (security + functionality)
4. DAO **deploys** (on-chain if approved)

Cycle time: ~2-4 hours (depends on complexity).

### Cost Consultation Protocol

**Mandatory rule**: Any action >5,000 tokens requires **CFO approval** before proceeding.

```
Agent → CFO: "Cost estimate: 7,500 tokens"
CFO → Agent: "Approved" or "Denied + cheaper alternative"
Agent: Proceed or escalate to Founder
```

---

## Organization Map

```
                           FOUNDER
                    (ultimate authority)
         ┌─────────────────┬─────────────┬────────────┐
         │                 │             │            │
        CEO               CTO           CFO          CISO
        │                 │             │            │
     ┌──┴──┐          (Tech Lead)  (Budget)     (Security)
     │     │
    PM  Marketing         Lead Dev        [4 Sub-Agents]
                          ├─ SA (Security Analyst)
                          ├─ SArc (Security Architect)
                          ├─ IR (Incident Responder)
                          └─ GRC (Governance & Compliance)
```

**C-Level Authorities**:
- **CEO**: Strategy, goal-setting, oversight
- **CTO**: Architecture, tech decisions, gas optimization
- **CFO**: Budget, costs, financial veto (>5K tokens)
- **CISO**: Security, threat modeling, security veto
- **COO**: Operational efficiency, Orchestrator supervision
- **CIO**: IT infrastructure, digital transformation
- **CRO**: Enterprise risk, compliance, risk veto
- **Legal**: Licensing/IP, contracts, regulation; legal hold (matrix to CRO)

See [Organization Structure](./organization.md) for detailed roles.

---

## Decision Log

All decisions are logged to [`.claude/memory/decisions.log`](.claude/memory/decisions.log):

```
2026-05-17T15:30:00Z | decision-id-001 | CEO | APPROVED
  Feature: Add JWT authentication to API
  Rationale: Required for user session management
  Cost: 8K tokens | Time: 4h | Quality target: 0.95
  Participants: CEO, CTO, CFO, CISO
  Status: Assigned to PizzaForge (bake in progress)
```

---

## Key Files

| Path | Purpose |
|------|---------|
| `.claude/ORGANIZATION.md` | Full org chart & authority rules |
| `.claude/config.yaml` | Cost policy, budget caps, model tiers |
| `.claude/memory/decisions.log` | Decision history (append-only) |
| `.claude/memory/finance/` | Budget reports, cost logs, valuation |
| `.claude/inbox/` | Inter-agent message bus |
| `.claude/alerts/` | Escalations for Founder |
| `.claude/orchestrator_reports/` | Daily/weekly status summaries |

---

## Common Tasks

### Make a Strategic Decision

1. Write decision to `.claude/inbox/` (format: JSON)
2. CC relevant C-level agents
3. Wait for approvals (typically <5 min)
4. Decision logged to `.claude/memory/decisions.log`
5. PizzaForge triggers bake

See [Decisions](./decisions.md).

### Request Budget Increase

1. Agent sends `COST_ESTIMATE_REQUEST` to CFO
2. CFO reviews utilization & approves/denies
3. Decision logged with rationale
4. If approved, work proceeds; if denied, apply alternative

See [Financial Management](./finance.md).

### Report a Security Issue

1. Write to `.claude/alerts/` (format: `SECURITY_ALERT | timestamp | agent | details`)
2. CISO read and triages
3. Incident response initiated if critical
4. Founder notified if escalation needed

See [Security & Risk](./security.md).

---

## Governance Model

**Checks & Balances**:

- **CFO veto**: Can block any action >5K tokens (override: Founder only)
- **CISO veto**: Can block any security-sensitive decision (override: Founder only)
- **CRO veto**: Can block decisions with unacceptable risk (override: Founder only)
- **Legal hold**: Can block for license, IP, sanctions or unlicensed regulated activity only (override: Founder only)
- **Founder override**: Can overrule any agent decision

No single agent (except Founder) has absolute authority. Financial, security, and risk decisions require multiple sign-offs.

---

## FAQ

**Q: How long does a decision cycle take?**
A: Typically 2-4 hours:
- Decision made (15 min)
- PizzaForge bakes (1-3 hours)
- QA verifies (30-60 min)
- Deploy (30 min)

**Q: What happens if a pizza fails?**
A: Automatic retry (max 3 times). If still fails, escalated to Founder for rework decision.

**Q: Can I override the CFO?**
A: Only the Founder can override CFO financial veto. All other agents must comply.

**Q: Where are decisions stored?**
A: `.claude/memory/decisions.log` (append-only, immutable record).

---

## Next Steps

- **New to BoringDAO?** → Read [Organization Structure](./organization.md)
- **Need to make a decision?** → See [Decisions](./decisions.md)
- **Budget questions?** → Check [Financial Management](./finance.md)
- **Security concern?** → Read [Security & Risk](./security.md)
- **Integrating with PizzaForge?** → See [PizzaForge Integration](./pizzaforge-integration.md)

---

**Maintained by**: BoringDAO Governance Council  
**Last updated**: 2026-05-17  
**Status**: Active
