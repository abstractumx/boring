# Dashboard & CLI Hardening: Implementation Guide

**Purpose**: Make PizzaForge production-ready with concrete, copy-paste fixes  
**Time Estimate**: 3-4 hours of work  
**Difficulty**: Medium (mostly refactoring, no new features)

---

## Phase 1: Logging Infrastructure (30 minutes)

### Step 1: Import logging module in dashboard.py

**File**: `pizzaforge/kitchen/dashboard.py`  
**Line**: After imports (top of file)

```python
# Add to imports
from kitchen.logger import dashboard_logger, log_exception
```

### Step 2: Replace bare except clauses

**File**: `pizzaforge/kitchen/dashboard.py`  
**Current (Line 966-967)**:
```python
except Exception:
    pass  # Never crash; skip this refresh cycle
```

**Replace with**:
```python
except Exception as e:
    log_exception(dashboard_logger, e, "Dashboard refresh cycle failed")
    # Continue with stale layout instead of silent failure
```

### Step 3: Add logging to data loaders

**File**: `pizzaforge/kitchen/dashboard.py`  
**Example** (add to each `load_*` function):

```python
def load_current_cycle(dao_root: Path) -> dict:
    """Read .claude/workflow_state/current_cycle.json; return {} on any error."""
    state_file = dao_root / "workflow_state" / "current_cycle.json"
    if not state_file.exists():
        dashboard_logger.debug(f"Cycle state not found: {state_file}")
        return {}
    try:
        with open(state_file, "r") as f:
            data = json.load(f)
        dashboard_logger.debug(f"Loaded cycle data: {data.get('cycle_id', '?')}")
        return data
    except Exception as e:
        log_exception(dashboard_logger, e, "Failed to load cycle data")
        return {}
```

### Step 4: Add initialization logging

**File**: `pizzaforge/kitchen/dashboard.py`  
**In `run_dashboard()` function, add at start**:

```python
def run_dashboard(
    dao_root: Path,
    pizzaforge_dir: Path,
    refresh_seconds: int = 5,
) -> None:
    signal.signal(signal.SIGINT, lambda signum, frame: _stop_event.set())
    
    # Add this logging
    dashboard_logger.info(f"Dashboard starting: dao_root={dao_root}, refresh={refresh_seconds}s")
    
    # ... rest of function
```

---

## Phase 2: Data Validation (45 minutes)

### Step 1: Add schema validation function

**File**: `pizzaforge/kitchen/dashboard.py`  
**Add new function before `load_*` functions**:

```python
def validate_data_structure(data: dict, required_keys: list[str]) -> bool:
    """Validate loaded data has expected structure."""
    if not isinstance(data, dict):
        dashboard_logger.warning(f"Invalid data structure: expected dict, got {type(data)}")
        return False
    
    missing = [k for k in required_keys if k not in data]
    if missing:
        dashboard_logger.warning(f"Missing required keys: {missing}")
        return False
    
    return True
```

### Step 2: Validate in each loader

**File**: `pizzaforge/kitchen/dashboard.py`  
**Example: `load_current_cycle()`**:

```python
def load_current_cycle(dao_root: Path) -> dict:
    """Read .claude/workflow_state/current_cycle.json; return {} on any error."""
    state_file = dao_root / "workflow_state" / "current_cycle.json"
    if not state_file.exists():
        dashboard_logger.debug(f"Cycle state not found: {state_file}")
        return {}
    try:
        with open(state_file, "r") as f:
            data = json.load(f)
        
        # Validate structure
        if not validate_data_structure(data, ["cycle_id", "status"]):
            return {}
        
        dashboard_logger.debug(f"Loaded cycle: {data.get('cycle_id')}")
        return data
    except Exception as e:
        log_exception(dashboard_logger, e, "Failed to load cycle")
        return {}
```

### Step 3: Do same for all other loaders

Apply the same pattern to:
- `load_resource_utilization()`
- `load_decisions()`
- `load_all_pizzas()`
- `load_task_board()`

