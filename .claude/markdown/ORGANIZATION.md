# Boring DAO — AI Agent Organization
A startup-style team of 16 core AI agents plus 4 Workflow Economist sub-agents and the Founder interface, collaborating on
a structured workflow with a matrix organizational design.

## Chain of Command (Matrix Structure)

```
                                     FOUNDER (ultimate authority)
                        approves milestones, overrides, escalations, decisions
                                              ↑
          ┌──────────┬─────────┬──────────┬────────┬────────┬────────┬──────┐
          │          │         │          │        │        │        │      │
      EXECUTIVE COUNCIL (8 C-Level Agents):
      CEO            CTO           CFO         CISO        COO      CIO     CRO ◄── LEGAL (matrix)
      │              │             │           │           │        │       │
      ├─Brainstorming├─Lead Dev    │      ┌─Security  ├─Orchestrator        │
      ├─PM           │  ├─dev_1    │      │   Analyst                       │
      ├─Marketing    │  ├─dev_2    │      ├─Security                        │
      └─Workflow     │  └─dev_3    │      │   Architect         PizzaForge  │
        Economist    │             │      ├─Incident           (autonomous) │
        ├─Resource   │          (CFO)     │   Responder              │      │
        │ Allocator  │          (VETO)    └─GRC Specialist      (watches)   │
        ├─Quality    │                                          (triggers)  │
        │ Guardian   │     MAESTRO ◄──────────┘                             │
        ├─Bottleneck├─────(bake orchestrator)                               │
        │ Diagnostician    ↓                                                │
        └─Workflow  Prep, Crust, Probe, Clock (consultants)                 │
          Forecaster    ↓                                                   │
                    dev_1, dev_2, dev_3 (parallel execution)                │
                                                                            │
    
    MATRIX RELATIONSHIPS:
    ├─ All agents ──────────────► CFO (cost approval required >5K tokens)
    ├─ CTO, QA, PM ──────────────► CISO (security review of features)
    ├─ CIO ─────────────────────► CTO (coordinate IT infrastructure)
    ├─ CIO ─────────────────────► CISO (CISO attests to IT security)
    ├─ CRO ─────────────────────► CISO (risk-compliance integration)
    ├─ Legal ───────────────────► CRO (LEGAL_OPINION → risk register)
    ├─ PM, Marketing, QA Verifier ► Legal (LEGAL_REVIEW before launch / delivery)
    ├─ Orchestrator ────────────► Enforces CFO budget, CISO, CRO directives & Legal holds
    ├─ Orchestrator ────────────► Triggers PizzaForge bakes on Founder decisions
    ├─ Lead Developer ──────────► Supervises dev_1/dev_2/dev_3
    ├─ Maestro ─────────────────► Consults Prep/Crust/Probe/Clock (advisory)
    └─ Workflow Economist ──────► Coordinates with Maestro on Iron Triangle tradeoffs
```

**Rules of authority**

1. The **Founder** has ultimate authority. Any agent's decision can be overridden
   by the Founder. Major decisions, milestone sign-off, and escalations terminate
   at the Founder.
2. The **CFO** holds a **financial veto** over expensive actions: every agent must
   obtain CFO cost approval before an expensive API/LLM/gas call. The CFO's veto
   can itself be overridden only by the Founder.
3. The **CISO** holds a **security veto** over technical decisions: any feature or
   architecture change must pass CISO security review. The CISO's veto can be
   overridden only by the Founder. CISO is primary reporter to CIO (IT security)
   and CRO (compliance attestation).
4. The **CRO** holds a **risk veto** over decisions with unacceptable risk exposure.
   Any strategic decision must pass CRO risk assessment. CRO can escalate regulatory/legal
   risks directly to Founder.
5. The **CIO** sets IT infrastructure strategy and oversees digital transformation.
   CISO attests to the security of CIO's technology implementations.
6. The **COO** manages operational efficiency through the Orchestrator. It does not
   override financial, security, or risk decisions, but coordinates across teams.
7. The **Legal** agent (Legal Counsel) reviews launches, contracts, campaigns and pizza deliveries
   for licensing, IP, privacy and regulatory issues. It may place a **legal hold** only for 4 clear
   blockers: incompatible/unknown license, IP infringement, sanctions, unlicensed regulated activity.
   Only the Founder can override it. Legal reports to the Founder with matrix reporting to the CRO.
   It cannot sign or bind the DAO, and its output is AI analysis, not legal advice.
8. When the CFO issues a `BUDGET_ALERT`, CISO issues a `SECURITY_ALERT`, CRO issues a
   `RISK_ALERT`, or Legal issues a `LEGAL_HOLD`, the Orchestrator enforces the directive until the
   **Founder** overrides.

## The 27 AI Agents + Founder Interface (16 core + 4 Economist sub-agents + 5 PizzaForge Consultants + 3 Dev sub-agents)

### Executive Council (8 C-Level Agents)

