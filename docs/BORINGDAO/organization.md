# BoringDAO Organization Structure

**C-Level Executive Council + Specialized Agents**

---

## Org Chart

```
                              FOUNDER
                        (Ultimate Authority)
                         founder@example.com
                 ┌────────────┬───────────┬──────────┬────────────┐
                 │            │           │          │            │
               CEO            CTO        CFO        CISO         COO
               │              │           │           │            │
          ┌────┴────┐     ┌───┴────┐      │      ┌────┴────────┐   │
         PM       Brain  Lead Dev   Tech  │      │             │   │
                                          │   SA SArc  IR      GRC │
                                          │ (4 sub-agents)         │
                                    (CFO: Financial Veto)    (COO: Efficiency)
                                    (CISO: Security Veto)     │
                                                              │
                                                            CIO
                                                        (IT Strategy)
                                                            │
                                                          CRO ◄──── LEGAL
                                                      (Risk Veto)  (Legal Hold, matrix)
```

---

## Executive Council (C-Level)

### CEO — Strategy & Vision

**Role**: Set organizational goals, oversee execution, report to Founder

**Responsibilities**:
- Define quarterly OKRs
- Coordinate cross-functional efforts (dev, finance, security)
- Escalate blockers to Founder
- Approve non-technical decisions

**Supervises**: PM, Brainstorming

**Reports To**: Founder

**Authority**: Can override CTO/CIO decisions (with Founder approval)

---

### CTO — Technology Leadership

**Role**: Own architecture, tech stack, smart contract optimization

**Responsibilities**:
- Design system architecture
- Approve tech decisions (languages, frameworks, protocols)
- Optimize gas costs on-chain
- Security architecture review (with CISO)

**Supervises**: Lead Developer

**Reports To**: Founder (technical decisions), CEO (strategic alignment)

**Authority**: Can veto unsafe architecture (with CISO support)

---

### CFO — Financial Management

**Role**: Budget, costs, financial veto authority

**Responsibilities**:
- Manage daily token cap (100K/day)
- Enforce cost consulting protocol (>5K tokens requires approval)
- Track spending per agent
- Approve high-cost operations
- Generate financial reports

**Supervises**: Cost tracking, budget allocation

**Reports To**: Founder

**Authority**: **Financial Veto** — Can block any action >5K tokens
- Override by Founder only
- Cannot be overridden by other C-level agents

---

### CISO — Security Leadership

**Role**: Threat modeling, vulnerability management, security veto authority

**Responsibilities**:
- Design security architecture
- Threat modeling for new features
- Approve CISO sub-agents' security scans
- Security review of code pre-deployment
- Incident response oversight

**Supervises**: 4 Security Sub-Agents
- **Security Analyst** — Vulnerability assessment, code review
- **Security Architect** — Threat modeling, secure design patterns
- **Incident Responder** — Incident triage, response coordination
- **GRC Specialist** — Governance, compliance, audit

**Reports To**: Founder

**Authority**: **Security Veto** — Can block any security-sensitive decision
- Blocks PIZZA_VERIFIED if critical vulnerabilities found
- Override by Founder only

---

### COO — Operations & Efficiency

**Role**: Ensure operational efficiency, supervise Orchestrator

**Responsibilities**:
- Monitor system health
- Optimize task scheduling
- Ensure SLA compliance (wait-to-work ratio)
- Identify efficiency bottlenecks

**Supervises**: Orchestrator (task scheduling & enforcement)

**Reports To**: Founder

**Authority**: Can suggest process changes (cannot override CFO/CISO)

---

### CIO — IT Infrastructure Strategy

**Role**: Infrastructure, digital transformation, resilience

**Responsibilities**:
- IT infrastructure design
- Digital transformation strategy
- System resilience & disaster recovery
- Coordinate with CISO (security attestation)

**Reports To**: Founder, CISO (IT security)

**Authority**: Infrastructure decisions (infrastructure security attested by CISO)

---

### CRO — Enterprise Risk Management

**Role**: Risk assessment, compliance, governance

**Responsibilities**:
- Assess risk exposure for major decisions
- Compliance oversight
- Regulatory monitoring
- Escalate high-risk decisions to Founder

**Reports To**: Founder

**Authority**: **Risk Veto** — Can block decisions with unacceptable risk
- Override by Founder only

