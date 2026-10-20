"""
PizzaForge CLI — Typer application.

Provides commands to manage pizza bakes: create, run, status, recall, logs, inspect, watch.
"""

import asyncio
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from kitchen import dashboard as dashboard_module  # NEW

from kitchen.state import create_initial_kitchen_state, KitchenState
from kitchen.models import ModelRouter
from kitchen.dao_bridge.bridge import DAOBridge
from kitchen.bake_graph import BakeGraph
from kitchen.checkpointer import PizzaForgeCheckpointer
from kitchen import daemon
from kitchen.logger import cli_logger
from kitchen.reliability import (
    validate_pizza_name,
    validate_numeric_input,
    RateLimiter,
)
from kitchen.pizza_archive import (
    archive_delivered,
    archive_recycled,
    archive_trashed,
)

app = typer.Typer(help="PizzaForge — Multi-agent autonomous coding system.")
console = Console()


# Error handling helper
def handle_error(error: Exception, context: str = "", suggestions: list = None):
    """Print user-friendly error message with suggestions."""
    error_type = type(error).__name__
    error_msg = str(error)

    console.print(f"[red]✗ {context}[/red]")
    console.print(f"[dim]{error_type}: {error_msg}[/dim]")

    if suggestions:
        console.print("[yellow]💡 Suggestions:[/yellow]")
        for suggestion in suggestions:
            console.print(f"  • {suggestion}")

    cli_logger.error(f"{context}: {error_type}: {error_msg}", exc_info=True)


# Pizza completion notification
def notify_pizza_completed(pizza_name: str, pizza_id: str, state: dict, elapsed_seconds: float, tokens_approved: int = 10000):
    """Write PIZZA_COMPLETED message to inbox for QA verification."""
    try:
        from datetime import timezone

        completion_msg = {
            "type": "PIZZA_COMPLETED",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "pizza_name": pizza_name,
            "pizza_id": pizza_id,
            "status": state.get("status", "unknown"),
            "sender": "pizzaforge",
            "receiver": "qa-verifier",

            "metrics": {
                "quality_score": state.get("quality_score", 0.0),
                "tokens_used": state.get("tokens_used", 0),
                "tokens_approved": tokens_approved,
                "cost_usd": state.get("cost_usd", 0.0),
                "elapsed_seconds": elapsed_seconds,
                "elapsed_human": f"{int(elapsed_seconds // 60)}m {int(elapsed_seconds % 60)}s",
            },

            "deliverables": {
                "git_commit_sha": state.get("git_commit_sha", ""),
                "git_branch": state.get("working_branch", ""),
                "git_tag": state.get("git_tag", ""),
                "repository": "boring-dao/smart-contracts",
            },

            "test_results": state.get("test_results", {
                "unit_tests": {"passed": 0, "failed": 0, "skipped": 0},
                "integration_tests": {"passed": 0, "failed": 0, "skipped": 0},
                "coverage": {"lines": 0, "branches": 0, "functions": 0},
            }),

            "code_quality": state.get("code_quality", {
                "linter_errors": 0,
                "linter_warnings": 0,
                "complexity": "unknown",
                "documentation_coverage": "unknown",
            }),

            "security": state.get("security_scan", {
                "static_analysis_passed": True,
                "critical_vulns": 0,
                "high_vulns": 0,
                "medium_vulns": 0,
                "dependencies_outdated": 0,
                "secrets_scan": "passed",
            }),

            "notes": state.get("completion_notes", "PizzaForge bake completed successfully."),
        }

        # Write to inbox via DAOBridge
        inbox_file = dao_bridge.inbox_dir / f"{completion_msg['timestamp'].replace(':', '-')}_pizza_completed_pizzaforge_{pizza_name}.json"
        with open(inbox_file, "w") as f:
            json.dump(completion_msg, f, indent=2)

        cli_logger.info(f"Pizza completion notification written: {inbox_file}")
        console.print(f"[cyan]📬 Notified QA Verifier at {inbox_file.name}[/cyan]")

    except Exception as e:
        cli_logger.error(f"Failed to write pizza completion notification: {e}", exc_info=True)
        console.print(f"[yellow]⚠️  Warning: Could not notify QA Verifier: {e}[/yellow]")


# Confirmation helper for destructive operations
def confirm_destructive_operation(action: str, target: str) -> bool:
    """Ask user to confirm a destructive operation."""
    console.print(f"[yellow]⚠️  {action} will DELETE all work for '{target}'[/yellow]")
    confirm = typer.prompt("Type 'yes' to confirm, or press Enter to cancel")

    if confirm.lower() in ["yes", "y"]:
        cli_logger.info(f"User confirmed: {action} {target}")
        return True
    else:
        console.print("[cyan]Cancelled.[/cyan]")
        cli_logger.debug(f"User cancelled: {action} {target}")
        return False


# Initialize global helpers
from kitchen.settings import per_bake_token_cap
from kitchen.paths import DAO_DIR, PIZZAFORGE_DIR, PIZZASLICE_DIR, ensure_runtime_dirs, resolve_pizza_dir