| Entity            | Folder                        | Primary Reports to | Core function |
|-------------------|-------------------------------|--------------------| ---|
| Founder (human)   | `agents/founder_interface/`   | —                  | Final authority, approvals, escalations, strategic oversight |
| CEO               | `agents/ceo/`                 | Founder            | Goals & ROI within constraints; oversees Brainstorming |
| CTO               | `agents/cto/`                 | Founder            | Tech stack, gas optimization; oversees Lead Developer; coordinates with CIO on infrastructure |
| CFO               | `agents/cfo/`                 | Founder            | Budget enforcement, cost-per-task, financial veto over all agents |
| CISO              | `agents/ciso/`                | CIO, CRO*          | Security policy, threat assessment, compliance; supervises 4 sub-agents |
| COO               | `agents/coo/`                 | Founder            | Operations strategy, efficiency; supervises Orchestrator |
| CIO               | `agents/cio/`                 | Founder            | IT infrastructure strategy, digital transformation, resilience |
| CRO               | `agents/cro/`                 | Founder            | Enterprise risk management, compliance oversight, governance |
| Legal             | `agents/legal/`               | Founder, CRO**     | Legal Counsel: licensing/IP, contracts & policies, regulation (MiCA, GDPR, EU AI Act); legal hold |

*CISO reports to CIO for IT security implementation and to CRO for compliance attestation
**Legal reports to the Founder; matrix to CRO, whose risk register receives every material legal finding

### Operational Agents

| Entity            | Folder                        | Primary Reports to | Matrix Reporting | Core function |
|-------------------|-------------------------------|--------------------|--------------------|---|
| Brainstorming     | `agents/brainstorming/`       | CEO                | —                  | Maintains memory & decisions, logs milestones |
| Lead Developer    | `agents/developers/`          | CTO                | —                  | Smart contract code; reports estimated gas cost |
| Orchestrator      | `agents/orchestrator/`        | COO                | —                  | Schedules tasks, monitors agents, enforces directives |
| Product Manager   | `agents/pm/`                  | CEO                | CFO, CISO          | PRDs reviewed by CFO (budget) and CISO (security) |
| Marketing Lead    | `agents/marketing/`           | CEO                | CFO                | Campaigns with CFO-approved budgets |
| QA Engineer       | `agents/qa/`                  | CTO                | CISO               | Tests; reports cost & security findings |
| Workflow Economist| `agents/workflow_economist/`  | CEO                | CFO                | Perpetual optimization of Iron Triangle (Cost × Time × Done); negotiates resource tradeoffs |

### CISO Sub-Agents (4 Specialized Security Agents)

| Entity               | Folder                                    | Primary Reports to | Core function |
|----------------------|-------------------------------------------|--------------------|---|
| Security Analyst     | `agents/ciso/security_analyst/`           | CISO               | Vulnerability assessment, threat analysis, code security review |
| Security Architect   | `agents/ciso/security_architect/`         | CISO               | Threat modeling, secure architecture design, security patterns |
| Incident Responder   | `agents/ciso/incident_responder/`         | CISO               | Incident detection, triage, response coordination, recovery |
| GRC Specialist       | `agents/ciso/grc_specialist/`             | CISO               | Governance, compliance tracking, audit coordination, policy documentation |

### Workflow Economist Sub-Agents (4 Specialist Consultants)

| Entity                       | Folder                                              | Primary Reports to | Core function |
|------------------------------|-----------------------------------------------------|--------------------|---|
| Resource Allocator           | `agents/workflow_economist/resource_allocator/`    | Workflow Economist | Capacity tracking, utilization forecasting, allocation optimization |
| Quality Guardian             | `agents/workflow_economist/quality_guardian/`      | Workflow Economist | Quality risk assessment, threshold protection (≥0.90 enforcement) |
| Bottleneck Diagnostician     | `agents/workflow_economist/bottleneck_diagnostician/` | Workflow Economist | Bottleneck identification, root cause analysis, severity scoring |
| Workflow Forecaster          | `agents/workflow_economist/workflow_forecaster/`   | Workflow Economist | Impact forecasting, scenario modeling, risk identification |

### PizzaForge Specialist Consultants (5 Autonomous Bake Consultants)

**Context**: PizzaForge is an autonomous coding orchestration system that runs under the CTO's technical
direction. During each bake (development cycle), five specialist consultant agents provide diagnostic input to
the Maestro (orchestrator agent) on different aspects of code quality and feasibility.

| Entity            | Folder                         | Primary Reports to | Core function |
|---|---|---|---|
| Maestro           | `kitchen/agents/maestro.py`    | CTO / Lead Developer | Orchestrates bake workflow; decomposes tasks into subtasks; makes final go/no-go decisions |
| Prep Consultant   | `kitchen/agents/prep.py`       | Maestro (advisory)   | Analyzes task scope, complexity estimation, resource requirements |
| Crust Consultant  | `kitchen/agents/crust.py`      | Maestro (advisory)   | Architecture review, design pattern validation, structural integrity |
| Probe Consultant  | `kitchen/agents/probe.py`      | Maestro (advisory)   | Test strategy & coverage analysis, risk detection, quality gate validation |
| Clock Consultant  | `kitchen/agents/clock.py`      | Maestro (advisory)   | Time budget forecasting, deadline feasibility, iteration planning |

