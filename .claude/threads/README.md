# Task Discussion Threads — Multi-Agent Collaboration

Each task in the task board gets its own discussion thread at `.claude/threads/<task_id>/` where agents collaborate in real-time, share progress, and coordinate handoffs.

---

## Directory Structure

```
threads/
├── TASK-001/
│   ├── 2026-05-16T10:15:00Z_cto.md              # CTO starts task discussion
│   ├── 2026-05-16T10:30:00Z_developers.md        # Dev joins and asks questions
│   ├── 2026-05-16T11:00:00Z_cto.md               # CTO clarifies requirements
│   ├── 2026-05-16T14:00:00Z_developers.md        # Dev shares implementation progress
│   ├── 2026-05-16T14:30:00Z_qa.md                # QA provides early feedback
│   ├── 2026-05-16T16:00:00Z_developers.md        # Dev addresses QA feedback
│   └── summary.md                                # Brainstorming agent's weekly synthesis
├── TASK-002/
│   ├── ...
└── TASK-NNN/
    └── ...
```

---

## Thread Entry Format

Each agent writes one markdown file per contribution. File naming:
```
<ISO8601_timestamp>_<agent_name>.md
```

**Examples**:
- `2026-05-16T10:15:00Z_cto.md`
- `2026-05-16T14:30:00Z_developers.md`
- `2026-05-16T15:00:00Z_qa.md`
- `2026-05-16T15:45:00Z_ciso/security_analyst.md`

**File content structure** (markdown):
```markdown
# Update: <agent_name> — <timestamp>

## Status
- Current phase: [Implementation / Testing / Review / Blocked]
- Blockers: [list any blockers, or "None"]

## Progress
- [What has been done since last update]
- [Specific accomplishments, findings, or results]

## Next Steps
- [What will be done next]
- [Estimated timeline]

## Questions / Help Needed
- [Any questions for collaborators]
- [Any requests for assistance]

## Findings
- [Important discoveries, test results, or insights]

## Links
- [Reference task file]
- [Reference any deliverables]
```

---

## Thread Lifecycle

### Phase 1: Task Created
**Initiator**: CTO or CEO  
When a new task is created, the initiator may write the first thread entry describing:
- Task context and goals
- Success criteria
- Known constraints or dependencies

### Phase 2: Agent Claims Task
**Initiator**: The agent claiming the task  
When an agent claims the task, they write a thread entry:
- "I am now working on this task"
- Initial questions or clarifications needed
- Links to relevant resources or prior work

### Phase 3: Collaboration
**Participants**: Any agent involved (required or optional)  
As work progresses, agents write updates:
- Progress summaries (what got done this session)
- Discoveries or obstacles
- Requests for help or collaboration
- Handoff points to other agents

### Phase 4: Review
**Initiator**: Agent completing the task  
Before marking task as done, the agent writes:
- "Task is ready for review"
- Summary of deliverables
- Any known limitations or edge cases

**Reviewers**: CTO/CEO/CFO/CISO as appropriate  
Reviewers write feedback directly in the thread:
- Approval or requested changes
- Questions about approach or design

### Phase 5: Completion
**Finalizer**: Completing agent  
Final thread entry:
- "Task marked done"
- Links to all final deliverables
- Actual token/gas costs vs. estimates
- Lessons learned

---

## Multi-Agent Collaboration Patterns

### Pattern 1: Sequential Handoff
When a task flows through multiple agents in sequence (e.g., Dev → QA → Security):

```
Dev writes update:
  "Initial implementation complete. Ready for testing."

QA writes update:
  "Beginning test suite execution..."

Security Analyst writes update:
  "Threat modeling complete. Recommending X changes."

Dev writes update:
  "Implementing security recommendations..."
```

### Pattern 2: Parallel Work
When multiple agents work simultaneously on related subtasks:

```
Dev writes update:
  "Implementing Core module. ETA 2 hours."
  "Need @qa to start writing integration tests."

QA writes update:
  "Starting integration test suite based on spec."
  "Asking @dev for clarification on error handling."

Dev responds:
  "Error handling will throw on invalid input (see XYZ)"
```

### Pattern 3: Escalation
When an agent hits a blocker and needs help from a supervisor:

```
Dev writes update:
  "BLOCKER: Gas cost for deployment exceeds threshold."
  "Need @cto guidance on optimization strategy."

CTO writes update:
  "Reviewed code. Suggest refactoring loops per XYZ pattern."
  "Estimated gas savings: ~30%."

Dev writes update:
  "Implementing CTO's refactoring suggestion..."
```

### Pattern 4: Cross-Discipline Review
When a feature needs simultaneous review from multiple disciplines:

```
PM writes update:
  "Feature ready for cross-functional review."
  "Awaiting feedback from @ciso, @cfo, @qa"

CISO writes update:
  "Security review complete. Recommend rate limiting on endpoint X."

CFO writes update:
  "Cost estimate approved. Within budget."

QA writes update:
  "Test coverage verified. Ready to ship."

PM writes update:
  "All reviews passed. Approving for production."
```

---

## Thread Best Practices

**Do:**
- ✅ Update the thread frequently (at least once per session)
- ✅ Link back to the task file when referencing deliverables
- ✅ Ask for help explicitly (mention @agent_name)
- ✅ Summarize blockers clearly with context
- ✅ Use markdown formatting for readability
- ✅ Timestamp all entries correctly in ISO8601 UTC format

**Don't:**
- ❌ Edit old thread entries (always write new ones)
- ❌ Use the thread as a chatroom (keep entries substantive)
- ❌ Leave threads silent for >24h without status update
- ❌ Share secrets/credentials in threads (use secure channels)
- ❌ Make decisions in threads without supervisor sign-off

---

## Thread Synthesis (Weekly)

The Brainstorming agent reads all active threads weekly and produces a `summary.md` for each task:

```markdown
# Summary: TASK-042 — Token Transfer Function

**Status**: In Progress (Day 3 of 5)  
**Primary Agent**: developers  
**Collaborators**: qa, ciso/security_analyst

## Key Decisions
- Implementing transfer function with event emission (per spec)
- Using safe-math library for overflow protection (CTO approved)
- Gas optimization in progress (estimated -30% vs. initial estimate)

## Blockers
- Awaiting QA's test framework decision (impacts implementation timeline)

## Next Steps
- Dev: Complete implementation by EOD
- QA: Finalize test suite
- Security: Begin threat modeling

## Metrics
- Estimated tokens: 4,500 | Spent so far: 2,100 (47%)
- Estimated gas: 0.05 SOL | Predicted actual: 0.035 SOL (30% savings)
```

The summary is read-only; it's for Founder and Orchestrator visibility only.

---

## Reference

- **Task board**: `.claude/tasks/`
- **Message protocol**: `.claude/inbox/README.md`
- **Orchestrator reports**: `.claude/orchestrator_reports/`
- **Cost tracking**: `.claude/cost_logs/`
