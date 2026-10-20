"""
PizzaForge Dashboard — Live Rich TUI for Boring DAO + PizzaForge monitoring.

Renders a split-panel terminal dashboard with DAO cycle metrics, agent
utilization, budget state, active pizza bakes, and alerts.  Designed for
continuous display: data is reloaded every `refresh_seconds`; the Rich Live
context redraws at 0.2 fps (5 Hz) independently.
"""

import json
from kitchen.paths import resolve_pizza_dir
import signal
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from kitchen.logger import dashboard_logger
from kitchen.reliability import load_json_with_retry, RetryConfig

# Module-level stop signal set by the SIGINT handler.
_stop_event = threading.Event()

console = Console()

# ---------------------------------------------------------------------------
# Data validation helpers
# ---------------------------------------------------------------------------

def validate_data_structure(data: dict, required_keys: list) -> bool:
    """Validate loaded data has expected structure."""
    if not isinstance(data, dict):
        dashboard_logger.warning(f"Invalid data structure: expected dict, got {type(data).__name__}")
        return False

    missing = [k for k in required_keys if k not in data]
    if missing:
        dashboard_logger.warning(f"Missing required keys: {missing}")
        return False

    return True

# ---------------------------------------------------------------------------
# Data-loading helpers
# ---------------------------------------------------------------------------

def load_current_cycle(dao_root: Path) -> dict:
    """Read .claude/workflow_state/current_cycle.json with retry logic."""
    state_file = dao_root / "workflow_state" / "current_cycle.json"
    if not state_file.exists():
        dashboard_logger.debug(f"Cycle state not found: {state_file}")
        return {}

    # Use retry-enabled loader
    data = load_json_with_retry(state_file, max_retries=3, default={})

    if not data:
        return {}

    # Validate structure
    if not validate_data_structure(data, ["cycle_id", "status"]):
        return {}

    dashboard_logger.debug(f"Loaded cycle: {data.get('cycle_id', '?')}")
    return data


def load_resource_utilization(dao_root: Path) -> dict:
    """Read .claude/workflow_state/resource_utilization.json with retry logic."""
    util_file = dao_root / "workflow_state" / "resource_utilization.json"
    if not util_file.exists():
        dashboard_logger.debug(f"Resource utilization not found: {util_file}")
        return {}

    data = load_json_with_retry(util_file, max_retries=3, default={})
    if data:
        dashboard_logger.debug("Loaded resource utilization")
    return data


def load_orchestrator_status(dao_root: Path) -> dict:
    """Read .claude/workflow_state/orchestrator_status.json with retry logic."""
    status_file = dao_root / "workflow_state" / "orchestrator_status.json"
    if not status_file.exists():
        dashboard_logger.debug(f"Orchestrator status not found: {status_file}")
        return {}

    data = load_json_with_retry(status_file, max_retries=3, default={})
    if data:
        dashboard_logger.debug("Loaded orchestrator status")
    return data


def load_dao_config(dao_root: Path) -> dict:
    """Read .claude/config.yaml as plain text parsed by PyYAML or fallback."""
    config_file = dao_root / "config.yaml"
    if not config_file.exists():
        dashboard_logger.debug(f"Config not found: {config_file}")
        return {}
    try:
        import yaml  # optional; fall back gracefully if not installed
        with open(config_file, "r") as f:
            data = yaml.safe_load(f) or {}
        dashboard_logger.debug("Loaded config from YAML")
        return data
    except ImportError:
        dashboard_logger.debug("PyYAML not available, using fallback parser")
        # yaml not available — parse the daily_token_cap line manually
        try:
            with open(config_file, "r") as f:
                raw = f.read()
            cap = None
            for line in raw.splitlines():
                if "daily_token_cap" in line:
                    parts = line.split(":")
                    if len(parts) == 2:
                        cap = int(parts[1].strip())
            return {"cost_policy": {"daily_token_cap": cap}} if cap else {}
        except Exception as e:
            dashboard_logger.error(f"Failed to parse config: {e}", exc_info=True)
            return {}
    except Exception:
        return {}


def load_decisions(dao_root: Path, limit: int = 3) -> list:
    """Return the last `limit` decision lines from decisions.log."""
    log_file = dao_root / "memory" / "decisions.log"
    if not log_file.exists():
        return []
    try:
        with open(log_file, "r") as f:
            lines = f.readlines()
        decision_lines = [
            l.strip()
            for l in lines
            if l.strip() and l.strip().startswith(("20", "19"))  # year-prefixed lines
        ]
        return decision_lines[-limit:]
    except Exception:
        return []


def load_inbox_count(dao_root: Path) -> int:
    """Count JSON files in .claude/inbox/ (excluding README and .processed)."""
    inbox_dir = dao_root / "inbox"
    if not inbox_dir.exists():
        return 0
    try:
        return sum(
            1
            for f in inbox_dir.iterdir()
            if f.is_file() and f.suffix == ".json"
        )
    except Exception:
        return 0


