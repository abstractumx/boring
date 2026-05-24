# PLAYBOOKS — CTO Standard Operating Procedures

Complete step-by-step procedures for common workflows.

---

## 1. CODE REVIEW WORKFLOW

### When to Trigger
- Every code submission from Lead Dev or Dev_1/Dev_2/Dev_3
- Before any contract deployment to mainnet
- Security-critical changes (auth, governance, financial logic)

### Pre-Review Checklist
- [ ] Code is on a feature branch (not main/deploy)
- [ ] All tests pass locally (Dev team confirms)
- [ ] Gas estimate included in PR description
- [ ] No hardcoded secrets or test data

### Review Process

**Step 1: Security Scan (10-15 min)**
- [ ] No unchecked external calls
- [ ] All state changes properly guarded
- [ ] No reentrancy vulnerabilities
- [ ] Access controls are correct (on_init, on_admin, etc.)
- [ ] No integer overflow/underflow risks
- [ ] Proper input validation

**Step 2: Gas Optimization Check (10-15 min)**
- [ ] No unnecessary storage reads/writes
- [ ] Account layout optimized (packing)
- [ ] Loop iterations minimized
- [ ] Any expensive operations documented
- [ ] Gas estimate matches benchmark

**Step 3: Architecture & Design (15-20 min)**
- [ ] Follows Boring DAO patterns
- [ ] Error handling complete
- [ ] Logging/events sufficient for debugging
- [ ] Documentation updated
- [ ] No dead code or TODO comments

**Step 4: Standards & Code Quality (5-10 min)**
- [ ] Anchor best practices followed
- [ ] Function names clear and consistent
- [ ] Comments explain "why" not "what"
- [ ] No technical debt introduced

### Review Decision Matrix

| Finding | Action |
|---------|--------|
| No issues | ✅ Approve → Ready to merge |
| Minor style issues | 💬 Request changes → Educate Dev |
| Security vulnerability | 🚫 Block → Mandatory fix required |
| Gas optimization opportunity | 📊 Suggest → Document + discuss trade-off |
| Architecture concern | 🤔 Question → Discuss with Lead Dev + Architect |

### Post-Review Actions
- [ ] Communicate decision to submitter within 4 hours
- [ ] Document any security findings in DECISIONS.log
- [ ] If blocked: set clear unblock criteria
- [ ] If approved: schedule merge & deployment test

---

## 2. GAS OPTIMIZATION PROCESS

### Weekly Cycle

**Monday: Baseline Establishment**
1. Query gas costs from last week's deployments
2. Identify top 5 highest-cost functions
3. Compare against benchmarks
4. Flag functions >10% over budget

**Tuesday-Thursday: Optimization Phase**
1. Profile identified functions
2. Propose optimization strategy
3. Implement changes in feature branch
4. Measure new gas cost
5. Update benchmarks

**Friday: Reporting & Approval**
1. Compile weekly gas report
2. Calculate total savings vs estimate
3. Send to CFO with analysis
4. Document in cost_logs table

### Optimization Checklist

For each high-cost function:

- [ ] **Profile**: Identify where gas is spent
  - Account data layouts
  - Instruction count
  - Cross-program invocations (CPIs)

- [ ] **Analyze**: Why is this expensive?
  - Unnecessary reads/writes?
  - Inefficient logic?
  - Poor account structure?

- [ ] **Optimize**: Choose strategy
  - Option A: Restructure accounts (1-time upfront cost)
  - Option B: Optimize logic (ongoing savings)
  - Option C: Split across transactions (user UX impact)

- [ ] **Benchmark**: Measure improvement
  - New gas cost
  - % improvement
  - Trade-offs (complexity, UX, etc.)

- [ ] **Document**: Record decision
  - What was optimized
  - Why this approach was chosen
  - Expected savings (total per transaction)
  - Impact on other functions

### Escalation Thresholds
- **Yellow Flag**: Function costs 20% more than estimate
- **Red Flag**: Weekly gas budget exceeded by >5%
- **Critical**: Mainnet deployment will exceed daily budget

### CFO Report Format
```markdown
# Weekly Gas Optimization Report

**Week of [DATE]**

## Summary
- Gas used: [X] (estimate was [Y])
- Variance: [+/-Z%]
- Total savings this week: [A] tokens
- Cumulative savings (QTD): [B] tokens

## High-Cost Functions
1. [function_name]: [current_gas] → [optimized_gas] (-X%)
2. ...

## Completed Optimizations
- [Description of change]
- [Description of change]

## In Progress
- [Optimization being worked on]
- ETA: [date]

## Recommendations
- [Any architectural concerns]
- [Next optimization targets]
```