ensure_runtime_dirs()
ORDER_LOGS_DIR = PIZZAFORGE_DIR / "order-logs"
KITCHEN_STATE_FILE = PIZZAFORGE_DIR / "kitchen-state.json"
CHECKPOINTS_DB = PIZZAFORGE_DIR / "oven_checkpoints.db"

router = ModelRouter()
dao_bridge = DAOBridge()
checkpointer = PizzaForgeCheckpointer(str(CHECKPOINTS_DB))


def load_kitchen_state() -> dict:
    """Load active pizza registry."""
    if KITCHEN_STATE_FILE.exists():
        with open(KITCHEN_STATE_FILE, "r") as f:
            state = json.load(f)
        # Stored relative to PIZZAFORGE_DIR; hand callers an absolute path.
        for info in state.values():
            if info.get("pizza_dir"):
                info["pizza_dir"] = str(resolve_pizza_dir(info["pizza_dir"]))
        return state
    return {}


def save_kitchen_state(state: dict) -> None:
    """Save active pizza registry."""
    stored = {}
    for name, info in state.items():
        info = dict(info)
        pizza_dir = Path(info.get("pizza_dir", ""))
        if pizza_dir.is_absolute() and pizza_dir.is_relative_to(PIZZAFORGE_DIR):
            info["pizza_dir"] = str(pizza_dir.relative_to(PIZZAFORGE_DIR))
        stored[name] = info
    with open(KITCHEN_STATE_FILE, "w") as f:
        json.dump(stored, f, indent=2)


@app.command()
def new(name: str, project_name: Optional[str] = None):
    """Create a new pizza (git worktree + KitchenState, or plain dir if no git repo)."""
    # Validate pizza name
    valid, error_msg = validate_pizza_name(name)
    if not valid:
        console.print(f"[red]✗ Invalid pizza name: {error_msg}[/red]")
        cli_logger.warning(f"Invalid pizza name: {name}")
        raise typer.Exit(1)

    if not project_name:
        project_name = name

    pizza_dir = PIZZASLICE_DIR / name
    if pizza_dir.exists():
        console.print(f"[red]✗ Pizza '{name}' already exists.[/red]")
        cli_logger.warning(f"Pizza already exists: {name}")
        raise typer.Exit(1)

    cli_logger.info(f"Creating pizza: {name}")

    # Create git worktree (assumes git repo at parent)
    try:
        import subprocess

        subprocess.run(
            ["git", "worktree", "add", str(pizza_dir), "-b", f"pizza/{name}"],
            cwd=str(PIZZAFORGE_DIR.parent),
            check=True,
        )
    except Exception as e:
        # Fallback: create plain directory if git fails (no git repo)
        console.print(f"[yellow]⚠ Worktree creation failed: {e}[/yellow]")
        console.print(f"[yellow]Creating plain directory instead.[/yellow]")
        try:
            pizza_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e2:
            console.print(f"[red]✗ Failed to create directory: {e2}[/red]")
            raise typer.Exit(1)

    # Create KitchenState
    recipe = {
        "ingredient_budget": per_bake_token_cap(),
        "max_bake_time": 3600,
        "quality_target": 0.95,
        "task_scope": "",
    }

    initial_state = create_initial_kitchen_state(
        pizza_id=f"Pizza+{name[:8]}",
        project_name=project_name,
        pizza_dir=str(pizza_dir),
        recipe=recipe,
    )

    # Register in kitchen-state.json
    kitchen_state = load_kitchen_state()
    kitchen_state[name] = {
        "pizza_id": initial_state["pizza_id"],
        "project_name": project_name,
        "pizza_dir": str(pizza_dir),
        "created_at": initial_state["last_updated"],
        "bake_count": 0,
    }
    save_kitchen_state(kitchen_state)

    console.print(f"[green]✓ Pizza '{name}' created.[/green]")
    console.print(f"  Worktree: {pizza_dir}")
    console.print(f"  Branch: pizza/{name}")


@app.command()
def status():
    """Show status of all pizzas (rich table)."""
    kitchen_state = load_kitchen_state()

    if not kitchen_state:
        console.print("[yellow]No pizzas. Use 'chef new <name>'.[/yellow]")
        return

    table = Table(title="🍕 PizzaForge Status")
    table.add_column("Pizza", style="cyan")
    table.add_column("Project", style="green")
    table.add_column("Bakes", justify="right")
    table.add_column("Status", style="yellow")
    table.add_column("Quality", justify="right")

    for name, info in kitchen_state.items():
        # Try to read actual state
        pizza_dir = Path(info.get("pizza_dir", ""))
        pizza_state_file = pizza_dir / "pizza-state.json"

        status = "preheating"
        quality = "—"

        if pizza_state_file.exists():
            try:
                with open(pizza_state_file, "r") as f:
                    pizza_state = json.load(f)
                    status = pizza_state.get("status", "unknown")
                    quality = f"{pizza_state.get('quality_score', 0.0):.2f}"
            except:
                pass

        table.add_row(
            name,
            info.get("project_name", "Unknown"),
            str(info.get("bake_count", 0)),
            status,
            quality,
        )

    console.print(table)


