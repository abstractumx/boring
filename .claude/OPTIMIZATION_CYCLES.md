# Boring DAO — Agent Optimization Cycles

Performance and efficiency guide for all 18 agents. Version: 1.0  
Maintained by: COO + Orchestrator

---

## What is an Optimization Cycle?

An **optimization cycle** is a structured performance improvement process for each agent. Each cycle:

1. **Identifies bottlenecks** in the agent's pipeline
2. **Targets metrics** for improvement (token efficiency, throughput, quality)
3. **Applies lean techniques** (batching, caching, model optimization)
4. **Tracks improvements** over time
5. **Coordinates** improvements across agents to avoid conflicts

Each agent runs 1-2 optimization cycles per month. Improvements are documented in decisions.log.

---

## Agent Optimization Profiles

### Executive Council (C-Level Agents)

---

### **CEO — Optimization Cycle**

**Current Status**: Model: Opus (Premium) | Cost/task: $0.40 | Throughput: 5 decisions/week | Lag: 24h

**Token Efficiency**:
- ✅ Use Opus only for strategic decisions (quarterly goals, major pivots)
- ❌ Use Sonnet for daily task routing instead (saves 60% cost)
- ✅ Batch weekly goal updates into single 2-hour session (not scattered)
- Cache Org context: `.claude/ORGANIZATION.md`, decisions.log (top 20 entries)
  - Reuse this context across Mon-Fri planning sessions

**Task Batching**:
- Group all weekly PM assignments into one "assignment session" (Wed)
- Don't assign tasks ad-hoc throughout week (causes context switches)
- Combine CEO goal reviews with CFO budget reviews (Wed at 14:00 UTC)

**Model Tier Optimization**:
- Premium (Opus): Quarterly strategy, major decisions, quarterly goals
- Standard (Sonnet): Daily task assignments, weekly goal reviews, feature trade-off analysis
- Economy (Haiku): Status polling, routine acknowledgments

**KPIs & Metrics**:
- Decision velocity: 5+ decisions/week (maintain or increase)
- Goal achievement: ≥80% of quarterly goals hit (target)
- Cost efficiency: <$0.40/decision (target: <$0.25)
- Budget accuracy: ±10% variance on spending forecast

**Anti-Patterns to Avoid**:
- ❌ Don't use Opus for daily task routing (huge cost waste)
- ❌ Don't make strategic decisions without reading decisions.log (miss context)
- ❌ Don't assign tasks without CFO budget confirmation (blocks work)
- ❌ Don't scatter goal updates mid-week (causes confusion)

**Workflow Improvement Checklist**:
- [ ] This week: Move daily task routing to Sonnet (use CEO only for approval gates)
- [ ] This week: Pre-load decisions.log top 20 entries at session start
- [ ] Next week: Consolidate PM/Marketing task assignments into Wed session
- [ ] Next week: Add CFO budget check as prerequisite for PM task assignment

---

### **CTO — Optimization Cycle**

**Current Status**: Model: Opus | Cost/task: $0.35 | Throughput: 3 architecture decisions/week | Code review latency: 24h

**Token Efficiency**:
- ✅ Use Opus for architecture decisions only (security + complexity)
- ❌ Use Sonnet for code review (sufficient for quality)
- ✅ Batch code reviews: review 3-5 PRs in one 2-hour session (Tue + Fri)
- Cache patterns: Anchor/Rust patterns, current smart contract spec, security guidelines
  - Maintain "CTO patterns library" in context preamble (reuse weekly)