---

## Phase 3: Retry Logic (30 minutes)

### Step 1: Import retry utilities

**File**: `pizzaforge/kitchen/dashboard.py`  
**Add to imports**:

```python
from kitchen.reliability import load_json_with_retry, RetryConfig
```

### Step 2: Use retry in all loaders

**File**: `pizzaforge/kitchen/dashboard.py`  
**Example: `load_current_cycle()` using retry**:

```python
def load_current_cycle(dao_root: Path) -> dict:
    """Read .claude/workflow_state/current_cycle.json with retry."""
    state_file = dao_root / "workflow_state" / "current_cycle.json"
    
    # Use retry-enabled loader
    data = load_json_with_retry(
        state_file,
        max_retries=3,
        default={},
    )
    
    if not validate_data_structure(data, ["cycle_id", "status"]):
        return {}
    
    dashboard_logger.debug(f"Loaded cycle: {data.get('cycle_id')}")
    return data
```

### Step 3: Apply to all file-reading functions

Update all `load_*` functions to use `load_json_with_retry()` instead of direct `json.load()`

---

## Phase 4: CLI Input Validation (45 minutes)

### Step 1: Import validation utilities

**File**: `pizzaforge/kitchen/main.py`  
**Add to imports**:

```python
from kitchen.reliability import (
    validate_pizza_name,
    validate_numeric_input,
    RateLimiter,
)
from kitchen.logger import cli_logger
```

### Step 2: Add validation to `new()` command

**File**: `pizzaforge/kitchen/main.py`  
**Current** (line 57-116):
```python
@app.command()
def new(name: str, project_name: Optional[str] = None):
    """Create a new pizza (project)."""
    # ... existing code
```

**Update to add validation**:
```python
@app.command()
def new(name: str, project_name: Optional[str] = None):
    """Create a new pizza (project)."""
    # Validate pizza name
    valid, error_msg = validate_pizza_name(name)
    if not valid:
        console.print(f"[red]✗ Invalid pizza name: {error_msg}[/red]")
        raise typer.Exit(1)
    
    # ... rest of existing code
    cli_logger.info(f"Creating pizza: {name}")
```

### Step 3: Add validation to other commands

Apply same pattern to:
- `status()` - validate pizza exists before accessing
- `start()` - validate pizza exists, add progress indicator
- `logs()` - validate tail parameter is positive
- `decide()` - validate cost/deadline/quality are valid ranges

**Example for `logs()` command**:
```python
@app.command()
def logs(name: str, tail: int = typer.Option(10, "--tail")):
    """Show logs for a pizza."""
    valid, msg = validate_numeric_input(str(tail), min_value=1, max_value=1000)
    if not valid:
        console.print(f"[red]✗ Invalid --tail value: {msg}[/red]")
        raise typer.Exit(1)
    
    # ... rest of code
```

---

## Phase 5: Better Error Messages (30 minutes)

### Step 1: Create error context helper

**File**: `pizzaforge/kitchen/main.py`  
**Add new function**:

```python
def handle_error(error: Exception, context: str = "", suggestions: list[str] = None):
    """Print user-friendly error message with suggestions."""
    error_type = type(error).__name__
    error_msg = str(error)
    
    console.print(f"[red]✗ {context}[/red]")
    console.print(f"[dim]{error_type}: {error_msg}[/dim]")
    
    if suggestions:
        console.print("[yellow]💡 Suggestions:[/yellow]")
        for suggestion in suggestions:
            console.print(f"  • {suggestion}")
    
    cli_logger.error(f"{context}: {error_type}: {error_msg}")
```

### Step 2: Replace generic error handlers

**Current (line 218)**:
```python
except Exception as e:
    console.print(f"[red]✗ Bake failed: {e}[/red]")
    state["status"] = "burnt"
```