def load_alerts(dao_root: Path, limit: int = 3) -> list:
    """Return the last `limit` alert file names from .claude/alerts/."""
    alerts_dir = dao_root / "alerts"
    if not alerts_dir.exists():
        return []
    try:
        files = sorted(
            (f for f in alerts_dir.iterdir() if f.is_file()),
            key=lambda f: f.stat().st_mtime,
        )
        return [f.name for f in files[-limit:]]
    except Exception:
        return []


def load_session_count(dao_root: Path) -> int:
    """Count session_end_*.json files in .claude/status/."""
    status_dir = dao_root / "status"
    if not status_dir.exists():
        return 0
    try:
        return sum(1 for f in status_dir.glob("session_end_*.json"))
    except Exception:
        return 0


def load_all_pizzas(pizzaforge_dir: Path) -> list:
    """Return list of (name, info) dicts from kitchen-state.json."""
    state_file = pizzaforge_dir / "kitchen-state.json"
    if not state_file.exists():
        dashboard_logger.debug(f"Kitchen state not found: {state_file}")
        return []

    data = load_json_with_retry(state_file, max_retries=3, default={})

    if not isinstance(data, dict):
        dashboard_logger.warning(f"Invalid kitchen state format: expected dict, got {type(data).__name__}")
        return []

    pizzas = [
        {"name": k, **v}
        for k, v in data.items()
        if not k.startswith("_")  # skip _comment / _example keys
    ]
    dashboard_logger.debug(f"Loaded {len(pizzas)} pizzas")
    return pizzas


def load_recipe(pizzaforge_dir: Path) -> dict:
    """Load pizzaforge/recipes/default.json; return {} on error."""
    recipe_file = pizzaforge_dir / "recipes" / "default.json"
    if not recipe_file.exists():
        dashboard_logger.debug(f"Recipe not found: {recipe_file}")
        return {}
    try:
        with open(recipe_file, "r") as f:
            data = json.load(f)
        dashboard_logger.debug("Loaded recipe")
        return data
    except Exception as e:
        dashboard_logger.error(f"Failed to load recipe: {e}", exc_info=True)
        return {}


def load_recent_inbox_messages(dao_root: Path, limit: int = 5) -> list:
    """Read recent messages from .claude/inbox/*.json; return sorted by timestamp."""
    inbox_dir = dao_root / "inbox"
    if not inbox_dir.exists():
        return []

    messages = []
    try:
        for msg_file in sorted(inbox_dir.glob("*.json"), reverse=True):
            try:
                with open(msg_file, "r") as f:
                    msg = json.load(f)
                    messages.append({
                        "timestamp": msg.get("timestamp", "unknown")[:19],
                        "sender": msg.get("sender", "?"),
                        "receiver": msg.get("receiver", "?"),
                        "type": msg.get("type", "?"),
                    })
                    if len(messages) >= limit:
                        break
            except Exception:
                continue
    except Exception:
        pass

    return messages


def load_task_board(dao_root: Path) -> dict:
    """Read task counts from .claude/tasks/ subdirectories."""
    tasks_dir = dao_root / "tasks"
    task_board = {"backlog": [], "in_progress": [], "review": [], "done": []}

    if not tasks_dir.exists():
        return task_board

    try:
        for status in ["backlog", "in_progress", "review", "done"]:
            status_dir = tasks_dir / status
            if status_dir.exists():
                tasks = [f.stem for f in status_dir.glob("*.md") if f.name != "README.md"]
                task_board[status] = tasks[:8]
    except Exception:
        pass

    return task_board


def load_pizza_archive(pizzaforge_dir: Path) -> dict:
    """Load pizza-index.json and return archive stats."""
    archive_file = pizzaforge_dir / "pizza-index.json"
    if not archive_file.exists():
        return {"delivered": [], "recycled": [], "trashed": []}

    try:
        with open(archive_file, "r") as f:
            data = json.load(f)
        return {
            "delivered": data.get("delivered", []),
            "recycled": data.get("recycled", []),
            "trashed": data.get("trashed", []),
        }
    except Exception:
        return {"delivered": [], "recycled": [], "trashed": []}


# ---------------------------------------------------------------------------
# Component builders — each returns a Rich renderable
# ---------------------------------------------------------------------------

def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d  %H:%M:%S UTC")


def build_header(cycle_data: dict, dao_config: dict) -> Text:
    """Single-line title bar with cycle ID, status, and timestamp."""
    cycle_id = cycle_data.get("cycle_id", "—")
    cycle_status = cycle_data.get("status", "—")
    org_name = dao_config.get("org", {}).get("name", "Boring DAO")

    header = Text(justify="center")
    header.append(f" {org_name} ", style="bold white on blue")
    header.append("  |  ", style="dim")
    header.append(f"Cycle: {cycle_id}", style="cyan bold")
    header.append("  |  ", style="dim")
    header.append(f"Status: {cycle_status}", style="yellow")
    header.append("  |  ", style="dim")
    header.append(_now_utc(), style="dim green")
    return header


