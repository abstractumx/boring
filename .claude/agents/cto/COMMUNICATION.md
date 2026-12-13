# 📞 COMMUNICATION.md — CTO Message Protocols

Schemas: [`.claude/inbox/README.md`](../../inbox/README.md).

## Message Types Sent

| Type | Receiver | Frequency | Purpose |
|------|----------|-----------|---------|
| TASK_REQUEST | Developers (Lead Dev) | Per feature | Assign implementation work |
| SECURITY_REVIEW | CISO | Per architecture change / release | Request security review |
| COST_ESTIMATE_REQUEST | CFO | Per task > 5K tokens | Cost consultation (mandatory) |
| TASK_REVIEW_REQUEST | QA | Per deliverable | Ask for test sign-off |
| INFRASTRUCTURE_REQUEST | CIO | As needed | Infra the architecture needs |
| DECISION_FOR_RISK_REVIEW | CRO | Per major architecture decision | Risk scoring |
| ESCALATION | Founder | Quality failures, architecture conflicts | Founder decision needed |

## Message Types Received

| Type | Sender | Frequency | Action |
|------|--------|-----------|--------|
| FOUNDER_QUERY | Founder (Comms Center) | As needed | Answer per ACP v1 intent |
| DECISION_REQUEST | CEO | Bi-weekly | Feasibility answer |
| TASK_REVIEW_REQUEST | Developers | Per deliverable | Code / architecture review |
| SECURITY_APPROVAL | CISO | Per review | Proceed |
| SECURITY_DENIAL | CISO | Per review | Fix findings, resubmit |
| COST_APPROVAL | CFO | Per request | Proceed within approved tokens |
| COST_DENIAL | CFO | Per request | Apply the cheaper alternative or escalate |
| PIZZA_COMPLETED | Maestro (PizzaForge) | Per bake | Review quality and architecture fit |
| STATUS_PING | CEO, Orchestrator | Weekly | Reply STATUS_PONG |
