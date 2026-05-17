# Agent Flow Analysis & Bottleneck Detection Plan

**Date**: 2026-05-17  
**Purpose**: Verify autonomous, perpetual, non-bottlenecked flow of all agents  
**Scope**: PizzaForge agents + Boring DAO agents + coordination

---

## Phase 1: Enhanced CISO Security (Scan Boring DAO)

### Current Scope (Pizza-Only)
CISO sub-agents only scan **completed pizzas**:
- Pentest: Vulnerability tests on pizza code
- Threat Intel: Dependency scans for pizza projects
- Risk/Compliance: Risk scoring for pizza work

### Enhanced Scope (Boring DAO + Pizzas)

**Vulnerability Management & Pentest must also**:
```
✅ Scan Boring DAO agent codebase for vulnerabilities
   ├─ Security issues in agent prompts
   ├─ Logic vulnerabilities in agent flows
   └─ Sensitive data exposure in agent decision-making

✅ Pentest the agent infrastructure itself
   ├─ Can agents be spoofed/impersonated?
   ├─ Can messages be intercepted?
   └─ Are escalation paths secure?
```

**Threat Intelligence must also**:
```
✅ Monitor Boring DAO dependencies
   ├─ Agent framework dependencies (LangGraph, etc.)
   ├─ External service dependencies (APIs)
   └─ Supply chain risks for agent infrastructure

✅ Monitor for insider threats
   ├─ Unusual agent behavior
   ├─ Cost anomalies (agent spending too much)
   └─ Authority overreach (agent approving beyond scope)
```

**Security Risk & Compliance must also**:
```
✅ Verify Boring DAO governance compliance
   ├─ Are agents following authority rules?
   ├─ Is CFO cost gate being enforced?
   ├─ Is CISO security veto being respected?
   └─ Is CRO risk assessment being followed?

✅ Continuous compliance monitoring
   ├─ Are all decisions logged?
   ├─ Are escalations properly handled?
   └─ Is the audit trail complete?
```

**Implementation**:
- Add "Boring DAO monitoring" section to each CISO agent prompt
- Create scheduled scans (daily: agent code review, real-time: behavioral monitoring)
- Feed findings into orchestrator for potential agent remediation

---

## Phase 2: Complete Agent Flow Mapping

### All Agents in the System

**Boring DAO Organization Agents**:
```
Executive Council:
├─ CEO (sets strategy)
├─ CTO (owns architecture)
├─ CFO (financial veto)
├─ CISO (security veto)
├─ COO (operations)
├─ CIO (infrastructure)
└─ CRO (risk veto)

Operational Agents:
├─ Orchestrator (task scheduling)
├─ Brainstorming (memory keeper)
├─ Developers (Dev 1, 2, 3)
├─ PM (product manager)
├─ Marketing (campaigns)
└─ QA (testing)

Workflow Economist Agents:
├─ Workflow Economist (optimization)
├─ Bottleneck Diagnostician
├─ Quality Guardian
├─ Resource Allocator
└─ Workflow Forecaster

CISO Security Sub-Agents:
├─ Security Analyst
├─ Security Architect
├─ Incident Responder
├─ GRC Specialist
├─ Vulnerability Management & Pentest (NEW)
├─ Threat Intelligence & Monitoring (NEW)
└─ Security Risk & Compliance (NEW)

QA Verification Agents:
├─ QA Verifier (pizza quality)
└─ [integrates with CISO for security]
```

**PizzaForge Execution Agents** (per pizza, 6-agent pipeline):
```
Consultant → Orchestrator → Brainstormer → Architect → Developer → QA
```

---

## Phase 3: Dependency Mapping

### Synchronous Dependencies (Must Wait)

```
CEO → CTO (approves architecture)
CTO → Developers (give spec)
Developers → QA (test the code)
QA → QA Verifier (basic quality checks)
QA Verifier → CISO Agents (security review)
CISO Agents → Orchestrator (approval to proceed)
Orchestrator → Brainstorming (log completion)
Brainstorming → next CEO decision (cycle advances)
```

### Asynchronous/Parallel (Can Run Simultaneously)

```
Multiple pizzas baking (parallel pipelines):
  Pizza 1: Consultant → Architect → Developer → QA
  Pizza 2: Consultant → Architect → Developer → QA
  Pizza 3: Consultant → Architect → Developer → QA

Multiple verifications (parallel CISO agents):
  Pizza 1 security: Pentest + Threat Intel + Risk/Compliance (parallel)
  Pizza 2 security: Pentest + Threat Intel + Risk/Compliance (parallel)

Continuous monitoring (independent of baking):
  CISO agents continuously scan Boring DAO
  Workflow Economist monitors Iron Triangle metrics
  Incident Responder watches for security events
```

### Cross-Dependencies (Can Create Bottlenecks)