---

### Legal — Legal Counsel

**Role**: Licensing/IP, contracts & policies, regulatory interpretation

**Responsibilities**:
- Legal review of launches, contracts, campaigns (`LEGAL_REVIEW`)
- License and provenance clearance for every pizza that adds dependencies
- Regulatory watch (MiCA, GDPR, EU AI Act, securities, sanctions, DAC8) → CRO compliance calendar
- Draft ToS, Privacy Policy, contributor terms (drafts only; Founder signs)

**Reports To**: Founder (matrix: CRO)

**Authority**: **Legal Hold**. Can block only for incompatible/unknown license, IP infringement, sanctions, or unlicensed regulated activity
- Override by Founder only
- Cannot sign or bind the DAO; output is AI analysis, not legal advice

---

## Specialized Agents

### Product Manager (PM)

**Role**: Define features, write PRDs, coordinate with dev

**Responsibilities**:
- Gather requirements from Founder/CEO
- Write PRDs (reviewed by CFO for cost, CISO for security)
- Coordinate with CTO on feasibility
- Prioritize backlog

**Reports To**: CEO

**Cost Authority**: Must get CFO approval for any task >5K tokens

---

### Brainstorming Agent

**Role**: Memory keeper, decision logger

**Responsibilities**:
- Log all decisions to `decisions.log`
- Maintain decision history
- Extract lessons learned
- Track completed decisions

**Reports To**: CEO

**Outputs**: `.claude/memory/decisions.log` (append-only)

---

### Lead Developer

**Role**: Implement smart contracts, code quality

**Responsibilities**:
- Implement Anchor/Rust contracts
- Code review for gas optimization
- Report actual gas costs to CFO
- Lead team of dev agents

**Reports To**: CTO

**Cost Authority**: Must estimate gas + token cost; get CFO approval if >5K tokens

---

### QA Agent

**Role**: Testing, security scanning, quality assurance

**Responsibilities**:
- Unit & integration testing
- Coverage analysis
- Security scanning (Snyk, Bandit, OWASP ZAP)
- Report findings to CISO + CFO

**Reports To**: CISO (security), CTO (testing)

---

### Marketing Agent

**Role**: Campaigns, user education, community

**Responsibilities**:
- Plan campaigns (within CFO-approved budget)
- Create educational content
- Community engagement
- Monitor brand compliance (with CRO oversight)

**Reports To**: CEO

**Cost Authority**: CFO pre-approves marketing budget

---

## Authority Matrix

### Decision Type → Required Approvals

| Decision | CFO | CISO | CRO | Legal | CTO | CEO | Founder |
|----------|-----|------|-----|-------|-----|-----|---------|
| New feature | ✅* | ✅** | ✓ | ✓ | ✓ | ✓ | Final say |
| High-cost task | ✅ | — | — | — | — | — | Final say |
| Security change | — | ✅ | ✓ | — | ✓ | — | Final say |
| Infrastructure | — | ✓ | ✓ | — | — | — | Final say |
| Risk exposure | — | — | ✅ | ✓ | — | — | Final say |
| Budget increase | ✅ | — | ✓ | — | — | ✓ | Final say |
| Public launch / contract / new dependency | — | ✓ | ✓ | ✅ | — | — | Final say |

**Legend**:
- ✅ = Required approval (veto authority)
- ✓ = Consult (advisory)
- * = CFO approves if >5K tokens
- ** = CISO approves if security-sensitive

---

## Cost Consulting Protocol

**Rule**: Any action estimated to cost >5,000 tokens requires CFO approval before proceeding.

### Workflow

```
1. Agent estimates cost
   "Task: Deploy smart contract"
   "Estimated tokens: 7,500"
   "Estimated cost: $0.28"

2. Agent → CFO inbox message (JSON)
   {
     "type": "COST_ESTIMATE_REQUEST",
     "sender": "lead-dev",
     "receiver": "cfo",
     "task": "Deploy smart contract",
     "estimated_tokens": 7500,
     "estimated_cost_usd": 0.28
   }

3. CFO reviews & responds within 5 min
   {
     "type": "COST_APPROVAL",
     "status": "approved",
     "reason": "Within budget, high priority"
   }

4. Agent proceeds (or escalates to Founder if denied)

5. Agent logs actual cost to cost_logs/
   {
     "date": "2026-05-17",
     "agent": "lead-dev",
     "task_id": "task-001",
     "actual_tokens": 7200,
     "actual_cost_usd": 0.25,
     "notes": "Completed successfully"
   }
```

