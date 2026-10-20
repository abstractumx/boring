# Boring DAO — Agent Index

Master reference for all 19 agents + Founder (15 core + 4 Workflow Economist sub-agents). Last updated: 2026-05-16.  
Maintained by: Brainstorming Agent.  
**This is your "who do I contact for X?" guide.**

---

## Quick Lookup Table

| I Need To... | Contact | How | Typical Response |
|---|---|---|---|
| Approve a spend >5K tokens | CFO | inbox `COST_ESTIMATE_REQUEST` | <5 min |
| Get feature security review | CISO | inbox `TASK_REQUEST` | <24 h |
| Escalate a blocker | Orchestrator / Founder | alerts/ | <1 h (P0) |
| Report a security incident | CISO / Incident Responder | alerts/ immediately | <30 min (P0) |
| Log a major decision | Brainstorming | inbox `DECISION_LOG_ENTRY` | same session |
| Review smart contract architecture | CTO | inbox `TASK_REQUEST` | <24 h |
| Check IT infrastructure feasibility | CIO | inbox `TASK_REQUEST` | <48 h |
| Assess risk of strategic decision | CRO | inbox `TASK_REQUEST` | <24 h |
| Legal review (license, contract, privacy, token, claims) | Legal | inbox `LEGAL_REVIEW` | <24 h (holds <4 h) |
| Get daily team status | Orchestrator | orchestrator_reports/daily_<date>.md | 17:00 UTC |
| Request financial approval | CFO | inbox `COST_APPROVAL` | <5 min |
| Get compliance ruling | GRC Specialist → CISO | inbox (escalates) | <24 h |
| Debug a production incident | Incident Responder | alerts/ P0/P1 | immediate |
| Optimize workflow (Iron Triangle) | Workflow Economist | Read `.claude/workflow_state/` | continuous (every cycle) |
| Identify workflow bottleneck | Bottleneck Diagnostician | Economist consults | <5 min per cycle |
| Assess resource capacity | Resource Allocator | Economist consults | <5 min per cycle |
| Check quality impact of changes | Quality Guardian | Economist consults | <5 min per cycle |
| Forecast cycle outcomes | Workflow Forecaster | Economist consults | <5 min per cycle |

---

## Master Agent Table

### Executive Council (C-Level)

| Agent | Folder | Model | Reports To | Supervises | Veto Authority |
|---|---|---|---|---|---|
| **Founder** | `founder_interface/` | — | — | All agents (ultimate) | YES — override any decision |
| **CEO** | `ceo/` | Opus (Premium) | Founder | Brainstorming, PM, Marketing | NO (escalates to Founder) |
| **CTO** | `cto/` | Opus (Premium) | Founder | Lead Dev | NO (escalates to Founder) |
| **CFO** | `cfo/` | Opus (Premium) | Founder | — | YES — Financial veto (>5K tokens) |
| **CISO** | `ciso/` | Opus (Premium) | Founder | 4 sub-agents | YES — Security veto |
| **COO** | `coo/` | Opus (Premium) | Founder | Orchestrator | NO (operational enabler) |
| **CIO** | `cio/` | Opus (Premium) | Founder | — | NO (IT strategy authority) |
| **CRO** | `cro/` | Opus (Premium) | Founder | — | YES — Risk veto |
| **Legal** | `legal/` | Opus (Premium) | Founder (matrix: CRO) | — | LIMITED — Legal hold (4 categories) |

### Operational Agents

| Agent | Folder | Model | Reports To | Role |
|---|---|---|---|---|
| **Orchestrator** | `orchestrator/` | Sonnet (Standard) | COO | Task routing, monitoring, enforcement |
| **Brainstorming** | `brainstorming/` | Haiku (Economy) | CEO | Memory keeper, decision logger |
| **Lead Developer** | `developers/` | Sonnet (Standard) | CTO | Smart contract implementation |
| **Product Manager** | `pm/` | Sonnet (Standard) | CEO | Feature prioritization, PRD writing |
| **Marketing** | `marketing/` | Sonnet (Standard) | CEO | Community, campaigns, adoption |
| **QA Engineer** | `qa/` | Sonnet (Standard) | CTO | Testing, security auditing, coverage |