@app.command()
def start(name: str, dry_run: bool = typer.Option(False, "--dry-run")):
    """Run one bake cycle for a pizza."""
    kitchen_state = load_kitchen_state()
    if name not in kitchen_state:
        console.print(f"[red]✗ Pizza '{name}' not found.[/red]")
        raise typer.Exit(1)

    info = kitchen_state[name]
    pizza_dir = Path(info["pizza_dir"])
    pizza_id = info["pizza_id"]

    # Load or create KitchenState
    pizza_state_file = pizza_dir / "pizza-state.json"
    if pizza_state_file.exists():
        with open(pizza_state_file, "r") as f:
            state = json.load(f)
    else:
        state = create_initial_kitchen_state(
            pizza_id=pizza_id,
            project_name=info["project_name"],
            pizza_dir=str(pizza_dir),
            recipe={
                "ingredient_budget": per_bake_token_cap(),
                "max_bake_time": 3600,
                "quality_target": 0.95,
                "task_scope": "Implement feature",
            },
        )

    state["bake_count"] = state.get("bake_count", 0) + 1
    state["status"] = "consulting"
    state["lifecycle_state"] = "work_assigned"
    state["bake_start_timestamp"] = time.time()  # Record start time for timeout detection

    bake_start_time = time.time()
    bake_mode = "DRY-RUN" if (dry_run or os.getenv("PIZZAFORGE_DRY_RUN")) else "LIVE"

    with console.status(f"[bold green]🔥 Baking (Bake #{state['bake_count']}, {bake_mode})..."):
        if dry_run or os.getenv("PIZZAFORGE_DRY_RUN"):
            # Mock bake for testing
            console.print("[dim]Starting consultant phase...[/dim]")
            state["status"] = "done"
            state["quality_score"] = 0.95
            state["tokens_used"] = 5000
            console.print("[yellow]✓ [DRY-RUN] Mock bake completed.[/yellow]")
        else:
            # Real bake using BakeGraph
            try:
                console.print("[dim]Initializing BakeGraph...[/dim]")
                bake_graph = BakeGraph(
                    pizza_id=pizza_id,
                    pizza_dir=str(pizza_dir),
                    project_name=info["project_name"],
                    recipe=state.get("recipe", {}),
                    router=router,
                    dao_bridge=dao_bridge,
                )

                console.print("[dim]Running orchestration pipeline...[/dim]")
                # Run the bake
                final_state = asyncio.run(bake_graph.graph.ainvoke(state))
                state = final_state

            except Exception as e:
                error_str = str(e).lower()
                suggestions = [
                    "Check ~/.pizzaforge/logs/ for detailed error logs",
                ]

                if "api" in error_str or "key" in error_str:
                    suggestions.insert(0, "Ensure ANTHROPIC_API_KEY and OPENAI_API_KEY are set in .env")
                elif "not found" in error_str:
                    suggestions.insert(0, f"Check if pizza directory exists: {pizza_dir}")
                elif "git" in error_str:
                    suggestions.insert(0, "Git operation failed - ensure you're in a git repository")

                handle_error(e, f"Bake failed for '{name}'", suggestions)
                state["status"] = "burnt"

    # Save updated state
    try:
        with open(pizza_state_file, "w") as f:
            json.dump(state, f, indent=2, default=str)
        cli_logger.debug(f"Saved state for pizza '{name}'")
    except Exception as e:
        cli_logger.error(f"Failed to save state for '{name}': {e}", exc_info=True)
        console.print(f"[red]✗ Failed to save state: {e}[/red]")

    # Update registry
    kitchen_state[name]["bake_count"] = state.get("bake_count", 0)
    save_kitchen_state(kitchen_state)

    actual_elapsed = time.time() - bake_start_time
    elapsed = state.get("elapsed_seconds", actual_elapsed)
    quality = state.get("quality_score", 0.0)
    tokens = state.get("tokens_used", 0)
    status = state.get("status", "unknown")

    # Completion message with metrics
    console.print()
    console.print(f"[green]✅ Bake #{state['bake_count']} Complete[/green]")
    console.print(f"[cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/cyan]")
    console.print(f"  Status:  {status.upper()}")
    console.print(f"  Time:    {actual_elapsed:.1f}s")
    console.print(f"  Quality: {quality:.2f} / 1.00")
    console.print(f"  Tokens:  {tokens:,}")
    console.print(f"[cyan]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/cyan]")

    cli_logger.info(
        f"Bake complete for '{name}': status={status}, quality={quality:.2f}, "
        f"tokens={tokens}, time={actual_elapsed:.1f}s"
    )

    # Notify QA Verifier if bake was successful
    if status == "done":
        notify_pizza_completed(
            pizza_name=name,
            pizza_id=pizza_id,
            state=state,
            elapsed_seconds=actual_elapsed,
            tokens_approved=10000,  # TODO: Get from CFO approval
        )


@app.command()
def bake(name: str, dry_run: bool = typer.Option(False, "--dry-run")):
    """Alias for 'start'."""
    start(name, dry_run=dry_run)


