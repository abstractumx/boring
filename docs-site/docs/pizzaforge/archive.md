---
sidebar_position: 3
title: Pizza Archive System
---

# Pizza Archive System

**Git-First Organization of Delivered, Recycled, and Trashed Pizzas**

---

## Overview

When a pizza finishes (delivered, recycled, or trashed), its work is **archived using git branches** instead of filesystem folders. This enables:

- ✅ **Zero code loss**: All completed work preserved in git history
- ✅ **Searchable catalog**: `pizza-index.json` enables discovery without scanning
- ✅ **Disk space management**: Worktrees removed after archival
- ✅ **Code reuse**: Agents search recycled components before each bake
- ✅ **Audit trail**: All branches immutable, full history preserved

---

## Three Archive Categories

### 1. Delivered Pizzas (`delivered/<name>`)

**Status**: Completed successfully, PIZZA_VERIFIED by QA + CISO

**Contents**:
- ✅ All code written
- ✅ All tests passing
- ✅ No security vulnerabilities
- ✅ Ready for production merge

**Branch**: `delivered/<name>` (from `pizza/<name>`)

**Example**:
```json
{
  "pizza_name": "auth-module",
  "branch": "delivered/auth-module",
  "delivered_at": "2026-05-17T15:30:00Z",
  "quality_score": 0.93,
  "bake_count": 1,
  "tokens_used": 4200,
  "files": [
    "src/auth/jwt_handler.py",
    "src/auth/token_manager.py",
    "tests/test_jwt.py"
  ]
}
```

**Worktree**: Removed (disk freed)

**Read code**: `git show delivered/auth-module:src/auth/jwt.py`

---

### 2. Recycled Pizzas (`recycled/<name>`)

**Status**: Timeout or max retries (3) exceeded, but **partial code written**

**Use case**: 70% of work completed, then ran out of iterations or tokens

**Contents**:
- ⚠️ Partial code (some files complete, some incomplete)
- ⚠️ Some tests passing, some failing
- ⚠️ Quality score < target (typically 0.5-0.8)
- ✅ Useful components extracted

**Branch**: `recycled/<name>` (from `pizza/<name>`)

**Keywords**: Extracted from recipe objective + file paths

**Completeness**: % of work estimated complete

**Reuse hint**: Markdown tip for next developer

**Example**:
```json
{
  "pizza_name": "db-pool",
  "branch": "recycled/db-pool",
  "archived_at": "2026-05-17T14:00:00Z",
  "reason": "max_retries_exceeded",
  "quality_achieved": 0.58,
  "completeness_pct": 57,
  "components": [
    {
      "file": "src/pool.py",
      "status": "partial"
    },
    {
      "file": "src/monitor.py",
      "status": "incomplete"
    },
    {
      "file": "tests/test_pool.py",
      "status": "partial"
    }
  ],
  "keywords": [
    "database",
    "pool",
    "connection",
    "monitor",
    "pooling"
  ],
  "reuse_hint": "src/pool.py is functional for basic operations. src/monitor.py needs implementation. See git show recycled/db-pool:src/pool.py"
}
```

**Worktree**: Removed (disk freed)

**Read code**: `git show recycled/db-pool:src/pool.py`

**Search**: Agents search by keywords ("database pool connection")

---

### 3. Trashed Pizzas (`trash/<name>` or deleted)

**Status**: Cancelled by user (or archived with zero code written)

**Use case**: Feature cancelled, direction changed, or experiment abandoned

**Contents**:
- ❌ No functional code
- ✅ Audit trail preserved

**Branch**: `trash/<name>` (if any code), or deleted (if empty)

**Example**:
```json
{
  "pizza_name": "payment-v1",
  "branch": "trash/payment-v1",
  "archived_at": "2026-05-17T13:00:00Z",
  "reason": "cancelled_by_founder",
  "status_at_archive": "baking"
}
```

**Worktree**: Removed

**Search**: Not searchable (trashed pizzas excluded from discovery)

---

## Archive Operations

### archive_delivered()

**Triggered by**: PIZZA_VERIFIED message from QA + CISO

**Function**: `kitchen/pizza_archive.py:archive_delivered()`

**Steps**:
1. Rename git branch `pizza/<name>` → `delivered/<name>`
2. Remove git worktree (`pizzaslice/<name>/`)
3. Create index entry (metadata + files list)
4. Update `pizza-index.json` (append delivered entry)
5. Remove from `kitchen-state.json` (no longer active)
6. Log event to activity tracker

**Example**:
```python
archive_delivered(
    pizza_name="auth-module",
    pizza_dir=Path("pizzaslice/auth-module"),
    pizza_state={...},  # from pizza-state.json
    pizzaforge_dir=Path(".")
)
```

---

### archive_recycled()

**Triggered by**: Timeout exceeded OR max retries (3) reached

