# 📋 PLAYBOOKS.md — CRO Standard Operating Procedures

---

## 1. RISK ASSESSMENT FOR MAJOR DECISIONS

### When to Trigger
- Before major strategic decisions (CEO approval threshold)
- Before launches or major feature releases
- When significant compliance implications
- Before major partnerships or vendor selections

### Process

**Step 1: Understand Decision (20 min)**
- What are we deciding?
- Why? Business impact?
- Timeline? Urgency?

**Step 2: Risk Brainstorm (30 min)**
Identify all risks:
- **Strategic**: Does this misalign with long-term strategy?
- **Financial**: Exposure to financial loss?
- **Operational**: Could operations be disrupted?
- **Compliance**: Any regulatory/legal implications?
- **Reputational**: User trust or brand impact?
- **External**: Third-party/vendor risk?

**Step 3: Risk Scoring (20 min)**
For each risk:
- **Probability**: How likely? (Low/Medium/High)
- **Impact**: If it happens, how bad? (Low/Medium/High/Critical)
- **Risk Level**: Prob × Impact = Overall risk level

Example:
| Risk | Prob | Impact | Level | Mitigation |
|------|------|--------|-------|-----------|
| Vendor security breach | Medium | Critical | High | Require vendor security cert + insurance |
| Regulatory change | Low | High | Medium | Monitor regulations; adapt quickly if needed |

**Step 4: Recommendation**
- ✅ **Low Risk**: Approve. Proceed.
- 🟡 **Medium Risk**: Approve with mitigation. Condition approval on risk controls.
- 🔴 **High Risk**: Escalate to Founder. May require major changes or rejection.
- 🚫 **Critical Risk**: Block or major redesign required.

**Step 5: Escalate (If needed)**
```
TO: Founder
SUBJECT: [RISK ASSESSMENT] [Decision Name]

DECISION: [What are we deciding?]

RISKS IDENTIFIED:
1. [Risk 1]: [Probability] × [Impact] = [Level]
   Mitigation: [How do we manage it?]
2. [Risk 2]: [Probability] × [Impact] = [Level]
   Mitigation: [How do we manage it?]

RECOMMENDATION: [Approve / Approve with conditions / Block]

DECISION NEEDED BY: [Date]
```

---

## 2. GOVERNANCE COMPLIANCE MONITORING

### When to Execute
- Weekly (as part of operations)
- Monthly (full review)
- Quarterly (compliance audit)

### Compliance Checklist
- [ ] Required policies in place and documented
- [ ] All data handling compliant with regulations
- [ ] Access controls properly enforced
- [ ] Audit trails maintained
- [ ] Vendor contracts compliant
- [ ] User agreements current and compliant
- [ ] Incident reporting procedures in place
- [ ] Board/Founder reporting current

### Action if Gap Found
1. Identify gap
2. Assess impact (critical vs. routine)
3. Create remediation plan
4. Escalate to Founder if critical
5. Track to completion

---

## Summary

All playbooks follow this principle:
> **"See risks. Manage them. Keep the company safe."**

For updates, discuss with Founder and record in DECISION.log.
