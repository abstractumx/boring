# PizzaForge Full Cycle Verification

**Date**: 2026-05-17  
**Status**: Ready for end-to-end testing

This document guides verification of the complete PizzaForge cycle:
- Pizza creation → bake → verification → archival

## Prerequisites

```bash
cd /Users/ss777/Desktop/template-setup

# Ensure .env is configured
cat .env  # Should have ANTHROPIC_API_KEY + OPENAI_API_KEY

# Ensure git repo is initialized
git status  # Should show current branch
```

## Phase 1: System Health Check

```bash
# Check all components are in place
python3 -c "
from pathlib import Path
from kitchen.pizza_archive import (
    archive_delivered, archive_recycled, archive_trashed,
    search_recycled_resources, format_recycled_context
)
from kitchen.bake_graph import BakeGraph
from kitchen.state import KitchenState, create_initial_kitchen_state
print('✅ All modules loaded successfully')
"

# Check pizza-index.json exists
cat pizzaforge/pizza-index.json
# Expected output: {"delivered": [], "recycled": [], "trashed": []}

# Check kitchen-state.json exists
cat pizzaforge/kitchen-state.json
# Expected output: {} or existing pizzas

# Check dashboard can load archive
python3 -c "
from kitchen.dashboard import load_pizza_archive
from pathlib import Path
archive = load_pizza_archive(Path('pizzaforge'))
print(f'Archive: {len(archive[\"delivered\"])} delivered, {len(archive[\"recycled\"])} recycled, {len(archive[\"trashed\"])} trashed')
"
```

## Phase 2: Create & Simulate a Pizza Bake

```bash
# Create a test pizza
python3 -m pizzaforge.kitchen.main new test-pizza-verify "Test Pizza for Verification"

# Confirm it's registered
python3 -c "
import json
from pathlib import Path
state = json.loads(Path('pizzaforge/kitchen-state.json').read_text())
assert 'test-pizza-verify' in state, 'Pizza not registered!'
pizza_info = state['test-pizza-verify']
print(f'Pizza created:')
print(f'  - Name: test-pizza-verify')
print(f'  - Dir: {pizza_info[\"pizza_dir\"]}')
print(f'  - Status: {pizza_info.get(\"status\", \"unknown\")}')
"

# Create a simulated pizza-state.json (as if bake completed successfully)
python3 << 'EOF'
import json
from pathlib import Path
from datetime import datetime, timezone

# Find pizza dir
state = json.loads(Path('pizzaforge/kitchen-state.json').read_text())
pizza_dir = Path(state['test-pizza-verify']['pizza_dir'])

# Create mock pizza state (successful bake)
pizza_state = {
    "pizza_id": "Pizza+test1234",
    "project_name": "Test Pizza",
    "pizza_dir": str(pizza_dir),
    "bake_count": 1,
    "status": "done",
    "lifecycle_state": "work_done",
    "quality_score": 0.87,
    "tokens_used": 4200,
    "recipe": {
        "project_objective": "test authentication module",
        "ingredient_budget": 10000,
        "max_bake_time": 3600,
    },
    "slice_results": [
        {
            "subtask_id": "slice_0",
            "success": True,
            "quality_score": 0.87,
            "tokens_used": 4200,
            "files_changed": ["src/auth.py", "tests/test_auth.py"],
            "git_commits": ["abc123"],
        }
    ],
    "current_subtasks": [],
    "active_dev_count": 0,
    "elapsed_seconds": 1240.5,
    "bake_history": [],
    "messages": [],
    "retry_count": 0,
    "bake_start_timestamp": None,
    "prep_report": None,
    "crust_report": None,
    "probe_report": None,
    "clock_report": None,
    "next_bake_assigned": False,
    "recycled_context": None,
    "wait_to_work_ratio": 0.15,
    "primary_bottleneck": None,
    "last_updated": datetime.now(timezone.utc).isoformat(),
}

# Create mock git branch (simulated; not actual git operations)
pizza_state_file = pizza_dir / "pizza-state.json"
pizza_state_file.parent.mkdir(parents=True, exist_ok=True)
pizza_state_file.write_text(json.dumps(pizza_state, indent=2, default=str))
print(f"✅ Created mock pizza-state.json at {pizza_state_file}")
EOF
```

## Phase 3: Test Archive Functions (No Git)

