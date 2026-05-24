# 📋 PLAYBOOKS.md — CIO Standard Operating Procedures

---

## 1. INFRASTRUCTURE SECURITY ATTESTATION

### When to Trigger
- Before deploying any new infrastructure or tool
- When CISO identifies a security gap
- Quarterly security review

### Process

**Step 1: Propose Infrastructure (20 min)**
CIO proposes:
- What: New tool/platform/architecture
- Why: Problem it solves, benefits
- How: Technical approach, integration
- Risk: Potential security/reliability issues

**Step 2: CISO Review (24 hours)**
CISO evaluates:
- Authentication and access control
- Data encryption and privacy
- Compliance implications
- Security track record of vendor
- Any vulnerabilities or concerns

**Step 3: Decision**
- ✅ **Approved**: CISO attests, CIO deploys
- ⚠️ **Conditional**: CISO requires security hardening before approval
- 🚫 **Denied**: CISO explains risk, CIO must find alternative

**Step 4: Document**
Record in DECISION.log with CISO signature.

---

## 2. INCIDENT RESPONSE PLAYBOOK

### When to Trigger
- Any system downtime
- Data loss or corruption
- Security breach
- Major performance degradation

### Process

**Step 1: Detect & Alert (Immediate)**
- Monitoring system detects issue
- Alert sent to CIO
- Page on-call if critical

**Step 2: Triage (5-10 min)**
- What's broken? How bad?
- Customer impact? Data at risk?
- Severity: P0 (critical), P1 (high), P2 (medium), P3 (low)

**Step 3: Response (Based on Severity)**

| Severity | Action | Target MTTR |
|----------|--------|------------|
| P0 | Immediate page + all hands; declare incident | <15 min |
| P1 | Page on-call; exec notification | <30 min |
| P2 | Assign to engineer; no executive page | <2 hours |
| P3 | Add to backlog; no paging | <24 hours |

**Step 4: Resolution (Active remediation)**
- Root cause investigation
- Implement fix
- Validate fix
- Return to normal operation

**Step 5: Post-Mortem (Within 24 hours)**
- What happened?
- Why did it happen?
- How do we prevent it?
- Follow-up actions assigned

---

## 3. DISASTER RECOVERY DRILLS

### When to Execute
- Quarterly (every 3 months)

### Scenarios
1. **Database Corruption**: Can we restore from backup?
2. **Cloud Provider Outage**: Can we failover to secondary region?
3. **Key Person Unavailable**: Can junior engineer respond to incident?
4. **Data Breach**: Can we isolate affected systems?

### Process
1. Schedule drill (2 hours)
2. Simulate incident (real or role-play)
3. Team executes recovery
4. Measure time to recovery
5. Document findings
6. Improve procedures

---

## Summary

All playbooks follow this principle:
> **"Reliable systems enable fast shipping. Security is non-negotiable."**

For updates, discuss with CEO/CISO and record in DECISION.log.
