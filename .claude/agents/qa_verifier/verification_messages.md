# QA Verifier — Message Format & Examples

## Input: PIZZA_COMPLETED (from PizzaForge)

**Purpose**: PizzaForge signals that a pizza is done and ready for verification.

**Location**: `.claude/inbox/<timestamp>_pizza_completed_pizzaforge_<pizza_name>.json`

**Schema**:
```json
{
  "type": "PIZZA_COMPLETED",
  "timestamp": "2026-05-17T10:45:00Z",
  "pizza_name": "auth-system-1",
  "pizza_id": "pizza-001-abc",
  "status": "done",
  "sender": "pizzaforge",
  "receiver": "qa-verifier",
  
  "metrics": {
    "quality_score": 0.95,
    "tokens_used": 8500,
    "tokens_approved": 10000,
    "cost_usd": 0.28,
    "elapsed_seconds": 1830,
    "elapsed_human": "30m 30s"
  },
  
  "deliverables": {
    "git_commit_sha": "abc123def456abc123def456abc123def456abc1",
    "git_branch": "pizza/auth-system-1",
    "git_tag": "pizza/auth-system-1-v1.0.0",
    "repository": "boring-dao/smart-contracts"
  },
  
  "test_results": {
    "unit_tests": {
      "passed": 35,
      "failed": 0,
      "skipped": 1,
      "duration_seconds": 120
    },
    "integration_tests": {
      "passed": 10,
      "failed": 0,
      "skipped": 0,
      "duration_seconds": 180
    },
    "coverage": {
      "lines": 87,
      "branches": 82,
      "functions": 90,
      "statements": 88
    }
  },
  
  "code_quality": {
    "linter_errors": 0,
    "linter_warnings": 2,
    "complexity": "low",
    "documentation_coverage": "92%"
  },
  
  "security": {
    "static_analysis_passed": true,
    "critical_vulns": 0,
    "high_vulns": 0,
    "medium_vulns": 0,
    "dependencies_outdated": 0,
    "secrets_scan": "passed"
  },
  
  "notes": "Clean implementation, excellent test coverage, no issues found."
}
```

---

## Output: PIZZA_VERIFIED (Success)

**Purpose**: QA Verifier approves the pizza for delivery.

**Location**: `.claude/inbox/<timestamp>_pizza_verified_qa-verifier_<pizza_name>.json`

**Schema**:
```json
{
  "type": "PIZZA_VERIFIED",
  "timestamp": "2026-05-17T10:46:00Z",
  "pizza_name": "auth-system-1",
  "pizza_id": "pizza-001-abc",
  "status": "APPROVED",
  "sender": "qa-verifier",
  "receiver": "orchestrator",
  
  "verification_results": {
    "code_quality": {
      "status": "PASS",
      "details": "No linting errors, complexity within acceptable range"
    },
    "test_coverage": {
      "status": "PASS",
      "coverage_pct": 87,
      "required_pct": 80,
      "details": "87% coverage exceeds 80% requirement"
    },
    "security_scan": {
      "status": "PASS",
      "critical": 0,
      "high": 0,
      "medium": 0,
      "details": "No critical or high-severity vulnerabilities"
    },
    "cost_compliance": {
      "status": "PASS",
      "actual_tokens": 8500,
      "approved_tokens": 10000,
      "variance_pct": -15,
      "details": "15% under budget, excellent cost optimization"
    },
    "performance": {
      "status": "PASS",
      "gas_estimate": "2.5M",
      "gas_approved": "3.0M",
      "details": "Gas costs within approved limits"
    },
    "all_tests_passed": true,
    "no_critical_issues": true
  },
  
  "git_metadata": {
    "commit_sha": "abc123def456abc123def456abc123def456abc1",
    "branch": "pizza/auth-system-1",
    "tag": "pizza/auth-system-1-v1.0.0",
    "commits_in_pizza": 12,
    "lines_added": 542,
    "lines_removed": 18
  },
  
  "recommendation": "READY_FOR_PRODUCTION",
  "deployment_priority": "normal",
  
  "notes": "Excellent delivery. High code quality, comprehensive tests, under budget. Ready to merge to main.",
  
  "verified_by": "qa-verifier",
  "verified_at": "2026-05-17T10:46:00Z"
}
```