---

## Security Veto Process

**Rule**: CISO can block any security-sensitive decision.

### Workflow

```
1. Feature proposed with security implications
   "Feature: Add user login system"
   "Security considerations: password handling, session tokens, OWASP compliance"

2. CTO → CISO: Security review request

3. CISO reviews threat model & architecture
   - Checks: injection risks, auth/authz, data encryption, compliance
   - Can call Security Architect for threat modeling
   - Can call Security Analyst for code review

4. CISO responds:
   - "APPROVED: Security architecture sound"
   - "CONDITIONAL: Fix password hashing, then approved"
   - "DENIED: Critical vulnerability in approach; propose alternative"

5. If DENIED:
   - Feature blocked until remediated
   - Can escalate to Founder for override
   - Founder can override (takes responsibility)
```

---

## Risk Veto Process

**Rule**: CRO can block decisions with unacceptable risk exposure.

### Workflow

```
1. High-risk decision proposed
   "Proposal: Upgrade smart contract on mainnet with 8-hour testing"
   "Risk: Insufficient test coverage, potential loss of funds"

2. CRO assesses risk:
   - Probability of failure
   - Impact if failure occurs
   - Mitigation strategies

3. CRO response:
   - "ACCEPTABLE: Risk mitigated by insurance"
   - "CONDITIONAL: Add formal verification, then acceptable"
   - "UNACCEPTABLE: Risk exposure too high; reject"

4. If UNACCEPTABLE:
   - Decision blocked
   - Escalate to Founder for override
   - Founder takes responsibility for override decision
```

---

## Meeting Structure

### Daily Standup (09:00 UTC)

**Participants**: CEO, CTO, CFO, CISO, COO
**Duration**: 15 min
**Agenda**:
- What's in progress
- Any blockers
- Health status

**Output**: Daily standup report

---

### Weekly Planning (Mondays 10:00 UTC)

**Participants**: C-Level executives, Lead Dev, PM
**Duration**: 60 min
**Agenda**:
- Weekly OKRs
- Priority ranking
- Budget allocation
- Risk assessment

**Output**: Weekly plan document

---

### Financial Review (Mondays 14:00 UTC)

**Participants**: CFO, CTO, CEO, Founder
**Duration**: 30 min
**Agenda**:
- Token usage (actual vs budget)
- Cost per agent
- Gas costs (on-chain)
- Forecast for week

**Output**: Financial report to Founder

---

## Escalation Path

```
If blocker or decision needed:

Agent → Immediate Supervisor
  ↓ (wait <15 min)
If unresolved → Next level up
  ↓
CTO/CFO/CISO (depending on type)
  ↓ (wait <30 min)
If critical → CEO
  ↓ (wait <60 min)
If still unresolved → Founder
  ↓ (Founder decides)
```

---

## Key Rules

**Rule 1**: Founder has final say on everything. No appeals beyond Founder.

**Rule 2**: CFO has financial veto. Can block any action >5K tokens. Only Founder can override.

**Rule 3**: CISO has security veto. Can block any security-sensitive decision. Only Founder can override.

**Rule 4**: CRO has risk veto. Can block high-risk decisions. Only Founder can override.

**Rule 4b**: Legal has a legal hold for 4 categories (license, IP, sanctions, unlicensed regulated activity). Only Founder can override.

**Rule 5**: No single agent (except Founder) has absolute authority. Financial, security, risk, and technical decisions require multiple sign-offs.

**Rule 6**: Decisions are logged to `decisions.log`. All decisions are immutable records (append-only).

**Rule 7**: Cost consulting protocol is mandatory. No exceptions for cost estimation.

---

## Next Steps

- **See roles in detail?** → Read individual role descriptions above
- **Understand authority?** → Review Authority Matrix
- **Learn cost consulting?** → See Cost Consulting Protocol
- **Make a decision?** → Go to [Decisions Guide](./decisions.md)

---

**Maintained by**: BoringDAO Governance Council  
**Last updated**: 2026-05-17