**Replace with**:
```python
except Exception as e:
    suggestions = [
        "Check that ANTHROPIC_API_KEY and OPENAI_API_KEY are set in .env",
        "Run 'chef logs <name>' to see detailed error logs",
        "Check ~/.pizzaforge/logs/ for debug information",
    ]
    handle_error(e, f"Bake failed for '{name}'", suggestions)
    state["status"] = "burnt"
```

---

## Phase 6: Confirmation for Destructive Ops (15 minutes)

### Step 1: Add confirmation helper

**File**: `pizzaforge/kitchen/main.py`  
**Add new function**:

```python
def confirm_destructive_operation(action: str, target: str) -> bool:
    """Ask user to confirm a destructive operation."""
    console.print(f"[yellow]⚠️  {action} will DELETE all work for '{target}'[/yellow]")
    confirm = typer.prompt("Type 'yes' to confirm, or 'no' to cancel")
    
    if confirm.lower() in ["yes", "y"]:
        return True
    else:
        console.print("[cyan]Cancelled.[/cyan]")
        return False
```

### Step 2: Update `recall()` command

**Current** (line 242-278):
```python
@app.command()
def recall(name: str):
    """Recall a pizza (delete all work)."""
    # ... existing code
```

**Update to add confirmation**:
```python
@app.command()
def recall(
    name: str,
    force: bool = typer.Option(False, "--force", help="Skip confirmation")
):
    """Recall a pizza (delete all work)."""
    if not force:
        if not confirm_destructive_operation("Recall", name):
            raise typer.Exit(0)
    
    # ... rest of existing code
    cli_logger.info(f"Recalled pizza: {name}")
```

---

## Phase 7: Progress Indicators (20 minutes)

### Step 1: Add progress indication to `start()`

**File**: `pizzaforge/kitchen/main.py`  
**Current** (line 194-199):
```python
with console.status("[bold green]🔥 Baking..."):
    if dry_run or os.getenv("PIZZAFORGE_DRY_RUN"):
        # Mock bake for testing
        state["status"] = "done"
```

**Keep as-is** (already has status), but add completion message:

```python
with console.status("[bold green]🔥 Baking..."):
    if dry_run or os.getenv("PIZZAFORGE_DRY_RUN"):
        state["status"] = "done"
        state["quality_score"] = 0.95
        state["tokens_used"] = 5000
        elapsed = state.get("elapsed_seconds", 0)
    else:
        # Real bake
        try:
            bake_start = time.time()
            bake_graph = BakeGraph(...)
            final_state = asyncio.run(bake_graph.graph.ainvoke(state))
            elapsed = time.time() - bake_start
            final_state["elapsed_seconds"] = elapsed
            state = final_state
        except Exception as e:
            # ... error handling
```

Then update completion message:
```python
# After bake completes
elapsed = state.get("elapsed_seconds", 0)
quality = state.get("quality_score", 0.0)
tokens = state.get("tokens_used", 0)
console.print(f"[green]✓ Bake #${state['bake_count']} complete in {elapsed:.1f}s[/green]")
console.print(f"  Quality: {quality:.2f} | Tokens: {tokens:,}")
```

---

## Phase 8: Rate Limiting on Watch (20 minutes)

### Step 1: Import rate limiter

**File**: `pizzaforge/kitchen/main.py`  
**Add to imports**:

```python
from kitchen.reliability import RateLimiter
```

### Step 2: Add rate limiter to watch loop

**File**: `pizzaforge/kitchen/main.py`  
**In `watch()` function** (line 322-383):

```python
def watch(
    once: bool = typer.Option(False, "--once"),
    dry_run: bool = typer.Option(False, "--dry-run"),
):
    """Daemon mode: poll DAO inbox for decisions, auto-trigger bakes, auto-recover burnt pizzas."""
    console.print("[cyan]👨‍🍳 Chef watching the oven...[/cyan]")

    # Add rate limiter
    bake_limiter = RateLimiter(max_per_minute=5)  # Max 5 bakes per minute
    iteration = 0
    burnt_retry_counts = {}

    while True:
        iteration += 1

        # ... burnt pizza recovery (existing code)

        # Poll for new decisions
        decision = dao_bridge.poll_for_decision()

        if decision:
            # Check rate limit
            if not bake_limiter.allow():
                remaining = bake_limiter.remaining()
                console.print(
                    f"[yellow]⚠️  Rate limited: {remaining} bakes remaining this minute[/yellow]"
                )
                # Skip this decision, will pick it up next cycle
                continue

            console.print(f"[green]📋 New decision: {decision['cycle_id']}[/green]")
            # ... rest of bake logic
```