def build_orchestrator_toolbar(orchestrator_status: dict) -> Text:
    """Orchestrator health toolbar showing daemon status, polling cycles, and health."""
    toolbar = Text(justify="left")

    # Daemon status
    daemon_running = orchestrator_status.get("orchestrator_status", {}).get("daemon_running", False)
    daemon_style = "bold green" if daemon_running else "bold red"
    daemon_text = "✓ ON" if daemon_running else "✗ OFF"
    toolbar.append(" Orchestrator: ", style="dim")
    toolbar.append(daemon_text, style=daemon_style)
    toolbar.append("  |  ", style="dim")

    # Health status
    health = orchestrator_status.get("health", {})
    health_status = health.get("status", "UNKNOWN")
    health_style = {
        "HEALTHY": "bold green",
        "DEGRADED": "yellow",
        "OFFLINE": "bold red",
        "BUSY": "yellow"
    }.get(health_status, "dim")
    toolbar.append(f"Health: {health_status}", style=health_style)
    toolbar.append("  |  ", style="dim")

    # Polling cycles
    polling = orchestrator_status.get("polling_cycles", {})
    inbox = polling.get("inbox_polling", {})
    ping = polling.get("agent_pinging", {})
    next_inbox = inbox.get("next_run", "—")
    next_ping = ping.get("next_run", "—")
    if next_inbox != "—":
        next_inbox = next_inbox.split("T")[1][:5] if "T" in next_inbox else "—"
    if next_ping != "—":
        next_ping = next_ping.split("T")[1][:5] if "T" in next_ping else "—"
    toolbar.append(f"Next inbox: {next_inbox}  Next ping: {next_ping}", style="dim cyan")
    toolbar.append("  |  ", style="dim")

    # Agent monitoring summary
    agents = orchestrator_status.get("agent_monitoring", {})
    active = agents.get("active_agents", 0)
    idle = agents.get("idle_agents", 15)
    stale = agents.get("unresponsive_agents", 0)
    toolbar.append(f"Active: {active}  Idle: {idle}  Stale: {stale}", style="cyan")

    return toolbar


def build_cycle_panel(cycle_data: dict) -> Table:
    """Iron Triangle cost/time/done metrics as a two-column key-value table."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(style="white")

    iron = cycle_data.get("iron_triangle", {})

    # Cost
    cost = iron.get("cost", {})
    tokens_used = cost.get("current", {}).get("tokens_used", 0)
    daily_remaining = cost.get("budget", {}).get("daily_remaining", "—")
    table.add_row("Tokens used", str(tokens_used))
    table.add_row("Daily remaining", str(daily_remaining))

    # Time
    time_block = iron.get("time", {})
    elapsed = time_block.get("current", {}).get("elapsed_seconds", 0)
    w2w = time_block.get("wait_to_work_ratio", cycle_data.get("wait_to_work_ratio", "—"))
    table.add_row("Elapsed (s)", str(elapsed))
    table.add_row("Wait/Work ratio", str(w2w))

    # Done
    done = iron.get("done", {})
    units = done.get("current", {}).get("units_processed", 0)
    quality = done.get("current", {}).get("quality_score", "—")
    scope = done.get("task_scope", "—")
    table.add_row("Units processed", str(units))
    table.add_row("Quality score", str(quality))
    table.add_row("Task scope", scope)

    return table


def build_agents_table(utilization_data: dict) -> Table:
    """Compact agent utilization table (name, %, status)."""
    table = Table(show_header=True, header_style="bold magenta", box=None, padding=(0, 1))
    table.add_column("Agent", style="cyan", no_wrap=True, max_width=24)
    table.add_column("%", justify="right", style="white", width=4)
    table.add_column("State", style="yellow", width=14)

    agents = utilization_data.get("agents", [])
    for agent in agents:
        name = agent.get("agent_name", "—")
        pct = agent.get("utilization_pct", 0)
        status = agent.get("status", "—")

        # Colour-code utilisation percentage
        if pct >= 85:
            pct_style = "bold red"
        elif pct >= 70:
            pct_style = "yellow"
        else:
            pct_style = "green"

        pct_text = Text(str(pct), style=pct_style)
        table.add_row(name, pct_text, status)

    if not agents:
        table.add_row("—", "—", "no data")

    return table


def build_active_agents_panel(utilization_data: dict) -> Table:
    """Detailed panel showing active agents and their current tasks."""
    table = Table(show_header=True, header_style="bold cyan", box=None, padding=(0, 1))
    table.add_column("Agent", style="magenta", no_wrap=True, max_width=18)
    table.add_column("Current Task", style="yellow", no_wrap=False, max_width=35)
    table.add_column("%", justify="right", style="white", width=4)

    agents = utilization_data.get("agents", [])
    # Filter to active agents (utilization > 0)
    active_agents = [a for a in agents if a.get("utilization_pct", 0) > 0]
    active_agents = sorted(active_agents, key=lambda a: a.get("utilization_pct", 0), reverse=True)

    if not active_agents:
        table.add_row("—", "[dim]No active agents[/dim]", "0")
        return table

    for agent in active_agents[:12]:  # Show up to 12 active agents
        name = (agent.get("agent_name") or "—")[:18]
        task = (agent.get("current_task") or "—")[:35]
        pct = agent.get("utilization_pct", 0)

        # Colour-code utilisation percentage
        if pct >= 85:
            pct_style = "bold red"
        elif pct >= 70:
            pct_style = "yellow"
        else:
            pct_style = "green"

        pct_text = Text(str(pct), style=pct_style)
        table.add_row(name, task, pct_text)

    return table


def build_budget_panel(dao_config: dict, cycle_data: dict) -> Table:
    """Budget snapshot: cap, used, remaining, threshold."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(style="white")

    cap = dao_config.get("cost_policy", {}).get("daily_token_cap", 100000)
    iron = cycle_data.get("iron_triangle", {})
    tokens_used = iron.get("cost", {}).get("current", {}).get("tokens_used", 0)
    daily_remaining = iron.get("cost", {}).get("budget", {}).get("daily_remaining", cap)
    threshold = dao_config.get("cost_policy", {}).get("cost_estimate_threshold_tokens", 5000)

    used_pct = round(tokens_used / cap * 100, 1) if cap else 0

    table.add_row("Daily cap", f"{cap:,} tokens")
    table.add_row("Used today", f"{tokens_used:,}  ({used_pct}%)")
    table.add_row("Remaining", f"{daily_remaining:,}")
    table.add_row("CFO threshold", f"{threshold:,} tokens")

    return table