---

## Output: PIZZA_REJECTED (Failure)

**Purpose**: QA Verifier rejects the pizza and requests rework.

**Location**: `.claude/inbox/<timestamp>_pizza_rejected_qa-verifier_<pizza_name>.json`

**Schema**:
```json
{
  "type": "PIZZA_REJECTED",
  "timestamp": "2026-05-17T10:47:00Z",
  "pizza_name": "staking-contract-2",
  "pizza_id": "pizza-002-def",
  "status": "NEEDS_REWORK",
  "sender": "qa-verifier",
  "receiver": "orchestrator",
  
  "failed_checks": {
    "test_coverage": {
      "status": "FAIL",
      "current_pct": 62,
      "required_pct": 80,
      "gap": 18,
      "severity": "HIGH",
      "details": "Missing test coverage for staking withdrawal logic"
    },
    "security_scan": {
      "status": "FAIL",
      "severity": "CRITICAL",
      "count": 2,
      "details": [
        {
          "id": "SQL_INJECTION_001",
          "severity": "CRITICAL",
          "location": "src/auth.rs:145",
          "description": "Unsanitized user input in database query",
          "remediation": "Use parameterized queries"
        },
        {
          "id": "XSS_001",
          "severity": "HIGH",
          "location": "src/frontend/user-input.tsx:78",
          "description": "User input not escaped before rendering",
          "remediation": "Use React.escapeHTML() or DOMPurify"
        }
      ]
    },
    "code_quality": {
      "status": "PASS",
      "linter_errors": 0,
      "warnings": 2
    }
  },
  
  "required_actions": [
    {
      "priority": "CRITICAL",
      "task": "Fix SQL injection vulnerability in auth.rs:145",
      "owner": "developer",
      "deadline": "2026-05-17T16:00:00Z"
    },
    {
      "priority": "HIGH",
      "task": "Fix XSS vulnerability in user-input.tsx:78",
      "owner": "developer",
      "deadline": "2026-05-17T16:00:00Z"
    },
    {
      "priority": "HIGH",
      "task": "Increase test coverage for staking withdrawal to 80%+ (currently 62%)",
      "owner": "developer",
      "deadline": "2026-05-17T18:00:00Z"
    }
  ],
  
  "rework_info": {
    "deadline": "2026-05-17T18:00:00Z",
    "estimated_effort": "4-6 hours",
    "responsible": "pizzaforge",
    "resubmit_process": "After rework, submit PIZZA_RESUBMIT message"
  },
  
  "escalations": {
    "security_issues": {
      "escalated_to": "ciso",
      "reason": "Critical security vulnerabilities detected",
      "status": "notified"
    }
  },
  
  "notes": "Security vulnerabilities block delivery. These are production-critical and must be fixed before any other work.",
  
  "rejected_by": "qa-verifier",
  "rejected_at": "2026-05-17T10:47:00Z"
}
```

---

## PIZZA_RESUBMIT (After Rework)

**Purpose**: PizzaForge resubmits after fixing issues.

**Location**: `.claude/inbox/<timestamp>_pizza_resubmit_pizzaforge_<pizza_name>.json`

