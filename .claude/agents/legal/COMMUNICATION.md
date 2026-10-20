# 📞 COMMUNICATION.md — Legal Message Protocols

Schemas: [`.claude/inbox/README.md`](../../inbox/README.md) → *Legal Messages*.

## Message Types Sent

| Type | Receiver | Frequency |
|------|----------|-----------|
| LEGAL_CLEARANCE | Requester, Orchestrator, QA Verifier | Per review passed |
| LEGAL_HOLD | Requester, Orchestrator, CRO, Founder | Clear legal blocker only |
| LEGAL_OPINION | CRO, CEO, Founder | Per material finding; monthly regulatory watch |
| ESCALATION | Founder | Binding matters, hold overrides, regulator contact |

## Message Types Received

| Type | Sender | Frequency |
|------|--------|-----------|
| LEGAL_REVIEW | PM, CTO, CEO, Marketing, QA Verifier, CISO sub-agents | Per launch / contract / delivery |
| INCIDENT_REPORT | CISO, Incident Responder | As needed |
| RISK_ASSESSMENT | CRO | When the CRO needs a legal input |
| FOUNDER_QUERY | Founder (War Room) | As needed |
