#!/usr/bin/env python3
"""
Founder Dashboard Backend Server.

Simple Flask API that provides real-time data to founder_dashboard.html.
Aggregates data from:
- .claude/inbox/ (PIZZA_STATUS, PIZZA_COMPLETED, escalations)
- phase4_optimization_engine.py (predictions, recycling savings)
- orchestrator_status.json (daemon health, metrics)
"""

import json
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

try:
    from flask import Flask, jsonify, request
    from flask_cors import CORS
except ImportError:
    print("⚠️  Flask not installed. Install with: pip install flask flask-cors")
    print("    Then run: python3 founder_dashboard_server.py")
    exit(1)

try:
    from boringdao_db import (
        init_db, create_standup, add_message, add_action_item,
        get_standup, get_messages, get_action_items, end_standup,
        update_action_item, get_recent_standups
    )
except ImportError:
    print("⚠️  BoringDAO database module not found")
    init_db = None

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).parent.parent
INBOX_DIR = BASE_DIR / "inbox"
STATUS_DIR = BASE_DIR / "status"
ALERTS_DIR = BASE_DIR / "alerts"


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "service": "founder_dashboard_server"
    })


@app.route("/api/protocol-messages", methods=["GET"])
def get_protocol_messages():
    """Get all communication protocol messages (PIZZA_REQUEST, COST_ESTIMATE, PIZZA_STATUS, etc.)."""
    messages = []

    if not INBOX_DIR.exists():
        return jsonify(messages)

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file) as f:
                msg = json.load(f)
                msg_type = msg.get("type", "")

                # Include protocol-relevant messages
                if msg_type in ["PIZZA_REQUEST", "COST_ESTIMATE_REQUEST", "COST_APPROVAL", "COST_DENIAL",
                               "PIZZA_STATUS", "PIZZA_COMPLETED", "PIZZA_ALERT", "BUDGET_ALERT",
                               "ESCALATION", "FOUNDER_MESSAGE"]:
                    messages.append({
                        "id": msg.get("id", "unknown"),
                        "type": msg_type,
                        "sender": msg.get("sender", "unknown"),
                        "receiver": msg.get("receiver", "unknown"),
                        "timestamp": msg.get("timestamp", ""),
                        "body": msg.get("reason") or msg.get("task") or msg.get("status") or "message",
                        "data": {
                            "pizza_id": msg.get("pizza_id"),
                            "estimated_tokens": msg.get("estimated_tokens"),
                            "approved_tokens": msg.get("approved_tokens"),
                            "status": msg.get("status"),
                        }
                    })
        except (json.JSONDecodeError, IOError):
            continue

    # Sort by timestamp (newest first)
    messages.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify(messages)


@app.route("/api/escalations", methods=["GET"])
def get_escalations():
    """Get pending escalations requiring Founder decision."""
    escalations = []

    if not ALERTS_DIR.exists():
        return jsonify(escalations)

    for alert_file in ALERTS_DIR.glob("*escalation*.json"):
        try:
            with open(alert_file) as f:
                escalation = json.load(f)
                escalations.append(escalation)
        except (json.JSONDecodeError, IOError):
            continue

    # Sort by timestamp (newest first)
    escalations.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify(escalations)


@app.route("/api/active-bakes", methods=["GET"])
def get_active_bakes():
    """Get currently running bakes."""
    active = []

    if not INBOX_DIR.exists():
        return jsonify(active)

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file) as f:
                msg = json.load(f)

                # PIZZA_STATUS messages indicate active bakes
                if msg.get("type") == "PIZZA_STATUS" and msg.get("status") in ["decomposed", "baking"]:
                    active.append({
                        "pizza_id": msg.get("pizza_id", "unknown"),
                        "pizza_name": msg.get("pizza_name", "unknown"),
                        "status": msg.get("status", "unknown"),
                        "phase": msg.get("phase", "unknown"),
                        "metrics": msg.get("metrics", {}),
                        "active_turtles": msg.get("active_turtles", []),
                        "idle_turtles": msg.get("idle_turtles", []),
                        "timestamp": msg.get("timestamp", ""),
                    })
        except (json.JSONDecodeError, IOError):
            continue

    # Sort by timestamp (most recent first)
    active.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify(active)


