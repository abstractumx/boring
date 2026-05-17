# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## ⚠️ API Keys Setup (Required)

**Before running PizzaForge**, configure your credentials:

1. **Copy template**: `cp .env.example .env`
2. **Add your API keys** to `.env`:
   - Anthropic: https://console.anthropic.com/
   - OpenAI: https://platform.openai.com/api-keys
3. **Start watch daemon**: `python3.11 -m pizzaforge.kitchen.main watch`

**Security**: `.env` is in `.gitignore` (protected from Git). See [SECURITY_API_KEYS.md](SECURITY_API_KEYS.md) for full guide.

---

## Project Overview

**Boring DAO** — A decentralized governance protocol with AI-powered treasury management.

This repository contains both the smart contract codebase (Solana/Anchor) and a **startup-style
AI agent organization** that manages development, finances, and operations.

---

## The AI Agent Organization

The project uses a structured team of **15 AI agents + 1 Founder interface**, all coordinated
through a shared `.claude/` directory with a matrix organizational design. This is **not** a simple coding task—it's a full
organizational structure with executive council, specialized sub-agents, roles, authority chains, budgets, security, risk, and decision-making protocols.

### Quick Navigation

**Key files to understand the org**:
- [`.claude/ORGANIZATION.md`](.claude/ORGANIZATION.md) — Chain of command, agent roles, rules of authority.
- [`.claude/config.yaml`](.claude/config.yaml) — Budget caps, model tiers, cost rates, paths.
- [`.claude/inbox/README.md`](.claude/inbox/README.md) — Message format and cost-consultation protocol.
- [`.claude/memory/decisions.log`](.claude/memory/decisions.log) — Full decision history (append-only).

**Executive Council (C-Level Agents)**:
- [`.claude/agents/ceo/`](.claude/agents/ceo/) — Strategy; sets goals with CFO/CISO/CRO constraints; oversees Brainstorming.
- [`.claude/agents/cto/`](.claude/agents/cto/) — Tech lead; owns architecture, gas optimization; oversees Lead Dev; coordinates with CIO.
- [`.claude/agents/cfo/`](.claude/agents/cfo/) — Finance; manages budget, cost per task, valuation; **financial veto** over all agents.
- [`.claude/agents/ciso/`](.claude/agents/ciso/) — Security; threat modeling, incident response, compliance; **security veto**; supervises 4 sub-agents; matrix reporting to CIO (IT security) and CRO (compliance).
- [`.claude/agents/coo/`](.claude/agents/coo/) — Operations strategy; ensures efficiency; supervises Orchestrator.
- [`.claude/agents/cio/`](.claude/agents/cio/) — IT infrastructure strategy, digital transformation, resilience; CISO attests to IT security.
- [`.claude/agents/cro/`](.claude/agents/cro/) — Enterprise risk management, compliance oversight, governance; **risk veto**.

**Operational Agents**:
- [`.claude/agents/orchestrator/`](.claude/agents/orchestrator/) — Task scheduling & monitoring; enforces CFO/CISO/CRO directives.
- [`.claude/agents/brainstorming/`](.claude/agents/brainstorming/) — Memory keeper; logs decisions to decisions.log.
- [`.claude/agents/developers/`](.claude/agents/developers/) — Lead Developer; implements smart contracts; reports gas costs.
- [`.claude/agents/pm/`](.claude/agents/pm/) — Product; writes PRDs reviewed by CFO (budget), CISO (security), CRO (risk).
- [`.claude/agents/marketing/`](.claude/agents/marketing/) — Campaigns; works within CFO-approved budgets and CRO compliance.
- [`.claude/agents/qa/`](.claude/agents/qa/) — Testing & security; reports cost (CFO) and security findings (CISO).

**CISO Sub-Agents** (specialized security):
- [`.claude/agents/ciso/security_analyst/`](.claude/agents/ciso/security_analyst/) — Vulnerability assessment, threat analysis, code review.
- [`.claude/agents/ciso/security_architect/`](.claude/agents/ciso/security_architect/) — Threat modeling, secure architecture design, patterns.
- [`.claude/agents/ciso/incident_responder/`](.claude/agents/ciso/incident_responder/) — Incident detection, triage, response coordination, recovery.
- [`.claude/agents/ciso/grc_specialist/`](.claude/agents/ciso/grc_specialist/) — Governance, compliance, audit coordination, policy documentation.

**Human Interface**:
- [`.claude/agents/founder_interface/`](.claude/agents/founder_interface/) — Founder's presence; ultimate authority.

---

## Authority & Rules of the Game

### Matrix Chain of Command