def build_alerts_panel(alerts: list, inbox_count: int, session_count: int, decisions: list) -> Table:
    """Recent alerts + inbox/session stats + latest decisions."""
    table = Table.grid(padding=(0, 1))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(style="white")

    table.add_row("Inbox msgs", str(inbox_count))
    table.add_row("Sessions", str(session_count))

    if alerts:
        table.add_row("", "")
        table.add_row("[bold]Alerts[/bold]", "")
        for alert in alerts:
            table.add_row("", Text(alert, style="red", overflow="ellipsis"))
    else:
        table.add_row("Alerts", "none")

    if decisions:
        table.add_row("", "")
        table.add_row("[bold]Recent decisions[/bold]", "")
        for dec in decisions:
            # Truncate to avoid line-wrap noise
            table.add_row("", Text(dec[:80], overflow="ellipsis", style="dim"))

    return table


def build_pizzas_table(pizzas: list) -> Table:
    """PizzaForge active pizza registry."""
    table = Table(show_header=True, header_style="bold magenta", box=None, padding=(0, 1))
    table.add_column("Pizza", style="cyan", no_wrap=True)
    table.add_column("Project", style="white")
    table.add_column("Bakes", justify="right", style="yellow", width=5)
    table.add_column("Status", style="green", width=12)
    table.add_column("Quality", justify="right", width=7)

    for pizza in pizzas:
        name = pizza.get("name", "—")
        project = pizza.get("project_name", "—")
        bake_count = str(pizza.get("bake_count", 0))

        # Try to read live pizza-state.json from its worktree
        pizza_dir = resolve_pizza_dir(pizza.get("pizza_dir", ""))
        status = "preheating"
        quality = "—"
        if pizza_dir.exists():
            state_file = pizza_dir / "pizza-state.json"
            if state_file.exists():
                try:
                    with open(state_file, "r") as f:
                        ps = json.load(f)
                    status = ps.get("status", "unknown")
                    qs = ps.get("quality_score", None)
                    quality = f"{qs:.2f}" if qs is not None else "—"
                except Exception:
                    pass

        table.add_row(name, project, bake_count, status, quality)

    if not pizzas:
        table.add_row("—", "No active pizzas", "0", "—", "—")

    return table


def build_specialist_table(pizzas: list) -> Table:
    """Latest specialist consultation results from the most recently active pizza."""
    table = Table(show_header=True, header_style="bold magenta", box=None, padding=(0, 1))
    table.add_column("Specialist", style="cyan", width=10)
    table.add_column("Confidence", justify="right", width=10)
    table.add_column("Recommendation", style="dim white")

    # Use the latest pizza state found on disk
    for pizza in pizzas:
        pizza_dir = resolve_pizza_dir(pizza.get("pizza_dir", ""))
        if not pizza_dir.exists():
            continue
        state_file = pizza_dir / "pizza-state.json"
        if not state_file.exists():
            continue
        try:
            with open(state_file, "r") as f:
                ps = json.load(f)
            for specialist in ("prep", "crust", "probe", "clock"):
                report = ps.get(f"{specialist}_report")
                if report:
                    conf = report.get("confidence", None)
                    conf_str = f"{conf:.2f}" if conf is not None else "—"
                    rec = report.get("recommendation", "—")
                    table.add_row(specialist, conf_str, rec[:60])
            break  # show only the first pizza with data
        except Exception:
            continue

    if table.row_count == 0:
        table.add_row("—", "—", "no specialist data")

    return table