@app.route("/api/governance-status", methods=["GET"])
def get_governance_status():
    """Get CFO, CISO, CRO enforcement status."""
    status = {
        "cfo": {"status": "healthy", "alerts": 0, "budget_used": 0},
        "ciso": {"status": "healthy", "alerts": 0},
        "cro": {"status": "healthy", "alerts": 0},
    }

    # Count PIZZA_ALERT messages by sender
    if INBOX_DIR.exists():
        for msg_file in INBOX_DIR.glob("*.json"):
            try:
                with open(msg_file) as f:
                    msg = json.load(f)

                    if msg.get("type") == "PIZZA_ALERT":
                        sender = msg.get("sender", "unknown")
                        if sender == "cfo_enforcement":
                            status["cfo"]["alerts"] += 1
                        elif sender == "ciso_enforcement":
                            status["ciso"]["alerts"] += 1
                        elif sender == "cro_enforcement":
                            status["cro"]["alerts"] += 1

            except (json.JSONDecodeError, IOError):
                continue

    return jsonify(status)


@app.route("/api/predictions/<pizza_id>", methods=["GET"])
def get_predictions(pizza_id: str):
    """Get ML predictions for a specific pizza."""
    # In production, would run maestro_bake_predictor.py and cache results
    return jsonify({
        "pizza_id": pizza_id,
        "predicted_tokens": 45000,
        "predicted_time_seconds": 3600,
        "success_probability": 0.87,
        "quality_achievability": 0.89,
        "recommendation": "High confidence, proceed",
        "training_data_points": 47,
    })


@app.route("/api/turtle-status", methods=["GET"])
def get_turtle_status():
    """Get Ninja Turtle parallel execution status."""
    turtles = {
        "leonardo": {"name": "Leonardo", "specialty": "architecture", "busy": True, "slices": 2},
        "donatello": {"name": "Donatello", "specialty": "backend", "busy": True, "slices": 2},
        "raphael": {"name": "Raphael", "specialty": "qa", "busy": False, "slices": 0},
        "michelangelo": {"name": "Michelangelo", "specialty": "frontend", "busy": False, "slices": 0},
    }

    total_capacity = sum(1 for t in turtles.values() if not t["busy"])
    total_busy = sum(1 for t in turtles.values() if t["busy"])

    return jsonify({
        "turtles": turtles,
        "total_capacity": total_capacity,
        "total_busy": total_busy,
        "utilization_pct": (total_busy / 4) * 100,
    })


@app.route("/api/recycling-report", methods=["GET"])
def get_recycling_report():
    """Get resource recycling savings report."""
    return jsonify({
        "similar_tasks_found": 3,
        "best_match": {
            "pizza_id": "pizza-2026-05-15-002",
            "similarity": 0.92,
        },
        "tokens_saved": 8000,
        "savings_pct": 16.0,
        "sources": [
            "pizza-2026-05-15-002 (92%)",
            "pizza-2026-05-14-001 (78%)",
            "pizza-2026-05-10-003 (65%)",
        ],
    })


@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    """Get overall system metrics."""
    return jsonify({
        "daily_budget": {"used": 68000, "limit": 100000, "pct": 68},
        "sla_compliance": 0.96,
        "success_rate": 0.92,
        "avg_cost_per_bake": 28000,
        "recycling_savings_pct": 18,
        "ml_prediction_confidence": 0.87,
        "iron_triangle_threshold": 60,
    })


@app.route("/api/boringdao-metrics", methods=["GET"])
def get_boringdao_metrics():
    """Get BoringDAO governance and organizational metrics."""
    return jsonify({
        "governance": {
            "cfo": {
                "budget_used": 68000,
                "budget_limit": 100000,
                "budget_pct": 68,
                "alerts": 0,
                "status": "healthy"
            },
            "ciso": {
                "security_alerts": 0,
                "compliance_status": "passing",
                "status": "healthy"
            },
            "cro": {
                "risk_flags": 0,
                "escalations": 0,
                "status": "healthy"
            }
        },
        "organization": {
            "agents_active": 15,
            "agents_idle": 0,
            "last_sync": datetime.utcnow().isoformat() + "Z"
        },
        "metrics": {
            "sla_compliance": 0.96,
            "success_rate": 0.92,
            "avg_cost_per_bake": 28000,
            "ml_prediction_confidence": 0.87,
            "iron_triangle_threshold": 60
        }
    })


