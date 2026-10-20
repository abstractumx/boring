# BoringDAO & PizzaForge Architecture Documentation

## Overview

This directory contains comprehensive architecture documentation for the BoringDAO and PizzaForge system, a two-layer agent-driven platform for decentralized development and governance.

## Files

### `ARCHITECTURE_BORINGDAO_PIZZAFORGE.pdf` (Main Document)
**22-page comprehensive architecture guide** in PDF format (360 KB)

This is the authoritative reference document that explains:

#### Part 1: BoringDAO Architecture (Pages 4–6)
- **Organizational Structure**: 15+ AI agents in a matrix hierarchy
  - Founder (human, ultimate authority)
  - Executive Council: 7 C-level agents (CEO, CTO, CFO, CISO, COO, CIO, CRO)
  - Operational agents (Orchestrator, Lead Dev, PM, Marketing, QA, Brainstorming, Workflow Economist)
  - Sub-agent layers (CISO's 4 specialists, Workflow Economist's 4 specialists, dev_1-3)
  
- **Authority & Veto Rules**: 
  - CFO financial veto (any action >5,000 tokens)
  - CISO security veto (architecture, deployment decisions)
  - CRO risk veto (regulatory/legal/enterprise risk)
  - Founder override authority
  
- **Cost-Consultation Protocol**: Mandatory CFO approval workflow for >5K token actions
- **Budget Model**: 100K token/day cap, model tiers (Opus/Sonnet/Haiku)
- **Org Chart Diagram** (TikZ rendering)

#### Part 2: PizzaForge Architecture (Pages 7–10)
- **Coding Factory Concept**: Parallelized multi-agent development execution engine
- **Kitchen Brigade Roles**:
  - Maestro (orchestration, Iron Triangle scoring)
  - Prep (budgeting), Crust (architecture), Probe (testing), Clock (time forecasting)
  - dev_1, dev_2, dev_3 (parallel developers)
  - QA Verifier, CISO Security Gate (quality & security gates)

- **BakeGraph State Machine** (LangGraph): 14 nodes from maestro_start → merge_work → dao_report → finalize_bake
- **Pizza Lifecycle**: 13 states from Spawned → Archived
- **Git-First Archive System**: delivered/recycled/trash branches with permanent audit trail
- **Iron Triangle Scoring**: Cost/Time/Done framework (≥60/100 gate, ≥0.90 quality threshold)
- **State Diagrams** (TikZ rendering)

#### Part 3: The Bridge (Pages 11–13)
- **Three-Layer Architecture**:
  - Layer 1: BoringDAO Governance
  - Layer 2: Orchestrator Daemon (message broker, enforcement)
  - Layer 3: PizzaForge Execution Engine
  
- **Message Protocol**: `DAO_DECISION`, `PIZZA_REQUEST`, `PIZZA_STATUS`, `PIZZA_COMPLETED`, `PIZZA_VERIFIED`/`PIZZA_REJECTED`, `PIZZA_CANCELLED`, `PIZZA_ALERT`
- **End-to-End Development Cycle** (13 steps from decision → QA → CISO Security Gate → archive)
- **Governance Enforcement**: CFO, CISO, CRO daemons polling every 5 min with pause/cancel authority

#### Part 4: Technical Details (Pages 15–18)
- **Directory Structure**: File layout for `.claude/`, `src/backend/pizzaforge/`, `docs/`, `src/frontend/`
- **Configuration Files**: `config.yaml`, `kitchen-state.json`, `pizza-index.json`
- **Message Examples**: JSON payloads for `DAO_DECISION`, `PIZZA_REQUEST`, `PIZZA_VERIFIED`

#### Part 5: Reference Materials (Pages 19–22)
- **Terminology Glossary**: Pizza, bake, slice, pizzaslice, recipe, kitchen, order-log, chef, etc.
- **Key File References**: Pointers to source files in `.claude/` and `src/`

### `ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex` (LaTeX Source)
**47 KB LaTeX source** file — the editable source that produces the PDF.

