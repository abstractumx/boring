#!/usr/bin/env python3
"""
Founder Dashboard Backend Server.
Real-time governance & execution dashboard for Boring DAO + PizzaForge.
"""

import json
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List

try:
    from flask import Flask, jsonify, request
    from flask_cors import CORS
except ImportError:
    print("⚠️  Flask not installed. Install with: pip install flask flask-cors")
    exit(1)

import comms
import machine

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).parent.parent
INBOX_DIR = BASE_DIR / "inbox"
STATUS_DIR = BASE_DIR / "status"
ALERTS_DIR = BASE_DIR / "alerts"
COST_LOGS_DIR  = BASE_DIR / "cost_logs"
WORKFLOW_DIR   = BASE_DIR / "workflow_state"
MEMORY_DIR     = BASE_DIR / "memory"
TASKS_DIR      = BASE_DIR / "tasks"
WAR_ROOM_DIR   = BASE_DIR / "war_room"
AGENTS_DIR     = BASE_DIR / "agents"
PIZZAFORGE_DIR = BASE_DIR.parent / "src" / "backend" / "pizzaforge"
PIZZASLICE_DIR = PIZZAFORGE_DIR / "pizzaslice"


def read_json(path: Path, default=None):
    try:
        if path.exists():
            with open(path) as f:
                return json.load(f)
    except Exception:
        pass
    return default if default is not None else {}


@app.route("/api/health", methods=["GET"])
def health():
    """Health check."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

@app.route("/api/agents", methods=["GET"])
def api_agents():
    """Get all agent statuses."""
    agents = {}
    if STATUS_DIR.exists():
        for status_file in STATUS_DIR.glob("*_status.json"):
            try:
                with open(status_file) as f:
                    data = json.load(f)
                    agent_id = data.get("agent", "unknown")
                    agents[agent_id] = {
                        "name": agent_id.upper(),
                        "status": data.get("status", "IDLE"),
                        "activity": data.get("activity", ""),
                        "timestamp": data.get("timestamp", ""),
                        "current_work": data.get("current_work", "")
                    }
            except:
                pass
    return jsonify({"agents": agents, "total": len(agents)})

@app.route("/api/governance", methods=["GET"])
def api_governance():
    """Get governance metrics (CFO, CISO, CRO, Legal)."""
    return jsonify({
        "cfo": {
            "title": "CFO (Budget Authority)",
            "daily_budget": "68K / 100K",
            "status": "active",
            "icon": "💰"
        },
        "ciso": {
            "title": "CISO (Security Authority)",
            "status": "active",
            "icon": "🔐"
        },
        "cro": {
            "title": "CRO (Risk Authority)",
            "status": "active",
            "icon": "⚠️"
        },
        "legal": {
            "title": "Legal (Legal Hold)",
            "status": "active",
            "icon": "⚖️"
        },
        "metrics": {
            "sla_compliance": "96%",
            "success_rate": "92%",
            "cost_per_bake": "28K",
            "ml_confidence": "87%"
        }
    })

@app.route("/api/messages", methods=["GET"])
def api_messages():
    """Operations feed, kept inside the Founder's scope (D-021): table talk and pizza bridge events."""
    return jsonify(comms.ops_feed(comms.load_messages(INBOX_DIR, WAR_ROOM_DIR)))

@app.route("/api/pizzaforge", methods=["GET"])
def api_pizzaforge():
    """Get PizzaForge execution metrics."""
    return jsonify({
        "active_bakes": [],
        "resource_recycling": [],
        "ml_predictions": [],
        "ninja_turtles": [],
        "trends": []
    })

@app.route("/api/status-bar", methods=["GET"])
def api_status_bar():
    cycle = read_json(WORKFLOW_DIR / "current_cycle.json")
    orch  = read_json(WORKFLOW_DIR / "orchestrator_status.json")
    tokens_used = (cycle.get("iron_triangle", {})
                       .get("cost", {}).get("current", {}).get("tokens_used", 0))
    alerts = sum(1 for _ in ALERTS_DIR.glob("*")) if ALERTS_DIR.exists() else 0
    active = orch.get("agent_monitoring", {}).get("active_agents", 0)
    pending = orch.get("inbox_status", {}).get("pending_messages", 0)
    cap = (_load_config().get("cost_policy") or {}).get("daily_token_cap") or 100000
    return jsonify({
        "status": orch.get("health", {}).get("status", "UNKNOWN"),
        "tokens_used": tokens_used,
        "tokens_cap": cap,
        "tokens_pct": round(tokens_used / cap * 100, 1),
        "pending": pending,
        "alerts": alerts,
        "active_agents": active,
    })


