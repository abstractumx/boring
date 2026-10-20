#!/usr/bin/env python3
"""
Agent Autonomous Daemon
Each agent runs this to listen to their inbox and act autonomously.

Usage:
  python agent_daemon.py --agent=cfo --interval=30
  python agent_daemon.py --agent=cto --interval=45
"""

import json
import sys
import os
import time
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional
import argparse

try:
    from anthropic import Anthropic
except ImportError:
    print("❌ Anthropic SDK not installed")
    sys.exit(1)

client = Anthropic()

# Setup paths
REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / "agents"
INBOX_DIR = REPO_ROOT / "inbox"
STATUS_DIR = REPO_ROOT / "status"
LOGS_DIR = REPO_ROOT / "logs"

LOGS_DIR.mkdir(parents=True, exist_ok=True)
STATUS_DIR.mkdir(parents=True, exist_ok=True)
INBOX_DIR.mkdir(parents=True, exist_ok=True)


def log(agent_id: str, message: str):
    """Log to agent-specific log file."""
    timestamp = datetime.now(timezone.utc).isoformat()
    log_line = f"[{timestamp}] {message}"
    print(f"[{agent_id.upper()}] {message}")

    agent_log = LOGS_DIR / f"agent_{agent_id}.log"
    with open(agent_log, "a") as f:
        f.write(log_line + "\n")


def update_agent_status(agent_id: str, status: str, current_task: str = ""):
    """Update agent status file for founder dashboard."""
    status_file = STATUS_DIR / f"{agent_id}_status.json"

    status_data = {
        "agent": agent_id,
        "status": status,
        "current_task": current_task,
        "last_active": datetime.now(timezone.utc).isoformat(),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    with open(status_file, "w") as f:
        json.dump(status_data, f, indent=2)


def load_agent_prompt(agent_id: str) -> Optional[str]:
    """Load agent's system prompt."""
    prompt_file = AGENTS_DIR / agent_id / "prompt.md"
    if prompt_file.exists():
        return prompt_file.read_text()
    return None


def get_agent_inbox(agent_id: str) -> List[Dict]:
    """Get all messages in inbox directed at this agent."""
    messages = []
    if not INBOX_DIR.exists():
        return messages

    for msg_file in INBOX_DIR.glob("*.json"):
        try:
            with open(msg_file) as f:
                msg = json.load(f)
                # Check if message is for this agent
                if msg.get("receiver") == agent_id or msg.get("target_agent") == agent_id:
                    messages.append(msg)
        except Exception:
            pass

    return messages


def send_inbox_message(sender: str, receiver: str, msg_type: str, content: Dict) -> bool:
    """Send a message to another agent via inbox."""
    msg_id = f"{msg_type.lower()}-{sender}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    message = {
        "id": msg_id,
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "type": msg_type,
        "sender": sender,
        "receiver": receiver,
        **content
    }

    msg_file = INBOX_DIR / f"{msg_id}.json"
    with open(msg_file, "w") as f:
        json.dump(message, f, indent=2)

    return True


def invoke_agent_thinking(agent_id: str, prompt: str, context: str, model: str = "claude-opus-5-5") -> Optional[str]:
    """Invoke agent's thinking to make autonomous decision."""
    try:
        response = client.messages.create(
            model=model,
            max_tokens=16000,
            system=prompt,
            messages=[{"role": "user", "content": context}]
        )

        return "".join(b.text for b in response.content if b.type == "text") or None
    except Exception as e:
        return None


def process_cost_estimate_request(agent_id: str, prompt: str, message: Dict) -> bool:
    """CFO processes a cost estimate request from another agent."""
    if agent_id != "cfo":
        return False

    context = f"""
You are the CFO. An agent has requested approval for an expensive task.

REQUESTER: {message.get('sender')}
TASK: {message.get('task')}
ESTIMATED TOKENS: {message.get('estimated_tokens')}
ESTIMATED COST: ${message.get('estimated_cost_usd', 0):.2f}
PRIORITY: {message.get('priority', 'MEDIUM')}

DECISION:
1. Is this within today's budget? (Daily cap: 100K tokens)
2. Is the cost reasonable for the value?
3. Can we defer this to a cheaper model?

Respond with:
- APPROVED / DENIED
- Brief justification
- If approved, any cost constraints?
"""

    decision = invoke_agent_thinking(agent_id, prompt, context, model="claude-opus-5-5")

    if decision and "APPROVED" in decision:
        send_inbox_message(
            sender="cfo",
            receiver=message['sender'],
            msg_type="COST_APPROVAL",
            content={
                "source_request": message.get('id'),
                "decision": "APPROVED",
                "notes": decision[:500]
            }
        )
        log("cfo", f"✅ Approved cost request from {message['sender']}")
        return True
    else:
        send_inbox_message(
            sender="cfo",
            receiver=message['sender'],
            msg_type="COST_DENIAL",
            content={
                "source_request": message.get('id'),
                "decision": "DENIED",
                "reason": decision[:500] if decision else "Budget exceeded"
            }
        )
        log("cfo", f"❌ Denied cost request from {message['sender']}")
        return True