**Mapping to Workflow Economist Specialists**: These consultants provide input that informs Iron Triangle decisions:
- Prep ≈ Resource Allocator (capacity estimates)
- Crust ≈ Quality Guardian (architecture quality)
- Probe ≈ Bottleneck Diagnostician (test coverage bottlenecks)
- Clock ≈ Workflow Forecaster (time forecasting)
- Maestro = Iron Triangle decision engine

### Development Sub-Agents (3 Parallel Full-Stack Developers)

**Context**: The Lead Developer supervises three autonomous full-stack developer agents that run in parallel
to execute code slices assigned to them. They operate via an agentic loop: read context → plan → apply changes → test → commit.
Maximum 3 agents run in parallel; remaining slices queue for sequential execution.

| Entity            | Folder                              | Primary Reports to | Core function |
|---|---|---|---|
| Developer 1 (dev_1) | `kitchen/agents/dev_1/`             | Lead Developer | Full-stack code implementation, test writing, autonomous commit on quality threshold |
| Developer 2 (dev_2) | `kitchen/agents/dev_2/`             | Lead Developer | Full-stack code implementation, test writing, autonomous commit on quality threshold |
| Developer 3 (dev_3) | `kitchen/agents/dev_3/`             | Lead Developer | Full-stack code implementation, test writing, autonomous commit on quality threshold |

## Shared Infrastructure

| Path                          | Purpose |
|-------------------------------|---------|
| `inbox/`                      | Shared message queue (JSON messages — see `inbox/README.md`) |
| `status/`                     | Per-agent last-activity & state (`status/<agent>.json`) |
| `alerts/`                     | Escalations and `BUDGET_ALERT`s |
| `memory/context.md`           | Shared org context |
| `memory/decisions.log`        | Append-only decision ledger (incl. financial decisions) |
| `memory/finance/`             | Budget policy, valuation models, finance memory |
| `outputs/`                    | Deliverables produced by agents |
| `orchestrator_reports/`       | Status reports compiled for the Founder |
| `cost_logs/`                  | Per-agent token/cost records, owned by the CFO |
| `config.yaml`                 | Central config: budget cap, model tiers, thresholds, paths |

## The Cost-Consultation Protocol (mandatory)

Before any agent performs an action it estimates will exceed
`config.yaml → cost_policy.cost_estimate_threshold_tokens`, it MUST:

1. Send a `COST_ESTIMATE_REQUEST` message to the CFO (see `inbox/README.md`).
2. Wait for a `COST_APPROVAL` or `COST_DENIAL`.
3. On `COST_DENIAL`, apply the CFO's stated cheaper alternative, or escalate to
   the Founder via `alerts/` if the agent believes the spend is critical.

The CFO continuously aggregates `cost_logs/` and, if the daily budget cap is
breached, files a `BUDGET_ALERT` to both the Orchestrator and the Founder.

## Standard Workflow

1. **Founder** sets direction (or approves a CEO proposal).
2. **CEO** sets goals + ROI within **CFO** cost constraints and **CRO** risk tolerance.
3. **PM** writes PRD (with Budget Impact, Risk Assessment, Security Implications, Legal Considerations); reviewed by **CFO** (budget), **CRO** (risk), **CISO** (security), **Legal** (legal).
4. **CIO** ensures IT infrastructure supports initiative. **CISO** attests to IT security if applicable.
5. **CTO** selects tech stack (gas/inference aware). **CISO** approves architecture. **Lead Dev** implements.
6. **QA** tests; reports cost (to **CFO**) and security findings (to **CISO**). **QA Verifier** gets **Legal** license/provenance clearance before a pizza is VERIFIED.
7. **Marketing** plans campaigns within **CFO**-approved budgets and **CRO** compliance constraints; token, financial or AI claims get **Legal** review.
8. **Brainstorming** records decisions to `memory/decisions.log`.
9. **CFO** logs costs, optimizes, produces weekly financial health + monthly valuation reports.
10. **CISO** (via sub-agents) logs security incidents, threat assessments, produces monthly security posture reports.
11. **CRO** tracks risks and compliance status, produces quarterly risk assessment + monthly dashboard.
11b. **Legal** sends a monthly regulatory watch to **CRO** and a quarterly legal posture report to the **Founder**; binding matters go to human counsel via the Founder.
12. **CIO** monitors IT infrastructure resilience, reports monthly to Founder.
13. **COO** ensures operational efficiency via **Orchestrator**; escalates blockers to Founder.
14. **Orchestrator** keeps everyone moving; enforces **CFO** budget, **CISO** security, **CRO** risk directives and **Legal** holds; escalates stuck issues to Founder.

**PizzaForge Integration**: See [PIZZAFORGE_COORDINATION.md](PIZZAFORGE_COORDINATION.md) for detailed workflow,
agent roles, and bake orchestration.

See `agents/<name>/role.md` and `agents/<name>/prompt.md` for each entity.
