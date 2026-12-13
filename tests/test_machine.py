"""Machine profile: parallel-work limits from CPU/RAM. No real sysctl/vm_stat calls."""

import machine

M2_MAX = {"chip": "Apple M2 Max", "os": "Darwin", "cores_logical": 12, "cores_perf": 8, "cores_eff": 4,
          "ram_total_gb": 32.0}
IDLE = {"load_1m": 1.0, "cpu_pct": 8.3, "ram_available_gb": 24.0, "ram_used_pct": 25.0}


def test_idle_m2_max_gets_six_dev_loops_and_full_council():
    lim = machine.limits(M2_MAX, IDLE)
    assert (lim["dev_loops_max"], lim["dev_loops_now"]) == (6, 6)   # min(8-2 P-cores, (32-8)/1.5 = 16)
    assert (lim["agents_max"], lim["agents_now"]) == (8, 8)
    assert lim["state"] == "ok"


def test_busy_cpu_drops_dev_loops_to_one_but_never_zero():
    busy = {**IDLE, "load_1m": 14.0, "cpu_pct": 100.0}
    lim = machine.limits(M2_MAX, busy)
    assert lim["dev_loops_now"] == 1
    assert lim["dev_loops_max"] == 6
    assert lim["state"] == "critical"


def test_low_ram_halves_parallel_agents_and_flags_pressure():
    low = {**IDLE, "ram_available_gb": 1.5, "ram_used_pct": 95.3}
    lim = machine.limits(M2_MAX, low)
    assert lim["agents_now"] == 4
    assert lim["dev_loops_now"] == 1
    assert lim["state"] == "critical"


def test_ram_bound_machine_is_limited_by_ram_not_cores():
    small = {**M2_MAX, "cores_perf": 8, "ram_total_gb": 12.0}       # (12-8)/1.5 = 2
    assert machine.limits(small, {**IDLE, "ram_available_gb": 10.0})["dev_loops_max"] == 2


def test_config_overrides_defaults_and_ignores_unknown_keys():
    cfg = {"machine": {"reserve_cores": 4, "max_parallel_agents": 3, "bogus": 99, "ram_per_dev_gb": "x"}}
    lim = machine.limits(M2_MAX, IDLE, cfg)
    assert lim["dev_loops_max"] == 4                                 # 8 - 4
    assert lim["agents_now"] == 3
    assert "bogus" not in lim["settings"] and lim["settings"]["ram_per_dev_gb"] == 1.5


def test_parse_vm_stat_counts_reclaimable_pages():
    text = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                                    10000.
Pages active:                                 700000.
Pages inactive:                               20000.
Pages speculative:                               500.
Pages wired down:                             200000.
Pages purgeable:                                1500.
"""
    assert machine.parse_vm_stat(text) == (10000 + 20000 + 500 + 1500) * 16384
    assert machine.parse_vm_stat("garbage") is None


def test_parse_meminfo():
    text = "MemTotal:       16384000 kB\nMemFree:          100000 kB\nMemAvailable:    8192000 kB\n"
    assert machine.parse_meminfo(text) == {"total": 16384000 * 1024, "available": 8192000 * 1024}