def build_archive_panel(archive: dict) -> Table:
    """Pizza archive status: delivered, recycled, trashed counts and recent entries."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(style="white")

    delivered = archive.get("delivered", [])
    recycled = archive.get("recycled", [])
    trashed = archive.get("trashed", [])

    # Summary counts
    table.add_row("📦 Delivered", Text(str(len(delivered)), style="bold green"))
    table.add_row("♻️  Recycled", Text(str(len(recycled)), style="bold yellow"))
    table.add_row("🗑️  Trashed", Text(str(len(trashed)), style="dim"))

    # Recent delivered pizzas
    if delivered:
        table.add_row("", "")
        table.add_row("[bold]Latest Delivered[/bold]", "")
        for entry in delivered[-3:]:
            pizza_name = entry.get("pizza_name", "—")[:20]
            quality = entry.get("quality_score", 0)
            table.add_row("", Text(f"✓ {pizza_name} ({quality:.2f})", style="green"))

    # Recent recycled pizzas (with reuse potential)
    if recycled:
        table.add_row("", "")
        table.add_row("[bold]Latest Recycled[/bold]", "")
        for entry in recycled[-2:]:
            pizza_name = entry.get("pizza_name", "—")[:20]
            completeness = entry.get("completeness_pct", 0)
            table.add_row("", Text(f"♻ {pizza_name} ({completeness}% done)", style="yellow"))

    return table


def build_active_bake(pizzas: list, recipe: dict) -> Table:
    """Current bake metrics: iron triangle live state + recipe settings."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(style="white")

    # Find the first pizza currently baking
    active_pizza = None
    for pizza in pizzas:
        pizza_dir = resolve_pizza_dir(pizza.get("pizza_dir", ""))
        state_file = pizza_dir / "pizza-state.json"
        if state_file.exists():
            try:
                with open(state_file, "r") as f:
                    ps = json.load(f)
                if ps.get("status") in ("consulting", "baking"):
                    active_pizza = ps
                    break
            except Exception:
                continue

    if active_pizza:
        table.add_row("Active pizza", active_pizza.get("pizza_id", "—"))
        table.add_row("Status", active_pizza.get("status", "—"))
        table.add_row("Bake #", str(active_pizza.get("bake_count", "—")))
        table.add_row("Tokens used", str(active_pizza.get("tokens_used", 0)))
        table.add_row("Elapsed (s)", str(active_pizza.get("elapsed_seconds", 0)))
        table.add_row("Quality", str(active_pizza.get("quality_score", "—")))
        table.add_row("Active devs", str(active_pizza.get("active_dev_count", 0)))
        bottleneck = active_pizza.get("primary_bottleneck") or "none"
        table.add_row("Bottleneck", bottleneck)
    else:
        table.add_row("Active bake", "none in progress")

    # Always show recipe settings
    iron = recipe.get("iron_triangle", {})
    if iron:
        table.add_row("", "")
        table.add_row("[bold]Recipe (default)[/bold]", "")
        table.add_row("Ingredient budget", f"{iron.get('ingredient_budget', '—'):,}")
        table.add_row("Max bake time", f"{iron.get('max_bake_time', '—')} s")
        table.add_row("Quality target", str(iron.get("quality_target", "—")))

    return table


def build_footer(
    cycle_data: dict,
    utilization_data: dict,
    dao_config: dict,
    pizzas: list,
    inbox_count: int,
    session_count: int,
) -> Text:
    """Status bar: health indicator, agent count, inbox, sessions, last refresh."""
    health, health_style = compute_system_health(cycle_data, utilization_data, dao_config, pizzas)

    footer = Text(justify="left")
    footer.append(" System: ", style="dim")
    footer.append(health, style=health_style)
    footer.append("  |  ", style="dim")
    total_agents = utilization_data.get("summary", {}).get("total_agents", "—")
    footer.append(f"Agents: {total_agents}", style="cyan")
    footer.append("  |  ", style="dim")
    footer.append(f"Inbox: {inbox_count}", style="yellow")
    footer.append("  |  ", style="dim")
    footer.append(f"Sessions: {session_count}", style="green")
    footer.append("  |  ", style="dim")
    footer.append(f"Refreshed: {_now_utc()}", style="dim green")
    footer.append("  [Ctrl+C to exit]", style="dim")
    return footer


def build_messages_panel(messages: list) -> Table:
    """Build agent message feed table showing recent inbox messages."""
    table = Table(title="Agent Messages", show_header=True, header_style="bold cyan")
    table.add_column("Time", style="dim", width=19)
    table.add_column("From", style="magenta", width=12)
    table.add_column("→", style="dim", width=2)
    table.add_column("To", style="cyan", width=12)
    table.add_column("Type", style="yellow", width=20)

    if not messages:
        table.add_row("—", "—", "→", "—", "[dim]No messages[/dim]")
    else:
        for msg in messages:
            table.add_row(
                msg["timestamp"],
                msg["sender"][:12],
                "→",
                msg["receiver"][:12],
                msg["type"][:20],
            )

    return table