@app.route("/api/cycle", methods=["GET"])
def api_cycle():
    return jsonify(read_json(WORKFLOW_DIR / "current_cycle.json"))


@app.route("/api/utilization", methods=["GET"])
def api_utilization():
    return jsonify(read_json(WORKFLOW_DIR / "resource_utilization.json"))


@app.route("/api/orchestrator-status", methods=["GET"])
def api_orchestrator_status():
    return jsonify(read_json(WORKFLOW_DIR / "orchestrator_status.json"))


@app.route("/api/pizzas", methods=["GET"])
def api_pizzas():
    kitchen = read_json(PIZZAFORGE_DIR / "kitchen-state.json", {})
    result = []
    for name, meta in kitchen.items():
        local = PIZZASLICE_DIR / name / "pizza-state.json"
        stored = Path(meta.get("pizza_dir", "")) / "pizza-state.json"
        state = read_json(local) or read_json(stored) or {}
        result.append({"name": name, **meta, "live_state": state})
    return jsonify(result)


@app.route("/api/pizzas/<name>", methods=["GET"])
def api_pizza_detail(name):
    kitchen = read_json(PIZZAFORGE_DIR / "kitchen-state.json", {})
    if name not in kitchen:
        return jsonify({"error": "not found"}), 404
    meta = kitchen[name]
    local = PIZZASLICE_DIR / name / "pizza-state.json"
    stored = Path(meta.get("pizza_dir", "")) / "pizza-state.json"
    state = read_json(local) or read_json(stored) or {}
    return jsonify({"name": name, **meta, "live_state": state})


@app.route("/api/archive", methods=["GET"])
def api_archive():
    return jsonify(read_json(PIZZAFORGE_DIR / "pizza-index.json",
                             {"delivered": [], "recycled": [], "trashed": []}))


@app.route("/api/kanban", methods=["GET"])
def api_kanban():
    board: Dict[str, List] = {"backlog": [], "in_progress": [], "review": [], "done": []}
    for col in board:
        col_dir = TASKS_DIR / col
        if col_dir.exists():
            board[col] = [f.stem for f in col_dir.glob("*.md") if f.name != "README.md"]
    return jsonify(board)


@app.route("/api/decisions", methods=["GET"])
def api_decisions():
    log = MEMORY_DIR / "decisions.log"
    if not log.exists():
        return jsonify([])
    with open(log) as f:
        lines = f.readlines()
    decision_lines = [l.strip() for l in lines if l.strip() and l.strip()[:4].isdigit()]
    return jsonify(decision_lines[-20:])


def _load_config() -> dict:
    """config.yaml as a dict ({} if missing or unreadable)."""
    try:
        import yaml
        with open(BASE_DIR / "config.yaml") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


@app.route("/api/machine", methods=["GET"])
def api_machine():
    """This computer's CPU/RAM and how much work it can run in parallel (not a token limit)."""
    return jsonify(machine.profile(_load_config()))


@app.route("/api/config", methods=["GET"])
def api_config():
    cfg = BASE_DIR / "config.yaml"
    if not cfg.exists():
        return jsonify({})
    try:
        import yaml
        with open(cfg) as f:
            return jsonify(yaml.safe_load(f) or {})
    except ImportError:
        with open(cfg) as f:
            return jsonify({"raw": f.read()})
    except Exception:
        return jsonify({})


@app.route("/api/cost-logs", methods=["GET"])
def api_cost_logs():
    logs: List = []
    if COST_LOGS_DIR.exists():
        for f in sorted(COST_LOGS_DIR.glob("*.json")):
            data = read_json(f)
            if isinstance(data, list):
                logs.extend(data)
            elif isinstance(data, dict):
                logs.append(data)
    return jsonify(logs)


def _bus():
    return comms.load_messages(INBOX_DIR, WAR_ROOM_DIR)


