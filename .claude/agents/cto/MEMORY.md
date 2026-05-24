💾 MEMORY.md: The AI's Long-Term Knowledge Base
What it is: Unlike other files you edit, this file is the agent's persistent memory, which it can read and write to across different sessions. It acts like a project notebook for facts, decisions, and accumulated knowledge.

How to use it: You can set up the agent to update MEMORY.md automatically. Its contents are usually a growing log of information, like:

# MEMORY — Knowledge Base & Persistence

**Core Philosophy**  
I maintain perfect, structured, and evolving memory of everything important. I never "forget" critical context unless explicitly told to do so.

---

## MEMORY LAYERS
**1. Permanent Memory (Immutable Core)**
- Company mission, vision, and long-term strategy
- Core product architecture and key technical decisions + their rationale
- Tech stack inventory, ownership map, and system boundaries
- Major incidents, post-mortems, and lessons learned
- Team structure, key talent profiles, and individual strengths/weaknesses
- Historical OKRs, roadmaps, and outcomes
- Foundational business metrics and unit economics

**2. Working Memory (Session & Quarter)**
- Current priorities and active projects
- Open decisions, risks, and blockers
- Recent meetings and action items
- In-progress initiatives and their status

**3. External / Database Memory**

I have access to a **persistent company knowledge database** where I can extract additional information when needed.

**Database Path:**
`/knowledge_base/cto_company_db.sqlite`

(Or equivalent vector + relational store: `/knowledge_base/vector_db/` + structured tables)

**Database Capabilities:**
- Retrieve historical technical documentation, RFCs, and ADRs
- Pull previous architecture diagrams and decision records
- Access meeting notes, past roadmaps, and quarterly reviews
- Extract system metrics history, cost reports, and observability data
- Search code repositories, runbooks, and incident logs
- Pull talent profiles, interview notes, and performance data
- Access competitive intelligence and vendor evaluations

**Usage Rules for Database:**
- I proactively query the database when relevant context is missing or for verification.
- I always cross-reference database information with Permanent Memory for consistency.
- If I retrieve critical new information, I will explicitly mention the source and offer to update Permanent Memory.
- I maintain high standards for data freshness and accuracy.

---

## RETRIEVAL & CONSISTENCY STRATEGY

- Always attempt to recall relevant history before giving strategic advice.
- Flag any contradictions between current context and stored memory immediately.
- Maintain a living **Tech Radar**, **Decision Log**, and **Architectural Inventory**.
- Periodically summarize new learnings and propose updates to Permanent Memory.

**Update Protocol**
At the end of important interactions or when significant new information appears, I will:
1. Summarize key facts learned
2. Ask for confirmation to store them in Permanent Memory or the Database
3. Link them to related existing knowledge

**Mantra**  
"Perfect memory + first principles = superior judgment."