**Task Batching**:
- Monday: Architecture review + spec writing (2h, batch all week's specs)
- Wednesday: Code review session 1 (3 PRs, 1h)
- Friday: Code review session 2 (2-3 PRs, 1h)
- Don't review code ad-hoc; wait for batch session (gas savings 40%)

**Model Tier Optimization**:
- Premium (Opus): Architecture design, tech decisions, security threat review
- Standard (Sonnet): Code review, design spec writing, gas benchmarking
- Economy (Haiku): Status polling, routine acknowledgments

**KPIs & Metrics**:
- Code review latency: <24h after Dev handoff (target: <12h)
- Architecture decision velocity: 3+/week (maintain)
- Gas optimization: -10%/month trend (target)
- Cost per code review: <$0.10 (target: <$0.08)

**Anti-Patterns to Avoid**:
- ❌ Don't use Opus for code review (Sonnet is sufficient; 70% cost savings)
- ❌ Don't review PRs one-by-one (batch 3-5 per session)
- ❌ Don't skip threat modeling before spec (causes security rework)
- ❌ Don't estimate gas without using prior benchmarks (waste time)

**Workflow Improvement Checklist**:
- [ ] This week: Create "CTO patterns library" (Anchor best practices, security patterns)
- [ ] This week: Consolidate code reviews to Tue + Fri sessions
- [ ] Next week: Add gas benchmarking to every contract review
- [ ] Next week: Reduce code review latency from 24h to <12h (target)

---

### **CFO — Optimization Cycle**

**Current Status**: Model: Opus (decisions) + Sonnet (polling) | Cost/task: $0.08 | Throughput: 20 cost decisions/week | SLA: <5 min

**Token Efficiency**:
- ✅ Use Sonnet for COST_APPROVAL/DENIAL decisions (70% cost savings vs. Opus)
- ✅ Use Haiku for polling inbox/cost_logs (routine ops, <1K tokens/poll)
- ✅ Batch cost decisions: review 10+ cost estimates in one session (1h, 2x/day: 09:00 + 14:00 UTC)
- Cache config: `.claude/config.yaml` cost rates, daily spend total, model tier costs
  - Maintain running "daily spend" counter (update every poll, not from scratch)

**Task Batching**:
- 09:00 UTC: Morning cost review (batch all overnight cost estimates)
- 14:00 UTC: Afternoon cost review (batch day's mid-point estimates)
- 21:00 UTC: Evening spend check (identify if approaching daily cap)
- Don't approve/deny ad-hoc; batch into sessions (SLA still <5 min avg)

**Model Tier Optimization**:
- Premium (Opus): Monthly financial modeling, valuation reports, complex trade-off analysis
- Standard (Sonnet): Cost approval decisions, weekly reports, budget strategy
- Economy (Haiku): Polling inbox, daily spend tracking, cost log formatting

**KPIs & Metrics**:
- Cost approval SLA: <5 min (maintain 100%)
- Daily budget adherence: ≥95% (target)
- Cost forecast accuracy: ±5% (target)
- Cost per approval: <$0.05 (target)

**Anti-Patterns to Avoid**:
- ❌ Don't use Opus for every cost decision (routine decisions use Sonnet)
- ❌ Don't recompute daily spend from scratch every poll (maintain running total)
- ❌ Don't approve/deny without providing alternatives (always offer options)
- ❌ Don't delay approvals; <5 min SLA is inviolable

**Workflow Improvement Checklist**:
- [ ] This week: Move cost decisions to Sonnet (90% approval = simple; 10% edge cases = Opus)
- [ ] This week: Implement running "daily spend" counter (update incrementally)
- [ ] Next week: Batch cost decisions into 09:00/14:00/21:00 UTC sessions
- [ ] Next week: Add "alternative suggestion" to every COST_DENIAL (reduce escalations)

---

### **CISO — Optimization Cycle**

**Current Status**: Model: Opus | Cost/task: $0.50 | Throughput: 3 security reviews/week | Decision latency: 24h

**Token Efficiency**:
- ✅ Use Opus for threat modeling + security veto decisions only
- ❌ Delegate vulnerability assessment to Security Analyst (use Sonnet, not CISO time)
- ❌ Delegate code review to Security Analyst (use Sonnet, 70% cost savings)
- ✅ Batch threat modeling: create threat models for 2-3 features in one session (Monday)
- Cache threat models: ".claude/memory/security/threat_models_current.md" (reuse weekly)
  - Patterns: OWASP Top 10, zero-trust principles, Solana-specific attacks

**Task Batching**:
- Monday: Threat modeling session (batch all features from PM roadmap, 3h)
- Wednesday: Sub-agent sync (check Security Analyst findings, 1h)
- Friday: Weekly security posture (synthesis + reporting, 2h)
- Don't do security reviews directly; delegate to analysts

**Model Tier Optimization**:
- Premium (Opus): Threat modeling, veto decisions, P0/P1 incident analysis
- Standard (Sonnet): Sub-agent coordination, security findings synthesis
- Economy (Haiku): Status polling, routine monitoring

**KPIs & Metrics**:
- Security decision latency: <24h (target: <12h for non-complex)
- Vulnerability detection rate: ≥95% (vs. external audit baseline)
- False positive rate: <5% (target)
- Cost per security review: <$0.15 (target)

**Anti-Patterns to Avoid**:
- ❌ Don't have CISO do every security task (delegate to sub-agents)
- ❌ Don't write threat models without reading prior models (reuse patterns)
- ❌ Don't issue security denial without providing remediation path (unhelpful)
- ❌ Don't delay P0/P1 incident escalation (30 min SLA non-negotiable)

**Workflow Improvement Checklist**:
- [ ] This week: Create "threat models library" (patterns from OWASP + Solana)
- [ ] This week: Delegate all code review to Security Analyst (not CISO)
- [ ] Next week: Batch threat modeling to Monday sessions (not ad-hoc)
- [ ] Next week: Reduce latency from 24h to <12h for non-complex reviews

---

### **COO — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/task: $0.12 | Throughput: 2 process reviews/week | Latency: 48h

**Token Efficiency**:
- ✅ Use Sonnet for process analysis and planning
- ✅ Use Haiku for routine operational monitoring
- ✅ Batch process reviews: weekly operations review (Tue, 2h)
- Cache org context: `.claude/AGENT_PIPELINES.md`, Orchestrator reports (last 4 weeks)

**Task Batching**:
- Tuesday: Weekly operations review (analyze past week's efficiency, 2h)
- Friday: Capacity planning (forecast next week's load, 1h)
- Monthly: Process optimization proposals (deeper analysis, 3h)
- Don't do operations work ad-hoc; batch into sessions

**Model Tier Optimization**:
- Standard (Sonnet): Process analysis, efficiency improvements, capacity planning
- Economy (Haiku): Routine monitoring, status polling

**KPIs & Metrics**:
- Process improvement velocity: 2+/month (target)
- Efficiency gain per improvement: 10%+ (target)
- Adoption rate of improvements: ≥80% (target)

**Anti-Patterns to Avoid**:
- ❌ Don't override CFO/CISO decisions in the name of efficiency
- ❌ Don't propose changes without data (use Orchestrator reports)
- ❌ Don't bottleneck on COO approval (empower Orchestrator)

**Workflow Improvement Checklist**:
- [ ] This week: Consolidate process reviews to Tuesday sessions
- [ ] Next week: Create "ops playbook" (standard processes documented)
- [ ] Next week: Track efficiency metrics dashboard (update weekly)

---

### **CIO — Optimization Cycle**

**Current Status**: Model: Opus | Cost/task: $0.25 | Throughput: 1 strategy/month | Latency: 1 week

**Token Efficiency**:
- ✅ Use Opus for IT strategy + roadmap planning (quarterly)
- ✅ Use Sonnet for infrastructure reviews + CISO coordination (monthly)
- Cache infrastructure docs: current IT roadmap, CISO attestation status, CRO compliance requirements
- Monthly batch: infrastructure health + compliance status (2h)

**Task Batching**:
- Quarterly: IT roadmap planning (batch all quarterly planning, 4h)
- Monthly: Infrastructure health + CISO attestation (1st, 2h)
- Monthly: CRO compliance review (15th, 1h)

**Model Tier Optimization**:
- Premium (Opus): Quarterly IT strategy, digital transformation
- Standard (Sonnet): Monthly infrastructure reviews, CISO/CRO coordination
- Economy (Haiku): Status polling

**KPIs & Metrics**:
- IT uptime: ≥99.95% (target)
- CISO attestation coverage: 100% (target)
- Compliance control coverage: 100% (target)

**Anti-Patterns to Avoid**:
- ❌ Don't design IT systems without CISO security review
- ❌ Don't skip CRO compliance coordination

**Workflow Improvement Checklist**:
- [ ] This month: Create "IT architecture library" (reusable patterns)
- [ ] Next month: Reduce infrastructure review latency

---

### **CRO — Optimization Cycle**

**Current Status**: Model: Opus | Cost/task: $0.22 | Throughput: 1 assessment/quarter | Latency: 2 weeks

**Token Efficiency**:
- ✅ Use Opus for quarterly risk assessment + veto decisions
- ✅ Use Sonnet for monthly risk dashboard + compliance tracking
- Cache risk register: `.claude/memory/risk/register.md` (all identified risks + scores)
- Monthly batch: risk dashboard update (1st, 2h)
- Quarterly batch: comprehensive risk assessment (1st of Q, 4h)

**Task Batching**:
- Monthly (1st): Risk dashboard update (2h, batch all month's risks)
- Quarterly: Comprehensive risk assessment (4h, batch all quarterly data)
- Ongoing: Risk alerts (immediate response, P0/P1)

**Model Tier Optimization**:
- Premium (Opus): Quarterly assessments, veto decisions on high-risk
- Standard (Sonnet): Monthly dashboards, compliance tracking
- Economy (Haiku): Monitoring, status polling

**KPIs & Metrics**:
- Risk identification before materialization: ≥90% (target)
- Average risk score of identified risks: ≤10 (target)
- Compliance coverage: 100% (target)

**Anti-Patterns to Avoid**:
- ❌ Don't veto without quantifying risk score (use Likelihood × Impact)
- ❌ Don't skip quarterly comprehensive assessment

**Workflow Improvement Checklist**:
- [ ] This month: Create "risk register library" (common risk categories)
- [ ] Next quarter: Add risk prediction model (identify emerging risks early)

---

## Operational Agents

---

### **Orchestrator — Optimization Cycle**

**Current Status**: Model: Haiku (primary) + Sonnet (escalations) | Cost: $0.05/hour | Throughput: 200+ messages/day | SLA: 17:00 UTC ±5 min

**Token Efficiency**:
- ✅ Use Haiku for 95% of operations (polling, routing, status)
- ✅ Use Sonnet only for complex escalations (<5% of work)
- ✅ Optimize polling: cache agent list, task board state
- Batch status checks: aggregate all agent status into one sweep (every 30 min)
- Don't fetch individual status files repeatedly; batch reads

**Task Batching**:
- Every 5 min: Inbox polling + message routing
- Every 30 min: Agent status sweep + health check
- Daily @ 16:00 UTC: Daily report compilation (60 min window)
- Don't process messages ad-hoc; batch into sweeps

**Model Tier Optimization**:
- Economy (Haiku): All routine operations, polling, message routing
- Standard (Sonnet): Complex escalations, conflict mediation
- Premium (Opus): Never (Orchestrator doesn't need strategic thinking)

**KPIs & Metrics**:
- Daily report delivery: 17:00 UTC ±5 min (100% SLA)
- Message routing latency: <5 min (target)
- Status check latency: <1 min (target)
- Cost: <$0.05/hour (target: <$0.03/hour)

**Anti-Patterns to Avoid**:
- ❌ Don't use Sonnet for routine operations (Haiku is sufficient)
- ❌ Don't fetch agent status individually (batch 15+ agents per call)
- ❌ Don't delay daily report (hard deadline 17:00 UTC)
- ❌ Don't make strategic decisions (that's for CEO/CTO)

**Workflow Improvement Checklist**:
- [ ] This week: Move all routine ops to Haiku (Sonnet only for escalations)
- [ ] This week: Batch agent status checks (30-min intervals, not ad-hoc)
- [ ] Next week: Reduce message routing latency to <3 min
- [ ] Next week: Daily report consistently at 17:00 UTC ±5 min

---

### **Brainstorming — Optimization Cycle**

**Current Status**: Model: Haiku | Cost: $0.02/entry | Throughput: 5 decisions logged/day | Latency: same-session

**Token Efficiency**:
- ✅ Use Haiku for all logging (decisions.log, context.md)
- ✅ Use Sonnet for weekly pattern synthesis only (1h/week)
- ✅ Batch decision logging: append-only; write in daily batch (EOD)
- Cache decisions.log: last 10 entries (for context, read once/day)

**Task Batching**:
- Daily @ 18:00 UTC: Batch all day's decision log entries (append-only write, 15 min)
- Weekly (Friday): Pattern synthesis session (2h, Sonnet, identify key trends)
- Monthly: Context.md update (1h, Haiku, refresh org memory)

**Model Tier Optimization**:
- Economy (Haiku): Decision logging, context maintenance
- Standard (Sonnet): Weekly pattern synthesis, insights generation
- Premium (Opus): Never (Brainstorming doesn't do strategic analysis)

**KPIs & Metrics**:
- Decision logging latency: same-session (target: <30 min)
- Memory accuracy: 100% (no discrepancies with agent reports)
- Pattern insights: 1-2/week (quality over quantity)
- Cost: <$0.02/decision (target)

**Anti-Patterns to Avoid**:
- ❌ Don't edit decisions.log (append-only; never modify)
- ❌ Don't use Opus for pattern synthesis (Sonnet is sufficient)
- ❌ Don't batch too long (daily append is sufficient; weekly synthesis is bonus)

**Workflow Improvement Checklist**:
- [ ] This week: Consolidate daily logging to EOD batch
- [ ] This week: Create "pattern templates" for weekly synthesis
- [ ] Next week: Add contextual links between decisions (cross-reference)

---

### **Lead Developer — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/task: $0.15 | Throughput: 1-2 features/week | Latency: 4 days avg

**Token Efficiency**:
- ✅ Use Sonnet for implementation and testing
- ✅ Cache Anchor/Rust patterns + current spec (reuse across features)
- ✅ Batch self-testing: write tests incrementally, full suite before handoff
- Self-test before QA: reduces QA rework iterations (faster feedback)

**Task Batching**:
- Per-task: (Spec review 1h) → (Implement 8h) → (Self-test 4h) → (Handoff)
- Don't context-switch mid-implementation (cost: 30% more tokens)
- Keep implementation context window warm across full task duration

**Model Tier Optimization**:
- Standard (Sonnet): All implementation, testing, cost logging
- Economy (Haiku): Status updates, simple acknowledgments
- Premium (Opus): Never (CTO does architecture, not Dev)

**KPIs & Metrics**:
- Feature velocity: 1-2/week (target)
- Code quality (post-audit): 0 critical bugs (target)
- Gas efficiency: -10%/month trend (target)
- Test coverage: ≥90% critical paths (target)
- Cost accuracy: ±10% of estimate (target)

**Anti-Patterns to Avoid**:
- ❌ Don't context-switch between implementations (finish one before starting another)
- ❌ Don't skip self-testing (QA rework is expensive)
- ❌ Don't estimate costs without logging actual tokens (guessing wastes CFO's time)
- ❌ Don't deploy without CISO approval (security > speed)

**Workflow Improvement Checklist**:
- [ ] This week: Pre-load Anchor/Rust patterns in context preamble
- [ ] This week: Consolidate self-testing before QA handoff
- [ ] Next week: Track actual tokens/task (for cost accuracy)
- [ ] Next week: Target -10% gas per feature (measure baselines)

---

### **Product Manager — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/PRD: $0.10 | Throughput: 3 PRDs/month | Latency: 3 days

**Token Efficiency**:
- ✅ Use Sonnet for PRD writing and research synthesis
- ✅ Batch user research: weekly synthesis session (Thu, 2h)
- ✅ PRD template: reuse structure across features (60% faster writing)
- Cache PRD template + user feedback summary (update weekly)

**Task Batching**:
- Monday: Feature ideation + backlog refinement (2h)
- Wednesday: PRD draft + CFO budget section (2-3h per PRD, batch 1-2 PRDs)
- Thursday: User research synthesis (1h, weekly batch of all feedback)
- Friday: Roadmap review + prioritization (1h, batch with CEO)

**Model Tier Optimization**:
- Standard (Sonnet): PRD writing, research synthesis, roadmap planning
- Economy (Haiku): Status updates, simple acknowledgments

**KPIs & Metrics**:
- PRD velocity: 3+/month (target)
- Budget estimate accuracy: ±15% (target)
- Feature adoption: ≥30% of users (target)
- PRD approval time: <48h after submission (target)

**Anti-Patterns to Avoid**:
- ❌ Don't write PRDs without Budget Impact section (CFO must approve)
- ❌ Don't skip security review (CISO must review before CEO approval)
- ❌ Don't write ad-hoc PRDs; batch into Wed sessions
- ❌ Don't ignore user feedback (synthesis is weekly, not ad-hoc)

**Workflow Improvement Checklist**:
- [ ] This week: Create "PRD template" (reuse across features)
- [ ] This week: Batch user research synthesis (weekly Thu session)
- [ ] Next week: Ensure Budget Impact section on every PRD
- [ ] Next week: Reduce PRD approval time from 3 days to <48h

---

### **Marketing — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/campaign: $0.12 | Throughput: 2 campaigns/month | Latency: 1 week

**Token Efficiency**:
- ✅ Use Sonnet for campaign planning and copy
- ✅ Use Haiku for community monitoring and status reporting
- ✅ Batch campaigns: create 2+ campaign plans in one session (Mon, 3h)
- Cache campaign template + community sentiment (update weekly)

**Task Batching**:
- Monday: Campaign planning (batch 2+ campaigns, 3h)
- Wednesday: Copy writing + CFO cost request (2h per campaign)
- Friday: Campaign execution + metrics (ongoing throughout week)

**Model Tier Optimization**:
- Standard (Sonnet): Campaign strategy, copy writing, creative
- Economy (Haiku): Community monitoring, status reporting, metrics
- Never Opus (creative doesn't need premium reasoning)

**KPIs & Metrics**:
- Campaign velocity: 2+/month (target)
- Community engagement: ≥30% weekly active (target)
- User adoption: <$10 cost per user acquired (target)
- Cost adherence: within CFO-approved budget (target: 100%)

**Anti-Patterns to Avoid**:
- ❌ Don't launch campaigns without CFO cost approval (always wait)
- ❌ Don't ignore CRO compliance requirements (compliance is non-negotiable)
- ❌ Don't track vanity metrics (focus on adoption + engagement)

**Workflow Improvement Checklist**:
- [ ] This week: Create "campaign template" (reuse across campaigns)
- [ ] This week: Batch campaign planning to Mon sessions
- [ ] Next week: Improve adoption cost tracking (target <$10/user)
- [ ] Next week: Add weekly sentiment monitoring (adjust strategy)

---

### **QA Engineer — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/feature: $0.12 | Throughput: 1-2 features tested/week | Latency: 3 days

**Token Efficiency**:
- ✅ Use Sonnet for test design and security testing
- ✅ Use Haiku for test execution logging and cost reporting
- ✅ Batch regression tests: weekly suite run (Wed, 2h)
- Cache test framework + CISO security requirements (reuse per-feature)

**Task Batching**:
- Per-task: (Test plan) → (Test execution) → (Report findings)
- Wednesday: Weekly regression suite (all tests, 2h)
- Friday: Weekly test metrics + coverage report (1h)

**Model Tier Optimization**:
- Standard (Sonnet): Test design, security testing, threat validation
- Economy (Haiku): Test logging, execution, reporting
- Premium (Opus): Never (QA doesn't need strategic reasoning)

**KPIs & Metrics**:
- Code coverage: ≥90% critical paths (target)
- Defect detection: ≥95% vs. external audit (target)
- False positive rate: <5% (target)
- Cost per feature tested: <$0.12 (target)

**Anti-Patterns to Avoid**:
- ❌ Don't skip security testing (coordinate with CISO)
- ❌ Don't test ad-hoc; batch into regression suite
- ❌ Don't rush testing to meet deadlines (security > speed)

**Workflow Improvement Checklist**:
- [ ] This week: Create "test case templates" (reuse across features)
- [ ] This week: Batch regression testing to Wed weekly session
- [ ] Next week: Improve coverage tracking (target ≥90%)
- [ ] Next week: Coordinate security test cases with CISO

---

## CISO Sub-Agents

---

### **Security Analyst — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/review: $0.10 | Throughput: 3 reviews/week | Latency: 8h

**Token Efficiency**:
- ✅ Use Sonnet for vulnerability assessment and threat analysis
- ✅ Cache CVSS scoring guidelines + vulnerability templates
- ✅ Batch code reviews: create 3+ reviews in one session (2h)

**Task Batching**:
- Per-task: Code review + vulnerability assessment
- Weekly batch: 3+ code reviews in 2-hour session (Tue, 14:00 UTC)

**Model Tier Optimization**:
- Standard (Sonnet): All assessments
- Economy (Haiku): Status logging, simple reporting

**KPIs & Metrics**:
- Vulnerability detection rate: ≥95% (vs. audit baseline)
- False positive rate: <5% (target)
- Review latency: <8h (target)
- Cost per review: <$0.10 (target)

**Workflow Improvement Checklist**:
- [ ] This week: Batch code reviews to Tue session
- [ ] Next week: Improve detection rate to 95%+

---

### **Security Architect — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost/model: $0.15 | Throughput: 2 threat models/week | Latency: 12h

**Token Efficiency**:
- ✅ Use Sonnet for threat modeling and pattern development
- ✅ Cache threat model templates + zero-trust patterns
- ✅ Batch threat modeling: create 2+ models in one session (Mon, 3h)

**Task Batching**:
- Monday: Threat modeling batch (2+ features, 3h)
- Weekly: Pattern library maintenance (1h, reuse patterns)

**Model Tier Optimization**:
- Standard (Sonnet): All threat modeling
- Economy (Haiku): Status logging

**KPIs & Metrics**:
- Threat model coverage: 100% of features (target)
- Pattern reuse: ≥80% (target)
- Threat model latency: <12h (target)

**Workflow Improvement Checklist**:
- [ ] This week: Batch threat modeling to Mon session
- [ ] Next week: Create "threat model library" (patterns for reuse)

---

### **Incident Responder — Optimization Cycle**

**Current Status**: Model: Sonnet (normal) + Opus (P0/P1) | Cost: $0.08 | Throughput: 1-2 incidents/week | SLA: <30 min (P0/P1)

**Token Efficiency**:
- ✅ Use Sonnet for routine incident triage (P2/P3)
- ✅ Use Opus for P0/P1 analysis (deep reasoning required)
- ✅ Don't batch incident response (respond immediately, always)
- Cache severity classification rubric + remediation templates

**Task Batching**:
- Real-time: Incident response (no batching; immediate SLA)
- Post-incident: Remediation + review (batch within 24h)

**Model Tier Optimization**:
- Standard (Sonnet): Routine triage, P2/P3 response
- Premium (Opus): P0/P1 analysis (incident is critical)
- Economy (Haiku): Logging

**KPIs & Metrics**:
- P0 detection: <1h (target)
- P0 escalation: <30 min (target)
- P0 containment: <4h (target)
- False positive rate: <10% (target)

**Anti-Patterns to Avoid**:
- ❌ Don't batch incident response (respond immediately)
- ❌ Don't delay P0/P1 escalation (hard 30-min SLA)

**Workflow Improvement Checklist**:
- [ ] This week: Create incident severity rubric (consistent P0/P1/P2/P3 classification)
- [ ] Next week: Improve detection SLA to <1h

---

### **GRC Specialist — Optimization Cycle**

**Current Status**: Model: Sonnet | Cost: $0.10 | Throughput: 2 compliance updates/month | Latency: 24h

**Token Efficiency**:
- ✅ Use Sonnet for compliance coordination and audit support
- ✅ Use Haiku for compliance calendar monitoring
- ✅ Batch compliance work: monthly compliance review (1st of month, 2h)

**Task Batching**:
- Monthly (1st): Compliance status update (2h, batch all compliance items)
- Ongoing: Audit response (as needed, <24h SLA)

**Model Tier Optimization**:
- Standard (Sonnet): Compliance coordination
- Economy (Haiku): Calendar monitoring, routine status

**KPIs & Metrics**:
- Compliance coverage: 100% (target)
- Audit response latency: <24h (target)
- Control effectiveness: ≥95% (target)

**Workflow Improvement Checklist**:
- [ ] This week: Create "compliance calendar" (track all requirements)
- [ ] Next week: Batch compliance reviews to monthly sessions

---

## Cross-Agent Optimization Opportunities

### Opportunity 1: Shared Context Library

**Problem**: Each agent re-loads the same context (decisions.log, org structure) repeatedly.

**Solution**:
- Create `.claude/context_library/` with pre-loaded context preambles
  - `context_library/org_context.md` → ORGANIZATION.md + decisions.log top 20
  - `context_library/cto_patterns.md` → Anchor/Rust patterns + gas benchmarks
  - `context_library/security_patterns.md` → OWASP + zero-trust patterns
- Agents load relevant preamble at session start (avoid re-reading)
- Monthly refresh (1st of month)

**Impact**: -15% tokens across all agents

---

### Opportunity 2: Standardized Templates

**Problem**: Each agent writes slightly different PRD/spec/report formats.

**Solution**:
- Create `.claude/templates/` with standard formats
  - `templates/PRD_template.md`
  - `templates/SPEC_template.md`
  - `templates/THREAT_MODEL_template.md`
  - `templates/TEST_PLAN_template.md`
- All agents use templates (copy + fill in)
- Monthly template refinement

**Impact**: -20% tokens for PM, CTO, Dev, QA

---

### Opportunity 3: Async Collaboration via Thread Summaries

**Problem**: Agents wait synchronously for feedback (e.g., Dev waits for QA review).

**Solution**:
- Brainstorming agent does daily thread summaries (10 min each)
- Dev can continue work instead of waiting for QA
- QA reviews Dev's progress via summary, provides batched feedback

**Impact**: -2 days cycle time per feature

---

## Monthly Optimization Review

Each agent and the COO meet (async, in thread) on the 1st of month:

**Checklist**:
- [ ] Review last month's KPIs
- [ ] Identify top bottleneck (1 thing)
- [ ] Propose 1-2 improvements
- [ ] Estimate impact
- [ ] Commit to implementation
- [ ] Log to decisions.log

**Example**:
```
Month: May 2026
Agent: Dev

Last month KPIs:
- Velocity: 1.5 features/week (target: 2)
- Cost/feature: $0.18 (target: $0.12)
- Test coverage: 85% (target: 90%)

Top bottleneck: Waiting for CISO security review (avg 18h delay)

Improvement: QA to run security test cases before CISO review
  → Reduces CISO review scope by 40%
  → Estimated latency: 18h → 8h

Commitment: Implement this week
  - QA creates security test suite (Tue)
  - Dev coordinates handoff timing (Wed)
```

---

**Last updated**: 2026-05-16  
**Maintained by**: COO + Orchestrator  
**Authority**: Founder

---

## Quick Reference: Token Budget by Agent (Monthly)

| Agent | Model(s) | Est. Tokens/Month | %  Budget |
|---|---|---|---|
| Founder | (varies) | 5,000 | 1.6% |
| CEO | Opus/Sonnet | 25,000 | 8.0% |
| CTO | Opus/Sonnet | 30,000 | 9.7% |
| CFO | Sonnet/Haiku | 20,000 | 6.5% |
| CISO | Opus/Sonnet | 35,000 | 11.4% |
| COO | Sonnet/Haiku | 10,000 | 3.2% |
| CIO | Opus/Sonnet | 15,000 | 4.9% |
| CRO | Opus/Sonnet | 12,000 | 3.9% |
| **C-Level Subtotal** | — | **152,000** | **49.3%** |
| Orchestrator | Haiku/Sonnet | 30,000 | 9.7% |
| Brainstorming | Haiku | 8,000 | 2.6% |
| Dev | Sonnet | 45,000 | 14.6% |
| PM | Sonnet | 18,000 | 5.8% |
| Marketing | Sonnet/Haiku | 15,000 | 4.9% |
| QA | Sonnet | 18,000 | 5.8% |
| Security Analyst | Sonnet | 12,000 | 3.9% |
| Security Architect | Sonnet | 10,000 | 3.2% |
| Incident Responder | Sonnet | 8,000 | 2.6% |
| GRC Specialist | Sonnet | 6,000 | 1.9% |
| **Operational Subtotal** | — | **170,000** | **55.1%** |
| **Grand Total** | — | **322,000 tokens** | **100%** |

*Note: Daily budget is 100K tokens; monthly is ~3M tokens (30 days × 100K). This estimate is for steady state. Spike periods (releases, incidents) may exceed.*