def build_task_board_panel(task_board: dict) -> Table:
    """Build Trello-style task board with columns: backlog, in_progress, review, done."""
    table = Table(title="Task Board (Kanban)", show_header=True, header_style="bold green", box=None)

    # Create three columns
    table.add_column("📋 Backlog", style="dim yellow", vertical="top")
    table.add_column("🔄 In Progress", style="bold blue", vertical="top")
    table.add_column("👀 Review", style="yellow", vertical="top")
    table.add_column("✅ Done", style="bold green", vertical="top")

    # Get max rows needed
    max_rows = max(
        len(task_board.get("backlog", [])),
        len(task_board.get("in_progress", [])),
        len(task_board.get("review", [])),
        len(task_board.get("done", [])),
        1,
    )

    # Build rows
    for i in range(max_rows):
        backlog_task = task_board.get("backlog", [])[i] if i < len(task_board.get("backlog", [])) else ""
        inprog_task = task_board.get("in_progress", [])[i] if i < len(task_board.get("in_progress", [])) else ""
        review_task = task_board.get("review", [])[i] if i < len(task_board.get("review", [])) else ""
        done_task = task_board.get("done", [])[i] if i < len(task_board.get("done", [])) else ""

        # Truncate long task names
        backlog_task = f"• {backlog_task[:20]}" if backlog_task else ""
        inprog_task = f"• {inprog_task[:20]}" if inprog_task else ""
        review_task = f"• {review_task[:20]}" if review_task else ""
        done_task = f"• {done_task[:20]}" if done_task else ""

        table.add_row(backlog_task, inprog_task, review_task, done_task)

    return table


# ---------------------------------------------------------------------------
# Layout assembly
# ---------------------------------------------------------------------------

def build_layout(
    cycle_data: dict,
    utilization_data: dict,
    dao_config: dict,
    pizzas: list,
    recipe: dict,
    decisions: list,
    inbox_count: int,
    session_count: int,
    alerts: list,
    messages: list,
    task_board: dict,
    archive: dict,
    orchestrator_status: dict,
) -> Layout:
    """
    Assemble the full Layout tree with 2 columns: DAO (left), PizzaForge (right).

    Structure
    ---------
    root
    ├── header           (size=3)
    ├── orchestrator     (size=2)
    ├── body             (ratio=1)
    │   ├── left      (ratio=40) - Boring DAO
    │   │   ├── cycle_panel          (size=8)
    │   │   ├── agents_table         (size=6)  - Top 5 by utilization %
    │   │   ├── active_agents_panel  (size=10) - All active agents + tasks
    │   │   ├── budget_panel         (size=3)
    │   │   └── alerts_panel         (ratio=1)
    │   └── right     (ratio=60) - PizzaForge
    │       ├── pizzas_table     (size=9)
    │       ├── archive_panel    (size=7)
    │       ├── messages_panel   (size=7)
    │       ├── task_board_panel (size=9)
    │       └── specialist_table (ratio=1)
    └── footer           (size=5)
    """

    root = Layout(name="root")

    header = Layout(name="header", size=3)
    orchestrator = Layout(name="orchestrator", size=2)
    body = Layout(name="body", ratio=1)
    footer = Layout(name="footer", size=5)

    root.split_column(header, orchestrator, body, footer)

    left = Layout(name="left", ratio=40)
    right = Layout(name="right", ratio=60)
    body.split_row(left, right)

    # Left column: Boring DAO
    cycle_panel = Layout(name="cycle_panel", size=8)
    agents_table = Layout(name="agents_table", size=6)
    active_agents_panel = Layout(name="active_agents_panel", size=10)
    budget_panel = Layout(name="budget_panel", size=3)
    alerts_panel = Layout(name="alerts_panel", minimum_size=4, ratio=1)
    left.split_column(cycle_panel, agents_table, active_agents_panel, budget_panel, alerts_panel)

    # Right column: PizzaForge + Messages + Tasks
    pizzas_table = Layout(name="pizzas_table", size=9)
    archive_panel = Layout(name="archive_panel", size=7)
    messages_panel = Layout(name="messages_panel", size=7)
    task_board_panel = Layout(name="task_board_panel", size=9)
    specialist_table = Layout(name="specialist_table", ratio=1)
    right.split_column(pizzas_table, archive_panel, messages_panel, task_board_panel, specialist_table)

    # Populate
    root["header"].update(
        Panel(build_header(cycle_data, dao_config), style="bold blue", border_style="blue")
    )
    root["orchestrator"].update(
        Panel(build_orchestrator_toolbar(orchestrator_status), style="dim", border_style="cyan", padding=(0, 1))
    )
    # LEFT: Boring DAO
    root["cycle_panel"].update(
        Panel(build_cycle_panel(cycle_data), title="[bold cyan]Iron Triangle[/bold cyan]")
    )
    root["agents_table"].update(
        Panel(build_agents_table(utilization_data), title="[bold cyan]Top Agents by Util %[/bold cyan]")
    )
    root["active_agents_panel"].update(
        Panel(build_active_agents_panel(utilization_data), title="[bold cyan]Active Agents[/bold cyan]")
    )
    root["budget_panel"].update(
        Panel(build_budget_panel(dao_config, cycle_data), title="[bold cyan]Budget[/bold cyan]")
    )
    root["alerts_panel"].update(
        Panel(
            build_alerts_panel(alerts, inbox_count, session_count, decisions),
            title="[bold cyan]Alerts[/bold cyan]",
        )
    )

    # RIGHT: PizzaForge + Messages + Tasks
    root["pizzas_table"].update(
        Panel(build_pizzas_table(pizzas), title="[bold green]Active Pizzas[/bold green]")
    )
    root["archive_panel"].update(
        Panel(build_archive_panel(archive), title="[bold cyan]Pizza Archive[/bold cyan]")
    )
    root["messages_panel"].update(
        Panel(build_messages_panel(messages), title="[bold magenta]Agent Messages[/bold magenta]")
    )
    root["task_board_panel"].update(
        Panel(build_task_board_panel(task_board), title="[bold green]Task Board[/bold green]")
    )
    root["specialist_table"].update(
        Panel(
            build_specialist_table(pizzas),
            title="[bold green]Specialist Reports[/bold green]",
        )
    )
    root["footer"].update(
        Panel(
            build_footer(cycle_data, utilization_data, dao_config, pizzas, inbox_count, session_count),
            style="dim",
            border_style="dim",
        )
    )

    return root