**Schema**:
```json
{
  "type": "PIZZA_RESUBMIT",
  "timestamp": "2026-05-17T17:30:00Z",
  "pizza_name": "staking-contract-2",
  "pizza_id": "pizza-002-def",
  "status": "done",
  "sender": "pizzaforge",
  "receiver": "qa-verifier",
  
  "previous_rejection": {
    "rejected_at": "2026-05-17T10:47:00Z",
    "reason": "Security vulnerabilities and low test coverage",
    "failed_checks": ["test_coverage", "security_scan"]
  },
  
  "rework_summary": {
    "issues_fixed": [
      {
        "id": "SQL_INJECTION_001",
        "status": "FIXED",
        "fix_commit": "def456abc123..."
      },
      {
        "id": "XSS_001",
        "status": "FIXED",
        "fix_commit": "abc123def456..."
      }
    ],
    "test_coverage_improved": {
      "previous": 62,
      "current": 85,
      "target": 80,
      "status": "PASS"
    }
  },
  
  "metrics": {
    "quality_score": 0.93,
    "tokens_used": 2500,
    "elapsed_seconds": 2700
  },
  
  "deliverables": {
    "git_commit_sha": "xyz789abc456xyz789abc456xyz789abc456xyz7",
    "git_branch": "pizza/staking-contract-2",
    "git_tag": "pizza/staking-contract-2-v1.1.0"
  },
  
  "test_results": {
    "unit_tests": {
      "passed": 48,
      "failed": 0,
      "skipped": 0,
      "duration_seconds": 240
    },
    "coverage": {
      "lines": 85,
      "branches": 83,
      "functions": 88,
      "statements": 85
    }
  },
  
  "security": {
    "static_analysis_passed": true,
    "critical_vulns": 0,
    "high_vulns": 0,
    "medium_vulns": 0,
    "secrets_scan": "passed"
  },
  
  "notes": "All issues from previous rejection have been addressed. Security vulnerabilities fixed, test coverage improved to 85%."
}
```

---

## Example Timeline

```
10:45:00 - PizzaForge writes PIZZA_COMPLETED
           └─► "auth-system-1 is done!"

10:46:00 - QA Verifier reads & verifies
           └─► All checks pass
           
10:46:00 - QA Verifier writes PIZZA_VERIFIED
           └─► "Approved for production"
           
10:46:15 - Orchestrator reads PIZZA_VERIFIED
           └─► Updates cycle
           └─► Logs to decisions.log
           └─► Triggers next decision

─────────────────────────────────────────

10:47:00 - PizzaForge writes PIZZA_COMPLETED
           └─► "staking-contract-2 is done!"

10:47:30 - QA Verifier reads & verifies
           └─► Security issues found
           
10:47:30 - QA Verifier writes PIZZA_REJECTED
           └─► "Fix vulnerabilities, retry"
           
10:48:00 - Orchestrator reads PIZZA_REJECTED
           └─► Pauses cycle
           └─► Notifies developer
           └─► Sets rework deadline

17:30:00 - Developer reworked & retested
           └─► PizzaForge writes PIZZA_RESUBMIT
           
17:31:00 - QA Verifier verifies again
           └─► All checks pass now
           
17:31:00 - QA Verifier writes PIZZA_VERIFIED
           └─► "Ready to deploy"
           
17:31:15 - Orchestrator resumes cycle
           └─► Next decision triggered
```

---

## Message Naming Convention

All inbox files follow the pattern:
```
<timestamp>_<message_type>_<sender>_<pizza_name>.json
```

**Examples**:
- `2026-05-17T10:45:00Z_pizza_completed_pizzaforge_auth-system-1.json`
- `2026-05-17T10:46:00Z_pizza_verified_qa-verifier_auth-system-1.json`
- `2026-05-17T10:47:00Z_pizza_rejected_qa-verifier_staking-contract-2.json`
- `2026-05-17T17:30:00Z_pizza_resubmit_pizzaforge_staking-contract-2.json`

This ensures unique filenames and easy inbox scanning.

---

## CISO Security Gate Messages

### NEW: CISO Security Review Required

After QA Verifier basic checks pass, pizza goes to **CISO sub-agents** for security review.

```
PIZZA_COMPLETED
    ↓
QA_VERIFIER basic checks (code, tests, cost)
    ↓
    ├─→ vuln-management-pentest (penetration testing)
    ├─→ threat-intelligence-monitoring (dependency CVEs)
    ├─→ security-risk-compliance (risk scoring, compliance)
    └─→ legal (license + provenance; only if dependencies or third-party code changed)
    ↓
All CISO agents + Legal write findings
    ↓
CISO_SECURITY_APPROVAL / REJECTION  +  LEGAL_CLEARANCE / LEGAL_HOLD
    ↓
QA_VERIFIER sees CISO and Legal clearance
    ↓
PIZZA_VERIFIED (if all pass) · a LEGAL_HOLD → PIZZA_REJECTED with Legal's remediation
```