```
                              FOUNDER (ultimate authority)
                 ┌────────────┬────────────┬─────────┬──────┬─────┬─────┐
                 │            │            │         │      │     │     │
              CEO            CTO           CFO       CISO   COO   CIO   CRO
              ├─ Brain       ├─ Lead Dev   │         │      │     │     │
              ├─ PM          │             │         ├─ SA  │     │     │
              └─ Marketing   └─ (tech)     │         ├─ SArc│     │     │
                                          │         ├─ IR  │     │     │
                            (Financial)   │         └─ GRC │     │     │
                            (VETO)        │              │     │     │
                                          │        CISO's Sub-Agents
                                   (Security)      │     │
                                   (VETO)          │     │
                                                   │     │
                                             (Risk VETO)

MATRIX RELATIONSHIPS:
- All agents ──────► CFO (cost approval required for >5K tokens)
- CTO, QA, PM ─────► CISO (security review required before feature approval)
- CIO ─────────────► CTO (coordinate infrastructure & smart contracts)
- CIO ─────────────► CISO (CISO attests to IT security)
- All agents ──────► CRO (risk assessment for major decisions)
- COO ─────────────► Orchestrator (operations supervision)
- Orchestrator ────► Enforces CFO budget, CISO security, CRO risk directives
```

**Rule 1**: The **Founder** has final say on everything. Can override any agent.

**Rule 2**: The **CFO** has **financial veto** over actions exceeding 5K tokens. This veto can only be
overridden by the Founder.

**Rule 3**: The **CISO** has **security veto** over technical decisions and architecture. Reports to CIO (IT security) and CRO (compliance). Veto can only be overridden by Founder.

**Rule 4**: The **CRO** has **risk veto** over decisions with unacceptable risk exposure. Can escalate regulatory/legal risks directly to Founder.

**Rule 5**: The **CIO** sets IT infrastructure strategy and oversees digital transformation. CISO attests to the security of CIO's technology implementations.

**Rule 6**: The **COO** manages operational efficiency via the Orchestrator. Does not override CFO, CISO, or CRO decisions.

**Rule 7**: The **Orchestrator** enforces CFO budget, CISO security, and CRO risk directives. It does not override the Founder.

### The Cost-Consultation Protocol (mandatory)

**Any agent estimating an action will exceed 5,000 tokens must**:

1. Send a `COST_ESTIMATE_REQUEST` message to the CFO (see [`.claude/inbox/README.md`](.claude/inbox/README.md)).
2. Wait for `COST_APPROVAL` or `COST_DENIAL` from CFO (typical response: <5 min).
3. If approved: proceed. If denied: apply CFO's cheaper alternative or escalate to Founder.

This **blocks** expensive actions until the CFO approves. It's a hard rule, not a guideline.

---

## How to Work in This Codebase

### If You're Here to Code

If you're implementing features (smart contracts, backend, etc.):

1. **Check the decision log**: Read [`.claude/memory/decisions.log`](.claude/memory/decisions.log)
   to understand what's been decided (tech stack, feature prioritization, security approach).

2. **Review your agent's prompt**: If you're helping the **Lead Developer**, read
   [`.claude/agents/developers/prompt.md`](.claude/agents/developers/prompt.md).
   Every agent has a prompt that explains its role and constraints.

3. **Respect the cost-consultation protocol**: Before any high-cost action (>5K tokens),
   check the CFO prompt and inbox for cost approval workflow.

4. **Log your work**: After completing a task, agents log costs to [`.claude/cost_logs/`](.claude/cost_logs/).
   This feeds into financial reporting.

5. **Update memory**: If you make a major decision (tech choice, architecture, etc.),
   the Brainstorming agent will log it to [`.claude/memory/decisions.log`](.claude/memory/decisions.log).

### If You're the Founder

You are **founder@example.com**. You have ultimate authority.

**To interact with the org**:
- **Daily**: Review status from `.claude/orchestrator_reports/daily_<date>.md` at 17:00 UTC.
- **Weekly**: Review financial health from CFO (in `.claude/memory/finance/`).
- **On demand**: Read escalations in `.claude/alerts/` and respond with approvals or overrides.

See [`.claude/agents/founder_interface/prompt.md`](.claude/agents/founder_interface/prompt.md) for detailed guidance.

---

## Budget & Cost Management

**Daily token cap**: 100K tokens/UTC day (all agents combined).

**Cost estimate threshold**: Any action >5K tokens triggers mandatory CFO approval.

**Model tier policy**:
- **Claude Opus** (premium): Architecture, financial modeling, security.
- **Claude Sonnet** (standard): Feature code, PRDs, campaigns, testing.
- **Claude Haiku** (economy): Status pings, summaries, logging.

CFO can recommend or mandate downgrades to cheaper models when budget is tight.

See [`.claude/memory/finance/budget_policy.md`](.claude/memory/finance/budget_policy.md) for full policy.

---

## Shared Infrastructure

| Path | Purpose |
|------|---------|
| `.claude/inbox/` | Shared message bus (JSON files for inter-agent communication). |
| `.claude/status/` | Per-agent last-activity timestamps. |
| `.claude/alerts/` | Escalations, budget alerts, Founder approvals. |
| `.claude/cost_logs/` | Token and gas cost logs (owned by CFO). |
| `.claude/memory/` | Org context, decision log, financial decisions. |
| `.claude/outputs/` | Deliverables (PRDs, reports, code, contracts). |
| `.claude/orchestrator_reports/` | Daily/weekly status summaries for Founder. |

---

## Tech Stack & Key Decisions

(See [`.claude/memory/decisions.log`](.claude/memory/decisions.log) for full context.)