```bash
# Test archive_delivered() with skip_git=True (no actual git operations)
python3 << 'EOF'
import json
from pathlib import Path
from kitchen.pizza_archive import archive_delivered
from datetime import datetime, timezone

# Load pizza state
state = json.loads(Path('pizzaforge/kitchen-state.json').read_text())
pizza_dir = Path(state['test-pizza-verify']['pizza_dir'])
pizza_state_file = pizza_dir / "pizza-state.json"

with open(pizza_state_file) as f:
    pizza_state = json.load(f)

# Call archive_delivered with skip_git=True (simulates git operations)
archive_delivered(
    'test-pizza-verify',
    pizza_dir,
    pizza_state,
    Path('pizzaforge'),
    skip_git=True  # ← Skip actual git operations
)

print("✅ archive_delivered() completed successfully")

# Verify pizza-index.json was updated
idx = json.loads(Path('pizzaforge/pizza-index.json').read_text())
assert len(idx['delivered']) > 0, 'No delivered entries in index!'
delivered = idx['delivered'][-1]
print(f"✅ Pizza indexed as delivered:")
print(f"   - Name: {delivered['pizza_name']}")
print(f"   - Quality: {delivered['quality_score']}")
print(f"   - Files: {delivered['files']}")

# Verify pizza removed from kitchen-state.json
state = json.loads(Path('pizzaforge/kitchen-state.json').read_text())
assert 'test-pizza-verify' not in state, 'Pizza not removed from registry!'
print(f"✅ Pizza removed from active registry")
EOF
```

## Phase 4: Test Recycled Archive

```bash
# Create another test pizza (for recycled archive)
python3 -m pizzaforge.kitchen.main new test-recycled-verify "Recycled Test Pizza"

# Create pizza-state.json with partial work (recycled scenario)
python3 << 'EOF'
import json
from pathlib import Path
from datetime import datetime, timezone

# Find pizza dir
state = json.loads(Path('pizzaforge/kitchen-state.json').read_text())
pizza_dir = Path(state['test-recycled-verify']['pizza_dir'])

# Create pizza state with partial work
pizza_state = {
    "pizza_id": "Pizza+test5678",
    "project_name": "Recycled Test",
    "pizza_dir": str(pizza_dir),
    "bake_count": 2,
    "status": "burnt",
    "lifecycle_state": "error",
    "quality_score": 0.45,
    "tokens_used": 8500,
    "recipe": {
        "project_objective": "database connection pooling module",
        "ingredient_budget": 10000,
        "max_bake_time": 3600,
    },
    "slice_results": [
        {
            "subtask_id": "slice_0",
            "success": False,
            "quality_score": 0.65,
            "tokens_used": 5000,
            "files_changed": ["src/db_pool.py", "src/config.py"],
            "git_commits": ["def456"],
        },
        {
            "subtask_id": "slice_1",
            "success": False,
            "quality_score": 0.25,
            "tokens_used": 3500,
            "files_changed": ["tests/test_pool.py"],
            "git_commits": ["ghi789"],
        }
    ],
    "current_subtasks": [],
    "active_dev_count": 0,
    "elapsed_seconds": 3200.0,
    "bake_history": [],
    "messages": [],
    "retry_count": 2,
    "bake_start_timestamp": None,
    "prep_report": None,
    "crust_report": None,
    "probe_report": None,
    "clock_report": None,
    "next_bake_assigned": False,
    "recycled_context": None,
    "wait_to_work_ratio": 0.25,
    "primary_bottleneck": "timeout",
    "last_updated": datetime.now(timezone.utc).isoformat(),
}

# Create files to simulate actual work
pizza_dir.mkdir(parents=True, exist_ok=True)
(pizza_dir / "src").mkdir(exist_ok=True)
(pizza_dir / "src" / "db_pool.py").write_text("# Partial database pooling implementation\ndef get_pool(): pass\n")
(pizza_dir / "src" / "config.py").write_text("# Configuration module\nDEFAULT_POOL_SIZE = 10\n")
(pizza_dir / "tests").mkdir(exist_ok=True)
(pizza_dir / "tests" / "test_pool.py").write_text("# Incomplete test suite\ndef test_pool(): pass\n")

# Write state
pizza_state_file = pizza_dir / "pizza-state.json"
pizza_state_file.write_text(json.dumps(pizza_state, indent=2, default=str))
print(f"✅ Created mock pizza for recycled archival with {len(pizza_state['slice_results'])} slices")
EOF

# Archive as recycled
python3 << 'EOF'
import json
from pathlib import Path
from kitchen.pizza_archive import archive_recycled

# Load state
state = json.loads(Path('pizzaforge/kitchen-state.json').read_text())
pizza_dir = Path(state['test-recycled-verify']['pizza_dir'])
pizza_state_file = pizza_dir / "pizza-state.json"

with open(pizza_state_file) as f:
    pizza_state = json.load(f)

# Archive as recycled
archive_recycled(
    'test-recycled-verify',
    pizza_dir,
    pizza_state,
    Path('pizzaforge'),
    skip_git=True
)

print("✅ archive_recycled() completed successfully")

# Verify index
idx = json.loads(Path('pizzaforge/pizza-index.json').read_text())
assert len(idx['recycled']) > 0, 'No recycled entries!'
recycled = idx['recycled'][-1]
print(f"✅ Pizza indexed as recycled:")
print(f"   - Name: {recycled['pizza_name']}")
print(f"   - Completeness: {recycled['completeness_pct']}%")
print(f"   - Keywords: {recycled['keywords']}")
print(f"   - Components: {len(recycled['components'])} files")
EOF
```