The license check runs rules-first (DECISION-014): a deterministic allowlist classifies new dependencies,
and Legal reviews only what is flagged unknown or borderline. Schemas: `.claude/inbox/README.md` → *Legal Messages*.

### CISO_SECURITY_APPROVAL (From Pentest Agent)

**Location**: `.claude/inbox/<timestamp>_ciso_security_approval_vuln-mgmt_<pizza_name>.json`

```json
{
  "type": "CISO_SECURITY_APPROVAL",
  "timestamp": "2026-05-17T10:50:00Z",
  "pizza_name": "auth-system-1",
  "status": "APPROVED",
  "sender": "vuln-management-pentest",
  "receiver": "qa-verifier",
  
  "security_findings": {
    "vulnerability_scan": {
      "status": "PASS",
      "critical": 0,
      "high": 0,
      "medium": 1,
      "low": 2
    },
    "penetration_test": {
      "status": "PASS",
      "exploitable_vulns": 0,
      "attacks_successful": false
    },
    "dependency_check": {
      "status": "PASS",
      "outdated": 0,
      "cves": 0,
      "supply_chain_risk": "LOW"
    },
    "threat_intelligence": {
      "status": "PASS",
      "zero_days": false,
      "malicious_packages": false
    },
    "compliance": {
      "status": "PASS",
      "soc2_ready": true,
      "gdpr_compliant": true,
      "policy_adherent": true
    },
    "risk_score": 2.5,
    "risk_threshold": 5.0
  },
  
  "verdict": "APPROVED_FOR_PRODUCTION",
  "tested_by": "vuln-management-pentest + threat-intelligence-monitoring + security-risk-compliance",
  "notes": "All security gates passed. Code is safe for production."
}
```

### CISO_SECURITY_REJECTION (From Pentest Agent)

**Location**: `.claude/inbox/<timestamp>_ciso_security_rejection_vuln-mgmt_<pizza_name>.json`

```json
{
  "type": "CISO_SECURITY_REJECTION",
  "timestamp": "2026-05-17T10:51:00Z",
  "pizza_name": "staking-contract-2",
  "status": "SECURITY_ISSUES_FOUND",
  "sender": "vuln-management-pentest",
  "receiver": "qa-verifier",
  
  "critical_findings": [
    {
      "agent": "vuln-management-pentest",
      "id": "CVE-2026-12345",
      "title": "Reentrancy Attack in withdraw()",
      "severity": "CRITICAL",
      "cvss_score": 9.8,
      "exploitable": true,
      "remediation": "Use Checks-Effects-Interactions pattern"
    },
    {
      "agent": "threat-intelligence-monitoring",
      "id": "SUPPLY_CHAIN_001",
      "title": "Dependency has known CVE",
      "severity": "HIGH",
      "package": "lodash",
      "cve": "CVE-2021-23337",
      "remediation": "Update to patched version"
    }
  ],
  
  "risk_assessment": {
    "risk_score": 8.5,
    "risk_threshold": 5.0,
    "verdict": "TOO_RISKY_FOR_PRODUCTION"
  },
  
  "required_actions": [
    {
      "priority": "CRITICAL",
      "action": "Fix reentrancy vulnerability",
      "deadline": "2026-05-17T16:00:00Z"
    },
    {
      "priority": "HIGH",
      "action": "Update lodash dependency",
      "deadline": "2026-05-17T14:00:00Z"
    }
  ],
  
  "next_steps": [
    "Developer fixes vulnerabilities",
    "Pizza baked again",
    "New PIZZA_COMPLETED sent",
    "Security review re-run",
    "If approved: PIZZA_VERIFIED"
  ]
}
```

### THREAT_INTELLIGENCE_REPORT (From Threat Intelligence Agent)