@app.command()
def recall(
    name: str,
    force: bool = typer.Option(False, "--force", help="Skip confirmation prompt"),
):
    """Remove pizza worktree and archive to order-logs/."""
    kitchen_state = load_kitchen_state()
    if name not in kitchen_state:
        console.print(f"[red]✗ Pizza '{name}' not found.[/red]")
        cli_logger.warning(f"Pizza not found for recall: {name}")
        raise typer.Exit(1)

    # Require confirmation unless --force is used
    if not force:
        if not confirm_destructive_operation("Recall", name):
            raise typer.Exit(0)

    cli_logger.info(f"Recalling pizza: {name}")

    info = kitchen_state[name]
    pizza_dir = Path(info["pizza_dir"])
    pizza_state_file = pizza_dir / "pizza-state.json"

    # Load pizza state and archive as delivered
    if pizza_state_file.exists():
        try:
            with open(pizza_state_file, "r") as f:
                pizza_state = json.load(f)
            archive_delivered(name, pizza_dir, pizza_state, PIZZAFORGE_DIR)
            console.print(f"  Archived: delivered/{name}")
            cli_logger.info(f"Archived recalled pizza: {name}")
        except Exception as e:
            cli_logger.error(f"Failed to archive recalled pizza {name}: {e}")
    else:
        # Fallback: if no state file, just remove worktree
        try:
            import subprocess
            subprocess.run(
                ["git", "worktree", "remove", str(pizza_dir)],
                cwd=str(PIZZAFORGE_DIR.parent),
                check=True,
            )
        except Exception as e:
            console.print(f"[yellow]⚠ Worktree removal failed: {e}[/yellow]")

    # Unregister
    del kitchen_state[name]
    save_kitchen_state(kitchen_state)

    console.print(f"[green]✓ Pizza '{name}' recalled and archived.[/green]")


@app.command()
def logs(name: str, tail: int = typer.Option(10, "--tail")):
    """Show After Bake Reports for a pizza."""
    # Validate tail parameter
    valid, msg = validate_numeric_input(str(tail), min_value=1, max_value=1000)
    if not valid:
        console.print(f"[red]✗ Invalid --tail value: {msg}[/red]")
        cli_logger.warning(f"Invalid tail value: {tail}")
        raise typer.Exit(1)

    aar_files = sorted(ORDER_LOGS_DIR.glob(f"{name}_bake_*.md"))

    if not aar_files:
        console.print(f"[yellow]No logs for '{name}'.[/yellow]")
        cli_logger.debug(f"No logs found for: {name}")
        return

    # Show last N reports
    console.print(f"[cyan]Showing last {tail} bake reports:[/cyan]\n")
    for aar_file in aar_files[-tail:]:
        console.print(f"\n[bold]{aar_file.name}[/bold]")
        with open(aar_file, "r") as f:
            console.print(f.read())
    cli_logger.debug(f"Displayed {len(aar_files[-tail:])} logs for: {name}")


@app.command()
def inspect(name: str):
    """Show LangGraph checkpoint state (debug)."""
    kitchen_state = load_kitchen_state()
    if name not in kitchen_state:
        console.print(f"[red]✗ Pizza '{name}' not found.[/red]")
        raise typer.Exit(1)

    # List checkpoints
    checkpoints = checkpointer.list_checkpoints()
    pizza_checkpoints = [cp for cp in checkpoints if name in str(cp)]

    if not pizza_checkpoints:
        console.print(f"[yellow]No checkpoints for '{name}'.[/yellow]")
        return

    table = Table(title=f"Checkpoints for {name}")
    table.add_column("Checkpoint ID", style="cyan")
    table.add_column("Timestamp", style="green")

    for cp in pizza_checkpoints[:10]:  # Show last 10
        table.add_row(str(cp), "—")

    console.print(table)


