"""
Orchestrator Daemon — Auto-schedule the Orchestrator agent on macOS via launchd.

Commands:
  install    Create launchd plist and load it (runs scheduler.sh every 5 min)
  uninstall  Unload and delete the plist
  status     Show plist presence, launchctl state, last run, next run
  run-once   Invoke scheduler.sh directly without waiting for launchd

Usage:
  python3 .claude/orchestrator/daemon.py install
  python3 .claude/orchestrator/daemon.py status
  python3 .claude/orchestrator/daemon.py run-once
  python3 .claude/orchestrator/daemon.py uninstall
"""

import os
import sys
import subprocess
import plistlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Tuple


LABEL = "com.boringdao.orchestrator"
PLIST_NAME = f"{LABEL}.plist"
START_INTERVAL = 300  # 5 minutes

# Resolve repo root relative to this file's location (.claude/orchestrator/daemon.py)
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCHEDULER = REPO_ROOT / ".claude" / "orchestrator" / "scheduler.sh"
LOG_DIR = REPO_ROOT / ".claude" / "logs"
LOG_FILE = LOG_DIR / "orchestrator.log"
ERROR_LOG_FILE = LOG_DIR / "orchestrator.error.log"


def get_plist_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / PLIST_NAME


def _ensure_log_dir() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def install() -> Tuple[bool, str]:
    """Install the Orchestrator daemon via launchd on macOS."""
    if sys.platform != "darwin":
        return False, "install only supported on macOS (launchd)"

    plist_path = get_plist_path()
    _ensure_log_dir()

    # Load ANTHROPIC_API_KEY from .env if available
    env_vars = {
        "PATH": os.getenv("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": str(Path.home()),
    }

    # Try to load .env file
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        try:
            with open(env_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        env_vars[key.strip()] = value.strip().strip("'\"")
        except Exception as e:
            print(f"⚠️  Warning: could not read .env file: {e}")

    # Ensure ANTHROPIC_API_KEY is set
    if "ANTHROPIC_API_KEY" not in env_vars:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            env_vars["ANTHROPIC_API_KEY"] = api_key

    plist_data = {
        "Label": LABEL,
        "ProgramArguments": ["/bin/bash", str(SCHEDULER)],
        "StartInterval": START_INTERVAL,
        "RunAtLoad": True,
        "KeepAlive": True,
        "StandardOutPath": str(LOG_FILE),
        "StandardErrorPath": str(ERROR_LOG_FILE),
        "EnvironmentVariables": env_vars,
    }

    plist_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(plist_path, "wb") as f:
            plistlib.dump(plist_data, f)

        subprocess.run(
            ["launchctl", "load", str(plist_path)],
            check=True,
            capture_output=True,
        )
        return True, f"Daemon installed and loaded: {plist_path}"
    except subprocess.CalledProcessError as e:
        return False, f"Failed to load launchd service: {e.stderr.decode().strip()}"
    except Exception as e:
        return False, f"Error during install: {e}"


def uninstall() -> Tuple[bool, str]:
    """Unload and remove the Orchestrator launchd plist."""
    if sys.platform != "darwin":
        return False, "uninstall only supported on macOS (launchd)"

    plist_path = get_plist_path()

    if not plist_path.exists():
        return False, f"Plist not found: {plist_path}"

    try:
        subprocess.run(
            ["launchctl", "unload", str(plist_path)],
            check=True,
            capture_output=True,
        )
        plist_path.unlink()
        return True, "Daemon unloaded and plist removed"
    except subprocess.CalledProcessError as e:
        return False, f"Failed to unload launchd service: {e.stderr.decode().strip()}"
    except Exception as e:
        return False, f"Error during uninstall: {e}"


def _last_run_timestamp() -> str:
    """Read the last timestamp line written to the orchestrator log."""
    if not LOG_FILE.exists():
        return "no log file found"
    try:
        lines = LOG_FILE.read_text().splitlines()
        # Walk backwards to find the last non-empty line
        for line in reversed(lines):
            if line.strip():
                return line.strip()
        return "log file is empty"
    except Exception as e:
        return f"could not read log: {e}"


def _next_run_estimate() -> str:
    """Estimate the next run time based on START_INTERVAL from now."""
    nxt = datetime.now() + timedelta(seconds=START_INTERVAL)
    return nxt.strftime("%Y-%m-%d %H:%M:%S local")


def status() -> Tuple[bool, str]:
    """Show plist presence, launchctl state, last run, and next scheduled run."""
    if sys.platform != "darwin":
        return False, "status only supported on macOS (launchd)"

    plist_path = get_plist_path()
    plist_exists = plist_path.exists()

    loaded = False
    try:
        result = subprocess.run(
            ["launchctl", "list"],
            capture_output=True,
            text=True,
            check=True,
        )
        loaded = LABEL in result.stdout
    except Exception:
        pass

    last_run = _last_run_timestamp()
    next_run = _next_run_estimate() if loaded else "n/a (daemon not loaded)"

    lines = [
        f"Plist path  : {plist_path}",
        f"Plist exists: {plist_exists}",
        f"launchd loaded: {loaded}",
        f"Last run    : {last_run}",
        f"Next run    : {next_run}",
    ]
    return loaded, "\n".join(lines)


def run_once() -> Tuple[bool, str]:
    """Invoke scheduler.sh directly without launchd."""
    _ensure_log_dir()

    if not SCHEDULER.exists():
        return False, f"scheduler.sh not found: {SCHEDULER}"

    try:
        result = subprocess.run(
            ["/bin/bash", str(SCHEDULER)],
            capture_output=True,
            text=True,
        )
        output = result.stdout.strip() or "(no stdout)"
        errors = result.stderr.strip()
        success = result.returncode == 0
        summary = f"Exit code: {result.returncode}\n{output}"
        if errors:
            summary += f"\nstderr: {errors}"
        return success, summary
    except Exception as e:
        return False, f"Error running scheduler.sh: {e}"


def main() -> None:
    commands = {
        "install": install,
        "uninstall": uninstall,
        "status": status,
        "run-once": run_once,
    }

    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print(f"Usage: python3 {sys.argv[0]} [{' | '.join(commands)}]")
        sys.exit(1)

    cmd = sys.argv[1]
    ok, message = commands[cmd]()
    print(message)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
