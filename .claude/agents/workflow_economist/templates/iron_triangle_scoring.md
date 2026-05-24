# Iron Triangle Scoring Rubric

**Purpose**: Standardized scoring framework for evaluating and comparing tradeoff proposals

**Constraint**: Quality score ≥0.90 is non-negotiable (hard constraint; any proposal dropping below violates this)

---

## Scoring Formula

```
Iron Triangle Score = (Cost_Score × 0.33) + (Time_Score × 0.33) + (Done_Score × 0.34)
Range: 0–100 (higher is better)
```

**Weights**:
- **Cost**: 33% (financial efficiency)
- **Time**: 33% (cycle speed)
- **Done**: 34% (throughput + quality; slightly higher weight)

CEO can adjust weights per project phase (e.g., sprint phase = higher Time weight).

---

## Cost Dimension Scoring

**Score 0–100 scale** based on cost increase relative to budget:

| Cost Delta | Score | Interpretation |
|-----------|-------|-----------------|
| 0% (no increase) | 100 | Ideal: no additional cost |
| +1–5% | 90 | Minimal increase; acceptable |
| +6–15% | 75 | Moderate increase; manageable within budget |
| +16–25% | 60 | Significant; requires CFO sign-off |
| +26–50% | 40 | High cost; consider alternatives |
| +51%+ | 20 | Extreme; only acceptable for critical path |
| Exceeds CFO budget | 0 | Unacceptable; rejected |

**Example**:
- Proposal increases cost by 12% → Cost_Score = 75

---

## Time Dimension Scoring

**Score 0–100 scale** based on cycle time reduction relative to deadline:

| Time Delta | Score | Interpretation |
|-----------|-------|-----------------|
| -50%+ (major speedup) | 95 | Excellent; highest priority |
| -30 to -49% | 85 | Strong improvement |
| -15 to -29% | 70 | Moderate improvement; valuable |
| -5 to -14% | 60 | Slight improvement; marginal benefit |
| 0% (no change) | 50 | Baseline; maintains status quo |
| +1 to +10% (slight slowdown) | 40 | Minor delay; acceptable if cost/quality tradeoff justifies |
| +11%+ (significant slowdown) | 20 | Problematic; only acceptable if quality/cost massive gains |
| Exceeds hard deadline | 0 | Unacceptable; rejected |

**Example**:
- Proposal reduces time by 35% → Time_Score = 85

---

## Done Dimension Scoring

**Score 0–100 scale** based on throughput + quality impact:

### Throughput Component (0–100)

| Throughput Delta | Score | Interpretation |
|-----------------|-------|-----------------|
| +50%+ more units | 100 | Exceptional output increase |
| +25 to +49% | 90 | Strong throughput gain |
| +10 to +24% | 80 | Solid output improvement |
| +1 to +9% | 70 | Marginal throughput gain |
| 0% (no change) | 50 | Baseline |
| -1 to -9% | 30 | Minor throughput loss; concerning |
| -10%+ | 10 | Significant throughput loss; problematic |

### Quality Component (0–100)

| Quality Score | Score | Interpretation |
|--------------|-------|-----------------|
| 0.95–1.00 (excellent) | 100 | Superior quality; maintain |
| 0.92–0.94 (good) | 85 | Acceptable; healthy threshold |
| 0.90–0.91 (minimum) | 70 | At minimum acceptable threshold |
| 0.88–0.89 | 40 | Below minimum; at risk |
| <0.88 | 0 | **HARD REJECT**: Violates quality constraint |

**Done_Score = (Throughput_Score × 0.6) + (Quality_Score × 0.4)**

**Example**:
- Proposal: throughput +15%, quality maintains 0.92
- Throughput_Score = 80, Quality_Score = 85
- Done_Score = (80 × 0.6) + (85 × 0.4) = 48 + 34 = 82

---

## Combined Iron Triangle Score

