#!/usr/bin/env python3
"""
Boring DAO Task Database Operations
Handles all task execution tracking, approvals, and status updates
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

DB_PATH = Path(__file__).resolve().parents[2] / "src" / "data" / "boringdao.db"


def get_db():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def create_task(task_id: str, task_type: str, title: str, description: str = "",
                assignee: str = "", priority: str = "MEDIUM", deadline: str = "",
                requires_approval: bool = False, metadata: Dict = None) -> bool:
    """Create new task in database"""
    try:
        conn = get_db()
        conn.execute("""
            INSERT INTO tasks
            (id, type, title, description, assignee, priority, status, deadline, requires_approval, metadata)
            VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?, ?, ?)
        """, (task_id, task_type, title, description, assignee, priority, deadline,
              requires_approval, json.dumps(metadata) if metadata else None))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error creating task: {e}")
        return False


def log_execution(task_id: str, agent_id: str, tokens: int, duration: float,
                  model: str, cost_usd: float = 0, output: str = "", status: str = "COMPLETED") -> bool:
    """Log agent execution for a task"""
    try:
        conn = get_db()
        conn.execute("""
            INSERT INTO task_executions
            (task_id, agent_id, duration_seconds, tokens_used, cost_usd, model, output, status, completed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (task_id, agent_id, duration, tokens, cost_usd, model, output[:5000], status))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error logging execution: {e}")
        return False


def log_approval(task_id: str, reviewer: str, decision: str, duration: float = 0, notes: str = "") -> bool:
    """Log approval decision from council member"""
    try:
        conn = get_db()
        conn.execute("""
            INSERT INTO task_approvals
            (task_id, reviewer_agent, decision, duration_seconds, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (task_id, reviewer, decision, duration, notes))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error logging approval: {e}")
        return False


def update_task_status(task_id: str, new_status: str, changed_by: str = "orchestrator", reason: str = "") -> bool:
    """Update task status and log change"""
    try:
        conn = get_db()
        cursor = conn.cursor()

        # Get current status
        cursor.execute("SELECT status FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        old_status = row['status'] if row else None

        # Update task
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))

        # Log status change
        cursor.execute("""
            INSERT INTO task_status_log
            (task_id, old_status, new_status, changed_by, reason)
            VALUES (?, ?, ?, ?, ?)
        """, (task_id, old_status, new_status, changed_by, reason))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error updating status: {e}")
        return False


def get_task(task_id: str) -> Optional[Dict]:
    """Get task details"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    except Exception as e:
        print(f"❌ Error fetching task: {e}")
        return None


def get_task_status(task_id: str) -> str:
    """Get current task status"""
    task = get_task(task_id)
    return task['status'] if task else 'UNKNOWN'


def get_task_approvals(task_id: str) -> List[Dict]:
    """Get all approvals for a task"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM task_approvals WHERE task_id = ? ORDER BY reviewed_at DESC
        """, (task_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"❌ Error fetching approvals: {e}")
        return []


def get_pending_approvals() -> List[Dict]:
    """Get tasks waiting for approval"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM tasks
            WHERE status = 'AWAITING_APPROVAL' AND requires_approval = 1
            ORDER BY created_at DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"❌ Error fetching pending approvals: {e}")
        return []


def get_agent_metrics(agent_id: str, days: int = 1) -> Dict:
    """Get performance metrics for an agent"""
    try:
        conn = get_db()
        cursor = conn.cursor()

        # Total tasks completed
        cursor.execute("""
            SELECT COUNT(*) as count, SUM(tokens_used) as tokens, AVG(duration_seconds) as avg_duration
            FROM task_executions
            WHERE agent_id = ? AND completed_at > datetime('now', '-' || ? || ' days')
        """, (agent_id, days))

        result = cursor.fetchone()
        conn.close()

        return {
            "agent": agent_id,
            "tasks_completed": result['count'] or 0,
            "tokens_used": result['tokens'] or 0,
            "avg_duration_seconds": result['avg_duration'] or 0
        }
    except Exception as e:
        print(f"❌ Error getting metrics: {e}")
        return {}


def get_tasks_by_status(status: str, limit: int = 20) -> List[Dict]:
    """Get all tasks with a specific status"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC LIMIT ?
        """, (status, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"❌ Error fetching tasks: {e}")
        return []


def get_dashboard_summary() -> Dict:
    """Get summary stats for dashboard"""
    try:
        conn = get_db()
        cursor = conn.cursor()

        # Count by status
        cursor.execute("""
            SELECT status, COUNT(*) as count FROM tasks GROUP BY status
        """)
        status_counts = {row['status']: row['count'] for row in cursor.fetchall()}

        # Total tokens today
        cursor.execute("""
            SELECT SUM(tokens_used) as total FROM task_executions
            WHERE completed_at > datetime('now', 'start of day')
        """)
        tokens_today = cursor.fetchone()['total'] or 0

        # Approval SLA
        cursor.execute("""
            SELECT AVG(duration_seconds) as avg_time FROM task_approvals
            WHERE reviewed_at > datetime('now', '-1 day')
        """)
        avg_approval_time = cursor.fetchone()['avg_time'] or 0

        conn.close()

        return {
            "tasks_pending": status_counts.get('PENDING', 0),
            "tasks_in_progress": status_counts.get('IN_PROGRESS', 0),
            "tasks_awaiting_approval": status_counts.get('AWAITING_APPROVAL', 0),
            "tasks_completed": status_counts.get('COMPLETED', 0),
            "tokens_used_today": int(tokens_today),
            "avg_approval_seconds": round(avg_approval_time, 1)
        }
    except Exception as e:
        print(f"❌ Error getting summary: {e}")
        return {}
