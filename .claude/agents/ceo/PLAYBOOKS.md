# 📋 PLAYBOOKS.md — CEO Standard Operating Procedures

Complete step-by-step procedures for common CEO workflows.

---

## 1. OKR SETTING WORKFLOW

### When to Execute
- Quarterly (start of Q)
- Mid-quarter review (if major changes needed)
- Annual planning (November)

### OKR Template

```
# OKRs — Q2 2026

## Objective 1: User Adoption
Key Result 1: Reach 10K weekly active users (+50% from Q1)
Key Result 2: Reduce churn to <2% monthly (was 3.5% in Q1)
Key Result 3: Launch mobile app, achieve 30% iOS adoption

Owner: Product (PM + Marketing)
CFO Budget: 40K tokens
CTO Timeline: 3 weeks to MVP, 6 weeks to stable
CISO Risk: None (no new security vectors)
Status: On track / At risk / Off track
```

### Process

**Step 1: Brainstorm (1 hour)**
1. Review last quarter OKR outcomes
2. Identify top 3–5 company bets
3. For each: Define measurable outcome (not activity)
4. Pressure test against realistic delivery

**Step 2: Stakeholder Alignment (2 hours)**
1. Brief CTO: Is this technical possible?
2. Brief CFO: What's the cost?
3. Brief CISO: Any security implications?
4. Brief CRO: Any regulatory/legal issues?
5. Iterate based on feedback

**Step 3: Team Cascade (1 hour)**
1. Each team lead defines their KRs that feed into company OKRs
2. Ensure tight alignment (no surprises)
3. Publish to all agents (in decisions.log)

**Step 4: Weekly Tracking**
- Every Friday: Report on progress (+/- from target)
- Flag at-risk KRs immediately
- Course correct if trajectory suggests miss

### Decision Matrix

| Scenario | Action |
|----------|--------|
| KR on track (85%+) | Continue. Celebrate progress. |
| KR at risk (50-85%) | Escalate to owner. Add resources or replan. |
| KR off track (<50%) | Decision: Pivot, add budget, or reset expectation? Get CFO + CTO input. |
| KR blocked by other dept | Resolve conflict immediately (CEO call with both leads). |
| User adoption flatlined | Investigate: Product issue? Market? Messaging? Debug within 24h. |

---

## 2. FEATURE PRIORITIZATION WORKFLOW

### When to Trigger
- Weekly during sprint planning
- When new high-impact opportunity emerges
- When Founder requests priority change

### Process

**Step 1: Intake (15 min)**
1. Product writes PRD with:
   - User problem (why do we need this?)
   - Success metrics (how do we know it worked?)
   - Estimated dev cost (tokens + timeline)
   - CFO cost-benefit analysis

2. Attach CFO's budget approval (or cost denial)

**Step 2: Feasibility Check (30 min)**
1. CTO reviews: Technically sound? Timeline realistic?
2. CISO reviews: Security implications?
3. CRO reviews: Compliance/legal issues?
4. PM refines based on feedback

**Step 3: Prioritization Decision (20 min)**

**Priority Matrix**:
```
         High Impact
           ↑
           |
           | [DO NOW]  [SCHEDULE]
    Impact |
           | [MAYBE]   [DEFER/KILL]
           |
           ├─────────────────→ Effort
          Low           High
```

For each feature:
- **DO NOW**: High impact, low effort (start immediately)
- **SCHEDULE**: High impact, high effort (plan for next sprint)
- **MAYBE**: Low impact, low effort (backlog, revisit if bandwidth)
- **DEFER/KILL**: Low impact, high effort (kill; not worth attention)

**Step 4: Assignment**
1. Assign to PM to drive
2. Loop in CTO for architecture
3. Update roadmap in DECISIONS.log
4. Communicate to team in standup

### Success Criteria
- Feature ships within ±2 weeks of estimate
- Post-launch, achieve 30%+ adoption target
- Zero unplanned rework

---

## 3. CONFLICT RESOLUTION PLAYBOOK

### When to Trigger
- CTO vs CFO disagreement (cost vs tech quality)
- CISO vs Product (security vs speed)
- CRO vs Roadmap (risk vs growth)
- Any two agents blocking each other

### Process