# ---------------------------------------------------------------------------
# Agent chat support
# ---------------------------------------------------------------------------

def load_chat_history(dao_root: Path, since_ts: str = "2000-01-01T00:00:00") -> list:
    """Load chat history: both founder messages sent and agent responses received."""
    inbox_dir = dao_root / "inbox"
    if not inbox_dir.exists():
        return []

    chat_entries = []
    try:
        for msg_file in sorted(inbox_dir.glob("*.json")):
            try:
                with open(msg_file, "r") as f:
                    msg = json.load(f)
                    ts = msg.get("timestamp", "")

                    # Load founder's SENT messages
                    if msg.get("sender") == "founder" and msg.get("type") == "FOUNDER_MESSAGE" and ts > since_ts:
                        chat_entries.append({
                            "direction": "sent",
                            "timestamp": ts[:19],
                            "agent": msg.get("receiver", "?"),
                            "body": msg.get("body", "—"),
                        })

                    # Load agent RESPONSES to founder
                    elif msg.get("receiver") == "founder" and ts > since_ts:
                        chat_entries.append({
                            "direction": "received",
                            "timestamp": ts[:19],
                            "agent": msg.get("sender", "?"),
                            "body": msg.get("body", msg.get("message", "—")),
                        })
            except Exception:
                continue
    except Exception:
        pass

    return sorted(chat_entries, key=lambda x: x["timestamp"])[-8:]  # Last 8 messages


def _dispatch_message(raw_text: str, dao_root: Path) -> bool:
    """
    Parse and send a message to agents.

    Format: @<agent> <message>
    Special: @all <message> broadcasts to all agents.

    Returns True if sent successfully, False otherwise.
    """
    raw_text = raw_text.strip()
    if not raw_text.startswith("@"):
        return False

    parts = raw_text.split(None, 1)
    if len(parts) < 2:
        return False

    agent_name = parts[0][1:]  # Remove @
    message_body = parts[1]

    # Determine recipients
    if agent_name.lower() == "all":
        recipients = ["ceo", "cto", "cfo", "ciso", "coo", "cio", "cro", "legal"]
    else:
        recipients = [agent_name]

    inbox_dir = dao_root / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.utcnow().isoformat()
    success = True

    for recipient in recipients:
        try:
            msg_file = inbox_dir / f"{ts.replace(':', '-')}_founder_msg_{recipient}.json"
            payload = {
                "type": "FOUNDER_MESSAGE",
                "sender": "founder",
                "receiver": recipient,
                "body": message_body,
                "timestamp": ts,
            }
            with open(msg_file, "w") as f:
                json.dump(payload, f, indent=2)
        except Exception:
            success = False

    return success


def build_chat_panel(chat_log: list) -> Table:
    """
    Build a chat panel showing recent sent/received messages with the agents.

    chat_log: list of {"direction": "sent"|"received", "timestamp": str, "agent": str, "body": str}
    """
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("msg", style="dim white", width=100)

    if not chat_log:
        table.add_row("[dim]No messages. Type @<agent> <msg> to send.[/dim]")
        return table

    for entry in chat_log[-8:]:  # Show last 8 messages
        direction = entry.get("direction", "?")
        timestamp = entry.get("timestamp", "?")
        agent = entry.get("agent", "?")
        body = entry.get("body", "—")

        if direction == "sent":
            line = f"[cyan]{timestamp}[/cyan] → {agent}: {body[:80]}"
        else:
            line = f"[green]{timestamp}[/green] ← {agent}: {body[:80]}"

        table.add_row(line)

    return table


# ---------------------------------------------------------------------------
# System health computation
# ---------------------------------------------------------------------------