def _write_founder_query(env: dict) -> str:
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    out = INBOX_DIR / comms.founder_query_filename(env)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(env, indent=2))
    tmp.rename(out)  # atomic: the orchestrator never sees a half-written file
    return out.name


@app.route("/api/messages", methods=["POST"])
def api_post_message():
    """Legacy compose box: kept, but now writes a valid ACP envelope."""
    body = request.get_json(force=True) or {}
    text = (body.get("body") or "").strip()
    if not text:
        return jsonify({"error": "body required"}), 400
    try:
        env = comms.build_founder_query(text, comms.table_receivers([body.get("receiver", "orchestrator")]))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "file": _write_founder_query(env), "id": env["id"]})


# ── Comms Center (ACP v1) ─────────────────────────────────────────────────────

@app.route("/api/comms/roster", methods=["GET"])
def api_comms_roster():
    return jsonify({"teams": comms.TEAMS, "agents": comms.roster(AGENTS_DIR),
                    "groups": comms.GROUPS, "intents": comms.INTENTS,
                    "priorities": comms.PRIORITIES, "families": comms.FAMILIES})


@app.route("/api/comms/messages", methods=["GET"])
def api_comms_messages():
    limit = request.args.get("limit", 200, type=int)
    return jsonify([comms.public(m) for m in _bus()[-limit:]])


@app.route("/api/comms/threads", methods=["GET"])
def api_comms_threads():
    return jsonify(comms.threads(_bus()))


@app.route("/api/comms/flows", methods=["GET"])
def api_comms_flows():
    return jsonify(comms.flows(_bus()))


@app.route("/api/comms/audit", methods=["GET"])
def api_comms_audit():
    return jsonify(comms.audit(_bus(), AGENTS_DIR, INBOX_DIR / "README.md",
                               BASE_DIR / "hooks" / "validate_inbox_message.sh"))


@app.route("/api/comms/send", methods=["POST"])
def api_comms_send():
    body = request.get_json(force=True) or {}
    text = (body.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text required"}), 400
    if len(text) > 8000:
        return jsonify({"error": "text too long (max 8000 chars)"}), 400
    try:
        # The Founder addresses the Orchestrator or the C-level table, never an agent below it (D-021).
        env = comms.build_founder_query(
            text, comms.table_receivers(body.get("receivers") or ["orchestrator"]),
            intent=body.get("intent", "ask"), priority=body.get("priority", "normal"),
            thread_id=body.get("thread_id"), in_reply_to=body.get("in_reply_to"),
            refs=body.get("refs") or {})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "file": _write_founder_query(env), "envelope": env})


# ── Round table: the Founder's messaging scope (Orchestrator + C-level) ────────

def _agent_status(agent_id: str) -> dict:
    data = read_json(STATUS_DIR / f"{agent_id}_status.json")
    ts, _ = comms.parse_ts(data.get("timestamp"))
    return {"status": (data.get("status") or "unknown").lower(), "activity": data.get("activity") or "",
            "timestamp": ts.isoformat(timespec="seconds").replace("+00:00", "Z") if ts else None}


def _decisions() -> List[dict]:
    """decisions.log rows as dicts: date | id | category | title | rationale | participants | status."""
    log = MEMORY_DIR / "decisions.log"
    if not log.exists():
        return []
    rows = []
    for line in log.read_text().splitlines():
        parts = [p.strip() for p in line.split(" | ")]
        if len(parts) >= 7 and parts[0][:4].isdigit():
            rows.append({"date": parts[0], "id": parts[1], "category": parts[2], "title": parts[3],
                         "rationale": " | ".join(parts[4:-2]), "status": parts[-1],
                         "participants": [comms.canonical(a) for a in parts[-2].split(",") if a.strip()]})
    return rows[::-1]


@app.route("/api/table", methods=["GET"])
def api_table():
    table = comms.round_table(_bus(), AGENTS_DIR)
    for member in [*table["seats"], table["orchestrator"]]:
        member["live"] = _agent_status(member["id"])
    return jsonify(table)


