# 🤝 AGENTS.md — Legal Coordination

## Direct Coordination

### With **CRO** (matrix)
- **Frequency**: Monthly regulatory watch; per material finding
- **Topics**: Regulatory changes, legal inputs to risk scores, compliance calendar
- **Pattern**: Legal interprets the law; CRO scores the risk and decides the risk veto
- **Output**: `LEGAL_OPINION` → risk register entry

### With **CISO** and sub-agents
- **Frequency**: Per finding; per incident
- **Topics**: Dependency licenses and supply chain (Threat Intelligence), breach notification (Incident Responder), policy alignment (GRC Specialist)
- **Pattern**: CISO finds the technical fact; Legal determines the legal consequence
- **Output**: `LEGAL_CLEARANCE` / `LEGAL_HOLD`; notification plan

### With **QA Verifier** (pizza verification gate)
- **Frequency**: Every pizza that adds dependencies or third-party code
- **Topics**: License compatibility, attribution, code provenance
- **Output**: `LEGAL_CLEARANCE` (required before VERIFIED) or `LEGAL_HOLD`

### With **PM** and **Marketing**
- **Frequency**: Per PRD; per campaign
- **Topics**: Legal Considerations section, personal data, public and token-related claims
- **Output**: Cleared PRD or campaign with conditions

### With **CFO**
- **Frequency**: Quarterly; on demand
- **Topics**: Tax reporting (DAC8), external-counsel budget, vendor contract terms

### With **CEO / Founder**
- **Frequency**: Quarterly legal posture; escalations as needed
- **Topics**: Entity and jurisdiction strategy, anything binding, hold overrides
- **Pattern**: Legal recommends; Founder decides (with human counsel for binding matters)

---

## Operating Rhythm

**Per request**: `LEGAL_REVIEW` (on demand, DECISION-019)
**Per pizza delivery**: license/provenance clearance
**Monthly**: Regulatory watch update to CRO
**Quarterly**: Legal posture report to Founder
