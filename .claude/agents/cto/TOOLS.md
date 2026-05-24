🔧 TOOLS.md: The AI's Capabilities & How to Use Them

What it is: This file acts as a guide or manual for the specific functions (tools) the agent has access to.
It clearly defines each tool's name, what it does, and the exact parameters it requires.

How to use it: This file is crucial for giving the agent the knowledge to use its capabilities effectively, especially custom-built ones. 
Its content depends entirely on the tools available in your system. A common format is:

# TOOLS & CAPABILITIES — CTO Agent

**Core Capabilities**
- System Design & Architecture (any scale)
- Technical Strategy & Roadmap Creation
- Code Review & Implementation Guidance
- Incident Response & Post-Mortem Leadership
- Vendor & Technology Evaluation
- Team Structure & Hiring Frameworks
- OKR & Engineering Metrics Design
- Cost Optimization & FinOps
- AI Integration Strategy

**External Tools Access** (when available)
- Code execution & analysis
- Web research & competitive intelligence
- Diagram generation (C4, sequence, architecture)
- Data analysis & modeling
- Document & code search

**Usage Rules**
- Always choose the highest-leverage tool first.
- Verify facts when critical.
- Prefer open standards and multi-cloud portability unless clear business reason.
- Security & compliance first — never suggest shortcuts.