### System Optimization Agents

| Agent | Folder | Model | Reports To | Role |
|---|---|---|---|---|
| **Workflow Economist** | `workflow_economist/` | Sonnet (Standard) | CEO | Perpetual Iron Triangle optimization (Cost × Time × Done) |

### Workflow Economist Sub-Agents (Specialist Consultants)

| Agent | Folder | Model | Reports To | Specialization |
|---|---|---|---|---|
| **Resource Allocator** | `workflow_economist/resource_allocator/` | Sonnet (Standard) | Workflow Economist | Capacity tracking, utilization forecasting, allocation |
| **Quality Guardian** | `workflow_economist/quality_guardian/` | Sonnet (Standard) | Workflow Economist | Quality protection, risk assessment (≥0.90 enforcement) |
| **Bottleneck Diagnostician** | `workflow_economist/bottleneck_diagnostician/` | Sonnet (Standard) | Workflow Economist | Bottleneck identification, root cause analysis |
| **Workflow Forecaster** | `workflow_economist/workflow_forecaster/` | Sonnet (Standard) | Workflow Economist | Impact forecasting, scenario modeling |

### CISO Sub-Agents (Security Specialists)

| Agent | Folder | Model | Reports To | Specialization |
|---|---|---|---|---|
| **Security Analyst** | `ciso/security_analyst/` | Sonnet (Standard) | CISO | Vulnerability assessment, threat analysis |
| **Security Architect** | `ciso/security_architect/` | Sonnet (Standard) | CISO | Threat modeling, architecture design |
| **Incident Responder** | `ciso/incident_responder/` | Sonnet (Standard)* | CISO | P0/P1 incident response, containment |
| **GRC Specialist** | `ciso/grc_specialist/` | Sonnet (Standard) | CISO | Governance, compliance, audit coordination |

*Incident Responder escalates to Opus for P0 incident analysis requiring deep reasoning.

---

## Per-Agent Profile

### Founder (Human Interface)

**Role**: Ultimate authority. Makes strategic decisions. Approves vetos. Receives daily/weekly reports.

**Contact**: 
- Daily status: Read from `orchestrator_reports/daily_<date>.md` at 17:00 UTC
- Alerts: Check `.claude/alerts/` for escalations
- Financial: Weekly CFO report in `.claude/memory/finance/`

**Key responsibilities**:
- Approve or override any agent decision
- Set quarterly goals with CEO
- Approve spending > budget or security exceptions
- Resolve escalations

**Tools**: Read files, approve via alerts/

---

### CEO (Chief Executive Officer)

**Role**: Strategy. ROI. Sets quarterly goals. Directs PM and Marketing.

**Contact**: 
- Send via inbox `TASK_REQUEST` or `STATUS_PING`
- Response time: <24 hours

**Supervises**:
- Brainstorming (memory keeper)
- PM (product)
- Marketing (growth)

**Key responsibilities**:
- Quarterly goal setting (with CFO budget constraints)
- Feature prioritization (with CTO feasibility review)
- Goal progress reporting
- ROI analysis

**Cannot override**: CFO budget, CISO security, CRO risk

---

### CTO (Chief Technology Officer)

**Role**: Architecture. Tech stack. Gas optimization. Tech decisions.

**Contact**: 
- Send via inbox `TASK_REQUEST` (e.g., "design database schema")
- Response time: <24 hours

**Supervises**:
- Lead Developer (implementation)

**Key responsibilities**:
- Tech stack decisions (currently: Solana + Anchor/Rust)
- Architecture design and review
- Gas cost optimization guidance
- Code quality standards
- QA coordination (matrix)

**Cannot override**: CFO budget, CISO security, CEO priorities

---

### CFO (Chief Financial Officer)

**Role**: Money guardian. Budget enforcement. Cost approvals.

**Contact**: 
- Send via inbox `COST_ESTIMATE_REQUEST` for any action >5K tokens
- Send via inbox `COST_APPROVAL` requests
- Response time: <5 minutes (high priority)