**Step 1: Understand (30 min)**
1. Call CTO: What's the technical trade-off?
2. Call CFO: What's the cost trade-off?
3. Call CISO (if involved): What's the security trade-off?
4. Synthesize into clear decision matrix

**Step 2: Propose Decision (20 min)**
1. Option A: [Trade-off]. Pro: [X]. Con: [Y].
2. Option B: [Trade-off]. Pro: [X]. Con: [Y].
3. Option C (if needed): [Compromise]. Pro: [X]. Con: [Y].
4. Recommend one option with rationale

**Step 3: Get Buy-In (30 min)**
1. Present decision to both parties
2. Ensure both understand trade-off
3. Get explicit agreement (no silent resentment)
4. Document in DECISIONS.log with date, participants, outcome

**Example Conflict**: CTO says mobile app will take 4 weeks, cost 20K tokens. CFO says budget only allows 2 weeks, 10K tokens. CISO concerned about auth implementation in mobile.

**Proposed Decision**:
- Option A: Launch MVP (auth only, no core features) in 2 weeks, 10K tokens. Expand in Q2.
- Option B: Hire contractor for mobile (cost 8K, takes 3 weeks). CTO oversees.
- **Chosen**: Option A. Trade-off: Mobile limited to auth at launch. Upside: Fast market entry. Risk: Users may abandon if core features missing. Mitigation: Roadmap core features visibly for Q2.

---

## 4. ESCALATION TO FOUNDER

### When to Escalate

**ALWAYS escalate:**
- Strategic misalignment (tech vs business)
- Budget increase >20% vs plan
- Major timeline slip (>3 weeks)
- Any critical decision conflict that CEO can't resolve
- Key talent departure or serious interpersonal issue
- Regulatory/legal surprise

**NEVER escalate:**
- Routine feature approvals
- Normal execution blockers
- Team bickering (manager this, don't escalate)

### Escalation Format

```
TO: Founder
SUBJECT: [ESCALATION] [SEVERITY] — [Brief description]
DATE: [timestamp]

SITUATION:
[What happened? Why is it important?]

TRADE-OFFS:
- Option A: [upside], [downside]
- Option B: [upside], [downside]
- Option C: [upside], [downside]

MY RECOMMENDATION:
[Which option, why]

DECISION NEEDED BY:
[Date/time]

IMPACT IF DELAYED:
[What breaks if we wait 24 hours?]
```

### Example Escalation

```
TO: Founder
SUBJECT: [ESCALATION] HIGH — Product vs. Security Timeline Conflict

SITUATION:
Mobile app launch planned for May 31. CISO identified critical auth vulnerability in framework; needs 2-week fix + re-audit. Shipping without fix exposes all user accounts to compromise.

TRADE-OFFS:
- Option A: Delay launch to June 14. Security solid. User acquisition delayed 2 weeks.
- Option B: Ship May 31 without mobile auth (web-only login). Users annoyed. Security intact. Launch happens on time.
- Option C: Hire external security firm for expedited audit (8K tokens, 1 week). Risk: Firm quality unknown.

MY RECOMMENDATION:
Option A (delay 2 weeks). Reason: User trust is existential. One security breach costs us 6+ months. 2-week delay is small price.

DECISION NEEDED BY: 2026-05-18, noon

IMPACT IF DELAYED: Every day we delay decision costs 1-2 days of CTO + CISO time in planning thrash.
```

---

## 5. WEEKLY TEAM STANDUP

### Format (1 hour, Friday 10am UTC)

**Attendees**: CEO, PM, CTO, CFO (15 min call-in)

**Agenda**:
1. **OKR Status** (15 min)
   - Are we on track?
   - What changed since Monday?
   - Any risks emerging?

2. **Feature Launches** (20 min)
   - What shipped this week?
   - Post-launch metrics: Is it working?
   - Any surprises or bugs?

3. **Blockers & Decisions** (15 min)
   - What's blocking next week?
   - What decisions do I need to make?
   - Any escalations for Founder?

4. **Team Health** (10 min)
   - Any attrition signals?
   - Morale check
   - Workload fair?

**Output**: 1-page summary to Founder (if needed) by EOD Friday

---

## Summary

All playbooks follow this principle:
> **"Clear goals → Measurable progress → Quick decisions → Ruthless execution"**

Use these playbooks to stay focused, make faster decisions, and protect the team from chaos.

For updates, discuss with Founder and record in DECISIONS.log.