- Self-contained: all diagrams are native TikZ (no embedded images)
- Fully documented and commented
- Can be recompiled with `pdflatex ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex` (run twice for TOC resolution)
- Uses standard LaTeX packages: `tikz`, `longtable`, `hyperref`, `xcolor`, `fancyhdr`

### Supporting Documentation

This document complements these existing guides:
- `.claude/markdown/ORGANIZATION.md` — Full org chart and authority rules
- `.claude/config.yaml` — Budget caps and model tiers
- `docs/PIZZAFORGE/architecture.md` — PizzaForge implementation details
- `docs/PIZZAFORGE/README.md` — PizzaForge overview and metaphor
- `docs/COMPLETE_VERIFICATION_SECURITY_ARCHITECTURE.md` — QA + Security Gate pipeline
- `.claude/orchestrator/SYSTEM_ARCHITECTURE.md` — Orchestrator design
- `src/backend/pizzaforge/README.md` — Backend developer guide

## How to Use This Documentation

**For architects & decision-makers:**
- Read the **Executive Summary** (page 3) for a 1-page overview
- Review **BoringDAO Architecture** (pages 4–6) to understand governance structure
- Review **The Bridge** (pages 11–13) to understand system integration

**For developers working in BoringDAO:**
- Reference **BoringDAO Architecture** (pages 4–6) for org roles and authority rules
- Review **Cost-Consultation Protocol** (page 5) before planning high-cost tasks
- Consult **Agent Organization Summary** (page 14) to find your role's responsibilities

**For developers working in PizzaForge:**
- Study **PizzaForge Architecture** (pages 7–10) for the BakeGraph and pizza lifecycle
- Reference **Kitchen Brigade: Agent Roles** (page 7) for your agent's function
- Review **Iron Triangle Scoring** (page 10) to understand feasibility gates

**For governance & security personnel:**
- Reference **Rules of Authority** (page 5) for veto and escalation procedures
- Study **Governance Enforcement** (page 13) for CFO/CISO/CRO responsibilities
- Review **CISO Security Gate** description (page 11) for security approval workflow

**For system operators:**
- Reference **Message Protocol** (page 11) for inter-system communication
- Review **End-to-End Development Cycle** (page 11) for standard workflow
- Consult **Technical Implementation Details** (pages 15–18) for file locations and configs

## Terminology Notes

- **Pizza** = a coding task/feature request
- **Bake** = one autonomous development cycle
- **Slice** = a unit of work assigned to one dev agent
- **Pizzaslice** = the isolated git worktree directory for a pizza
- **Maestro** = the orchestration agent in PizzaForge
- **Kitchen** = the PizzaForge orchestration engine (LangGraph)
- **Chef** = the human Founder
- **Iron Triangle** = Cost/Time/Done scoring framework

See full glossary on page 19 of the PDF.

## Diagrams in This Document

The PDF includes several TikZ-rendered diagrams (native vector graphics, no rasterization):

1. **BoringDAO Organizational Hierarchy** (page 4) — Tree structure of all agents
2. **BakeGraph State Machine** (page 8) — LangGraph nodes and edges
3. **Pizza Lifecycle State Diagram** (page 9) — State transitions and terminal states
4. **Three-Layer Architecture** (page 11) — BoringDAO ↔ Orchestrator ↔ PizzaForge

## Compilation

To regenerate the PDF from the LaTeX source:

```bash
cd docs/
pdflatex -interaction=nonstopmode ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex
pdflatex -interaction=nonstopmode ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex  # Second pass for TOC
```

The second pass ensures that the table of contents and all cross-references are resolved correctly.

## Version & Maintenance

- **Created**: July 29, 2026
- **Last Updated**: July 29, 2026
- **Status**: Complete (Phase 1)
- **Pages**: 22
- **File Size**: 360 KB

For updates to this documentation, edit `ARCHITECTURE_BORINGDAO_PIZZAFORGE.tex` and recompile.

---

**Questions or clarifications needed?** Refer to the related documentation listed above or consult the CLAUDE.md file at the project root for detailed guidance.