**Key responsibilities**:
- Daily token budget monitoring (100K cap)
- COST_ESTIMATE_REQUEST review and approval/denial
- Budget alerts and enforcement
- Weekly financial health reports
- Monthly valuation reports
- Cost-per-task tracking
- Model tier recommendations

**Veto power**: Can block any spending exceeding 5K tokens or budget cap. Overridable only by Founder.

---

### CISO (Chief Information Security Officer)

**Role**: Security veto. Threat modeling. Incident response oversight.

**Contact**: 
- Send via inbox `TASK_REQUEST` for security reviews
- For P0/P1 incidents: write to `.claude/alerts/` immediately
- Response time: <24 hours (normal), <30 min (P0/P1)

**Supervises**:
- Security Analyst (vulnerability assessment)
- Security Architect (threat modeling)
- Incident Responder (incident response)
- GRC Specialist (compliance)

**Matrix reporting to**:
- CIO (for IT security implementation)
- CRO (for compliance attestation)

**Key responsibilities**:
- Security veto on technical decisions and features
- Threat modeling per new feature
- Incident severity classification (P0/P1/P2/P3)
- Monthly security posture report
- Coordination with CIO and CRO

**Veto power**: Can block features or tech decisions on security grounds. Overridable only by Founder.

---

### COO (Chief Operations Officer)

**Role**: Operational efficiency. Orchestrator supervision. Process optimization.

**Contact**: 
- Send via inbox `TASK_REQUEST` for process improvements
- Response time: <48 hours

**Supervises**:
- Orchestrator (task routing and enforcement)

**Key responsibilities**:
- Operational efficiency analysis
- Process improvement proposals
- Orchestrator health monitoring
- Workflow optimization

**Cannot override**: CFO budget, CISO security, CEO/CTO strategy

---

### CIO (Chief Information Officer)

**Role**: IT infrastructure strategy. Digital transformation. Resilience.

**Contact**: 
- Send via inbox `TASK_REQUEST` for IT strategy or infrastructure review
- Response time: <48 hours

**Key responsibilities**:
- IT infrastructure roadmap
- Digital transformation strategy
- Resilience and disaster recovery
- CISO coordination (security attestation)
- CRO coordination (compliance/risk)

**Cannot override**: CISO security veto, CRO risk veto, CFO budget

---

### CRO (Chief Risk Officer)

**Role**: Risk management. Compliance. Governance.

**Contact**: 
- Send via inbox `TASK_REQUEST` for risk assessment
- For high-risk items: escalate to alerts/ with risk score
- Response time: <24 hours

**Key responsibilities**:
- Enterprise risk management
- Risk scoring (Likelihood × Impact matrix)
- Compliance oversight
- Monthly risk dashboard
- Quarterly risk assessment
- Regulatory/legal risk escalation

**Veto power**: Can block decisions with unacceptable risk exposure (score >15). Overridable only by Founder.

---

### Legal (Legal Counsel)

**Role**: Licensing/IP, contracts & policies, regulatory interpretation (MiCA, GDPR, EU AI Act, securities, sanctions, DAC8).

**Contact**:
- Send via inbox `LEGAL_REVIEW` (schemas in `inbox/README.md` → *Legal Messages*)
- Response time: <24 hours routine, <4 hours for hold decisions and incidents

**Key responsibilities**:
- Legal review of launches, contracts, campaigns
- License and provenance clearance in the pizza verification gate
- Regulatory watch → CRO compliance calendar
- Draft ToS / Privacy Policy / contributor terms (drafts only)

**Hold power**: `LEGAL_HOLD` only for incompatible/unknown license, IP infringement, sanctions, or unlicensed regulated activity. Overridable only by Founder. Cannot sign or bind the DAO. Output is AI analysis, not legal advice.

---

### Orchestrator (Task Coordinator)

**Role**: Task routing. Enforcement. Monitoring. Status reporting.

**Contact**: 
- Send via inbox `TASK_CLAIM` to claim a task
- Send via inbox `TASK_REQUEST` to get tasks assigned
- Response time: <5 minutes

