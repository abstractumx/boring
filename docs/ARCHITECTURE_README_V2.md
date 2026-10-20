# BoringDAO & PizzaForge Architecture Documentation - Version 2

## Overview

This is the **enhanced v2** of the comprehensive architecture documentation for the BoringDAO and PizzaForge system. The v2 edition adds detailed sections on decision-making processes, workload management, task prioritization, and integration flows.

## Files

### `ARCHITECTURE_BORINGDAO_PIZZAFORGE.pdf` (Enhanced Version 2)
**27-page comprehensive architecture guide** in PDF format (410 KB)

This is the authoritative reference document that explains all aspects of the two-layer system with new emphasis on decision-making and workload management.

## What's New in Version 2

### New Section 2.7: Decision-Making Framework (Pages 7-9)
- **Decision Flow Hierarchy Diagram** — Founder → Executive Council → Operational Agents
- **Distributed Authority Model** — Each C-level executive has specific domain authority
- **Veto Authority** — CFO (cost), CISO (security), CRO (risk) with Founder override
- **Preventive Cost Control** — Approval happens BEFORE spending (not after)
- **Decision Principles** — Explains how governance works without bottlenecking

### New Section 2.8: Task Prioritization and Workload Management (Pages 9-10)
- **Hybrid Pull-Push Kanban Model** — Task board states (backlog, in_progress, review, done)
- **Multi-Dimensional Prioritization** — P0-P3 levels + Iron Triangle scoring
- **Workflow Economist Negotiation Protocol** — 3-phase structured negotiation for resource conflicts
- **Quality Constraints** — Non-negotiable 0.90 quality threshold with escalation paths
- **Task State JSON Structure** — Metadata and tracking for all work items

### New Section 4.5: Escalation Paths and Decision Gates (Pages 16-17)
- **Five Critical Gates** — CFO Cost, CISO Security, CRO Risk/SLA, Iron Triangle Impossible, Bottleneck
- **Escalation Decision Tree Diagram** — How blocked decisions reach the Founder
- **Gate Details** — Specific thresholds and triggers for each governance gate
- **Cost Spread Analysis** — Transparency mechanism for budget escalations

### New Section 4.6: Decision to Bake Integration (Pages 17-18)
- **Orchestrator Watch Daemon Lifecycle** — Autonomous polling loop diagram
- **Auto-Pizza Creation** — How DAO_DECISION messages trigger PizzaForge execution
- **Governance Enforcement Cycle** — 5-minute polling by CFO/CISO/CRO
- **Cost Spread Breakdown** — Example of budget transparency during escalations
- **Perpetual Bake Flow** — Continuous execution model when next_bake_assigned=True

### Enhanced Terminology Glossary (Pages 25-27)
Added 18 new terms covering decision-making and workload concepts:
- Matrix Organization, Decision Framework, Escalation Path
- Kanban Board, Priority Level (P0-P3), Iron Triangle Score
- Workflow Economist, Negotiation Protocol, Quality Constraint
- Cost Spread, Watch Daemon, Perpetual Bake Flow
- Governance Enforcement Cycle, PIZZA_ALERT, PIZZA_CANCELLED

## Complete Document Structure

### Part 1: Governance & Decision-Making (Pages 3-10)
- **Executive Summary** — 2-layer system overview
- **BoringDAO Architecture** — Org structure, hierarchy, authority rules
- **NEW: Decision-Making Framework** — How decisions flow and who has authority
- **NEW: Task Prioritization & Workload Management** — Multi-dimensional prioritization and negotiation

### Part 2: Execution Engine (Pages 10-14)
- **PizzaForge Architecture** — Coding factory, agent roles, BakeGraph state machine
- **Pizza Lifecycle** — 13 states from Spawned to Archived
- **Iron Triangle Scoring** — Cost/Time/Done framework and gates

### Part 3: Integration & Governance (Pages 14-18)
- **Three-Layer Architecture** — BoringDAO ↔ Orchestrator ↔ PizzaForge
- **Message Protocol** — JSON inbox communication between systems
- **End-to-End Development Cycle** — 13-step workflow from decision to delivery
- **Governance Enforcement** — CFO/CISO/CRO monitoring and veto authority
- **NEW: Escalation Paths & Decision Gates** — 5 gates with escalation routes
- **NEW: Decision to Bake Integration** — Watch daemon, auto-pizza creation, perpetual flow

### Part 4: Reference (Pages 19-27)
- **Agent Organization Summary** — Table of 30+ agents, roles, reports-to
- **Technical Implementation Details** — Directory structure, config files, message examples
- **Terminology Glossary** — Comprehensive glossary of all terms (including new ones)
- **Key File References** — Pointers to source documentation

## Key Diagrams in This Edition

The PDF includes several TikZ-rendered vector diagrams:

1. **Organizational Hierarchy** (page 4) — Tree of all agents with roles
2. **Decision Flow** (page 7) — Founder → Council with veto points
3. **BakeGraph State Machine** (page 11) — LangGraph nodes and edges
4. **Pizza Lifecycle** (page 12) — State transitions (13 states)
5. **Three-Layer Architecture** (page 14) — BoringDAO ↔ Orchestrator ↔ PizzaForge
6. **Escalation Decision Gates** (page 16) — 5 gates converging to Founder
7. **Orchestrator Watch Daemon** (page 17) — Autonomous polling lifecycle

## How to Use Version 2

### For Strategic Decision-Makers
- Read **Executive Summary** (page 3)
- Study **Decision-Making Framework** (pages 7-9) for authority structure
- Review **Escalation Paths** (pages 16-17) for decision gates and override procedures
- Reference **Founder Override** capability (page 5)

### For Managers & PMs
- Review **Task Prioritization & Workload Management** (pages 9-10)
- Understand **Multi-Dimensional Prioritization** (Iron Triangle scoring)
- Learn **Workflow Economist Negotiation Protocol** (3-phase process)
- See **Kanban Board States** (backlog → done workflow)

### For Development Team
- Study **PizzaForge Architecture** (pages 10-14) — coding factory operations
- Understand **Decision to Bake Integration** (pages 17-18) — how decisions trigger work
- Reference **Kitchen Brigade Roles** (page 10) — agent functions
- Review **BakeGraph State Machine** (page 11) — execution flow

### For Governance & Compliance
- Reference **Rules of Authority** (page 5) — veto and override mechanisms
- Study **Governance Enforcement** (page 16) — CFO/CISO/CRO monitoring
- Understand **Escalation Paths** (pages 16-17) — how blocks reach Founder
- Review **Cost-Consultation Protocol** (page 5) — mandatory approval workflow

### For Operations & Orchestration
- Study **Decision to Bake Integration** (pages 17-18) — watch daemon logic
- Understand **Message Protocol** (page 14) — JSON message types
- Reference **Governance Enforcement Cycle** (page 16) — 5-minute monitoring
- Learn **Perpetual Bake Flow** — continuous execution model

## Key Concepts

### Decision-Making (New in v2)
- **Distributed Authority**: CEO handles strategy, CFO handles cost, CISO handles security, etc.
- **Veto Authority**: CFO, CISO, CRO can block decisions; Founder can override
- **Preventive Control**: CFO approves BEFORE spending (not after)
- **Escalation Paths**: 5 gates with defined routes to Founder for blocked decisions

### Workload Management (New in v2)
- **Pull-Push Hybrid**: Supervisors push tasks OR idle agents pull from backlog
- **Kanban Board**: 4-state flow (backlog → in_progress → review → done)
- **Multi-Dimensional Prioritization**: P0-P3 levels + Iron Triangle scoring
- **Negotiation Protocol**: Structured 3-phase process to resolve resource conflicts

### Integration (New in v2)
- **Watch Daemon**: Autonomous polling (10-sec) detects decisions, creates pizzas
- **Governance Enforcement**: CFO/CISO/CRO monitor (5-min) during execution
- **Perpetual Flow**: If next_bake_assigned=True, no cooldown between cycles
- **Cost Spread**: Transparent budget analysis shown during escalations

## Comparison: Version 1 vs. Version 2

| Aspect | v1 | v2 |
|--------|----|----|
| Pages | 22 | 27 |
| File Size | 360 KB | 410 KB |
| BoringDAO Architecture | Overview + org chart | + Decision framework + Task prioritization |
| PizzaForge Architecture | Full (BakeGraph, lifecycle) | Unchanged (still comprehensive) |
| Integration | Overview + 13-step cycle | + Escalation paths + Watch daemon + Perpetual flow |
| Diagrams | 4 | 7 (added 3 new diagrams) |
| Terminology | 25 terms | 43 terms (18 new) |
| Decision-Making Detail | None | Comprehensive (2 new sections) |
| Workload Management Detail | None | Comprehensive (embedded in 2.8) |

## Compilation

To regenerate the PDF from the LaTeX source:

```bash
cd docs/
pdflatex -interaction=nonstopmode ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex
pdflatex -interaction=nonstopmode ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex  # Second pass
```

## Version History

- **v1.0** (July 29, 2026, 22 pages): Initial comprehensive architecture document
- **v2.0** (July 29, 2026, 27 pages): Enhanced with decision-making, workload management, and escalation paths

## Quality & Verification

- ✅ Compiles with zero LaTeX errors (warnings about overfull hboxes are acceptable)
- ✅ All diagrams render correctly as TikZ vector graphics
- ✅ Table of Contents auto-resolves with correct page numbers
- ✅ Cross-references functional
- ✅ PDF opens and is inspection-ready
- ✅ All sections are logically placed and interconnected

---

**For questions, clarifications, or updates**, refer to the related source documentation referenced in the document or consult the CLAUDE.md file at the project root for guidance.
