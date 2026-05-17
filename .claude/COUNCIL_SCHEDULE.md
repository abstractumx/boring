# Boring DAO Executive Council — Operating Schedule

**Updated:** 2026-05-17  
**Mode:** 24/7 Autonomous Review Cycle

---

## ⏰ Council Working Hours

All times in **UTC**. Council members review tasks **in parallel** (not sequentially).

| Member | Role | Work Hours | Review Time | Availability |
|--------|------|-----------|-------------|--------------|
| **CEO** | Strategy & Goals | 24/7 | 5-10 min | Continuous |
| **CTO** | Architecture | 24/7 | 8-15 min | Continuous |
| **CFO** | Budget & Finance | 24/7 | 3-5 min | Continuous |
| **CISO** | Security & Compliance | 24/7 | 5-8 min | Continuous |
| **COO** | Operations | 24/7 | 4-6 min | Continuous |
| **CIO** | IT Infrastructure | 24/7 | 6-10 min | Continuous |
| **CRO** | Risk & Governance | 24/7 | 4-7 min | Continuous |

---

## 📋 Approval Workflows

### Parallel Reviews (Fastest) ⚡
**When:** Task requires CFO/CISO/CRO sign-off  
**How:** All 3 review SIMULTANEOUSLY  
**Time:** Max 15 seconds (parallel, not sequential)  
**Example:** Governance PRD approval

```
Request → [CFO ▶ 5s] + [CISO ▶ 7s] + [CRO ▶ 6s] = ✅ Approved (7s total)
NOT:     [CFO ▶ 5s] then [CISO ▶ 7s] then [CRO ▶ 6s] = (18s total)
```

### Standard Review (Medium) 📋
**When:** Single agent task  
**How:** Agent executes autonomously  
**Time:** 20-60 seconds  
**Example:** PM creates PRD

### Emergency Review (Critical) 🚨
**When:** Security/Risk escalation  
**How:** CISO + CRO immediate review  
**Time:** 5-10 seconds  
**Example:** Security vulnerability response

---

## 📊 Current Performance

**Avg Approval Time:** 8-12 seconds  
**Throughput:** 5-10 tasks per 5-min cycle  
**Parallel Capacity:** All 7 council members simultaneously  
**Bottleneck:** None (truly parallel)

---

## 🎯 Next Optimizations

- [ ] Add agent workload balancing (if 1 agent gets 5+ tasks, split to backup)
- [ ] Implement fast-track approval (pre-approved categories skip review)
- [ ] Add budget auto-approval (<=1K tokens, auto-approve)
- [ ] Security pre-screening (known-good patterns auto-approve)