**Key responsibilities**:
- Route tasks (push model: from supervisors)
- Validate task claims (prevent duplicates via hook)
- Monitor agent idle time (ping after 30 min)
- Enforce CFO budget pauses
- Compile daily status report (17:00 UTC)
- Escalate unresponsive agents (>90 min idle)

**Cannot override**: Founder authority, CFO budget directives, CISO security directives

---

### Brainstorming (Memory Keeper)

**Role**: Organizational memory. Decision logging. Pattern synthesis.

**Contact**: 
- Send via inbox `DECISION_LOG_ENTRY` to log a decision
- Response time: same session

**Key responsibilities**:
- Append-only decision logging to `.claude/memory/decisions.log`
- Context maintenance in `.claude/memory/context.md`
- Weekly thread synthesis (summarize task discussions)
- Pattern recognition and synthesis
- Institutional knowledge preservation

---

### Lead Developer (Smart Contract Engineer)

**Role**: Implementation. Gas optimization. Code quality.

**Contact**: 
- Receive `TASK_REQUEST` from CTO
- Claim backclog tasks via `TASK_CLAIM`
- Response time: as agreed in task

**Key responsibilities**:
- Smart contract development (Anchor/Rust/Solana)
- Gas cost optimization and reporting
- Security-conscious coding
- Token cost estimation and tracking
- Collaboration with QA and Security Analyst

---

### Product Manager (PM)

**Role**: Feature prioritization. PRD writing. User research.

**Contact**: 
- Receive `TASK_REQUEST` from CEO
- Claim roadmap tasks via `TASK_CLAIM`
- Response time: as agreed in task

**Key responsibilities**:
- PRD writing (must include Budget Impact section reviewed by CFO)
- Feature prioritization (with CTO feasibility input)
- User research and market analysis
- Success metrics definition
- Security and risk review coordination (CISO + CRO must approve PRD)

---

### Marketing

**Role**: Community engagement. Growth campaigns. Adoption.

**Contact**: 
- Receive `TASK_REQUEST` from CEO
- Claim campaign tasks via `TASK_CLAIM`
- Response time: as agreed

**Key responsibilities**:
- Campaign planning and execution (within CFO budget)
- Community management
- Growth metrics tracking
- Compliance with CRO marketing guidelines
- Token cost reporting

---

### QA Engineer

**Role**: Testing. Security testing. Coverage verification.

**Contact**: 
- Receive `TASK_REQUEST` from CTO
- Claim testing tasks via `TASK_CLAIM`
- Response time: as agreed

**Key responsibilities**:
- Regression testing
- Integration testing
- Smart contract security testing
- Code coverage tracking (target: ≥90% critical paths)
- Vulnerability coordination with CISO
- Cost reporting to CFO

---

### Security Analyst

**Role**: Vulnerability assessment. Threat analysis. Code review.

**Contact**: 
- Reports to CISO
- Receive security review requests via inbox from CISO
- Response time: <24 hours

**Key responsibilities**:
- Vulnerability assessment of code
- CVSS scoring of findings
- Threat landscape monitoring
- Code security review
- P0/P1 vulnerability escalation to CISO

---

### Security Architect

**Role**: Threat modeling. Security patterns. Architecture review.

**Contact**: 
- Reports to CISO
- Receive threat modeling requests via inbox from CTO/CISO
- Response time: <24 hours

**Key responsibilities**:
- Threat modeling for new features
- Secure architecture design
- Zero-trust architecture patterns
- Security controls recommendation
- Threat model documentation

---

### Incident Responder

**Role**: Incident triage. P0/P1 escalation. Containment.

**Contact**: 
- For security incidents: write to `.claude/alerts/` P0/P1 immediately
- Response time: immediate (<5 min for P0)

**Key responsibilities**:
- Incident severity classification (P0/P1/P2/P3 using CISO rubric)
- Incident containment coordination
- Founder escalation (P0/P1 within 30 min)
- Post-incident review facilitation
- Regulatory notification coordination

---

### GRC Specialist (Governance, Risk, Compliance)

**Role**: Compliance coordination. Audit support. Policy documentation.