```
❌ BOTTLENECK 1: Single Orchestrator
   Multiple decisions waiting → Orchestrator polls one-by-one
   Risk: If Orchestrator is slow, all pizzas queue

❌ BOTTLENECK 2: CFO Cost Gate
   If CFO approval is slow, all >5K token pizzas block
   Risk: 15-minute CFO delay = 15-minute pizza delay

❌ BOTTLENECK 3: CISO Security Gate
   If Pentest takes 30 minutes, 5 pizzas queued behind it
   Risk: Sequential CISO review = pipeline stalls

❌ BOTTLENECK 4: QA Verifier Serialization
   QA Verifier can only review one pizza at a time
   Risk: If QA takes 20 minutes, pizzas queue

❌ BOTTLENECK 5: Inbox Message Ordering
   If inbox messages must be processed in order
   Risk: Old message blocks newer ones
```

---

## Phase 4: Bottleneck Detection Framework

### Bottleneck #1: Orchestrator Serialization

**Problem**:
```
Decision 1 → Create pizza 1 → Start bake 1
             (wait for Decision 1 complete)
Decision 2 → Create pizza 2 → Start bake 2
             (wait for Decision 2 complete)
```

**Impact**: If each decision takes 5 minutes, max throughput = 12 pizzas/day

**Solution**:
```
✅ Orchestrator processes messages non-blocking
✅ Multiple pizzas start simultaneously
✅ Polling is asynchronous (don't wait for response)

Decision 1 → Create pizza 1, START BAKE 1 (don't wait)
Decision 2 → Create pizza 2, START BAKE 2 (don't wait)
Decision 3 → Create pizza 3, START BAKE 3 (don't wait)
(all bake in parallel)
```

### Bottleneck #2: CFO Cost Gate

**Problem**:
```
Pizza 1: Estimated 7K tokens → CFO approval needed
Pizza 2: Estimated 8K tokens → CFO approval needed
Pizza 3: Estimated 3K tokens → Can proceed immediately
         But queued behind Pizza 1
```

**Impact**: CFO becomes bottleneck for high-cost pizzas

**Solution**:
```
✅ Auto-approve under threshold (5K default)
✅ Process high-cost in parallel (don't serialize)
✅ Parallel approval channels for different cost levels

Pizza 1: 7K tokens → CFO approval channel (parallel)
Pizza 2: 8K tokens → CFO approval channel (parallel)
Pizza 3: 3K tokens → Auto-approve (no queue)
(all proceed simultaneously)
```

### Bottleneck #3: CISO Security Gate Serialization

**Problem**:
```
Pizza 1 security review: 20 minutes
  → Pentest: 15 min (sequential)
  → Threat Intel: 5 min (wait for pentest)
  → Risk/Compliance: 2 min (wait for threat intel)

Pizza 2 starts security review after Pizza 1 finishes
```

**Impact**: Only 1 pizza verified per 20 minutes = 72 pizzas/day max

**Solution**:
```
✅ CISO sub-agents work in PARALLEL (unanimous voting)
✅ Multiple pizzas verified simultaneously
✅ No serialization in security review

Pizza 1 security:
  ├─ Pentest: 0-15 min
  ├─ Threat Intel: 0-5 min (parallel with pentest)
  └─ Risk/Compliance: 0-2 min (parallel with both)
     → All finish by 15 min, can approve

Pizza 2 security: (same 3 agents, parallel execution)
  ├─ Pentest (different agent instance): 0-15 min
  ├─ Threat Intel (different agent instance): 0-5 min
  └─ Risk/Compliance (different agent instance): 0-2 min
     → All finish by 15 min

Result: 2 pizzas verified in parallel, not serially
```

### Bottleneck #4: QA Verifier Single Instance

**Problem**:
```
QA Verifier can only review 1 pizza at a time
5 pizzas complete simultaneously
→ QA becomes bottleneck
```

**Impact**: Queue of 4 pizzas waiting for QA

**Solution**:
```
✅ Multiple QA Verifier instances (one per pizza)
✅ OR stateless QA logic that can run in parallel

Pizza 1: QA instance 1 (basic checks)
Pizza 2: QA instance 2 (basic checks)
Pizza 3: QA instance 3 (basic checks)
(all verify in parallel)
```

### Bottleneck #5: Inbox Message Ordering

**Problem**:
```
Inbox receives:
1. PIZZA_COMPLETED for pizza-1
2. PIZZA_COMPLETED for pizza-2
3. CFO_APPROVAL for pizza-1
4. PIZZA_COMPLETED for pizza-3
5. SECURITY_APPROVAL for pizza-1

Must process in order?
→ Message 3 can't be processed until pizzas 1 and 2 done
→ Message 5 blocked behind messages 3 and 4
```

**Impact**: Message dependency chain creates serialization