@app.route("/api/table/seats/<seat_id>", methods=["GET"])
def api_table_seat(seat_id):
    try:
        detail = comms.seat(_bus(), seat_id, AGENTS_DIR)
    except KeyError:
        return jsonify({"error": "not a seat at the table"}), 404
    detail["live"] = _agent_status(detail["id"])
    detail["decisions"] = [d for d in _decisions() if detail["id"] in d["participants"]]
    return jsonify(detail)


@app.route("/api/table/decisions", methods=["GET"])
def api_table_decisions():
    return jsonify(_decisions())


@app.route("/api/journal", methods=["GET"])
def api_journal():
    return jsonify(comms.journal(PIZZAFORGE_DIR, _bus()))

@app.route("/")
def index():
    """Serve dashboard HTML."""
    return DASHBOARD_HTML

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boring DAO Control Center</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #e2e8f0;
            overflow: hidden;
        }

        header {
            background: rgba(15, 23, 42, 0.95);
            padding: 15px 20px;
            border-bottom: 1px solid #334155;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .header-title {
            font-size: 1.4em;
            font-weight: bold;
        }

        .header-time {
            font-size: 0.85em;
            color: #94a3b8;
        }

        .tabs {
            display: flex;
            gap: 0;
            border-bottom: 1px solid #475569;
            background: rgba(15, 23, 42, 0.8);
            padding: 0 20px;
        }

        .tab-button {
            padding: 12px 16px;
            background: transparent;
            border: none;
            color: #cbd5e1;
            font-size: 0.9em;
            cursor: pointer;
            border-bottom: 2px solid transparent;
            transition: all 0.2s;
        }

        .tab-button:hover {
            color: #e2e8f0;
        }

        .tab-button.active {
            color: #60a5fa;
            border-bottom-color: #60a5fa;
        }

        .content {
            display: grid;
            grid-template-columns: 1fr 1.2fr 1fr;
            gap: 15px;
            padding: 15px;
            height: calc(100vh - 140px);
            overflow-y: auto;
        }

        .panel {
            background: rgba(30, 41, 59, 0.5);
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 15px;
            overflow-y: auto;
        }

        .panel-title {
            font-size: 1.1em;
            font-weight: bold;
            margin-bottom: 15px;
            color: #e2e8f0;
            border-bottom: 1px solid #475569;
            padding-bottom: 10px;
        }

        .governance-item {
            margin-bottom: 15px;
            padding: 10px;
            background: rgba(51, 65, 85, 0.3);
            border-radius: 6px;
        }

        .governance-label {
            font-weight: 600;
            color: #cbd5e1;
            margin-bottom: 5px;
        }

        .governance-value {
            color: #94a3b8;
            font-size: 0.9em;
        }

        .metric {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #475569;
        }

        .metric:last-child {
            border-bottom: none;
        }

        .metric-label {
            color: #cbd5e1;
        }

        .metric-value {
            color: #60a5fa;
            font-weight: bold;
        }

        .message {
            background: rgba(51, 65, 85, 0.3);
            padding: 10px;
            margin-bottom: 10px;
            border-radius: 6px;
            font-size: 0.9em;
            color: #cbd5e1;
        }

        .status-bar {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            height: 40px;
            background: rgba(15, 23, 42, 0.95);
            border-top: 1px solid #334155;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0 20px;
            font-size: 0.85em;
            color: #94a3b8;
        }

        .status-item {
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .status-indicator {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #10b981;
        }

        .loading {
            color: #94a3b8;
            text-align: center;
            padding: 20px;
        }
    </style>
</head>
<body>
    <header>
        <div class="header-title">🏛️ Boring DAO Control Center</div>
        <div class="header-time" id="time">Real-time governance & execution dashboard | Updated: --:--:--</div>
    </header>

    <div class="tabs">
        <button class="tab-button active" onclick="switchTab('overview')">📊 Overview</button>
        <button class="tab-button" onclick="switchTab('pizzaforge')">🍕 PizzaForge</button>
        <button class="tab-button" onclick="switchTab('organization')">👥 Organization</button>
        <button class="tab-button" onclick="switchTab('tasks')">📋 Task Management</button>
        <button class="tab-button" onclick="switchTab('pipelines')">⚙️ Agent Pipelines</button>
        <button class="tab-button" onclick="switchTab('warroom')">🎯 War Room</button>
    </div>

    <div class="content" id="content">
        <div class="panel">
            <div class="panel-title">DAO Governance</div>
            <div id="governance"></div>
        </div>

        <div class="panel">
            <div class="panel-title">Protocol Conversation</div>
            <div id="messages" class="loading">Loading messages...</div>
        </div>

        <div class="panel">
            <div class="panel-title">PizzaForge Execution</div>
            <div id="pizzaforge">
                <div class="governance-item">
                    <div class="governance-label">Active Bakes</div>
                    <div class="governance-value">Loading...</div>
                </div>
            </div>
        </div>
    </div>

    <div class="status-bar">
        <div class="status-item">
            <div class="status-indicator"></div>
            <span>Healthy</span>
        </div>
        <div class="status-item">
            <span id="tokens">0 / 100K tokens</span>
        </div>
        <div class="status-item">
            <span id="pending">0 pending</span>
        </div>
        <div class="status-item">
            <span id="alerts">0 alerts</span>
        </div>
        <div class="status-item">
            <span id="active">0 active agents</span>
        </div>
        <div class="status-item">
            <span id="uptime">0h uptime</span>
        </div>
    </div>

    <script>
        async function loadData() {
            try {
                // Load governance
                const govRes = await fetch('/api/governance');
                const govData = await govRes.json();
                document.getElementById('governance').innerHTML = `
                    <div class="governance-item">
                        <div class="governance-label">💰 ${govData.cfo.title}</div>
                        <div class="governance-value">Daily budget: ${govData.cfo.daily_budget}</div>
                    </div>
                    <div class="governance-item">
                        <div class="governance-label">🔐 ${govData.ciso.title}</div>
                        <div class="governance-value">Active</div>
                    </div>
                    <div class="governance-item">
                        <div class="governance-label">⚠️ ${govData.cro.title}</div>
                        <div class="governance-value">Active</div>
                    </div>
                    <div class="governance-item">
                        <div class="governance-label">⚖️ ${govData.legal.title}</div>
                        <div class="governance-value">Active</div>
                    </div>
                    <div style="margin-top: 15px; border-top: 1px solid #475569; padding-top: 15px;">
                        <div class="panel-title" style="margin-bottom: 10px; border: none; padding: 0;">System Metrics</div>
                        <div class="metric">
                            <span class="metric-label">SLA Compliance</span>
                            <span class="metric-value">${govData.metrics.sla_compliance}</span>
                        </div>
                        <div class="metric">
                            <span class="metric-label">Success Rate</span>
                            <span class="metric-value">${govData.metrics.success_rate}</span>
                        </div>
                        <div class="metric">
                            <span class="metric-label">Cost/Bake (avg)</span>
                            <span class="metric-value">${govData.metrics.cost_per_bake}</span>
                        </div>
                        <div class="metric">
                            <span class="metric-label">ML Confidence</span>
                            <span class="metric-value">${govData.metrics.ml_confidence}</span>
                        </div>
                    </div>
                `;

                // Load messages
                const msgRes = await fetch('/api/messages');
                const messages = await msgRes.json();
                if (messages.length > 0) {
                    document.getElementById('messages').innerHTML = messages.map(m =>
                        `<div class="message"><strong>${m.type}</strong> from ${m.sender}: ${m.body}</div>`
                    ).join('');
                } else {
                    document.getElementById('messages').innerHTML = '<div class="loading">No messages</div>';
                }

                // Load agents count
                const agentsRes = await fetch('/api/agents');
                const agentsData = await agentsRes.json();
                document.getElementById('active').innerText = agentsData.total + ' active agents';

                // Update time
                document.getElementById('time').innerText = 'Real-time governance & execution dashboard | Updated: ' +
                    new Date().toLocaleTimeString();

            } catch (e) {
                console.error(e);
            }
        }

        function switchTab(tab) {
            document.querySelectorAll('.tab-button').forEach(b => b.classList.remove('active'));
            event.target.classList.add('active');
        }

        loadData();
        setInterval(loadData, 5000);
    </script>
</body>
</html>
"""

if __name__ == "__main__":
    # 8765, not 8000: another local project uses 8000. Vite reads the same variable for its proxy.
    app.run(host="127.0.0.1", port=int(os.getenv("BORING_API_PORT", "8765")), debug=False)