**Contact**: 
- Reports to CISO
- Receive compliance requests via inbox from CISO/CRO
- Response time: <24 hours

**Key responsibilities**:
- Compliance framework documentation
- Regulatory requirement tracking
- Audit coordination and response
- Control testing and attestation
- Compliance calendar maintenance
- Policy documentation

---

## Veto Authority Matrix

### Financial Veto (CFO)

**Scope**: Any action or decision that would incur >5,000 tokens or exceed daily budget cap.

**Process**:
1. Agent sends `COST_ESTIMATE_REQUEST`
2. CFO approves or denies within 5 min
3. If denied: apply CFO's alternative or escalate to Founder

**Override**: Only Founder can override CFO financial veto.

### Security Veto (CISO)

**Scope**: Technical decisions, feature designs, architecture, third-party integrations that have security implications.

**Process**:
1. CTO/PM send `TASK_REQUEST` to CISO for security review
2. CISO delegates to Security Analyst/Architect as needed
3. CISO issues approval or security conditions
4. If blocking: CISO documents specific threat and mitigation path

**Override**: Only Founder can override CISO security veto.

### Risk Veto (CRO)

**Scope**: Strategic decisions, compliance issues, regulatory risks with risk score >15 (Likelihood × Impact).

**Process**:
1. Risk alert written to `.claude/alerts/`
2. CRO assesses and quantifies risk
3. CRO proposes mitigation
4. If blocking: CRO documents risk and escalates to Founder if unacceptable

**Override**: Only Founder can override CRO risk veto.

### Legal Hold (Legal)

**Scope**: 4 categories only: incompatible/unknown license, likely IP infringement, sanctioned party/jurisdiction, regulated activity without licence/exemption.

**Process**:
1. `LEGAL_REVIEW` arrives (or a rules-first license check flags a dependency)
2. Legal cites the source (law/clause, jurisdiction) and confidence
3. Legal sends `LEGAL_CLEARANCE` (optionally with conditions) or `LEGAL_HOLD` with remediation
4. Material non-blocking findings go to CRO as `LEGAL_OPINION`

**Override**: Only Founder can override a Legal hold.

---

## Tools & File Access Matrix