**Solution**:
```
✅ Inbox messages are idempotent (no order dependency)
✅ Process messages by pizza_name, not timestamp order
✅ Parallel inbox processors

Processor 1: All messages for pizza-1
Processor 2: All messages for pizza-2
Processor 3: All messages for pizza-3
(each pizza's messages processed in order, but pizzas parallel)
```

---

## Phase 5: Throughput Model

### Current Bottlenecked Scenario

```
Timeline:
00:00 - Decision 1 issued
00:05 - Pizza 1 created & baking starts
00:35 - Pizza 1 bake completes, QA verifies (5 min)
00:40 - CISO reviews pizza 1 security (15 min)
00:55 - Pizza 1 approved, logged
01:00 - Orchestrator polls, reads approval
01:05 - Next decision polled
01:10 - Pizza 2 created & baking starts
... repeats ...

Result: 1 pizza per 1+ hour = ~8 pizzas/day
```

### Optimized Non-Bottlenecked Scenario

```
Timeline:
00:00 - Decisions 1, 2, 3, 4, 5 all issued
00:05 - Pizzas 1-5 all created & baking starts (parallel)
00:35 - All 5 pizzas bake complete
00:40 - QA Verifier instances verify all 5 (parallel, 5 min)
00:45 - CISO agents review all 5 (parallel, 15 min)
        ├─ Pentest agents: 5 instances checking different pizzas
        ├─ Threat Intel agents: 5 instances checking different pizzas
        └─ Risk/Compliance agents: 5 instances checking different pizzas
01:00 - All 5 pizzas approved, logged
01:05 - Orchestrator polls, reads 5 approvals
01:10 - Next 5 decisions polled
01:15 - Pizzas 6-10 created & baking starts
... repeats every 80 minutes ...

Result: 5 pizzas per 80 minutes = 450 pizzas/day
```

**Key Difference**: Parallelization at every stage.

---

## Phase 6: Autonomous Flow Verification Checklist

### ✅ What Makes Flow Autonomous (Not Manual)

```
[✓] Decisions automatically trigger pizza creation (no human)
[✓] Pizza baking automatic (6-agent pipeline)
[✓] QA verification automatic (no human review)
[✓] Security verification automatic (CISO agents)
[✓] Approval automatic (unanimous voting, no human)
[✓] Completion logging automatic (decisions.log update)
[✓] Next decision automatic (orchestrator polls, no queue)
[✓] Recovery automatic (burnt pizza auto-retry)
[✓] Rate limiting automatic (prevent token exhaustion)
[✓] Cost gates automatic (auto-approve under threshold)
```

### ✅ What Makes Flow Perpetual (Continuous)

```
[✓] Orchestrator continuously polls (daemon mode)
[✓] CISO agents continuously monitor Boring DAO
[✓] Workflow Economist continuously optimizes
[✓] Incident Responder continuously watches
[✓] Brainstorming continuously logs decisions
[✓] No manual approvals required
[✓] No single point of failure
[✓] No bottleneck queuing
```

### ❌ What Would Break Perpetual Flow

```
[✗] CFO takes 30 minutes to respond → blocks all >5K pizzas
[✗] QA Verifier is single instance → serializes all verifications
[✓] CISO agents can't run in parallel → security review queues
[✗] Orchestrator polling is slow → decisions queue in inbox
[✗] Brainstorming logging is slow → decisions log backs up
[✗] One developer crashes → all Solana contracts stop
[✓] Manual approvals required somewhere → introduces human delay
```

---

## Proposed Implementation

### Step 1: Document Current Dependencies
- Map every agent → what it waits for
- Map every agent → what waits for it
- Identify critical paths

### Step 2: Eliminate Serialization Points
- Replace serial CFO approval with auto-approve + escalation
- Replace serial QA with multiple QA instances
- Replace serial CISO with parallel sub-agent execution
- Replace serial Orchestrator with async polling

### Step 3: Add Parallel Execution Guarantees
- Multiple pizzas can bake simultaneously ✅
- Multiple CISO agents review different pizzas ✅
- Multiple verifications happen in parallel ✅
- Decisions polled without blocking ✅

### Step 4: Verify No Saturation
- Load test with 100 concurrent pizzas
- Measure queue depths at each stage
- Ensure throughput doesn't degrade
- Verify response times are predictable

### Step 5: Continuous Monitoring
- CISO agents monitor for bottlenecks
- Workflow Economist detects queue building
- Alerts if any agent is overwhelmed
- Auto-scaling recommendations

---

## Next Steps

1. Implement CISO sub-agents with **Boring DAO monitoring** scope
2. Create **dependency mapping diagram** (all agents, all relationships)
3. Perform **bottleneck analysis** (identify weak points)
4. Design **parallel execution** (verify no serialization)
5. Build **throughput model** (predict pizza/day capacity)
6. Create **load testing plan** (verify perpetual flow)