@app.command()
def watch(
    once: bool = typer.Option(False, "--once"),
    dry_run: bool = typer.Option(False, "--dry-run"),
):
    """Daemon mode: poll DAO inbox for decisions, auto-trigger bakes, auto-recover burnt pizzas."""
    console.print("[cyan]👨‍🍳 Chef watching the oven...[/cyan]")

    iteration = 0
    bake_limiter = RateLimiter(max_per_minute=5)  # Max 5 bakes per minute

    cli_logger.info("Watch daemon started")

    while True:
        iteration += 1

        # P6: Poll for QA verification results and archive if verified (PIZZA_VERIFIED or PIZZA_REJECTED)
        try:
            verified_msg = dao_bridge.poll_for_message(message_type="PIZZA_VERIFIED")
            if verified_msg:
                pizza_name = verified_msg.get("pizza_name", "unknown")
                console.print(f"[green]✅ Pizza '{pizza_name}' verified and approved for deployment![/green]")
                cli_logger.info(f"Pizza verified: {pizza_name}")

                # Archive delivered pizza
                kitchen_state = load_kitchen_state()
                pizza_info = kitchen_state.get(pizza_name)
                if pizza_info:
                    pizza_dir = Path(pizza_info.get("pizza_dir", ""))
                    pizza_state_file = pizza_dir / "pizza-state.json"
                    if pizza_state_file.exists():
                        try:
                            with open(pizza_state_file, "r") as f:
                                pizza_state = json.load(f)
                            archive_delivered(
                                pizza_name,
                                pizza_dir,
                                pizza_state,
                                PIZZAFORGE_DIR,
                            )
                            console.print(f"  Archived: delivered/{pizza_name}")
                            cli_logger.info(f"Archived delivered pizza: {pizza_name}")
                        except Exception as e:
                            cli_logger.error(f"Failed to archive delivered pizza {pizza_name}: {e}")

            rejected_msg = dao_bridge.poll_for_message(message_type="PIZZA_REJECTED")
            if rejected_msg:
                pizza_name = rejected_msg.get("pizza_name", "unknown")
                deadline = rejected_msg.get("rework_info", {}).get("deadline", "ASAP")
                console.print(f"[yellow]⚠️  Pizza '{pizza_name}' rejected - rework required by {deadline}[/yellow]")
                console.print(f"[yellow]Reasons: {rejected_msg.get('failed_checks', {})}[/yellow]")
                cli_logger.warning(f"Pizza rejected, rework needed: {pizza_name}")

        except Exception as e:
            cli_logger.debug(f"Error checking verification results: {e}")

        # P3, P4: Check for burnt/timeout pizzas and auto-retry with persisted retry_count
        kitchen_state = load_kitchen_state()
        for pizza_name, info in kitchen_state.items():
            pizza_dir = Path(info.get("pizza_dir", ""))
            pizza_state_file = pizza_dir / "pizza-state.json"

            if pizza_state_file.exists():
                try:
                    with open(pizza_state_file, "r") as f:
                        pizza_state = json.load(f)

                    # Skip terminal states
                    if pizza_state.get("lifecycle_state") in ("archived", "cancelled", "completed"):
                        continue

                    # P4: Wall-clock timeout detection
                    if pizza_state.get("status") == "baking":
                        recipe = pizza_state.get("recipe", {})
                        max_bake_time = recipe.get("max_bake_time", 3600)
                        bake_start_ts = pizza_state.get("bake_start_timestamp")
                        if bake_start_ts:
                            elapsed = time.time() - bake_start_ts
                            if elapsed > max_bake_time:
                                console.print(f"[red]⏰ Timeout detected for '{pizza_name}' (elapsed: {elapsed:.0f}s > {max_bake_time}s)[/red]")
                                pizza_state["status"] = "burnt"
                                pizza_state["lifecycle_state"] = "timeout"
                                cli_logger.warning(f"Pizza timeout: {pizza_name} (elapsed {elapsed:.0f}s)")
                                # Archive as recycled (if any code written) or trashed
                                try:
                                    archive_recycled(pizza_name, pizza_dir, pizza_state, PIZZAFORGE_DIR)
                                    console.print(f"  Archived: recycled/{pizza_name}")
                                    cli_logger.info(f"Archived timeout pizza: {pizza_name}")
                                except Exception as e:
                                    cli_logger.error(f"Failed to archive timeout pizza {pizza_name}: {e}")

                    # P3: Auto-retry burnt pizzas with persisted retry_count (max 3)
                    if pizza_state.get("status") == "burnt":
                        retry_count = pizza_state.get("retry_count", 0)
                        if retry_count < 3:
                            console.print(f"[yellow]🔥 Auto-recovering burnt pizza '{pizza_name}' (attempt {retry_count + 1}/3)...[/yellow]")
                            try:
                                start(pizza_name, dry_run=dry_run)
                                pizza_state["retry_count"] = retry_count + 1
                                pizza_state["lifecycle_state"] = "retry"
                                with open(pizza_state_file, "w") as f:
                                    json.dump(pizza_state, f, indent=2, default=str)
                                cli_logger.info(f"Auto-recovered pizza: {pizza_name} (attempt {retry_count + 1})")
                            except Exception as e:
                                console.print(f"[red]✗ Retry failed for '{pizza_name}': {e}[/red]")
                                cli_logger.error(f"Auto-recovery failed for {pizza_name}: {e}")
                        else:
                            console.print(f"[red]✗ Pizza '{pizza_name}' failed 3 times. Archiving.[/red]")
                            pizza_state["lifecycle_state"] = "archived"
                            with open(pizza_state_file, "w") as f:
                                json.dump(pizza_state, f, indent=2, default=str)
                            # Archive as recycled (if any code written) or trashed
                            try:
                                archive_recycled(pizza_name, pizza_dir, pizza_state, PIZZAFORGE_DIR)
                                console.print(f"  Archived: recycled/{pizza_name}")
                                cli_logger.info(f"Archived max-retries pizza: {pizza_name}")
                            except Exception as e:
                                cli_logger.error(f"Failed to archive max-retries pizza {pizza_name}: {e}")
                            cli_logger.warning(f"Pizza failed 3 times, archived: {pizza_name}")
                    else:
                        # Persist state updates from timeout/other checks
                        if pizza_state.get("lifecycle_state") == "timeout":
                            with open(pizza_state_file, "w") as f:
                                json.dump(pizza_state, f, indent=2, default=str)

                except Exception as e:
                    cli_logger.debug(f"Error checking pizza state for {pizza_name}: {e}")

        # Poll for new decisions
        decision = dao_bridge.poll_for_decision()

        if decision:
            # Check rate limit
            if not bake_limiter.allow():
                remaining = bake_limiter.remaining()
                console.print(f"[yellow]⚠️  Rate limited: {remaining} bakes remaining this minute[/yellow]")
                cli_logger.warning(f"Rate limit reached, skipping decision: {decision.get('cycle_id')}")
                # Skip this decision, will pick it up next cycle
            else:
                console.print(f"[green]📋 New decision: {decision['cycle_id']}[/green]")

                # Create pizza from decision
                pizza_name = f"{decision['project_name']}-{iteration}"
                console.print(f"[cyan]Creating pizza '{pizza_name}'...[/cyan]")

                try:
                    new(pizza_name, decision["project_name"])
                    # Trigger bake
                    start(pizza_name, dry_run=dry_run)
                    cli_logger.info(f"Auto-bake triggered: {pizza_name}")
                except Exception as e:
                    console.print(f"[red]✗ Auto-bake failed: {e}[/red]")
                    cli_logger.error(f"Auto-bake failed for {pizza_name}: {e}")
        else:
            if iteration == 1:
                console.print("[yellow]⏳ Waiting for Economist decisions...[/yellow]")

        if once:
            cli_logger.info("Watch daemon (--once mode) completed")
            break

        time.sleep(60)  # Poll every 60s

    cli_logger.info("Watch daemon stopped")