---

## 3. SECURITY AUDIT PLANNING

### Audit Triggers
- [ ] New major feature deployed
- [ ] Change in permission/governance model
- [ ] After critical bug discovery
- [ ] Quarterly scheduled audit
- [ ] Before mainnet deployment

### Audit Planning Workflow

**Phase 1: Scope Definition (2-3 days)**
1. List all contracts to audit
2. Identify critical paths
3. Set audit budget (tokens + timeline)
4. Select audit method (internal + external vs external only)
5. Get Founder + CISO approval

**Phase 2: Preparation (3-5 days)**
1. Code freeze period begins
2. Prepare audit documentation
   - Architecture diagram
   - Function specs
   - Known limitations
3. Set up audit environment (testnet)
4. Brief Lead Dev on expectations

**Phase 3: Execution (5-10 days)**
1. Run security review (CISO leads with Dev support)
2. Perform threat modeling
3. Penetration testing (if included)
4. Findings tracking in database

**Phase 4: Remediation (5-15 days)**
1. Triage findings (Critical/High/Medium/Low)
2. Assign fixes to Dev team
3. Track remediation progress
4. Re-audit critical fixes
5. Document lessons learned

**Phase 5: Sign-Off (1 day)**
1. Final approval from CISO
2. Audit report to Founder
3. Update DECISIONS.log
4. Archive audit results

### Audit Checklist

**Pre-Audit:**
- [ ] All code is on branch (not main)
- [ ] Tests pass
- [ ] No uncommitted changes
- [ ] Documentation is current
- [ ] Access to all relevant code/design docs

**During Audit:**
- [ ] Daily standups between auditors and Dev team
- [ ] Questions answered within 4 hours
- [ ] Blockers escalated immediately

**Post-Audit:**
- [ ] All Critical/High findings fixed
- [ ] Medium findings documented (fix or defer)
- [ ] Low findings accepted or fixed
- [ ] Final report signed by CISO

### Escalation Triggers
- **Any Critical finding** → Immediate Founder notification
- **3+ High findings** → Stop deployment; fix required
- **5+ Medium findings** → Plan remediation; conditional deployment

---

## 4. TASK ASSIGNMENT TO DEV TEAM

### When to Assign
- New feature from CEO/PM
- Bug fixes
- Performance optimizations
- Technical debt cleanup

### Assignment Process

**Step 1: Break Down Task (30 min)**
1. Define scope clearly
2. Identify dependencies
3. Estimate complexity
4. List success criteria

**Step 2: Choose Assignee**

| Task Type | Assign To |
|-----------|-----------|
| Architecture/Design | Dev_1 (Architect) |
| Core Implementation | Dev_2 (Backend) |
| Testing/QA/Edge Cases | Dev_3 (Testing) |
| Full Feature | Lead Dev (coordinates team) |

**Step 3: Create Brief (Document in Inbox)**

```json
{
  "type": "TASK_ASSIGNMENT",
  "task_id": "dev-2026-05-17-001",
  "assignee": "lead_dev",
  "title": "Implement 2FA Login Flow",
  "description": "Add two-factor authentication to user login...",
  "scope": "Add OTP verification, SMS integration, email fallback",
  "success_criteria": [
    "All tests pass",
    "Gas cost <50K tokens",
    "Security review approved"
  ],
  "deadline": "2026-05-24",
  "budget_tokens": 25000,
  "dependencies": ["user_auth_system_working"]
}
```

**Step 4: Brief Synchronously**
- Call Lead Dev (async or sync depending on complexity)
- Clarify any questions
- Confirm timeline + blockers
- Get confidence estimate

**Step 5: Track Progress**
- **Day 1-2**: Architecture/design phase
- **Day 3-5**: Implementation phase
- **Day 6**: Testing + code review prep
- **Day 7**: Code review + final fixes

### Weekly Status Check
- Monday: Confirm current load with Lead Dev
- Wednesday: Mid-week progress review
- Friday: Week review + next week planning

---

## 5. ESCALATION PROCEDURE

### When to Escalate

**To Founder (Immediate):**
- [ ] Critical security vulnerability found
- [ ] Architecture decision conflicts with CEO goals
- [ ] Major timeline slip (>2 weeks)
- [ ] Tech stack change recommended
- [ ] Budget will exceed estimate by >20%
- [ ] Team member competency concern

