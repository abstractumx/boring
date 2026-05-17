"""
Daemon manager — Auto-start PizzaForge chef watch on system boot.

Supports macOS (launchd) and Linux (systemd).
"""

import os
import sys
import subprocess
import plistlib
from pathlib import Path
from typing import Tuple


def get_python_exe() -> str:
    """Get the absolute path to the current Python interpreter."""
    return sys.executable


def get_chef_entry_point() -> str:
    """Get the absolute path to the chef CLI entry point."""
    # chef command is installed via setuptools entry_point
    # Find it in the current environment
    try:
        result = subprocess.run(["which", "chef"], capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        # Fallback: use python -m kitchen.main
        return f"{get_python_exe()} -m kitchen.main"


def get_plist_path() -> Path:
    """Get the macOS launchd plist path."""
    return Path.home() / "Library" / "LaunchAgents" / "com.pizzaforge.chef.plist"


def get_systemd_path() -> Path:
    """Get the systemd service file path."""
    return Path.home() / ".config" / "systemd" / "user" / "pizzaforge-chef.service"


def is_macos() -> bool:
    """Check if running on macOS."""
    return sys.platform == "darwin"


def is_linux() -> bool:
    """Check if running on Linux."""
    return sys.platform == "linux"


def install_macos() -> Tuple[bool, str]:
    """Install PizzaForge daemon on macOS via launchd."""
    plist_path = get_plist_path()
    chef_cmd = get_chef_entry_point()

    plist_data = {
        "Label": "com.pizzaforge.chef",
        "ProgramArguments": ["/bin/bash", "-c", f"{chef_cmd} watch"],
        "RunAtLoad": True,
        "KeepAlive": True,
        "StandardOutPath": str(Path.home() / ".pizzaforge" / "daemon.log"),
        "StandardErrorPath": str(Path.home() / ".pizzaforge" / "daemon-error.log"),
        "EnvironmentVariables": {
            "PATH": os.getenv("PATH", ""),
            "HOME": str(Path.home()),
        },
    }

    # Ensure log directory exists
    log_dir = Path.home() / ".pizzaforge"
    log_dir.mkdir(exist_ok=True)

    # Ensure LaunchAgents directory exists
    plist_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(plist_path, "wb") as f:
            plistlib.dump(plist_data, f)

        # Load the service
        subprocess.run(
            ["launchctl", "load", str(plist_path)],
            check=True,
            capture_output=True,
        )

        return True, f"✓ Daemon installed: {plist_path}"
    except subprocess.CalledProcessError as e:
        return False, f"✗ Failed to load launchd service: {e.stderr.decode()}"
    except Exception as e:
        return False, f"✗ Error: {e}"


def uninstall_macos() -> Tuple[bool, str]:
    """Uninstall PizzaForge daemon on macOS."""
    plist_path = get_plist_path()

    if not plist_path.exists():
        return False, f"✗ Plist not found: {plist_path}"

    try:
        subprocess.run(
            ["launchctl", "unload", str(plist_path)],
            check=True,
            capture_output=True,
        )
        plist_path.unlink()
        return True, f"✓ Daemon uninstalled"
    except subprocess.CalledProcessError as e:
        return False, f"✗ Failed to unload launchd service: {e.stderr.decode()}"
    except Exception as e:
        return False, f"✗ Error: {e}"


def status_macos() -> Tuple[bool, str]:
    """Check if PizzaForge daemon is running on macOS."""
    try:
        result = subprocess.run(
            ["launchctl", "list"],
            capture_output=True,
            text=True,
            check=True,
        )
        if "com.pizzaforge.chef" in result.stdout:
            return True, "✓ Daemon is loaded (running)"
        else:
            return False, "✗ Daemon is not loaded"
    except Exception as e:
        return False, f"✗ Error: {e}"


def install_linux() -> Tuple[bool, str]:
    """Install PizzaForge daemon on Linux via systemd."""
    service_path = get_systemd_path()
    chef_cmd = get_chef_entry_point()

    service_content = f"""[Unit]
Description=PizzaForge Chef Daemon
After=network.target

[Service]
Type=simple
ExecStart={chef_cmd} watch
Restart=always
RestartSec=10
StandardOutput=append:{Path.home() / ".pizzaforge" / "daemon.log"}
StandardError=append:{Path.home() / ".pizzaforge" / "daemon-error.log"}
Environment="PATH={os.getenv('PATH', '')}"
Environment="HOME={str(Path.home())}"

[Install]
WantedBy=default.target
"""

    # Ensure log directory exists
    log_dir = Path.home() / ".pizzaforge"
    log_dir.mkdir(exist_ok=True)

    # Ensure systemd user directory exists
    service_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(service_path, "w") as f:
            f.write(service_content)

        # Reload systemd and enable the service
        subprocess.run(
            ["systemctl", "--user", "daemon-reload"],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["systemctl", "--user", "enable", "pizzaforge-chef"],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["systemctl", "--user", "start", "pizzaforge-chef"],
            check=True,
            capture_output=True,
        )

        return True, f"✓ Daemon installed: {service_path}"
    except subprocess.CalledProcessError as e:
        return False, f"✗ Failed to install systemd service: {e.stderr.decode()}"
    except Exception as e:
        return False, f"✗ Error: {e}"


def uninstall_linux() -> Tuple[bool, str]:
    """Uninstall PizzaForge daemon on Linux."""
    service_path = get_systemd_path()

    if not service_path.exists():
        return False, f"✗ Service file not found: {service_path}"

    try:
        subprocess.run(
            ["systemctl", "--user", "stop", "pizzaforge-chef"],
            check=False,
            capture_output=True,
        )
        subprocess.run(
            ["systemctl", "--user", "disable", "pizzaforge-chef"],
            check=True,
            capture_output=True,
        )
        service_path.unlink()
        subprocess.run(
            ["systemctl", "--user", "daemon-reload"],
            check=True,
            capture_output=True,
        )
        return True, "✓ Daemon uninstalled"
    except subprocess.CalledProcessError as e:
        return False, f"✗ Failed to uninstall systemd service: {e.stderr.decode()}"
    except Exception as e:
        return False, f"✗ Error: {e}"


def status_linux() -> Tuple[bool, str]:
    """Check if PizzaForge daemon is running on Linux."""
    try:
        result = subprocess.run(
            ["systemctl", "--user", "is-active", "pizzaforge-chef"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return True, "✓ Daemon is running"
        else:
            return False, "✗ Daemon is not running"
    except Exception as e:
        return False, f"✗ Error: {e}"


def install() -> Tuple[bool, str]:
    """Install the daemon (auto-detect OS)."""
    if is_macos():
        return install_macos()
    elif is_linux():
        return install_linux()
    else:
        return False, "✗ Unsupported OS (requires macOS or Linux)"


def uninstall() -> Tuple[bool, str]:
    """Uninstall the daemon (auto-detect OS)."""
    if is_macos():
        return uninstall_macos()
    elif is_linux():
        return uninstall_linux()
    else:
        return False, "✗ Unsupported OS (requires macOS or Linux)"


def status() -> Tuple[bool, str]:
    """Check daemon status (auto-detect OS)."""
    if is_macos():
        return status_macos()
    elif is_linux():
        return status_linux()
    else:
        return False, "✗ Unsupported OS (requires macOS or Linux)"