@app.command()
def dashboard(
    dao_root: Optional[str] = typer.Option(
        None,
        "--dao-root",
        envvar="DAO_ROOT",
        help="Path to .claude/ DAO root directory.",
    ),
    refresh: int = typer.Option(5, "--refresh", help="Data refresh interval in seconds."),
):
    """Open the live Boring DAO + PizzaForge monitoring dashboard."""
    from kitchen import dashboard as dash_module

    # Resolve DAO root
    if dao_root:
        dao_path = Path(dao_root)
    else:
        dao_path = DAO_DIR

    if not dao_path.exists():
        console.print(f"[yellow]Warning: DAO root not found at {dao_path}. Showing partial data.[/yellow]")

    dash_module.run_dashboard(dao_path, PIZZAFORGE_DIR, refresh_seconds=refresh)


@app.command()
def daemon_install():
    """Install PizzaForge daemon to auto-start chef watch on boot."""
    success, message = daemon.install()
    if success:
        console.print(f"[green]{message}[/green]")
    else:
        console.print(f"[red]{message}[/red]")
        raise typer.Exit(1)


@app.command()
def daemon_uninstall():
    """Uninstall PizzaForge daemon."""
    success, message = daemon.uninstall()
    if success:
        console.print(f"[green]{message}[/green]")
    else:
        console.print(f"[red]{message}[/red]")
        raise typer.Exit(1)


@app.command()
def daemon_status():
    """Check PizzaForge daemon status."""
    success, message = daemon.status()
    console.print(message)
    if not success:
        raise typer.Exit(1)


@app.command()
def cancel(
    name: str = typer.Argument(..., help="Pizza name to cancel (e.g., 'auth-module')"),
):
    """Cancel a running or paused pizza. Archives it permanently. (P5)"""
    kitchen_state = load_kitchen_state()

    if name not in kitchen_state:
        console.print(f"[red]✗ Pizza '{name}' not found[/red]")
        raise typer.Exit(1)

    pizza_info = kitchen_state[name]
    pizza_dir = Path(pizza_info.get("pizza_dir", ""))
    pizza_state_file = pizza_dir / "pizza-state.json"

    if not pizza_state_file.exists():
        console.print(f"[red]✗ No state file for pizza '{name}'[/red]")
        raise typer.Exit(1)

    try:
        with open(pizza_state_file, "r") as f:
            pizza_state = json.load(f)

        current_status = pizza_state.get("status")
        current_lifecycle = pizza_state.get("lifecycle_state")

        # Check if pizza is in a cancellable state
        if current_lifecycle in ("archived", "completed"):
            console.print(f"[yellow]⚠️  Pizza '{name}' is already {current_lifecycle}[/yellow]")
            raise typer.Exit(1)

        # Confirm cancellation
        if not confirm_destructive_operation(f"Cancel pizza '{name}' (status: {current_status})?"):
            console.print("[yellow]Cancellation aborted[/yellow]")
            raise typer.Exit(0)

        # Update state
        pizza_state["status"] = "cancelled"
        pizza_state["lifecycle_state"] = "cancelled"

        # Write updated state
        with open(pizza_state_file, "w") as f:
            json.dump(pizza_state, f, indent=2, default=str)

        # Archive as trashed
        try:
            archive_trashed(name, pizza_dir, pizza_state, PIZZAFORGE_DIR)
            console.print(f"  Archived: trash/{name}")
            cli_logger.info(f"Archived cancelled pizza: {name}")
        except Exception as e:
            cli_logger.error(f"Failed to archive cancelled pizza {name}: {e}")

        # Write cancellation message to inbox
        try:
            inbox_dir = DAO_DIR / "inbox"
            inbox_dir.mkdir(parents=True, exist_ok=True)
            cancel_msg = {
                "type": "PIZZA_CANCELLED",
                "pizza_name": name,
                "pizza_id": pizza_state.get("pizza_id", "unknown"),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "cancelled_by": "founder",
                "status": current_status,
                "lifecycle_state": current_lifecycle,
            }
            msg_file = inbox_dir / f"{int(time.time())}_{name}_PIZZA_CANCELLED.json"
            with open(msg_file, "w") as f:
                json.dump(cancel_msg, f, indent=2)
            cli_logger.info(f"Written cancellation message: {msg_file}")
        except Exception as e:
            cli_logger.debug(f"Failed to write cancellation message: {e}")

        console.print(f"[green]✅ Pizza '{name}' cancelled and archived[/green]")
        cli_logger.info(f"Pizza cancelled: {name}")

    except Exception as e:
        handle_error(e, f"Failed to cancel pizza '{name}'", [])
        raise typer.Exit(1)