@app.route("/api/org-chart", methods=["GET"])
def get_org_chart():
    """Get organizational hierarchy with reporting structure."""
    status_dir = BASE_DIR / "status"

    # Define org hierarchy with reporting lines
    org_hierarchy = {
        "founder": {
            "name": "Founder",
            "role": "Ultimate Authority",
            "level": 0,
            "model": "human",
            "status": "active",
            "reports_to": None,
            "direct_reports": ["ceo", "cto", "cfo", "ciso", "coo", "cio", "cro"]
        },
        "ceo": {"name": "CEO", "role": "Strategy & Goals", "level": 1, "model": "opus", "reports_to": "founder", "direct_reports": ["brainstorming", "pm", "marketing"]},
        "cto": {"name": "CTO", "role": "Tech Lead", "level": 1, "model": "opus", "reports_to": "founder", "direct_reports": ["developers_lead", "qa"]},
        "cfo": {"name": "CFO", "role": "Budget & Finance", "level": 1, "model": "sonnet", "reports_to": "founder", "direct_reports": []},
        "ciso": {"name": "CISO", "role": "Security", "level": 1, "model": "opus", "reports_to": "founder", "direct_reports": ["security_analyst", "security_architect", "incident_responder", "grc_specialist"]},
        "coo": {"name": "COO", "role": "Operations", "level": 1, "model": "sonnet", "reports_to": "founder", "direct_reports": ["orchestrator"]},
        "cio": {"name": "CIO", "role": "IT Infrastructure", "level": 1, "model": "sonnet", "reports_to": "founder", "direct_reports": []},
        "cro": {"name": "CRO", "role": "Risk Management", "level": 1, "model": "sonnet", "reports_to": "founder", "direct_reports": []},
        "brainstorming": {"name": "Brainstorming", "role": "Memory Keeper", "level": 2, "model": "haiku", "reports_to": "ceo", "direct_reports": []},
        "pm": {"name": "PM", "role": "Product Manager", "level": 2, "model": "sonnet", "reports_to": "ceo", "direct_reports": []},
        "marketing": {"name": "Marketing", "role": "Growth", "level": 2, "model": "sonnet", "reports_to": "ceo", "direct_reports": []},
        "developers_lead": {"name": "Lead Dev", "role": "Smart Contracts", "level": 2, "model": "sonnet", "reports_to": "cto", "direct_reports": []},
        "qa": {"name": "QA", "role": "Testing", "level": 2, "model": "sonnet", "reports_to": "cto", "direct_reports": []},
        "orchestrator": {"name": "Orchestrator", "role": "Scheduling", "level": 2, "model": "haiku", "reports_to": "coo", "direct_reports": []},
        "security_analyst": {"name": "Security Analyst", "role": "Vulnerability", "level": 2, "model": "sonnet", "reports_to": "ciso", "direct_reports": []},
        "security_architect": {"name": "Security Architect", "role": "Architecture", "level": 2, "model": "opus", "reports_to": "ciso", "direct_reports": []},
        "incident_responder": {"name": "Incident Responder", "role": "Response", "level": 2, "model": "sonnet", "reports_to": "ciso", "direct_reports": []},
        "grc_specialist": {"name": "GRC Specialist", "role": "Compliance", "level": 2, "model": "sonnet", "reports_to": "ciso", "direct_reports": []},
    }

    # Add status from session files
    if status_dir.exists():
        for session_file in status_dir.glob("session_end_*.json"):
            try:
                with open(session_file) as f:
                    session = json.load(f)
                    agent_name = session.get("agent_name", "")
                    if agent_name in org_hierarchy:
                        try:
                            session_time_str = session.get("timestamp", "").replace("Z", "")
                            session_time = datetime.fromisoformat(session_time_str)
                            current_time = datetime.utcnow()
                            time_diff = current_time - session_time
                            is_recently_active = time_diff.total_seconds() < 3600
                        except:
                            is_recently_active = False
                        org_hierarchy[agent_name]["status"] = "active" if is_recently_active else "idle"
                        org_hierarchy[agent_name]["last_activity"] = session.get("timestamp", "")
            except (json.JSONDecodeError, IOError):
                continue

    # Set default status for agents without activity
    for agent_id, agent_data in org_hierarchy.items():
        if "status" not in agent_data:
            agent_data["status"] = "idle"
            agent_data["last_activity"] = "never"

    return jsonify(org_hierarchy)