```
Iron Triangle Score = (Cost_Score × 0.33) + (Time_Score × 0.33) + (Done_Score × 0.34)
```

**Score Interpretation**:

| Range | Decision |
|-------|----------|
| 85–100 | **Accept immediately** — excellent tradeoff |
| 75–84 | **Accept** — good tradeoff, proceed |
| 65–74 | **Negotiate** — revisit with sub-agents, try to improve |
| 50–64 | **Reject** — insufficient benefit |
| <50 | **Reject** — likely harmful; do not proceed |

---

## Example Scoring Walkthrough

**Scenario**: Economist proposes "Increase Cost 12% to reduce Time 35% while maintaining quality 0.92"

**Step 1: Cost Score**
- Cost increase: +12% → Cost_Score = 75

**Step 2: Time Score**
- Time reduction: -35% → Time_Score = 85

**Step 3: Done Score**
- Throughput impact: +0% (no change) → Throughput_Score = 50
- Quality impact: 0.92 (good) → Quality_Score = 85
- Done_Score = (50 × 0.6) + (85 × 0.4) = 30 + 34 = 64

**Step 4: Iron Triangle Score**
- Score = (75 × 0.33) + (85 × 0.33) + (64 × 0.34)
- Score = 24.75 + 28.05 + 21.76 = **74.6**
- **Decision**: Accept (falls in 75–84 range, borderline; discuss with CEO on whether to proceed)

---

## Tiebreaker Rules

**When multiple proposals score within 5 points**:

1. **Rule 1 (Primary)**: Pick lowest cost option (conservative resource use)
   - Example: Proposal A (75 score, +15% cost) vs. Proposal B (77 score, +20% cost)
   - **Choose B** (higher score)
   - If scores are 75 vs. 76 (within 5), **choose Proposal A** (lower cost)

2. **Rule 2 (Secondary)**: If costs are equal, pick option with highest time reduction
   - Reason: Speed is often more valuable than extra throughput in perpetual flow

3. **Rule 3 (Tertiary)**: If all else equal, escalate to CEO for weights adjustment
   - CEO chooses: "This phase prioritizes Time over Cost" or vice versa

---

## Anti-Deadlock Scoring (When Negotiations Stall)

**Use Case**: After 2+ rounds of negotiation, specialists disagree on recommendation.

**Process**:
1. Collect all proposals from all agents
2. Score each independently on Iron Triangle
3. Pick highest-scoring proposal
4. If scores within 5 points, apply tiebreaker (lowest cost)
5. If still deadlocked, escalate to Founder

**Example**:
```
Specialist 1 proposes: Cost +20% → Score 72
Specialist 2 proposes: Cost +15% → Score 74
Specialist 3 proposes: Cost +10% → Score 68

Highest score wins: Specialist 2 (74)
Proceed with Specialist 2 proposal
```

---

## Quality Constraint (HARD RULE)

**Any proposal that drops quality below 0.90 is automatically rejected.**

Quality is non-negotiable. If a tradeoff requires sacrificing quality:
- **Reject the proposal**
- **Escalate to Founder** with message: "Cannot satisfy Iron Triangle within quality constraint"

Example escalation:
```
Problem: To reduce time by 50%, we must reduce quality to 0.88
Solution: Either (A) Relax time deadline, (B) Accept lower throughput, (C) Increase budget for more resources
Awaiting Founder decision.
```

---

## Notes for Decision Log

When logging a tradeoff decision, include:

1. **All proposal scores** (show working)
2. **Rationale for chosen proposal** ("Chose Proposal 2 because of highest Iron Triangle score: 82")
3. **Any constraints that blocked alternatives** ("Proposal 1 would drop quality to 0.88; auto-rejected")
4. **CEO/CFO approval** (if applicable)
5. **Risk assessment** (if this is pushing limits)

---

**Last updated**: 2026-05-16  
**Maintained by**: Workflow Economist  
**Authority**: CEO (weights adjustment), Founder (constraint overrides)
