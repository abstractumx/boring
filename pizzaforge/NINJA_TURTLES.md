# 🐢 Ninja Turtles — PizzaForge Dev Team

The four autonomous developers in PizzaForge are named after the legendary Ninja Turtles.

## The Team

| Turtle | Specialty | Focus | Parallel Capacity |
|--------|-----------|-------|-------------------|
| **Leonardo** (Lead) | Architecture & Core | System design, critical paths | 1st assignment |
| **Donatello** (Tech) | Backend & APIs | Database, services, integration | 2nd assignment |
| **Raphael** (Testing) | QA & Hardening | Testing, validation, robustness | 3rd assignment |
| **Michelangelo** (Frontend) | UI & Experience | UX, frontend, polish | 4th assignment |

## How They Work

**Parallel Assignment:**
Each subtask (slice) is assigned to one turtle in round-robin order:
```
Subtask 1 → Leonardo
Subtask 2 → Donatello
Subtask 3 → Raphael
Subtask 4 → Michelangelo
Subtask 5 → Leonardo (cycle back)
```

Up to **4 turtles can work in parallel** on different slices of the same pizza (bake).

## Agentic Loop

Each turtle runs the **Autonomous Development Loop**:
```
1. READ       — Understand context, existing code, architecture
2. PLAN       — Design changes, break into steps
3. APPLY      — Write code, follow patterns, idiomatic style
4. TEST       — Write/update tests to ensure quality >= 0.90
5. COMMIT     — Git commit with clear message

↻ ITERATE up to 5 times until quality_target is met or max iterations reached
```

## State Tracking

Each slice result includes:
- `subtask_id` — which slice was worked on
- `iterations` — how many loops it took
- `quality_score` — final code quality (0.0–1.0)
- `tokens_used` — token cost of the work
- `files_changed` — which files were modified
- `git_commits` — commit hashes
- `success` — whether quality target was met

## Iron Triangle Constraints

Each turtle respects the **Iron Triangle** limits set by Maestro:
- **Cost** (tokens): Don't exceed ingredient_budget
- **Time** (seconds): Don't exceed max_bake_time
- **Quality**: Meet quality_target

If a turtle can't meet all three, Maestro escalates to Boring DAO CFO for approval.

## Git Integration

Each turtle:
1. Works in an **isolated git worktree** (per pizza)
2. Creates **feature branches** for each slice
3. Writes **clean commits** after each iteration
4. Integrates via **merge_work node** after all turtles finish

## Hooks & Monitoring

Turtles fire hooks at key points:
- `pre_dev_work` — Before starting a slice
- `post_dev_work` — After each iteration
- `pre_merge` — Before merging changes
- `post_merge` — After successful merge

## Example Bake Assignment

**Pizza: "Smart Contract Refactor"**

Recipe:
- Budget: 75,000 tokens
- Time limit: 7,200 seconds (2 hours)
- Quality target: 0.93

Maestro decomposes into 4 subtasks:
- **Slice 1:** Refactor treasury module → **Leonardo** (architecture)
- **Slice 2:** Update API endpoints → **Donatello** (backend)
- **Slice 3:** Add integration tests → **Raphael** (QA)
- **Slice 4:** Update UI components → **Michelangelo** (frontend)

All 4 turtles work in parallel in their own feature branches until:
- All subtasks complete, OR
- Max bake time reached, OR
- Quality targets met

Then **merge_work** node integrates their changes and creates a unified commit.

---

**Master Splinter** (Maestro) coordinates them all. 🥋