---

## Phase 9: Health Status Command (30 minutes)

### Step 1: Create health check function

**File**: `pizzaforge/kitchen/main.py`  
**Add new function**:

```python
@app.command()
def health():
    """Show system health and diagnostics."""
    console.print("\n[bold cyan]PizzaForge Health Check[/bold cyan]\n")
    
    status_items = []
    
    # Check API keys
    api_key_set = bool(os.getenv("ANTHROPIC_API_KEY"))
    openai_key_set = bool(os.getenv("OPENAI_API_KEY"))
    status_items.append((
        "API Keys",
        "✓ Set" if (api_key_set and openai_key_set) else "✗ Missing",
        "green" if (api_key_set and openai_key_set) else "red"
    ))
    
    # Check kitchen state file
    state_file = PIZZAFORGE_DIR / "kitchen-state.json"
    status_items.append((
        "Kitchen State",
        "✓ Found" if state_file.exists() else "✗ Missing",
        "green" if state_file.exists() else "red"
    ))
    
    # Check active pizzas
    try:
        kitchen_state = load_kitchen_state()
        active = sum(1 for p in kitchen_state.values() if p.get("status") in ["baking", "consulting"])
        status_items.append((
            "Active Pizzas",
            f"{active} active",
            "green" if active >= 0 else "yellow"
        ))
    except Exception as e:
        status_items.append(("Active Pizzas", f"Error: {e}", "red"))
    
    # Check logs
    log_dir = Path.home() / ".pizzaforge" / "logs"
    status_items.append((
        "Log Directory",
        "✓ Found" if log_dir.exists() else "✗ Missing",
        "green" if log_dir.exists() else "yellow"
    ))
    
    # Print status table
    for name, status, color in status_items:
        console.print(f"  {name:.<30} [{color}]{status}[/{color}]")
    
    console.print()
```

---

## Implementation Checklist

### Critical (Do First)
- [ ] Add `logger.py` module
- [ ] Add `reliability.py` module
- [ ] Update dashboard imports
- [ ] Replace bare except clauses with logging
- [ ] Add data validation to loaders
- [ ] Test with malformed JSON files

### High Priority
- [ ] Add input validation to CLI commands
- [ ] Add better error messages
- [ ] Add confirmation prompts for destructive ops
- [ ] Add rate limiting to watch daemon
- [ ] Add `chef health` command

### Nice to Have
- [ ] Add progress indicators
- [ ] Add health status to dashboard
- [ ] Clean up old log files
- [ ] Performance profiling

---

## Testing After Implementation

```bash
# 1. Test logging is working
tail -f ~/.pizzaforge/logs/dashboard.log
tail -f ~/.pizzaforge/logs/cli.log

# 2. Test input validation
chef new "invalid pizza!name"  # Should reject
chef new "valid-pizza-name"    # Should work

# 3. Test error handling
rm ~/.claude/workflow_state/current_cycle.json
chef dashboard  # Should still show placeholder, no crash

# 4. Test confirmation
chef recall auth-module  # Should ask to confirm

# 5. Test rate limiting
for i in {1..10}; do chef decide test-$i --scope "Test" --cost 1000 --deadline 300 --quality 0.95; done
chef watch --once  # Should rate limit after 5 bakes

# 6. Test health command
chef health  # Should show all checks
```

---

**Next Steps**: Start with Phase 1 (Logging) and work through systematically. Each phase takes ~30 minutes.