@app.command()
def health():
    """Show system health and diagnostics."""
    console.print("\n[bold cyan]PizzaForge Health Check[/bold cyan]\n")

    status_items = []

    # Check API keys
    api_key_set = bool(os.getenv("ANTHROPIC_API_KEY"))
    openai_key_set = bool(os.getenv("OPENAI_API_KEY"))
    api_status = "✓ Set" if (api_key_set and openai_key_set) else "✗ Missing"
    api_color = "green" if (api_key_set and openai_key_set) else "red"
    status_items.append(("API Keys", api_status, api_color))

    # Check kitchen state file
    state_file = PIZZAFORGE_DIR / "kitchen-state.json"
    state_status = "✓ Found" if state_file.exists() else "✗ Missing"
    state_color = "green" if state_file.exists() else "yellow"
    status_items.append(("Kitchen State", state_status, state_color))

    # Check active pizzas
    try:
        kitchen_state = load_kitchen_state()
        active = sum(1 for p in kitchen_state.values() if p.get("status") in ["baking", "consulting"])
        done = sum(1 for p in kitchen_state.values() if p.get("status") == "done")
        burnt = sum(1 for p in kitchen_state.values() if p.get("status") == "burnt")

        status_items.append((f"Active Pizzas", f"{active} active, {done} done, {burnt} burnt", "green"))
    except Exception as e:
        status_items.append(("Active Pizzas", f"Error: {str(e)[:30]}...", "red"))

    # Check logs directory
    log_dir = Path.home() / ".pizzaforge" / "logs"
    log_status = "✓ Found" if log_dir.exists() else "✗ Missing"
    log_color = "green" if log_dir.exists() else "yellow"
    status_items.append(("Log Directory", log_status, log_color))

    # Check log files
    if log_dir.exists():
        log_files = list(log_dir.glob("*.log"))
        status_items.append(("Log Files", f"{len(log_files)} files", "green"))

    # Check DAO root
    dao_root = Path(os.getenv("DAO_ROOT", str(DAO_DIR)))
    dao_status = "✓ Found" if dao_root.exists() else "✗ Missing"
    dao_color = "green" if dao_root.exists() else "red"
    status_items.append(("DAO Root", dao_status, dao_color))

    # Check Watch Daemon
    try:
        import subprocess
        result = subprocess.run(
            ["pgrep", "-f", "chef watch"],
            capture_output=True,
            text=True,
        )
        watch_status = "✓ Running" if result.returncode == 0 else "✗ Stopped"
        watch_color = "green" if result.returncode == 0 else "yellow"
        status_items.append(("Watch Daemon", watch_status, watch_color))
    except Exception:
        status_items.append(("Watch Daemon", "? Unknown", "dim"))

    # Print status table
    console.print("[cyan]System Status:[/cyan]")
    for name, status, color in status_items:
        console.print(f"  {name:.<30} [{color}]{status}[/{color}]")

    # Overall health
    console.print()
    all_ok = all(color in ["green"] for _, _, color in status_items if color != "dim")
    if all_ok:
        console.print("[green]✓ System Healthy[/green]")
        cli_logger.info("Health check: all systems OK")
    else:
        console.print("[yellow]⚠️  System has warnings - check above[/yellow]")
        cli_logger.warning("Health check: warnings detected")

    console.print()


