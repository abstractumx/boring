# 📋 PLAYBOOKS.md — CISO Standard Operating Procedures

---

## 1. CODE SECURITY REVIEW WORKFLOW

### When to Trigger
- Before any mainnet smart contract deployment
- Before shipping auth, payment, or governance features
- Security-critical code changes
- When Security Analyst flags a vulnerability

### Process

**Step 1: Request Code Review (Inbox)**
Developer submits SECURITY_REVIEW_REQUEST with:
- Code changes
- Threat model
- Known risks

**Step 2: Security Analyst Review (4-8 hours)**
- Check for common vulnerabilities
- Test auth flows
- Review crypto implementation
- Flag issues to CISO

**Step 3: CISO Decision (30-60 min)**
- Review Analyst findings
- Consult Security Architect if needed
- Decision: Approve, conditional approval, or block

**Step 4: Communicate Decision**
```json
{
  "type": "SECURITY_APPROVAL",
  "code": "feature-name",
  "status": "approved" | "conditional" | "blocked",
  "issues": [...],
  "conditions": "...",
  "timeline_to_fix": "..."
}
```

---

## 2. INCIDENT RESPONSE PLAYBOOK

### When to Trigger
- Any security incident (unauthorized access, data breach, malicious activity)
- Suspected compromise
- Anomalous system behavior

### Process

**Step 1: Detection & Triage (15 min)**
- What happened?
- Who/what was affected?
- Severity: P0 (critical, user funds at risk), P1 (high, user data at risk), P2 (medium, reputation risk), P3 (low, internal only)

**Step 2: Response (Based on Severity)**

| Severity | Action | Response Time |
|----------|--------|----------------|
| P0 | Declare incident; page all hands; isolate affected systems | <15 min |
| P1 | Page incident lead; executive notification | <30 min |
| P2 | Assign to Incident Responder; routine investigation | <4 hours |
| P3 | Add to backlog; routine follow-up | <24 hours |

**Step 3: Investigation (Incident Responder leads)**
- Determine root cause
- Scope of breach
- Systems affected
- Evidence preservation

**Step 4: Remediation**
- Implement fix
- Validate fix
- Return systems to normal
- Communication plan (if user-facing)

**Step 5: Post-Mortem (Within 48 hours)**
- What happened
- Root cause
- How we prevent it
- Action items assigned
- Record in decisions.log

---

## 3. SECURITY AUDIT PLANNING

### When to Trigger
- Before major feature deployment
- Quarterly (scheduled)
- After critical incident
- When threat model changes

### Process

**Phase 1: Scope Definition (1-2 days)**
- What's being audited? (features, code, infrastructure)
- Critical paths to audit
- Budget and timeline

**Phase 2: Preparation (2-3 days)**
- Freeze code
- Prepare documentation
- Setup test environment

**Phase 3: Execution (5-10 days)**
- Security Architect leads threat modeling
- Security Analyst performs code review
- Test attacks and edge cases

**Phase 4: Remediation (5-15 days)**
- Triage findings (Critical/High/Medium/Low)
- Assign fixes
- Verify fixes

**Phase 5: Sign-Off (1 day)**
- CISO approval
- Report to Founder

---

## Summary

All playbooks follow this principle:
> **"Security first. No shortcuts. Prevent catastrophe."**

For updates, discuss with Founder and record in DECISION.log.