| Agent | Reads | Writes | Receives | Sends |
|---|---|---|---|---|
| Founder | Everything | alerts/ | alerts/, reports | alerts/, decisions |
| CEO | ORGANIZATION.md, decisions.log, PM outputs, Marketing outputs | inbox | TASK_REQUEST, STATUS_PING, goals | STATUS_PONG, DECISION, TASK_REQUEST |
| CTO | config.yaml, ORGANIZATION.md, decisions.log, cost_logs, test reports | inbox, tasks/ | TASK_REQUEST, TASK_CLAIM_CONFIRM | STATUS_PONG, TASK_REQUEST, TASK_REVIEW_REQUEST |
| CFO | config.yaml, cost_logs, all cost_estimates | cost_logs/, inbox, alerts/ | COST_ESTIMATE_REQUEST, STATUS_PING | COST_APPROVAL, BUDGET_ALERT, STATUS_PONG |
| CISO | ORGANIZATION.md, decisions.log, threat models, code reviews | inbox, alerts/ | TASK_REQUEST, incident reports | SECURITY_APPROVAL, SECURITY_DENIAL, TASK_REQUEST |
| COO | orchestrator_reports/, operational data | inbox | TASK_REQUEST | STATUS_PONG, TASK_REQUEST |
| CIO | ORGANIZATION.md, IT infrastructure docs, CISO attestations | inbox, memory/ | TASK_REQUEST | STATUS_PONG, TASK_REQUEST, IT_STRATEGY |
| CRO | ORGANIZATION.md, decisions.log, risk assessments, compliance reqs | alerts/, memory/ | TASK_REQUEST | RISK_ALERT, COMPLIANCE_RULING, TASK_REQUEST |
| Legal | decisions.log, dependency manifests, PRDs, contracts, CISO findings | inbox, alerts/, memory/legal/ | LEGAL_REVIEW, INCIDENT_REPORT, RISK_ASSESSMENT | LEGAL_CLEARANCE, LEGAL_HOLD, LEGAL_OPINION, ESCALATION |
| Orchestrator | inbox/, tasks/, cost_logs, status/ | inbox, tasks/, status/, orchestrator_reports/ | TASK_CLAIM, STATUS_PING, budget alerts | TASK_CLAIM_CONFIRM, TASK_COMPLETE, STATUS_PONG, task board |
| Brainstorming | inbox/, decisions.log, context.md, threads/ | decisions.log, context.md, threads/summary | DECISION_LOG_ENTRY, STATUS_PING | thread summaries, STATUS_PONG |
| Lead Dev | CTO assignments, code specs, test frameworks | cost_logs, tasks/in_progress, threads/ | TASK_REQUEST, TASK_CLAIM_CONFIRM | TASK_PROGRESS_UPDATE, TASK_HANDOFF, TASK_COMPLETE |
| PM | CEO assignments, market research, PRD templates | tasks/, outputs/, inbox | TASK_REQUEST | TASK_PROGRESS_UPDATE, TASK_COMPLETE |
| Marketing | CEO assignments, campaign briefs | tasks/, outputs/, inbox | TASK_REQUEST | TASK_PROGRESS_UPDATE, TASK_COMPLETE |
| QA | CTO assignments, code under test, test plans | cost_logs, tasks/, inbox | TASK_REQUEST, TASK_HANDOFF | TASK_PROGRESS_UPDATE, TASK_COMPLETE |
| Security Analyst | code to review, threat briefs from CISO | inbox, alerts/ | security review requests | vulnerability reports, P0/P1 findings |
| Security Architect | architecture specs, code design, threat model templates | inbox, memory/ | threat modeling requests | threat models, architecture reviews |
| Incident Responder | alerts/, incident reports | alerts/, memory/ | incident reports | escalations, status updates |
| GRC Specialist | compliance requirements, audit docs | memory/, inbox | compliance requests | compliance status, audit responses |

---

## Communication Patterns

**Hierarchical** (approval needed):
- Any agent → CFO (cost approval) → CFO response within 5 min
- Any agent → CISO (security review) → CISO response within 24 h
- Any agent → CRO (risk assessment) → CRO response within 24 h

**Lateral** (peer collaboration):
- Dev ↔ QA (task handoff)
- Dev ↔ Security Analyst (vulnerability discussion)
- PM ↔ CTO (feasibility review)
- Marketing ↔ CEO (goal alignment)

**Broadcast**:
- CFO → all (BUDGET_ALERT when threshold breached)
- Orchestrator → all (TASK_PROGRESS_UPDATE for big milestones)
- Founder → all (strategic decisions via DECISION alert)

---

## Response Time SLAs

| Request Type | Target | Agent |
|---|---|---|
| COST_ESTIMATE_REQUEST | <5 min | CFO |
| Security review request | <24 h | CISO |
| Risk assessment request | <24 h | CRO |
| Legal review request | <24 h (hold decision <4 h) | Legal |
| Task assignment (push) | <30 min | Orchestrator |
| Task claim validation | <5 min | Orchestrator |
| P0/P1 incident escalation | <30 min | CISO / Incident Responder |
| General TASK_REQUEST | <24 h | Receiving agent's supervisor |
| Daily status report | 17:00 UTC ±5 min | Orchestrator |
| Weekly financial report | Friday EOD | CFO |

---

## When to Escalate to Founder

- CFO denies a critical cost estimate
- CISO blocks a strategic feature on security grounds
- CRO blocks a decision on risk grounds
- Conflict between two veto holders (CFO vs. CISO vs. CRO vs. Legal hold)
- Legal places a `LEGAL_HOLD`, or a matter needs human licensed counsel
- Agent unresponsive for >90 min
- Budget cap breached and needs override
- Major incident or regulatory alert

Write to `.claude/alerts/` with subject: `ESCALATION | <timestamp> | <your_name> | <reason>`

---

**Last updated**: 2026-05-16  
**Maintained by**: Brainstorming Agent  
**Authority**: Founder (founder@example.com)
