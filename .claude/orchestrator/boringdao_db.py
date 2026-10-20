#!/usr/bin/env python3
"""
Boring DAO Complete Database Schema

Comprehensive SQLite database for:
- Executive standups & decisions
- Pizza workflow (PIZZA_REQUEST → COMPLETION)
- Budget & cost tracking
- Agent activity & sessions
- Governance (CFO/CISO/CRO) decisions
- Phase 4 optimization metrics
- Resource recycling
- Organization structure
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = Path(__file__).resolve().parents[2] / "src" / "data" / "boringdao.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def init_db():
    """Initialize complete database schema."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # ============================================================================
    # STANDUPS & DECISIONS
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS standups (
            id TEXT PRIMARY KEY,
            topic TEXT NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            duration_seconds INTEGER,
            participants TEXT NOT NULL,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS standup_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            standup_id TEXT NOT NULL,
            speaker TEXT NOT NULL,
            turn INTEGER NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (standup_id) REFERENCES standups(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS action_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            standup_id TEXT NOT NULL,
            description TEXT NOT NULL,
            owner TEXT,
            priority TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'pending',
            due_date TEXT,
            completed_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (standup_id) REFERENCES standups(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS decisions (
            id TEXT PRIMARY KEY,
            decision_id TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL,
            requester TEXT NOT NULL,
            decider TEXT NOT NULL,
            status TEXT NOT NULL,
            rationale TEXT,
            timestamp TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ============================================================================
    # PIZZA WORKFLOW (REQUEST → COMPLETION)
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS pizzas (
            id TEXT PRIMARY KEY,
            pizza_name TEXT NOT NULL,
            task TEXT NOT NULL,
            status TEXT NOT NULL,
            phase TEXT,
            recipe_tokens INTEGER,
            recipe_time_seconds INTEGER,
            recipe_quality_target REAL,
            created_at TEXT NOT NULL,
            completed_at TEXT,
            cost_estimate INTEGER,
            cost_actual INTEGER,
            success BOOLEAN DEFAULT NULL,
            quality_score REAL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS pizza_status_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_id TEXT NOT NULL,
            status TEXT NOT NULL,
            phase TEXT,
            progress_percent INTEGER,
            tokens_used INTEGER,
            elapsed_time_seconds INTEGER,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS pizza_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_id TEXT NOT NULL,
            metric_name TEXT NOT NULL,
            metric_value TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    # ============================================================================
    # PHASE 4 OPTIMIZATION
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS phase4_optimization (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_id TEXT NOT NULL,
            iron_triangle_score INTEGER,
            cost_weight REAL,
            time_weight REAL,
            quality_weight REAL,
            success_threshold INTEGER,
            optimization_status TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS turtle_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_id TEXT NOT NULL,
            turtle_name TEXT NOT NULL,
            specialty TEXT,
            slices_assigned INTEGER,
            status TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS resource_recycling (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_id TEXT NOT NULL,
            similar_tasks_found INTEGER,
            best_match_pizza_id TEXT,
            best_match_similarity REAL,
            tokens_saved INTEGER,
            savings_pct REAL,
            sources TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS ml_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pizza_id TEXT NOT NULL,
            predicted_tokens INTEGER,
            predicted_time_seconds INTEGER,
            success_probability REAL,
            quality_achievability REAL,
            confidence REAL,
            recommendation TEXT,
            training_data_points INTEGER,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    # ============================================================================
    # BUDGET & COST TRACKING
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS budget_daily (
            date TEXT PRIMARY KEY,
            limit_tokens INTEGER,
            used_tokens INTEGER,
            pizza_count INTEGER,
            success_rate REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS cost_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            agent_name TEXT NOT NULL,
            task_id TEXT,
            pizza_id TEXT,
            tokens_used INTEGER,
            cost_usd REAL,
            model_tier TEXT,
            notes TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS cost_estimates (
            id TEXT PRIMARY KEY,
            requester TEXT NOT NULL,
            task_description TEXT,
            estimated_tokens INTEGER,
            estimated_cost_usd REAL,
            status TEXT NOT NULL,
            approved_tokens INTEGER,
            spread_tokens INTEGER,
            spread_pct REAL,
            reason TEXT,
            timestamp TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ============================================================================
    # GOVERNANCE (CFO/CISO/CRO)
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS governance_decisions (
            id TEXT PRIMARY KEY,
            pizza_id TEXT,
            decision_type TEXT NOT NULL,
            decision_maker TEXT NOT NULL,
            decision_value TEXT NOT NULL,
            reason TEXT,
            impact TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS budget_alerts (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            alert_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            daily_used INTEGER,
            daily_limit INTEGER,
            amount_exceeded INTEGER,
            reason TEXT,
            action_taken TEXT,
            timestamp TEXT NOT NULL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS security_incidents (
            id TEXT PRIMARY KEY,
            pizza_id TEXT,
            incident_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            description TEXT NOT NULL,
            remediation TEXT,
            resolved BOOLEAN DEFAULT FALSE,
            resolved_at TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS risk_assessments (
            id TEXT PRIMARY KEY,
            pizza_id TEXT,
            risk_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            probability REAL,
            impact_score INTEGER,
            mitigation TEXT,
            status TEXT DEFAULT 'open',
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    # ============================================================================
    # AGENT ACTIVITY & SESSIONS
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS agent_sessions (
            id TEXT PRIMARY KEY,
            agent_name TEXT NOT NULL,
            agent_role TEXT,
            model_tier TEXT,
            session_type TEXT,
            status TEXT NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            duration_seconds INTEGER,
            tokens_used INTEGER,
            cost_usd REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS agent_status (
            agent_name TEXT PRIMARY KEY,
            last_activity TEXT NOT NULL,
            status TEXT DEFAULT 'idle',
            current_task TEXT,
            model_tier TEXT,
            tokens_used_today INTEGER,
            sessions_today INTEGER,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS agent_relationships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_name TEXT NOT NULL,
            reports_to TEXT,
            supervises TEXT,
            peer_agents TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ============================================================================
    # PROTOCOL MESSAGES
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS protocol_messages (
            id TEXT PRIMARY KEY,
            message_type TEXT NOT NULL,
            sender TEXT NOT NULL,
            receiver TEXT NOT NULL,
            pizza_id TEXT,
            subject TEXT,
            body TEXT,
            data JSON,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS escalations (
            id TEXT PRIMARY KEY,
            pizza_id TEXT,
            escalation_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            from_agent TEXT NOT NULL,
            to_agent TEXT NOT NULL,
            subject TEXT,
            reason TEXT,
            status TEXT DEFAULT 'pending',
            resolved_at TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (pizza_id) REFERENCES pizzas(id)
        )
    ''')

    # ============================================================================
    # PROJECT TRACKING
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS project_items (
            id TEXT PRIMARY KEY,
            item_type TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            priority TEXT,
            owner TEXT,
            started_at TEXT,
            completed_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS project_milestones (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            target_date TEXT,
            status TEXT DEFAULT 'pending',
            items_completed INTEGER,
            items_total INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ============================================================================
    # ORGANIZATION STRUCTURE
    # ============================================================================

    c.execute('''
        CREATE TABLE IF NOT EXISTS agents (
            name TEXT PRIMARY KEY,
            role TEXT NOT NULL,
            team TEXT,
            model_tier TEXT,
            status TEXT DEFAULT 'idle',
            direct_reports TEXT,
            reports_to TEXT,
            specialty TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS teams (
            name TEXT PRIMARY KEY,
            leader TEXT NOT NULL,
            member_count INTEGER,
            focus_area TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()

# ============================================================================
# GENERIC CRUD OPERATIONS
# ============================================================================

def insert_record(table: str, data: Dict) -> int:
    """Insert record into any table."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    columns = ', '.join(data.keys())
    placeholders = ', '.join(['?' for _ in data])
    sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

    c.execute(sql, tuple(data.values()))
    conn.commit()
    last_id = c.lastrowid
    conn.close()

    return last_id

def query_records(table: str, where: str = None, limit: int = None) -> List[Dict]:
    """Query records from any table."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    sql = f"SELECT * FROM {table}"
    if where:
        sql += f" WHERE {where}"
    if limit:
        sql += f" LIMIT {limit}"

    c.execute(sql)
    records = [dict(row) for row in c.fetchall()]
    conn.close()

    return records

def update_record(table: str, set_data: Dict, where: str) -> int:
    """Update records in any table."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    set_clause = ', '.join([f"{k} = ?" for k in set_data.keys()])
    sql = f"UPDATE {table} SET {set_clause} WHERE {where}"

    c.execute(sql, tuple(set_data.values()))
    conn.commit()
    rows_affected = c.rowcount
    conn.close()

    return rows_affected

def delete_record(table: str, where: str) -> int:
    """Delete records from any table."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    sql = f"DELETE FROM {table} WHERE {where}"
    c.execute(sql)
    conn.commit()
    rows_affected = c.rowcount
    conn.close()

    return rows_affected

# ============================================================================
# LEGACY STANDUP FUNCTIONS (COMPATIBILITY)
# ============================================================================

def create_standup(standup_id: str, topic: str, participants: List[str]) -> Dict:
    """Create a new standup session."""
    participants_json = json.dumps(participants)
    now = datetime.utcnow().isoformat() + "Z"

    insert_record('standups', {
        'id': standup_id,
        'topic': topic,
        'started_at': now,
        'participants': participants_json,
        'status': 'active'
    })

    return {
        "id": standup_id,
        "topic": topic,
        "started_at": now,
        "participants": participants,
        "status": "active"
    }

def add_message(standup_id: str, speaker: str, turn: int, message: str) -> Dict:
    """Add a message to standup discussion."""
    timestamp = datetime.utcnow().isoformat() + "Z"

    insert_record('standup_messages', {
        'standup_id': standup_id,
        'speaker': speaker,
        'turn': turn,
        'message': message,
        'timestamp': timestamp
    })

    return {
        "speaker": speaker,
        "turn": turn,
        "message": message,
        "timestamp": timestamp
    }

def add_action_item(standup_id: str, description: str, owner: str = None, priority: str = "medium") -> Dict:
    """Add an action item extracted from discussion."""
    item_id = insert_record('action_items', {
        'standup_id': standup_id,
        'description': description,
        'owner': owner,
        'priority': priority,
        'status': 'pending'
    })

    return {
        "id": item_id,
        "standup_id": standup_id,
        "description": description,
        "owner": owner,
        "priority": priority,
        "status": "pending"
    }

def get_standup(standup_id: str) -> Optional[Dict]:
    """Get standup details."""
    records = query_records('standups', f"id = '{standup_id}'")
    if not records:
        return None

    standup = records[0]
    standup['participants'] = json.loads(standup['participants'])
    return standup

def get_messages(standup_id: str) -> List[Dict]:
    """Get all messages from a standup."""
    return query_records('standup_messages', f"standup_id = '{standup_id}'")

def get_action_items(standup_id: str) -> List[Dict]:
    """Get action items from a standup."""
    return query_records('action_items', f"standup_id = '{standup_id}'")

def end_standup(standup_id: str, duration_seconds: int) -> Dict:
    """End a standup session."""
    now = datetime.utcnow().isoformat() + "Z"

    update_record('standups', {
        'ended_at': now,
        'duration_seconds': duration_seconds,
        'status': 'completed'
    }, f"id = '{standup_id}'")

    return {
        "standup_id": standup_id,
        "ended_at": now,
        "duration_seconds": duration_seconds,
        "status": "completed"
    }

def update_action_item(item_id: int, status: str, completed_at: str = None) -> Dict:
    """Update action item status."""
    if status == "completed" and not completed_at:
        completed_at = datetime.utcnow().isoformat() + "Z"

    update_record('action_items', {
        'status': status,
        'completed_at': completed_at
    }, f"id = {item_id}")

    return {
        "id": item_id,
        "status": status,
        "completed_at": completed_at
    }

def get_recent_standups(limit: int = 10) -> List[Dict]:
    """Get recent standups."""
    records = query_records('standups', limit=limit)
    for s in records:
        s['participants'] = json.loads(s['participants'])
    return records

if __name__ == "__main__":
    init_db()
    print("✅ Boring DAO database initialized with complete schema")
    print("\nTables created:")
    print("  STANDUPS: standups, standup_messages, action_items")
    print("  PIZZAS: pizzas, pizza_status_updates, pizza_metrics")
    print("  PHASE 4: phase4_optimization, turtle_assignments, resource_recycling, ml_predictions")
    print("  BUDGET: budget_daily, cost_logs, cost_estimates")
    print("  GOVERNANCE: governance_decisions, budget_alerts, security_incidents, risk_assessments")
    print("  AGENTS: agent_sessions, agent_status, agent_relationships")
    print("  PROTOCOL: protocol_messages, escalations")
    print("  ORGANIZATION: project_items, project_milestones, agents, teams")