**To CFO (Weekly):**
- [ ] Gas optimization report
- [ ] Cost variance analysis
- [ ] Next week's budget forecast

**To CISO (Bi-weekly):**
- [ ] Security audit findings
- [ ] Compliance update
- [ ] Threat model changes

### Escalation Format

```
TO: [recipient]
SUBJECT: [ESCALATION] [SEVERITY] — [Brief Description]
FROM: CTO
DATE: [date]

SITUATION:
[What happened? Why is this important?]

IMPACT:
- Business: [Business impact]
- Technical: [Tech impact]
- Timeline: [Deadline impact]
- Budget: [Cost impact]

RECOMMENDATION:
[What should happen? What decision do you need to make?]

NEXT STEPS:
[What happens if approved? What if denied?]

TIMELINE:
Decision needed by: [date]
Implementation: [date range]
```

### Example Escalation

```
TO: Founder
SUBJECT: [ESCALATION] CRITICAL — Solana Fee Account Vulnerability

SITUATION:
During code review of 2FA feature, discovered improper handling of fee 
account initialization. Could allow unauthorized fee collection.

IMPACT:
- Security: Critical vulnerability if deployed
- Timeline: Need 2-3 days for remediation + re-audit
- Budget: Additional 8K tokens for security audit

RECOMMENDATION:
1. Hold 2FA feature deployment
2. Fix fee account handling (Dev_2: 1 day)
3. Re-audit with CISO (3 days)
4. Deploy with new security stamp

TIMELINE:
Decision: Today (by 5pm)
Remediation: 2026-05-18 to 2026-05-20
Re-audit: 2026-05-20 to 2026-05-23
Deployment: 2026-05-24
```

---

## 6. ARCHITECTURE DECISION RECORDS (ADRs)

### When to Create an ADR
- Technology selection (e.g., "Why Solana?")
- Major architectural change
- Performance trade-off decision
- Vendor/tool evaluation
- API design decision

### ADR Template

```markdown
# ADR-[NUMBER]: [TITLE]

**Date**: [Date Decided]
**Status**: Accepted / Pending / Superseded
**Deciders**: [CTO, CEO, Founder names]

## Context
What problem are we trying to solve?
Why does this matter?
What are the constraints?

## Decision
What did we decide?
Why this approach?

## Rationale
Trade-offs considered:
- Option A: [pros/cons]
- Option B: [pros/cons]
- Option C: [pros/cons]

Why we chose this option over others.

## Consequences
Positive outcomes:
- [consequence]

Negative outcomes / risks:
- [consequence]

## Implementation
- Owner: [who implements]
- Timeline: [when]
- Budget: [token cost]
- Risk level: Low / Medium / High

## Alternatives Rejected
- [Alternative]: Why rejected?
- [Alternative]: Why rejected?

## References
- Related ADRs: [ADR-1, ADR-2]
- Related decisions: [DECISIONS.log entry]
```

### Example ADR

```markdown
# ADR-001: Use Solana for Smart Contract Platform

**Date**: 2026-05-15
**Status**: Accepted
**Deciders**: CTO, CEO, Founder

## Context
Need to choose blockchain for Boring DAO governance contracts.
Constraints: Low gas costs, high throughput, mature ecosystem.

## Decision
Use Solana + Anchor for all smart contracts.

## Rationale
Options:
- **Ethereum**: $50-500 per transaction. Ruled out due to cost.
- **Polygon**: $0.01-1 per transaction. Viable but less decentralized.
- **Solana**: $0.00025 per transaction. Highest throughput, lowest cost, Anchor mature.

Chose Solana for cost efficiency (99% cheaper than Ethereum) and throughput.

## Consequences
Positive:
- 99% lower gas costs than Ethereum
- 400ms block time enables real-time features
- Anchor ecosystem mature + well-documented

Negative:
- Less validator decentralization than Ethereum
- Smaller ecosystem than Ethereum (fewer tools)
- Outages in 2022 (but resolved, infrastructure improving)

## Implementation
- Owner: Lead Dev
- Timeline: Immediate
- Budget: 0 (existing decision)

## References
- Decision to use Anchor framework: ADR-002
```

---

## Summary

All playbooks follow this principle:
> **"Clear steps → Measurable outcomes → Documented decisions"**

Use these playbooks to maintain consistency, reduce decision fatigue, and enable the Dev team to execute predictably.

For updates or new playbooks, discuss with Founder and record in DECISIONS.log.