def compute_system_health(
    cycle_data: dict,
    utilization_data: dict,
    dao_config: dict,
    pizzas: list,
) -> tuple:
    """
    Derive a (label, style) health indicator from available data.

    Returns a tuple of (health_str, rich_style_str).
    Priority: CRITICAL > DEGRADED > HEALTHY > UNKNOWN.
    """
    issues = []

    # Budget pressure
    cap = dao_config.get("cost_policy", {}).get("daily_token_cap", 100000)
    tokens_used = (
        cycle_data
        .get("iron_triangle", {})
        .get("cost", {})
        .get("current", {})
        .get("tokens_used", 0)
    )
    if cap and tokens_used >= cap:
        issues.append("budget_cap_breached")
    elif cap and tokens_used >= cap * 0.75:
        issues.append("budget_soft_warn")

    # Agent utilization — any agent >= 95% is critical
    for agent in utilization_data.get("agents", []):
        if agent.get("utilization_pct", 0) >= 95:
            issues.append("agent_overloaded")
            break

    # Wait/work SLA
    w2w = utilization_data.get("wait_to_work_ratio", 0)
    hard_limit = utilization_data.get("wait_to_work_hard_limit", 0.20)
    if isinstance(w2w, (int, float)) and isinstance(hard_limit, (int, float)):
        if w2w > hard_limit:
            issues.append("w2w_sla_breach")

    if not cycle_data:
        return ("UNKNOWN", "dim yellow")

    if "budget_cap_breached" in issues or "agent_overloaded" in issues or "w2w_sla_breach" in issues:
        return ("CRITICAL", "bold red")

    if "budget_soft_warn" in issues:
        return ("DEGRADED", "yellow")

    return ("HEALTHY", "bold green")


# ---------------------------------------------------------------------------
# Main render loop
# ---------------------------------------------------------------------------

def run_dashboard(
    dao_root: Path,
    pizzaforge_dir: Path,
    refresh_seconds: int = 5,
) -> None:
    """
    Entry point for the live dashboard.  Called from main.py's `dashboard` command.

    Registers a SIGINT handler, performs an initial data load, then enters
    a Rich Live loop that reloads data every `refresh_seconds`.
    """
    dashboard_logger.info(f"Dashboard starting: dao_root={dao_root}, refresh={refresh_seconds}s")
    signal.signal(signal.SIGINT, lambda signum, frame: _stop_event.set())

    # Initial load so the first frame is populated
    try:
        cycle_data = load_current_cycle(dao_root)
        utilization_data = load_resource_utilization(dao_root)
        orchestrator_status = load_orchestrator_status(dao_root)
        dao_config = load_dao_config(dao_root)
        decisions = load_decisions(dao_root, limit=3)
        inbox_count = load_inbox_count(dao_root)
        alerts = load_alerts(dao_root, limit=3)
        session_count = load_session_count(dao_root)
        pizzas = load_all_pizzas(pizzaforge_dir)
        recipe = load_recipe(pizzaforge_dir)
        messages = load_recent_inbox_messages(dao_root, limit=5)
        task_board = load_task_board(dao_root)
        archive = load_pizza_archive(pizzaforge_dir)
    except Exception:
        cycle_data = {}
        utilization_data = {}
        orchestrator_status = {}
        dao_config = {}
        decisions = []
        inbox_count = 0
        alerts = []
        session_count = 0
        pizzas = []
        recipe = {}
        messages = []
        task_board = {}
        archive = {"delivered": [], "recycled": [], "trashed": []}

    initial_layout = build_layout(
        cycle_data, utilization_data, dao_config, pizzas, recipe,
        decisions, inbox_count, session_count, alerts, messages, task_board, archive, orchestrator_status,
    )

    with Live(initial_layout, refresh_per_second=0.2, screen=True) as live:
        while not _stop_event.is_set():
            try:
                # Load data
                cycle_data = load_current_cycle(dao_root)
                utilization_data = load_resource_utilization(dao_root)
                orchestrator_status = load_orchestrator_status(dao_root)
                dao_config = load_dao_config(dao_root)
                decisions = load_decisions(dao_root, limit=3)
                inbox_count = load_inbox_count(dao_root)
                alerts = load_alerts(dao_root, limit=3)
                session_count = load_session_count(dao_root)
                pizzas = load_all_pizzas(pizzaforge_dir)
                recipe = load_recipe(pizzaforge_dir)
                messages = load_recent_inbox_messages(dao_root, limit=5)
                task_board = load_task_board(dao_root)
                archive = load_pizza_archive(pizzaforge_dir)

                layout = build_layout(
                    cycle_data, utilization_data, dao_config, pizzas, recipe,
                    decisions, inbox_count, session_count, alerts, messages, task_board, archive, orchestrator_status,
                )
                live.update(layout)
            except Exception as e:
                dashboard_logger.error(f"Dashboard refresh failed: {e}", exc_info=True)
                # Continue with stale layout instead of silent failure

            time.sleep(refresh_seconds)

    dashboard_logger.info("Dashboard closed")
    console.print("[green]Dashboard closed.[/green]")
