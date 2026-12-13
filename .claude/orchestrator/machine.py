"""Machine profile: what this computer can run in parallel.

Tokens are a spending limit (config.yaml -> cost_policy) and do not depend on local hardware:
models run on Anthropic's servers. What the local CPU and RAM do limit is how much work runs at
the same time: agent calls in parallel and PizzaForge dev loops (write code, run tests).

stdlib only (no psutil). macOS via sysctl / vm_stat, Linux via /proc, generic fallback otherwise.
"""

from __future__ import annotations

import math
import os
import platform
import re
import subprocess
from functools import lru_cache
from typing import Optional

GB = 1024 ** 3

# Tunables; override any of them in config.yaml -> machine:
DEFAULTS = {
    "reserve_cores": 2,          # P-cores kept free for macOS, editor, browser
    "reserve_ram_gb": 8,         # RAM kept free for the same
    "ram_per_dev_gb": 1.5,       # one dev loop: model client + git + test run in a worktree
    "max_parallel_agents": 8,    # council fan-out; agent calls wait on the network, not the CPU
    "reserve_ram_live_gb": 2,    # below this much available RAM, halve parallel agents
}
BUSY_PCT = 85
CRITICAL_PCT = 95


def _sysctl(name: str) -> Optional[str]:
    try:
        out = subprocess.run(["sysctl", "-n", name], capture_output=True, text=True, timeout=2)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _int(v: Optional[str]) -> Optional[int]:
    try:
        return int(v) if v is not None else None
    except ValueError:
        return None


def parse_vm_stat(text: str) -> Optional[int]:
    """Available bytes from `vm_stat` output: free + inactive + speculative + purgeable pages."""
    m = re.search(r"page size of (\d+) bytes", text)
    if not m:
        return None
    page = int(m.group(1))
    pages = {k.lower(): int(v) for k, v in re.findall(r"^Pages ([\w ]+?):\s+(\d+)\.", text, re.M)}
    avail = sum(pages.get(k, 0) for k in ("free", "inactive", "speculative", "purgeable"))
    return avail * page


def parse_meminfo(text: str) -> dict:
    """Total and available bytes from /proc/meminfo."""
    kb = {k: int(v) for k, v in re.findall(r"^(\w+):\s+(\d+) kB", text, re.M)}
    return {"total": kb.get("MemTotal", 0) * 1024, "available": kb.get("MemAvailable", kb.get("MemFree", 0)) * 1024}


@lru_cache(maxsize=1)
def specs() -> dict:
    """Static hardware facts, read once per process."""
    logical = os.cpu_count() or 1
    chip, perf, eff, ram = platform.processor() or platform.machine(), None, None, None
    if platform.system() == "Darwin":
        chip = _sysctl("machdep.cpu.brand_string") or chip
        logical = _int(_sysctl("hw.ncpu")) or logical
        perf = _int(_sysctl("hw.perflevel0.physicalcpu"))
        eff = _int(_sysctl("hw.perflevel1.physicalcpu"))
        ram = _int(_sysctl("hw.memsize"))
    elif os.path.exists("/proc/meminfo"):
        ram = parse_meminfo(open("/proc/meminfo").read())["total"]
        try:
            m = re.search(r"^model name\s*:\s*(.+)$", open("/proc/cpuinfo").read(), re.M)
            chip = m.group(1).strip() if m else chip
        except OSError:
            pass
    return {
        "chip": chip,
        "os": f"{platform.system()} {platform.release()}",
        "cores_logical": logical,
        "cores_perf": perf or logical,     # no P/E split reported -> treat every core as a P-core
        "cores_eff": eff or 0,
        "ram_total_gb": round((ram or 0) / GB, 1),
    }


def usage() -> dict:
    """Live load: 1-minute load average and available RAM."""
    sp = specs()
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    avail = None
    if platform.system() == "Darwin":
        try:
            avail = parse_vm_stat(subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=2).stdout)
        except (OSError, subprocess.SubprocessError):
            avail = None
    elif os.path.exists("/proc/meminfo"):
        avail = parse_meminfo(open("/proc/meminfo").read())["available"]
    total = sp["ram_total_gb"]
    avail_gb = round(avail / GB, 1) if avail is not None else total
    return {
        "load_1m": round(load1, 2),
        "cpu_pct": round(min(100.0, load1 / max(1, sp["cores_logical"]) * 100), 1),
        "ram_available_gb": avail_gb,
        "ram_used_pct": round(max(0.0, (1 - avail_gb / total) * 100), 1) if total else 0.0,
    }


def settings(cfg: Optional[dict]) -> dict:
    """DEFAULTS overridden by config.yaml -> machine (unknown keys ignored)."""
    out = dict(DEFAULTS)
    for k, v in ((cfg or {}).get("machine") or {}).items():
        if k in out and isinstance(v, (int, float)):
            out[k] = v
    return out


def limits(sp: dict, us: dict, cfg: Optional[dict] = None) -> dict:
    """How much work to run in parallel, from hardware (max) and current load (now). Pure function."""
    s = settings(cfg)
    by_cores = sp["cores_perf"] - s["reserve_cores"]
    by_ram = math.floor((sp["ram_total_gb"] - s["reserve_ram_gb"]) / s["ram_per_dev_gb"])
    dev_max = max(1, min(by_cores, by_ram))

    free_cores = math.floor(sp["cores_logical"] - us["load_1m"])
    free_ram = math.floor((us["ram_available_gb"] - s["reserve_ram_live_gb"]) / s["ram_per_dev_gb"])
    dev_now = max(1, min(dev_max, free_cores, free_ram))

    agents_max = max(1, int(s["max_parallel_agents"]))
    agents_now = agents_max if us["ram_available_gb"] >= s["reserve_ram_live_gb"] else max(1, agents_max // 2)

    worst = max(us["cpu_pct"], us["ram_used_pct"])
    state = "critical" if worst >= CRITICAL_PCT else "busy" if worst >= BUSY_PCT else "ok"
    return {"dev_loops_max": dev_max, "dev_loops_now": dev_now,
            "agents_max": agents_max, "agents_now": agents_now, "state": state, "settings": s}


def profile(cfg: Optional[dict] = None) -> dict:
    sp, us = specs(), usage()
    return {"specs": sp, "usage": us, "limits": limits(sp, us, cfg)}