**Function**: `kitchen/pizza_archive.py:archive_recycled()`

**Steps**:
1. Check if any code was written
   - If NO → call `archive_trashed()` instead (nothing to recycle)
   - If YES → continue
2. Rename git branch `pizza/<name>` → `recycled/<name>`
3. Remove git worktree
4. Extract keywords from recipe objective + file paths
5. Build components list from `slice_results.files_changed`
6. Calculate completeness % (estimated quality_score as %)
7. Create index entry with keywords + reuse hint
8. Update `pizza-index.json` (append recycled entry)
9. Remove from `kitchen-state.json`
10. Log event

**Example**:
```python
archive_recycled(
    pizza_name="db-pool",
    pizza_dir=Path("pizzaslice/db-pool"),
    pizza_state={...},
    pizzaforge_dir=Path(".")
)
```

---

### archive_trashed()

**Triggered by**: `chef cancel` command OR max retries with zero code

**Function**: `kitchen/pizza_archive.py:archive_trashed()`

**Steps**:
1. Check if any code written
   - If YES → rename to `trash/<name>` (keep for audit)
   - If NO → delete branch (nothing to keep)
2. Remove git worktree
3. Create index entry (name + reason + status)
4. Update `pizza-index.json` (append trashed entry)
5. Remove from `kitchen-state.json`
6. Log event

**Example**:
```python
archive_trashed(
    pizza_name="payment-v1",
    pizza_dir=Path("pizzaslice/payment-v1"),
    pizza_state={...},
    pizzaforge_dir=Path(".")
)
```

---

## Search & Discovery

### search_recycled_resources()

**Purpose**: Find prior work matching a new project

**Function**: `kitchen/pizza_archive.py:search_recycled_resources()`

**Algorithm**:
1. Read `pizza-index.json`
2. Get `recycled` entries
3. Extract keywords from query (project description)
4. For each recycled entry:
   - Count keyword overlap
   - Score = len(query_words ∩ entry_words)
5. Sort by score (highest first)
6. Return top N matches

**Example**:
```python
from kitchen.pizza_archive import search_recycled_resources
from pathlib import Path

matches = search_recycled_resources(
    "database connection pool with monitoring",
    pizzaforge_dir=Path("pizzaforge"),
    limit=5
)

for match in matches:
    print(f"{match['pizza_name']}: {match['completeness_pct']}%")
    print(f"  Keywords: {match['keywords']}")
    print(f"  Reuse hint: {match['reuse_hint']}")
```

**Output**:
```
db-pool: 57%
  Keywords: [database, pool, connection, monitor, pooling]
  Reuse hint: src/pool.py is functional... See git show recycled/db-pool:src/pool.py
```

---

### format_recycled_context()

**Purpose**: Format search results as markdown for LLM injection

**Function**: `kitchen/pizza_archive.py:format_recycled_context()`

**Output**: Markdown string suitable for agent context

**Example**:
```python
from kitchen.pizza_archive import format_recycled_context

matches = [...]  # from search_recycled_resources()

context = format_recycled_context(matches)
print(context)
```

**Output**:
```markdown
## Available Recycled Components

### db-pool (branch: `recycled/db-pool`, quality: 0.58, completeness: 57%)

**Files available:**
- `src/pool.py` (partial)
- `src/monitor.py` (partial)
- `tests/test_pool.py` (partial)

**Reuse hint:** Branch recycled/db-pool contains 3 files written before failure. Use git show recycled/db-pool:<file> to read.

### cache-layer (branch: `recycled/cache-layer`, quality: 0.42, completeness: 42%)

**Files available:**
- `src/cache.py` (partial)

**Reuse hint:** src/cache.py has basic LRU implementation but needs timeout logic. See git show recycled/cache-layer:src/cache.py
```

---

## Integration with Bake Cycle

### Before Maestro Planning

**In `bake_graph.py:_maestro_start()`**:

```python
async def _maestro_start(self, state: KitchenState) -> dict:
    # ...
    
    # Search for recycled components BEFORE maestro plans
    project_objective = state.get("recipe", {}).get("project_objective", "")
    pizzaforge_dir = Path(state["pizza_dir"]).parent.parent
    
    matches = search_recycled_resources(project_objective, pizzaforge_dir)
    
    if matches:
        state["recycled_context"] = format_recycled_context(matches)
    
    # Now maestro sees recycled context
    return await maestro_node(state, self.router)
```

**Result**: Agents receive markdown with available prior work before planning.

---

### After Verification

**In `main.py` watch loop**:

```python
# When PIZZA_VERIFIED received
archive_delivered(
    pizza_name,
    pizza_dir,
    pizza_state,
    PIZZAFORGE_DIR
)

# When timeout detected
archive_recycled(
    pizza_name,
    pizza_dir,
    pizza_state,
    PIZZAFORGE_DIR
)

# When chef cancel called
archive_trashed(
    pizza_name,
    pizza_dir,
    pizza_state,
    PIZZAFORGE_DIR
)
```