@app.command()
def decide(
    project: str = typer.Argument(..., help="Project name (e.g., 'auth-system')"),
    scope: str = typer.Option("", "--scope", "-s", help="Task scope description"),
    cost: int = typer.Option(50000, "--cost", "-c", help="Token budget limit"),
    deadline: int = typer.Option(3600, "--deadline", "-d", help="Time limit in seconds"),
    quality: float = typer.Option(0.95, "--quality", "-q", help="Quality target (0.0-1.0)"),
):
    """Send a decision to PizzaForge via Economist inbox."""
    import time as time_module

    dao_root = Path(os.getenv("DAO_ROOT", str(DAO_DIR)))
    inbox_dir = dao_root / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique cycle ID
    cycle_id = f"CYCLE-{int(time_module.time())}-{project[:8].upper()}"

    # Create decision
    decision = {
        "cycle_id": cycle_id,
        "assigned_to": "pizzaforge",
        "task_scope": scope or f"Implement {project}",
        "cost_limit": cost,
        "time_deadline": deadline,
        "quality_target": quality,
        "project_name": project,
    }

    # Write to inbox
    decision_file = inbox_dir / f"ECONOMIST_TRADEOFF_DECISION_{cycle_id}.json"

    try:
        with open(decision_file, "w") as f:
            json.dump(decision, f, indent=2)

        console.print(f"\n[green]✓ Decision created:[/green]")
        console.print(f"  Cycle ID: {cycle_id}")
        console.print(f"  Project: {project}")
        console.print(f"  Scope: {scope or f'Implement {project}'}")
        console.print(f"  Budget: {cost:,} tokens | Deadline: {deadline}s | Quality: {quality}")
        console.print(f"  File: {decision_file}")
        console.print(f"\n[cyan]Chef watch will pick this up within 60 seconds...[/cyan]\n")
    except Exception as e:
        console.print(f"[red]✗ Failed to create decision: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def standup():
    """Generate PM standup report: Boring DAO + PizzaForge status (8h interval)."""
    dao_root = Path(os.getenv("DAO_ROOT", str(DAO_DIR)))

    # Load current state
    cycle_data = load_current_cycle(dao_root) if hasattr(locals(), 'load_current_cycle') else {}
    kitchen_state = load_kitchen_state()

    # Generate report
    console.print("\n[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold yellow]📋 PM STANDUP REPORT[/bold yellow]")
    console.print(f"[dim]{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}[/dim]")
    console.print("[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]\n")

    # Boring DAO Status
    console.print("[bold magenta]🏛️  BORING DAO STATUS[/bold magenta]")
    cycle_id = cycle_data.get("cycle_id", "—")
    status = cycle_data.get("status", "unknown")
    tokens_used = cycle_data.get("iron_triangle", {}).get("cost", {}).get("current", {}).get("tokens_used", 0)
    quality = cycle_data.get("iron_triangle", {}).get("quality", {}).get("current_score", 0.0)
    console.print(f"  Cycle: {cycle_id} | Status: {status}")
    console.print(f"  Tokens Used: {tokens_used:,} | Quality: {quality:.2f}")
    console.print()

    # PizzaForge Status
    console.print("[bold green]🍕 PIZZAFORGE STATUS[/bold green]")
    total_pizzas = len(kitchen_state)
    active = sum(1 for p in kitchen_state.values() if p.get("status") in ["baking", "consulting"])
    done = sum(1 for p in kitchen_state.values() if p.get("status") == "done")
    burnt = sum(1 for p in kitchen_state.values() if p.get("status") == "burnt")

    console.print(f"  Total Pizzas: {total_pizzas} | Active: {active} | Done: {done} | Burnt: {burnt}")
    console.print()

    # Active Projects
    if kitchen_state:
        console.print("[bold cyan]📊 ACTIVE PROJECTS[/bold cyan]")
        for name, info in list(kitchen_state.items())[:5]:  # Top 5
            status = info.get("status", "unknown")
            bakes = info.get("bake_count", 0)
            status_color = "green" if status == "done" else "yellow" if status == "baking" else "red"
            console.print(f"  • {name:20} [{status_color}]{status:12}[/{status_color}] Bakes: {bakes}")
        console.print()
    else:
        console.print("[yellow]No active pizzas[/yellow]\n")

    # Key Metrics
    console.print("[bold cyan]📈 KEY METRICS[/bold cyan]")
    w2w = cycle_data.get("wait_to_work_ratio", 0.0)
    bottleneck = cycle_data.get("primary_bottleneck", "none")
    console.print(f"  Wait-to-Work Ratio: {w2w:.2f} | Primary Bottleneck: {bottleneck}")
    console.print()

    # Next Steps
    console.print("[bold yellow]⚡ NEXT STEPS[/bold yellow]")
    console.print("  • Monitor active pizzas for completion")
    console.print("  • Review bottlenecks and resource allocation")
    console.print("  • Check inbox for new decisions from Economist")
    console.print()

    console.print("[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]\n")

    # Save to file
    reports_dir = Path.home() / ".pizzaforge" / "standups"
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_file = reports_dir / f"standup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
    console.print(f"[dim]Report saved to: {report_file}[/dim]")


@app.command()
def msg(agent: str = typer.Argument(..., help="Agent name or 'all' to broadcast"), message: str = typer.Argument(..., help="Message body")):
    """Send a message to an agent from the dashboard (outside Live view)."""
    dao_root = Path(os.getenv("DAO_ROOT", str(DAO_DIR)))
    inbox_dir = dao_root / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    # Determine recipients
    if agent.lower() == "all":
        recipients = ["ceo", "cto", "cfo", "ciso", "coo", "cio", "cro", "legal"]
    else:
        recipients = [agent]

    ts = datetime.utcnow().isoformat()

    for recipient in recipients:
        try:
            msg_file = inbox_dir / f"{ts.replace(':', '-')}_founder_msg_{recipient}.json"
            payload = {
                "type": "FOUNDER_MESSAGE",
                "sender": "founder",
                "receiver": recipient,
                "body": message,
                "timestamp": ts,
            }
            with open(msg_file, "w") as f:
                json.dump(payload, f, indent=2)
            console.print(f"[green]✓ Sent to {recipient}[/green]")
        except Exception as e:
            console.print(f"[red]✗ Failed to send to {recipient}: {e}[/red]")
            raise typer.Exit(1)

    console.print(f"[cyan]Message saved. Check dashboard for replies.[/cyan]")


@app.callback()
def main():
    """PizzaForge — Multi-agent autonomous coding system."""
    # Ensure directories exist
    PIZZASLICE_DIR.mkdir(parents=True, exist_ok=True)
    ORDER_LOGS_DIR.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    app()