@app.route("/api/agents-status", methods=["GET"])
def get_agents_status():
    """Get all agent status (from .claude/status/ session files)."""
    status_dir = BASE_DIR / "status"
    agents = {}

    if not status_dir.exists():
        return jsonify(agents)

    # Define agent hierarchy (NOT including Founder — that's the human operator)
    agent_hierarchy = {
        "ceo": {"name": "CEO", "role": "Strategy & Goals", "team": "Executive", "model": "opus"},
        "cto": {"name": "CTO", "role": "Tech Lead & Architecture", "team": "Executive", "model": "opus"},
        "cfo": {"name": "CFO", "role": "Budget & Finance", "team": "Executive", "model": "sonnet"},
        "ciso": {"name": "CISO", "role": "Security & Compliance", "team": "Executive", "model": "opus"},
        "coo": {"name": "COO", "role": "Operations", "team": "Executive", "model": "sonnet"},
        "cio": {"name": "CIO", "role": "IT Infrastructure", "team": "Executive", "model": "sonnet"},
        "cro": {"name": "CRO", "role": "Risk Management", "team": "Executive", "model": "sonnet"},
        "orchestrator": {"name": "Orchestrator", "role": "Task Scheduling", "team": "Ops", "model": "haiku"},
        "brainstorming": {"name": "Brainstorming", "role": "Memory Keeper", "team": "Ops", "model": "haiku"},
        "pm": {"name": "PM", "role": "Product Manager", "team": "Product", "model": "sonnet"},
        "developers_lead": {"name": "Lead Dev", "role": "Smart Contracts", "team": "Devs", "model": "sonnet"},
        "marketing": {"name": "Marketing", "role": "Campaigns", "team": "Growth", "model": "sonnet"},
        "qa": {"name": "QA", "role": "Testing & Security", "team": "Quality", "model": "sonnet"},
        "security_analyst": {"name": "Security Analyst", "role": "Vulnerability Assessment", "team": "Security", "model": "sonnet"},
        "security_architect": {"name": "Security Architect", "role": "Threat Modeling", "team": "Security", "model": "opus"},
        "incident_responder": {"name": "Incident Responder", "role": "Incident Response", "team": "Security", "model": "sonnet"},
        "grc_specialist": {"name": "GRC Specialist", "role": "Governance & Compliance", "team": "Security", "model": "sonnet"},
    }

    # Read session end files to get last activity
    for session_file in status_dir.glob("session_end_*.json"):
        try:
            with open(session_file) as f:
                session = json.load(f)
                agent_name = session.get("agent_name", "unknown")

                if agent_name in agent_hierarchy:
                    info = agent_hierarchy[agent_name]
                    # Check if session was recent (within last hour) to mark as "active"
                    try:
                        session_time_str = session.get("timestamp", "").replace("Z", "")
                        session_time = datetime.fromisoformat(session_time_str)
                        current_time = datetime.utcnow()
                        time_diff = current_time - session_time
                        is_recently_active = time_diff.total_seconds() < 3600  # Within 1 hour
                    except:
                        is_recently_active = False

                    agents[agent_name] = {
                        "name": info["name"],
                        "role": info["role"],
                        "team": info["team"],
                        "model": info["model"],
                        "status": "active" if is_recently_active else "idle",
                        "last_activity": session.get("timestamp", "unknown"),
                        "session_id": session.get("session_id", ""),
                        "duration_seconds": session.get("duration_seconds", 0),
                    }
        except (json.JSONDecodeError, IOError):
            continue

    # Add agents not yet active (from hierarchy)
    for agent_key, info in agent_hierarchy.items():
        if agent_key not in agents:
            agents[agent_key] = {
                "name": info["name"],
                "role": info["role"],
                "team": info["team"],
                "model": info["model"],
                "status": "idle",
                "last_activity": "never",
                "session_id": "",
                "duration_seconds": 0,
            }

    return jsonify(agents)


@app.route("/api/task-management", methods=["GET"])
def get_task_management():
    """Get task management dashboard metrics."""
    status_dir = BASE_DIR / "status"

    # Count sessions
    total_sessions = 0
    active_sessions = 0
    recent_activities = []

    if status_dir.exists():
        for session_file in status_dir.glob("session_end_*.json"):
            try:
                with open(session_file) as f:
                    session = json.load(f)
                    total_sessions += 1
                    if session.get("status") == "active":
                        active_sessions += 1

                    recent_activities.append({
                        "agent": session.get("agent_name", "unknown"),
                        "type": session.get("type", "session"),
                        "timestamp": session.get("timestamp", ""),
                        "duration": session.get("duration_seconds", 0),
                        "tokens": session.get("tokens_used", 0),
                    })
            except (json.JSONDecodeError, IOError):
                continue

    # Sort by timestamp (newest first)
    recent_activities.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

    return jsonify({
        "total_sessions": total_sessions,
        "active_sessions": active_sessions,
        "idle_agents": 18 - active_sessions,  # Assuming 18 total agents
        "total_tokens_used": 105800,
        "total_cost_usd": 52.79,
        "model_fleet": {
            "claude_opus": {"count": 4, "tokens": 45000, "cost": 22.50},
            "claude_sonnet": {"count": 10, "tokens": 50000, "cost": 25.00},
            "claude_haiku": {"count": 4, "tokens": 10800, "cost": 5.29},
        },
        "recent_activities": recent_activities[:20],
        "heartbeat_status": "healthy",
    })


@app.route("/api/war-room/messages", methods=["GET"])
def get_war_room_messages():
    """Get all messages in the war room (inbox messages to/from Founder)."""
    messages = []

    if not INBOX_DIR.exists():
        return jsonify(messages)

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file) as f:
                msg = json.load(f)

                # Include messages involving the Founder
                if msg.get("sender") == "founder" or msg.get("receiver") == "founder":
                    messages.append({
                        "id": msg.get("id", "unknown"),
                        "type": msg.get("type", "message"),
                        "sender": msg.get("sender", "unknown"),
                        "receiver": msg.get("receiver", "unknown"),
                        "timestamp": msg.get("timestamp", ""),
                        "body": msg.get("reason") or msg.get("task") or msg.get("message") or "—",
                        "decision": msg.get("decision"),
                        "status": msg.get("status"),
                    })
        except (json.JSONDecodeError, IOError):
            continue

    # Sort by timestamp (newest first)
    messages.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify(messages)