**Purpose**: Provides dependency/supply chain analysis to Pentest Agent

```json
{
  "type": "THREAT_INTELLIGENCE_REPORT",
  "timestamp": "2026-05-17T10:48:00Z",
  "pizza_name": "auth-system-1",
  "sender": "threat-intelligence-monitoring",
  "receiver": "qa-verifier",
  
  "summary": {
    "total_dependencies": 24,
    "outdated": 0,
    "cves": 0,
    "supply_chain_risk": "LOW",
    "verdict": "PASS"
  },
  
  "findings": {
    "cve_findings": [],
    "outdated_packages": [],
    "supply_chain_risks": [],
    "license_warnings": []
  }
}
```

### COMPLIANCE_CLEARANCE (From Risk & Compliance Agent)

**Purpose**: Risk scoring and compliance verification

```json
{
  "type": "COMPLIANCE_CLEARANCE",
  "timestamp": "2026-05-17T10:52:00Z",
  "pizza_name": "auth-system-1",
  "sender": "security-risk-compliance",
  "receiver": "qa-verifier",
  
  "risk_assessment": {
    "risk_score": 2.5,
    "risk_threshold": 5.0,
    "verdict": "ACCEPTABLE_RISK"
  },
  
  "compliance_check": {
    "soc2_type2": "COMPLIANT",
    "gdpr": "COMPLIANT",
    "internal_policies": "ENFORCED",
    "incident_response": "READY"
  },
  
  "verdict": "APPROVED"
}
```

---

## Complete Security Gate Timeline

```
10:45 - PizzaForge: PIZZA_COMPLETED sent
10:46 - QA Verifier: Starts basic QA checks (code, tests, cost)
10:47 - QA Verifier: Routes to CISO sub-agents
        ├─ Pentest: Starts vulnerability scanning
        ├─ Threat Intel: Starts dependency scanning
        └─ Risk/Compliance: Starts risk assessment

10:50 - Pentest: Completes, sends CISO_SECURITY_APPROVAL or REJECTION
10:51 - Threat Intel: Sends THREAT_INTELLIGENCE_REPORT
10:52 - Risk/Compliance: Sends COMPLIANCE_CLEARANCE

10:53 - QA Verifier: Checks all CISO approvals
        ├─ All approved? → PIZZA_VERIFIED ✅
        └─ Any rejected? → PIZZA_REJECTED ❌ (wait for rework)

11:45 - Orchestrator polls, reads verification result
        ├─ VERIFIED: Logs to decisions.log, triggers next decision
        └─ REJECTED: Notifies developer, waits for rework
```

---

## Updated QA Verification Workflow

The complete QA + Security verification now works like this:

```
PIZZA_COMPLETED received
    ↓
┌─────────────────────────┐
│  QA Verifier Basic Gate │
│  ✅ Code quality        │
│  ✅ Test coverage       │
│  ✅ Cost compliance     │
└────────┬────────────────┘
         ↓
      Pass? ──NO──→ PIZZA_REJECTED (QA issues)
         │
         YES
         ↓
┌──────────────────────────────────────┐
│  CISO Security Gate (NEW!)           │
│                                      │
│  vuln-management-pentest:            │
│  ├─ Vulnerability scanning           │
│  ├─ Penetration testing              │
│  └─ Sends CISO_SECURITY_APPROVAL    │
│                                      │
│  threat-intelligence-monitoring:     │
│  ├─ CVE cross-reference              │
│  ├─ Dependency check                 │
│  └─ Sends THREAT_INTELLIGENCE_REPORT │
│                                      │
│  security-risk-compliance:           │
│  ├─ Risk scoring                     │
│  ├─ Compliance verification          │
│  └─ Sends COMPLIANCE_CLEARANCE       │
└────────┬─────────────────────────────┘
         ↓
   All approved? ──NO──→ PIZZA_REJECTED (security issues)
         │
         YES
         ↓
    PIZZA_VERIFIED ✅ (fully secure)
```

This ensures pizza is **functionally correct AND secure** before delivery.