## Phase 5: Test Dashboard with Archive

```bash
# Verify dashboard can render archive panel
python3 << 'EOF'
from pathlib import Path
from kitchen.dashboard import (
    load_pizza_archive, load_all_pizzas, load_recipe,
    load_current_cycle, load_resource_utilization, load_dao_config,
    load_decisions, load_inbox_count, load_alerts, load_session_count,
    load_recent_inbox_messages, load_task_board, build_layout
)

dao_root = Path('.claude')
pizzaforge_dir = Path('pizzaforge')

# Load all data
cycle_data = load_current_cycle(dao_root)
utilization_data = load_resource_utilization(dao_root)
dao_config = load_dao_config(dao_root)
pizzas = load_all_pizzas(pizzaforge_dir)
recipe = load_recipe(pizzaforge_dir)
decisions = load_decisions(dao_root, limit=3)
inbox_count = load_inbox_count(dao_root)
alerts = load_alerts(dao_root, limit=3)
session_count = load_session_count(dao_root)
messages = load_recent_inbox_messages(dao_root, limit=5)
task_board = load_task_board(dao_root)
archive = load_pizza_archive(pizzaforge_dir)

print(f"✅ Loaded dashboard data:")
print(f"   - Active pizzas: {len(pizzas)}")
print(f"   - Delivered: {len(archive['delivered'])}")
print(f"   - Recycled: {len(archive['recycled'])}")
print(f"   - Trashed: {len(archive['trashed'])}")

# Build layout
layout = build_layout(
    cycle_data, utilization_data, dao_config, pizzas, recipe,
    decisions, inbox_count, session_count, alerts, messages, task_board, archive
)
print(f"✅ Dashboard layout rendered successfully")
EOF
```

## Phase 6: Test Recycled Resource Search

```bash
# Verify search_recycled_resources() finds matches
python3 << 'EOF'
from pathlib import Path
from kitchen.pizza_archive import search_recycled_resources, format_recycled_context

pizzaforge_dir = Path('pizzaforge')

# Search for database-related work
matches = search_recycled_resources("database pooling connection", pizzaforge_dir, limit=5)
if matches:
    print(f"✅ Found {len(matches)} recycled pizza(s) matching 'database pooling':")
    for match in matches:
        print(f"   - {match['pizza_name']}: {match['completeness_pct']}% complete")
        print(f"     Keywords: {match['keywords']}")

# Format context for LLM injection
context = format_recycled_context(matches)
if context:
    print(f"✅ Formatted recycled context ({len(context)} chars):")
    print(context[:200] + "..." if len(context) > 200 else context)
else:
    print("✅ No recycled context (index may be empty)")
EOF
```

## Phase 7: Clean Up Test Pizzas

```bash
# Remove test pizzas from disk (optional; can keep for demo)
rm -rf pizzaforge/pizzaslice/test-pizza-verify
rm -rf pizzaforge/pizzaslice/test-recycled-verify

echo "✅ Test pizzas cleaned up"
```

## Phase 8: Full Dashboard Demo

```bash
# Start the live dashboard to see archive panel in action
python3 -m pizzaforge.kitchen.main dashboard

# Expected output: Live TUI with:
#   - Left: Iron Triangle, Agents, Budget, Alerts (Boring DAO)
#   - Right: Active Pizzas, [NEW] Pizza Archive, Messages, Task Board, Specialist Reports (PizzaForge)
#
# Pizza Archive panel should show:
#   - 📦 Delivered: 1 (if test-pizza-verify completed)
#   - ♻️  Recycled: 1 (if test-recycled-verify archived)
#   - 🗑️  Trashed: 0
#   - Recent entries with quality/completeness scores

# Press Ctrl+C to exit
```

## Verification Checklist

- [ ] System health check passes (all modules load)
- [ ] Pizza creation works (`chef new`)
- [ ] Pizza state file created correctly
- [ ] `archive_delivered()` renames branch & updates index
- [ ] `archive_recycled()` handles partial work correctly
- [ ] Pizza removed from `kitchen-state.json` after archival
- [ ] Dashboard loads archive data without errors
- [ ] Archive panel displays counts & recent entries
- [ ] Search finds recycled components by keyword
- [ ] Recycled context formatted correctly for LLM
- [ ] Full cycle: create → bake → verify → archive → search ✅

## Success Criteria

✅ All 6 phases complete:
1. System hardening (logging, validation, retry, error handling, confirmations, progress, rate limiting, health)
2. Dashboard with real-time metrics
3. Autonomy gaps filled (parallel agents, maestro cycles, perpetual flow)
4. Lifecycle state machine (13-state formal transitions)
5. Verification loop with QA Verifier → CISO security gate
6. Pizza archive system (git-first, recycled resource search)

**Next: Phase 7** — CISO sub-agent logic with real security scanning (Snyk, bandit)