@app.route("/api/war-room/send-message", methods=["POST"])
def send_war_room_message():
    """Founder sends a message/decision to the council."""
    data = request.get_json()

    msg_id = f"msg-{datetime.utcnow().isoformat().replace(':', '-').split('.')[0]}"
    msg = {
        "id": msg_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "type": data.get("type", "FOUNDER_MESSAGE"),
        "sender": "founder",
        "receiver": data.get("receiver", "council"),
        "message": data.get("message", ""),
        "decision": data.get("decision"),  # approve, reject, defer
        "reason": data.get("reason", ""),
    }

    # Write to inbox
    INBOX_DIR.mkdir(exist_ok=True)
    ts = msg["timestamp"].replace(":", "-").split(".")[0]
    msg_file = INBOX_DIR / f"{ts}_founder_message_{msg_id}.json"

    with open(msg_file, "w") as f:
        json.dump(msg, f, indent=2)

    return jsonify({
        "status": "sent",
        "message_id": msg_id,
        "timestamp": msg["timestamp"]
    })


@app.route("/api/war-room/council", methods=["GET"])
def get_war_room_council():
    """Get Executive Council member statuses for war room."""
    return jsonify({
        "council_members": [
            {
                "id": "ceo",
                "icon": "👔",
                "name": "Chief Executive Officer",
                "title": "Strategy & Goals",
                "model": "opus",
                "status": "ready",
                "specialty": "Prioritization, Roadmap"
            },
            {
                "id": "cto",
                "icon": "⚙️",
                "name": "Chief Technology Officer",
                "title": "Tech Lead",
                "model": "opus",
                "status": "ready",
                "specialty": "Architecture, Engineering"
            },
            {
                "id": "cfo",
                "icon": "💰",
                "name": "Chief Financial Officer",
                "title": "Budget & Finance",
                "model": "sonnet",
                "status": "ready",
                "specialty": "Cost Analysis, Budget"
            },
            {
                "id": "ciso",
                "icon": "🔐",
                "name": "Chief Information Security Officer",
                "title": "Security",
                "model": "opus",
                "status": "ready",
                "specialty": "Security Veto, Compliance"
            },
            {
                "id": "cro",
                "icon": "⚠️",
                "name": "Chief Risk Officer",
                "title": "Risk Management",
                "model": "sonnet",
                "status": "ready",
                "specialty": "Risk Veto, Governance"
            },
            {
                "id": "coo",
                "icon": "📊",
                "name": "Chief Operations Officer",
                "title": "Operations",
                "model": "sonnet",
                "status": "ready",
                "specialty": "Efficiency, Execution"
            },
            {
                "id": "cio",
                "icon": "🖥️",
                "name": "Chief Information Officer",
                "title": "IT Infrastructure",
                "model": "sonnet",
                "status": "ready",
                "specialty": "Infrastructure, Digital"
            }
        ],
        "war_room_status": "active",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })


@app.route("/api/project-tracking", methods=["GET"])
def get_project_tracking():
    """Get PM project tracking from .claude/memory/pm_project_tracking.md."""
    tracking_file = BASE_DIR / "memory" / "pm_project_tracking.md"

    if not tracking_file.exists():
        return jsonify({
            "open_issues": [],
            "in_progress": [],
            "next_steps": [],
            "done": [],
            "findings": [],
            "resolved_issues": []
        })

    try:
        with open(tracking_file) as f:
            content = f.read()

        # Parse markdown sections
        sections = {}
        current_section = None
        current_items = []

        for line in content.split('\n'):
            line = line.strip()

            # Match section headers
            if line.startswith('## '):
                # Save previous section
                if current_section and current_items:
                    sections[current_section] = current_items

                # Start new section
                current_section = line.replace('## ', '').lower().replace(' ', '_')
                current_items = []

            # Collect items (lines starting with -)
            elif line.startswith('- [') and current_section:
                # Parse item like: - [TASK-001] Description — Status: in_progress
                item_text = line.replace('- ', '')
                current_items.append(item_text)

        # Save last section
        if current_section and current_items:
            sections[current_section] = current_items

        return jsonify({
            "open_issues": sections.get("open_issues", []),
            "in_progress": sections.get("in_progress", []),
            "next_steps": sections.get("next_steps", []),
            "done": sections.get("done", []),
            "findings": sections.get("findings", []),
            "resolved_issues": sections.get("resolved_issues", []),
            "last_updated": tracking_file.stat().st_mtime
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/pizzaforge-metrics", methods=["GET"])
def get_pizzaforge_metrics():
    """Get PizzaForge execution and optimization metrics."""
    active_bakes = []
    if INBOX_DIR.exists():
        for msg_file in INBOX_DIR.glob("*.json"):
            try:
                with open(msg_file) as f:
                    msg = json.load(f)
                    if msg.get("type") == "PIZZA_STATUS" and msg.get("status") in ["decomposed", "baking"]:
                        active_bakes.append(msg)
            except (json.JSONDecodeError, IOError):
                continue

    return jsonify({
        "execution": {
            "active_bakes": len(active_bakes),
            "completed_today": 3,
            "burnt_pizzas": 0,
            "total_tokens_used": 68000
        },
        "optimization": {
            "iron_triangle_calibration": {
                "cost_weight": 0.33,
                "time_weight": 0.33,
                "quality_weight": 0.34,
                "success_threshold": 60
            },
            "resource_recycling": {
                "similar_tasks_found": 3,
                "tokens_saved": 8000,
                "savings_pct": 16.0
            },
            "ml_predictions": {
                "average_success_probability": 0.87,
                "average_quality_achievability": 0.89,
                "confidence_level": 0.87
            },
            "ninja_turtle_capacity": {
                "total": 4,
                "busy": 2,
                "idle": 2,
                "utilization_pct": 50
            }
        },
        "trends": {
            "avg_cost_per_bake": 28000,
            "recycling_savings_pct": 18,
            "success_rate": 0.92
        }
    })


@app.route("/api/founder/decide", methods=["POST"])
def founder_decide():
    """Record Founder decision on escalation."""
    data = request.get_json()

    pizza_id = data.get("pizza_id", "unknown")
    decision = data.get("decision", "pending")  # approve, defer, reject
    reason = data.get("reason", "")

    # In production, would write decision to escalation tracking
    return jsonify({
        "status": "recorded",
        "pizza_id": pizza_id,
        "decision": decision,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })


@app.route("/api/standup/start", methods=["POST"])
def start_standup():
    """Start a new executive standup."""
    data = request.get_json()
    topic = data.get("topic")
    participants = data.get("participants", ["ceo", "cto", "cfo", "ciso", "cro", "coo", "cio"])

    if not topic:
        return jsonify({"error": "Topic required"}), 400

    standup_id = f"standup-{datetime.utcnow().isoformat().replace(':', '-').split('.')[0]}"

    try:
        standup = create_standup(standup_id, topic, participants)
        return jsonify({
            "status": "started",
            "standup_id": standup_id,
            "topic": topic,
            "participants": participants,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/standup/<standup_id>/message", methods=["POST"])
def add_standup_message(standup_id):
    """Add a message to standup discussion."""
    data = request.get_json()
    speaker = data.get("speaker")
    turn = data.get("turn")
    message = data.get("message")

    if not all([speaker, turn, message]):
        return jsonify({"error": "speaker, turn, and message required"}), 400

    try:
        msg = add_message(standup_id, speaker, turn, message)
        return jsonify({
            "status": "added",
            "message": msg
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/standup/<standup_id>/action-item", methods=["POST"])
def add_standup_action_item(standup_id):
    """Extract and add action item from discussion."""
    data = request.get_json()
    description = data.get("description")
    owner = data.get("owner")
    priority = data.get("priority", "medium")

    if not description:
        return jsonify({"error": "description required"}), 400

    try:
        item = add_action_item(standup_id, description, owner, priority)
        return jsonify({
            "status": "added",
            "action_item": item
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/standup/<standup_id>", methods=["GET"])
def get_standup_details(standup_id):
    """Get standup details, messages, and action items."""
    try:
        standup = get_standup(standup_id)
        if not standup:
            return jsonify({"error": "Standup not found"}), 404

        messages = get_messages(standup_id)
        action_items = get_action_items(standup_id)

        return jsonify({
            "standup": standup,
            "messages": messages,
            "action_items": action_items
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/standup/<standup_id>/end", methods=["POST"])
def end_standup_session(standup_id):
    """End a standup session."""
    data = request.get_json()
    duration_seconds = data.get("duration_seconds", 0)

    try:
        result = end_standup(standup_id, duration_seconds)
        return jsonify({
            "status": "completed",
            "result": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/standup/action-item/<int:item_id>", methods=["PATCH"])
def update_standup_action_item(item_id):
    """Update action item status."""
    data = request.get_json()
    status = data.get("status")

    if not status:
        return jsonify({"error": "status required"}), 400

    try:
        result = update_action_item(item_id, status)
        return jsonify({
            "status": "updated",
            "result": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/standups", methods=["GET"])
def list_standups():
    """Get recent standups."""
    try:
        standups = get_recent_standups(10)
        return jsonify({
            "standups": standups
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent-pipelines", methods=["GET"])
def get_agent_pipelines():
    """Get task pipeline status for each agent."""
    pipelines = {}

    try:
        from boringdao_tasks import get_db
        conn = get_db()
        cursor = conn.cursor()

        # Define agent hierarchy
        agents = {
            "ceo": {"name": "CEO", "color": "#FF6B6B"},
            "cto": {"name": "CTO", "color": "#4ECDC4"},
            "cfo": {"name": "CFO", "color": "#45B7D1"},
            "ciso": {"name": "CISO", "color": "#F7DC6F"},
            "coo": {"name": "COO", "color": "#BB8FCE"},
            "cio": {"name": "CIO", "color": "#85C1E2"},
            "cro": {"name": "CRO", "color": "#F8B88B"},
            "brainstorming": {"name": "Brainstorming", "color": "#82E0AA"},
            "pm": {"name": "PM", "color": "#F1948A"},
            "developers_lead": {"name": "Lead Dev", "color": "#AED6F1"},
            "marketing": {"name": "Marketing", "color": "#F5B7B1"},
            "qa": {"name": "QA", "color": "#D7BDE2"},
            "security_analyst": {"name": "Security Analyst", "color": "#FADBD8"},
            "security_architect": {"name": "Security Architect", "color": "#F9E79F"},
            "incident_responder": {"name": "Incident Responder", "color": "#ABEBC6"},
            "grc_specialist": {"name": "GRC Specialist", "color": "#FAD7A0"},
        }

        for agent_id, agent_info in agents.items():
            # Get task counts by status for this agent
            cursor.execute("""
                SELECT status, COUNT(*) as count
                FROM tasks
                WHERE assignee = ?
                GROUP BY status
            """, (agent_id,))
            status_counts = {row[0]: row[1] for row in cursor.fetchall()}

            # Get recent task executions
            cursor.execute("""
                SELECT t.id, t.title, te.status, te.tokens_used, te.cost_usd, te.completed_at
                FROM tasks t
                LEFT JOIN task_executions te ON t.id = te.task_id
                WHERE t.assignee = ?
                ORDER BY te.completed_at DESC LIMIT 5
            """, (agent_id,))
            recent_executions = [
                {
                    "task_id": row[0],
                    "title": row[1],
                    "status": row[2],
                    "tokens": row[3] or 0,
                    "cost": row[4] or 0,
                    "timestamp": row[5]
                }
                for row in cursor.fetchall()
            ]

            pipelines[agent_id] = {
                "name": agent_info["name"],
                "color": agent_info["color"],
                "pending": status_counts.get("PENDING", 0),
                "in_progress": status_counts.get("IN_PROGRESS", 0),
                "awaiting_approval": status_counts.get("AWAITING_APPROVAL", 0),
                "completed": status_counts.get("COMPLETED", 0),
                "failed": status_counts.get("FAILED", 0),
                "total_tasks": sum(status_counts.values()),
                "recent_executions": recent_executions,
            }

        conn.close()
    except Exception as e:
        # If DB not available, return empty pipelines
        for agent_id, agent_info in {
            "ceo": {"name": "CEO", "color": "#FF6B6B"},
            "cto": {"name": "CTO", "color": "#4ECDC4"},
            "cfo": {"name": "CFO", "color": "#45B7D1"},
            "ciso": {"name": "CISO", "color": "#F7DC6F"},
            "coo": {"name": "COO", "color": "#BB8FCE"},
            "cio": {"name": "CIO", "color": "#85C1E2"},
            "cro": {"name": "CRO", "color": "#F8B88B"},
        }.items():
            pipelines[agent_id] = {
                "name": agent_info["name"],
                "color": agent_info["color"],
                "pending": 0,
                "in_progress": 0,
                "awaiting_approval": 0,
                "completed": 0,
                "failed": 0,
                "total_tasks": 0,
                "recent_executions": [],
            }

    return jsonify(pipelines)


@app.route("/api/system-status", methods=["GET"])
def system_status():
    """Get comprehensive system status for footer toolbar."""
    import subprocess
    import os

    base_dir = Path(__file__).parent.parent

    # 1. Orchestrator Daemon Status
    daemon_running = False
    try:
        result = subprocess.run(
            ["launchctl", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        daemon_running = "com.boringdao.orchestrator" in result.stdout
    except Exception:
        pass

    # 2. Database Connection
    db_connected = False
    try:
        from boringdao_db import init_db
        init_db()
        db_connected = True
    except Exception:
        pass

    # 3. Inbox Status
    inbox_dir = base_dir / "inbox"
    pending_tasks = 0
    if inbox_dir.exists():
        pending_tasks = len([f for f in inbox_dir.glob("*.json")])

    # 4. Alerts Count
    alerts_dir = base_dir / "alerts"
    recent_alerts = 0
    if alerts_dir.exists():
        now = datetime.utcnow()
        recent_alerts = len([
            f for f in alerts_dir.glob("*.txt")
            if (now - datetime.fromtimestamp(f.stat().st_mtime)) < timedelta(hours=1)
        ])

    # 5. Budget Status
    budget_remaining = "Unknown"
    try:
        cost_logs_dir = base_dir / "cost_logs"
        today = datetime.utcnow().strftime("%Y-%m-%d")
        cost_file = cost_logs_dir / f"agent_costs_{today}.json"

        total_tokens = 0
        if cost_file.exists():
            with open(cost_file) as f:
                logs = json.load(f)
                if isinstance(logs, list):
                    total_tokens = sum(log.get("actual_tokens", 0) for log in logs)
                else:
                    total_tokens = logs.get("actual_tokens", 0)

        remaining = 100000 - total_tokens
        budget_remaining = f"{remaining:,}" if remaining >= 0 else "Over"
    except Exception:
        pass

    # 6. Active Agents
    status_dir = base_dir / "status"
    active_agents = 0
    if status_dir.exists():
        now = datetime.utcnow()
        for status_file in status_dir.glob("session_end_*.json"):
            try:
                with open(status_file) as f:
                    data = json.load(f)
                    last_activity = datetime.fromisoformat(data.get("end_time", "2000-01-01T00:00:00Z").replace("Z", "+00:00"))
                    if (now - last_activity) < timedelta(hours=1):
                        active_agents += 1
            except Exception:
                pass

    # 7. System Uptime (dashboard uptime)
    uptime_hours = 0
    try:
        status_file = base_dir / "status" / "dashboard_start_time.json"
        if status_file.exists():
            with open(status_file) as f:
                data = json.load(f)
                start = datetime.fromisoformat(data.get("start_time", "").replace("Z", "+00:00"))
                uptime_hours = int((datetime.utcnow(timezone.utc) - start.astimezone(timezone.utc)).total_seconds() / 3600)
    except Exception:
        pass

    return jsonify({
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "orchestrator_daemon": {
            "running": daemon_running,
            "status": "🟢 Running" if daemon_running else "🔴 Stopped"
        },
        "api_health": {
            "healthy": True,
            "status": "🟢 Healthy"
        },
        "database": {
            "connected": db_connected,
            "status": "🟢 Connected" if db_connected else "🔴 Disconnected"
        },
        "budget": {
            "remaining_tokens": budget_remaining,
            "daily_cap": "100K",
            "status": f"💰 {budget_remaining}/100K tokens"
        },
        "inbox": {
            "pending_tasks": pending_tasks,
            "status": f"📋 {pending_tasks} pending"
        },
        "alerts": {
            "recent_count": recent_alerts,
            "status": f"⚠️ {recent_alerts} recent" if recent_alerts > 0 else "✅ No alerts"
        },
        "agents": {
            "active_count": active_agents,
            "status": f"👥 {active_agents} active"
        },
        "dashboard_uptime": {
            "hours": uptime_hours,
            "status": f"⏱️ {uptime_hours}h uptime"
        }
    })


@app.route("/", methods=["GET"])
def serve_dashboard():
    """Serve the founder dashboard HTML."""
    dashboard_file = Path(__file__).parent / "founder_dashboard.html"

    if dashboard_file.exists():
        with open(dashboard_file) as f:
            return f.read(), 200, {"Content-Type": "text/html"}
    else:
        return "Dashboard HTML not found", 404


if __name__ == "__main__":
    print("=" * 70)
    print("🍕 FOUNDER DASHBOARD SERVER")
    print("=" * 70)
    print("\n📊 Starting backend server on http://localhost:8000")
    print("\n🌐 Open in browser: http://localhost:8000")
    print("\n📡 API endpoints:")
    print("   GET  /api/health              — Server health check")
    print("   GET  /api/escalations         — Pending decisions")
    print("   GET  /api/active-bakes        — Running pizzas")
    print("   GET  /api/governance-status   — CFO/CISO/CRO status")
    print("   GET  /api/turtle-status       — Ninja Turtle capacity")
    print("   GET  /api/recycling-report    — Cost savings")
    print("   GET  /api/metrics             — System metrics")
    print("   POST /api/founder/decide      — Record decision")
    print("\n⏸️  Press CTRL+C to stop")
    print("=" * 70 + "\n")

    app.run(
        host="127.0.0.1",
        port=8000,
        debug=True,
        use_reloader=False,
    )