def process_security_review(agent_id: str, prompt: str, message: Dict) -> bool:
    """CISO processes a security review request."""
    if agent_id != "ciso":
        return False

    context = f"""
You are the CISO. An agent has requested security review for a technical decision.

REQUESTER: {message.get('sender')}
COMPONENT: {message.get('component', 'Unknown')}
DECISION: {message.get('decision')}
SECURITY_CONCERNS: {message.get('concerns', 'None specified')}

REVIEW:
1. Are there known vulnerabilities?
2. Does this follow secure design patterns?
3. Are there compliance implications?

Respond with:
- APPROVED / REJECTED
- Key security findings
- Required mitigations (if any)
"""

    decision = invoke_agent_thinking(agent_id, prompt, context, model="claude-opus-5-5")

    if decision and "APPROVED" in decision:
        send_inbox_message(
            sender="ciso",
            receiver=message['sender'],
            msg_type="SECURITY_APPROVAL",
            content={
                "source_request": message.get('id'),
                "decision": "APPROVED",
                "notes": decision[:500]
            }
        )
        log("ciso", f"✅ Approved security review from {message['sender']}")
        return True
    else:
        send_inbox_message(
            sender="ciso",
            receiver=message['sender'],
            msg_type="SECURITY_REJECTION",
            content={
                "source_request": message.get('id'),
                "decision": "REJECTED",
                "reason": decision[:500] if decision else "Security concerns found"
            }
        )
        log("ciso", f"❌ Rejected security review from {message['sender']}")
        return True


def process_escalation(agent_id: str, prompt: str, message: Dict) -> bool:
    """Supervisor (CEO/CTO/etc) processes escalation from agent."""

    context = f"""
You are a supervisor. An agent has escalated a blocker to you.

AGENT: {message.get('sender')}
ISSUE: {message.get('issue')}
BLOCKING_REASON: {message.get('blocking_reason')}
REQUESTED_DECISION: {message.get('requested_decision')}

Analyze the situation and provide:
1. Root cause of the blocker
2. Your decision/guidance
3. Next steps for the agent

Be clear and actionable.
"""

    guidance = invoke_agent_thinking(agent_id, prompt, context, model="claude-opus-5-5")

    if guidance:
        send_inbox_message(
            sender=agent_id,
            receiver=message['sender'],
            msg_type="ESCALATION_RESPONSE",
            content={
                "source_escalation": message.get('id'),
                "decision": guidance[:1000]
            }
        )
        log(agent_id, f"📋 Responded to escalation from {message['sender']}")
        return True

    return False


def run_agent_cycle(agent_id: str) -> int:
    """Run one polling cycle for an agent."""
    update_agent_status(agent_id, "polling")

    # Load agent prompt
    prompt = load_agent_prompt(agent_id)
    if not prompt:
        log(agent_id, f"❌ Prompt not found for {agent_id}")
        return 1

    # Get agent's inbox
    inbox = get_agent_inbox(agent_id)

    if not inbox:
        update_agent_status(agent_id, "idle")
        return 0

    log(agent_id, f"📬 Found {len(inbox)} messages in inbox")

    for message in inbox:
        msg_type = message.get("type")
        msg_id = message.get("id")

        update_agent_status(agent_id, "processing", f"Message: {msg_type}")
        log(agent_id, f"  📨 Processing {msg_type} from {message.get('sender')}")

        # Route to appropriate handler
        if msg_type == "COST_ESTIMATE_REQUEST" and agent_id == "cfo":
            process_cost_estimate_request(agent_id, prompt, message)
            # Delete processed message
            (INBOX_DIR / f"{msg_id}.json").unlink(missing_ok=True)

        elif msg_type == "SECURITY_REVIEW" and agent_id == "ciso":
            process_security_review(agent_id, prompt, message)
            (INBOX_DIR / f"{msg_id}.json").unlink(missing_ok=True)

        elif msg_type == "ESCALATION" and agent_id in ["ceo", "cto", "cfo", "ciso", "cro", "legal"]:
            # Supervisors respond to escalations
            if message.get('receiver') == agent_id:
                process_escalation(agent_id, prompt, message)
                (INBOX_DIR / f"{msg_id}.json").unlink(missing_ok=True)

    update_agent_status(agent_id, "idle")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Agent autonomous daemon")
    parser.add_argument("--agent", required=True, help="Agent ID (cfo, ciso, cto, etc)")
    parser.add_argument("--interval", type=int, default=30, help="Polling interval in seconds")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    args = parser.parse_args()

    agent_id = args.agent.lower()
    interval = args.interval

    log(agent_id, f"🚀 Agent daemon started (polling every {interval}s)")
    update_agent_status(agent_id, "starting")

    try:
        if args.once:
            run_agent_cycle(agent_id)
        else:
            while True:
                run_agent_cycle(agent_id)
                time.sleep(interval)

    except KeyboardInterrupt:
        log(agent_id, "⏹️  Agent daemon stopped")
        update_agent_status(agent_id, "stopped")
        sys.exit(0)
    except Exception as e:
        log(agent_id, f"❌ Fatal error: {e}")
        update_agent_status(agent_id, "error")
        sys.exit(1)


if __name__ == "__main__":
    main()
