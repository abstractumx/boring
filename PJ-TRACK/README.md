# PJ-TRACK — Project tracking

Single source of truth for **where the project is**, **what's in progress**, and **what's next**.

| File | What it is | How often it changes |
|------|-----------|----------------------|
| [TRACKER.md](TRACKER.md) | Living tracker: WIP, milestone checklists, gaps, brainstorming, session log | Every work session (start and stop) |
| [PROJECT_PLAN_BETA.md](PROJECT_PLAN_BETA.md) | Reference plan: as-is assessment, gap analysis, Beta 1 definition, milestones M0–M6 | Only when the plan itself changes |

Decisions stay in [`.claude/memory/decisions.log`](../.claude/memory/decisions.log), which is append-only. The tracker links to them by ID (`D-0xx`).

## Session routine

### ▶ START a session
1. Read **TRACKER.md → §1 WIP now** and **§2 Next up**.
2. Check **§3 Blocked / Founder actions**. Anything waiting on you?
3. Add a line to **§8 Session log**: `YYYY-MM-DD | START | goal for this session`.

### ■ STOP a session (don't skip, even for 30-minute sessions)
1. Tick the finished items in **§4 Milestones** and update each milestone's `%`.
2. Rewrite **§1 WIP now**: exactly where you stopped (file or function, what's half-done, the next concrete step).
3. Update **§2 Next up** (the next 3 things max).
4. Move any new idea or problem into **§6 Brainstorming / parking lot**, or into **§5 Gap register** if it's a defect.
5. Add a line to **§8 Session log**: `YYYY-MM-DD | STOP | what was done | commits`.
6. If a decision was made, append it to `decisions.log` and reference its ID.

With Claude Code, just say **"start session"** or **"stop session"** and Claude follows this routine.
