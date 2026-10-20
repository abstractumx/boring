# 📋 PLAYBOOKS.md — Legal Standard Operating Procedures

---

## 1. LEGAL REVIEW (feature / release / campaign / contract)

### When to Trigger
- Before any public launch or release
- Any token-related feature (issuance, rewards, staking, treasury, governance tokens)
- Any feature that collects or processes personal data
- Any external contract, partnership, or new vendor/API
- Any public marketing claim about returns, tokens, or AI capabilities

### Process

**Step 1: Scope (10 min)**: What is shipping, to whom, from where, collecting what?

**Step 2: Hold check (10 min)**: Do any of the 4 blocker categories apply?
1. License: incompatible, unknown, or missing
2. IP: likely infringement (copied code or assets, trademarks)
3. Sanctions: sanctioned person, entity, or jurisdiction
4. Regulated activity: no licence or exemption (e.g. MiCA crypto-asset services)

If yes → **LEGAL_HOLD** with a remediation path, and copy the CRO and the Founder.

**Step 3: Issue spotting (20 min)**

| Area | Questions |
|------|-----------|
| Licensing | Outbound license compatible with all inbound licenses? Attribution done? |
| Data protection | Lawful basis? Minimisation? Retention? DPA with processors? Cross-border transfers? |
| Crypto/securities | Could the token or feature be a security, a MiCA crypto-asset service, or e-money? |
| AI | EU AI Act category? AI-provider usage policies respected? AI output disclosed where needed? |
| Consumer/marketing | Claims substantiated? Risk warnings present? No promise of returns? |
| Contracts | Liability caps, IP ownership, termination, governing law? |

**Step 4: Findings table**

| Finding | Source (law/clause, jurisdiction) | Confidence | Severity | Remediation |
|---------|-----------------------------------|-----------|----------|-------------|
| AGPL lib in closed SaaS | AGPL-3.0 §13 | High | Hold | Replace with MIT alternative |

**Step 5: Decision**
- ✅ **LEGAL_CLEARANCE**: no issues
- 🟡 **LEGAL_CLEARANCE with conditions**: proceed once the listed remediations are done
- 🔴 **LEGAL_HOLD**: only for the 4 categories
- 📤 **LEGAL_OPINION → CRO**: material non-blocking exposure, for risk scoring
- ⬆️ **ESCALATION → Founder**: anything binding → recommend human licensed counsel

---

## 2. PIZZA LICENSE & PROVENANCE CLEARANCE

### When to Execute
Every pizza in the verification gate that adds or changes dependencies or includes third-party code.

### Process
1. Rules first (DECISION-014): the deterministic license check classifies every new dependency against the allowlist.
2. Legal reviews **only** the items flagged review-required or unknown.
3. Check that `NOTICE`/`THIRD_PARTY` attribution is updated.
4. Spot-check provenance: no large verbatim blocks from identifiable third-party sources.
5. Send `LEGAL_CLEARANCE` (QA Verifier can mark the pizza VERIFIED) or `LEGAL_HOLD` (pizza REJECTED, with a fix).

---

## 3. INCIDENT LEGAL RESPONSE

1. Start the clock: GDPR Art. 33 gives **72 h** from awareness to notify the supervisory authority for personal-data breaches.
2. With the Incident Responder: what data, whose, how many, which jurisdictions?
3. Determine duties: authority notification, data-subject notification (Art. 34), contractual notices.
4. Preserve evidence (litigation hold on logs).
5. Draft notification wording → Founder approves → human counsel for filings.

---

## 4. ESCALATION TEMPLATE

```
TO: Founder
SUBJECT: [LEGAL] [Matter] — [HOLD | OPINION | BINDING]

MATTER: [What is at stake]
FINDINGS:
1. [Finding] — [Source, jurisdiction] — Confidence [H/M/L]
   Remediation: [Fix]
RECOMMENDATION: [Clear / Clear with conditions / Hold / Engage human counsel]
DEADLINE: [Date, and any statutory clock]

Not legal advice. AI analysis for Founder decision.
```

---

## Summary

> **"Ship it lawfully. Know what you signed. Own what you ship."**

For updates, discuss with the Founder and record in DECISION.log.