- **Blockchain**: Solana (chosen for 99.99% lower gas costs vs. Ethereum).
- **Smart contracts**: Anchor/Rust (Solana native).
- **Primary model**: Claude Sonnet for feature development; Opus for architecture/security; Haiku for routine work.
- **Cost optimization**: Model tier policy (Opus/Sonnet/Haiku) reduces daily token spend ~30%.

---

## Common Tasks

### Implementing a Feature

1. **Receive task from CEO or CTO** via [`.claude/inbox/`](.claude/inbox/).
2. **Estimate cost** (tokens + gas).
3. **If >5K tokens, request CFO approval** via `COST_ESTIMATE_REQUEST`.
4. **Implement** (code, tests, etc.).
5. **Log actual cost** to `.claude/cost_logs/agent_costs_<date>.json`.
6. **Submit to supervisor** (CTO for code, PM for features).

### Making a Major Decision

1. **Propose** to your supervisor (or CEO/Founder if strategic).
2. **Get cost estimate from CFO** if it affects token budget.
3. **Write decision to [`.claude/memory/decisions.log`](.claude/memory/decisions.log)** (Brainstorming agent does this).
4. **Notarize**: Timestamp, decision ID, rationale, participants, status.

### Escalating a Blocker

1. **Write to [`.claude/alerts/`](.claude/alerts/)** with details.
2. **Mark as escalation** (subject line: `ESCALATION | timestamp | agent_name | reason`).
3. **Orchestrator and/or Founder** will respond.

### Reviewing Financial Health

1. **Weekly**: Check CFO's financial health report (in `.claude/memory/finance/`).
2. **Monthly**: Review valuation report (also in `.claude/memory/finance/`).
3. **On demand**: Query cost logs (`.claude/cost_logs/`) for spending patterns.

---

## Examples

### Cost-Consultation Example

**Dev wants to deploy a smart contract. Estimated cost: 7,500 tokens (+ 0.15 USD gas).**

1. Dev writes to `.claude/inbox/`:
   ```json
   {
     "type": "COST_ESTIMATE_REQUEST",
     "sender": "dev",
     "receiver": "cfo",
     "task": "Deploy DAO.sol on devnet",
     "estimated_tokens": 7500,
     "estimated_cost_usd": 0.28
   }
   ```

2. CFO reads and approves (within 5 min):
   ```json
   {
     "type": "COST_APPROVAL",
     "status": "approved",
     "approved_tokens": 7500,
     "reason": "High priority, within budget."
   }
   ```

3. Dev proceeds. After completion, logs to `.claude/cost_logs/`:
   ```json
   {
     "date": "2025-05-15",
     "agent": "dev",
     "task_id": "task-001",
     "actual_tokens": 7200,
     "actual_cost_usd": 0.25,
     "notes": "Slightly under estimate. Deployed successfully."
   }
   ```

### Budget Alert Example

**Daily spend reaches 100K tokens. CFO issues BUDGET_ALERT.**

1. CFO writes to `.claude/alerts/`:
   ```
   BUDGET_ALERT | 2025-05-15T22:00:00Z | cfo | daily_cap_breached
   Daily budget (100K tokens) exceeded. Spend: 100,150 tokens.
   Recommended action: Pause Marketing and QA (non-critical) until tomorrow.
   Exempt agents (continue work): Orchestrator, CFO, Founder Interface.
   Awaiting Founder override or confirmation to pause.
   ```

2. Orchestrator reads alert and stops assigning tasks to Marketing and QA.

3. Founder responds:
   ```
   OVERRIDE | 2025-05-15T22:15:00Z | founder | budget_exceeded_override
   Approved additional spend. Reason: Security audit is critical path.
   Allocate +20K tokens for QA. Approved.
   ```

4. Orchestrator resumes assigning tasks to QA.

---

## How to Continue This Project

1. **Read [`.claude/ORGANIZATION.md`](.claude/ORGANIZATION.md)** to understand the org structure.
2. **Find your agent's folder** in [`.claude/agents/`](.claude/agents/) and read its `prompt.md` and `role.md`.
3. **Check [`.claude/memory/decisions.log`](.claude/memory/decisions.log)** for context on what's been decided.
4. **Review your direct supervisor's expectations** (listed in each agent's file).
5. **Start work**. When stuck, escalate to Founder via [`.claude/alerts/`](.claude/alerts/).

---

## Questions?

- **About the org structure?** → Read [`.claude/ORGANIZATION.md`](.claude/ORGANIZATION.md).
- **About your agent's role?** → Read [`.claude/agents/<agent_name>/role.md`](.claude/agents/).
- **About cost policy?** → Read [`.claude/memory/finance/budget_policy.md`](.claude/memory/finance/budget_policy.md).
- **About past decisions?** → Read [`.claude/memory/decisions.log`](.claude/memory/decisions.log).
- **About your daily task?** → Check [`.claude/inbox/`](.claude/inbox/) for incoming messages.

---

**Last updated**: 2025-05-15  
**Maintained by**: Brainstorming Agent (memory keeper)  
**Authority**: Founder (founder@example.com)