---

## pizza-index.json Structure

**Location**: `pizzaforge/pizza-index.json`

**Format**: JSON with three top-level keys

```json
{
  "delivered": [
    {
      "pizza_name": "string",
      "branch": "delivered/<name>",
      "delivered_at": "ISO8601 timestamp",
      "quality_score": 0.0-1.0,
      "bake_count": integer,
      "tokens_used": integer,
      "files": ["src/...", "tests/..."]
    }
  ],
  "recycled": [
    {
      "pizza_name": "string",
      "branch": "recycled/<name>",
      "archived_at": "ISO8601 timestamp",
      "reason": "max_retries_exceeded" | "timeout",
      "quality_achieved": 0.0-1.0,
      "completeness_pct": 0-100,
      "components": [
        {
          "file": "src/...",
          "status": "complete" | "partial" | "incomplete"
        }
      ],
      "keywords": ["keyword1", "keyword2", ...],
      "reuse_hint": "markdown string describing what's useful"
    }
  ],
  "trashed": [
    {
      "pizza_name": "string",
      "branch": "trash/<name>" | null,
      "archived_at": "ISO8601 timestamp",
      "reason": "cancelled_by_founder" | "cancelled_by_orchestrator",
      "status_at_archive": "string"
    }
  ]
}
```

**Atomic updates**: Written via temp file + rename (prevents corruption)

---

## Dashboard Integration

**Archive Panel** (right column, PizzaForge section):

```
┌─────────────────────────────────┐
│ 📦 Pizza Archive                │
│                                 │
│ 📦 Delivered: 4                 │
│    ✓ auth-module (0.93)         │
│    ✓ payment-v1 (0.91)          │
│    ✓ db-caching (0.89)          │
│    ✓ cache-layer (0.87)         │
│                                 │
│ ♻️  Recycled: 2                  │
│    ♻ db-pool (57% done)         │
│    ♻ logging-service (42% done) │
│                                 │
│ 🗑️  Trashed: 1                   │
│    ✗ payment-v0 (cancelled)     │
└─────────────────────────────────┘
```

**Refresh**: Every 5 seconds (with dashboard refresh)

**Shows**: Latest entries, quality scores, completeness %

---

## Workflow Example

```
1. New project: "Database connection pool"

2. Maestro starts bake
   → search_recycled_resources("database connection pool")
   → Found: recycled/db-pool (57% complete)
   → Inject context: "db-pool exists with partial implementation..."

3. Agents see recycled context
   → Read: git show recycled/db-pool:src/pool.py
   → Extend it: "pool.py is 80% done, just add monitoring"

4. Dev implements quickly
   → Completes remaining 20%
   → Tests pass
   → QA verifies

5. PIZZA_VERIFIED
   → archive_delivered("database-pool-v2")
   → Rename branch: delivered/database-pool-v2
   → Index updated

6. Next related project
   → search_recycled_resources("database monitoring")
   → Found: delivered/database-pool-v2 (but not searchable)
   → Found: recycled/logging-service (42% complete)
   → Can use both for reference
```

---

## Performance

| Operation | Time |
|-----------|------|
| search_recycled_resources() | <100ms (O(n) scan of pizza-index.json) |
| format_recycled_context() | <50ms (markdown formatting) |
| archive_delivered() | <1s (git rename + json update) |
| archive_recycled() | <2s (git rename + keywords + json) |
| archive_trashed() | <1s (git ops + cleanup) |

**Scalability**: Works efficiently up to 1000+ archived pizzas (single json file scan).

---

## Best Practices

### For Agents

✅ **DO**:
- Search for recycled components before planning
- Read partial code from recycled branches
- Note what's missing/incomplete when reusing
- Complete + test before delivery
- Always run QA before PIZZA_VERIFIED

❌ **DON'T**:
- Re-invent code that exists in recycled/delivered
- Ignore security warnings from CISO gate
- Ship code without tests
- Forget to search before starting new work

### For Founders

✅ **DO**:
- Review pizza archive in dashboard (visible real-time)
- Search for reusable components before deciding new features
- Keep delivered pizzas in main git (not orphaned)
- Clean up old recycled entries if stale (>6 months)

❌ **DON'T**:
- Delete archive branches manually (use archive functions)
- Modify pizza-index.json by hand (auto-maintained)
- Assume recycled code works (verify before reuse)

---

## Next Steps

- **Understand bake cycle?** → Read [Bake Cycle](./bake-cycle.md)
- **Check architecture?** → See [Architecture](./architecture.md)
- **Use the CLI?** → Go to [CLI Reference](./cli.md)
- **See dashboard?** → Run `chef dashboard`

---

**Maintained by**: PizzaForge Archive System  
**Last updated**: 2026-05-17
