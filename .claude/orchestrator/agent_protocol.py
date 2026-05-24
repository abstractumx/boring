#!/usr/bin/env python3
"""
Agent Communication Protocol

Provides utilities for agents to:
- Request cost approval before expensive actions
- Request security review
- Escalate blockers to supervisors
- Send status updates
"""

import json
import time
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Optional


REPO_ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = REPO_ROOT / "inbox"


def send_cost_estimate_request(
    sender: str,
    task: str,
    estimated_tokens: int,
    estimated_cost_usd: float,
    priority: str = "MEDIUM"
) -> str:
    """
    Request CFO approval before expensive action.

    Returns: request_id (used to wait for approval)
    """
    request_id = f"cost-req-{sender}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    message = {
        "id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "type": "COST_ESTIMATE_REQUEST",
        "sender": sender,
        "receiver": "cfo",
        "task": task,
        "estimated_tokens": estimated_tokens,
        "estimated_cost_usd": round(estimated_cost_usd, 2),
        "priority": priority
    }

    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    msg_file = INBOX_DIR / f"{request_id}.json"
    with open(msg_file, "w") as f:
        json.dump(message, f, indent=2)

    return request_id


def send_security_review_request(
    sender: str,
    component: str,
    decision: str,
    concerns: str = ""
) -> str:
    """Request CISO security review before deployment."""
    request_id = f"sec-req-{sender}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    message = {
        "id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "type": "SECURITY_REVIEW",
        "sender": sender,
        "receiver": "ciso",
        "component": component,
        "decision": decision,
        "concerns": concerns
    }

    msg_file = INBOX_DIR / f"{request_id}.json"
    with open(msg_file, "w") as f:
        json.dump(message, f, indent=2)

    return request_id


def send_escalation(
    sender: str,
    supervisor: str,
    issue: str,
    blocking_reason: str,
    requested_decision: str
) -> str:
    """Escalate blocker to supervisor."""
    escalation_id = f"esc-{sender}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    message = {
        "id": escalation_id,
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "type": "ESCALATION",
        "sender": sender,
        "receiver": supervisor,
        "issue": issue,
        "blocking_reason": blocking_reason,
        "requested_decision": requested_decision
    }

    msg_file = INBOX_DIR / f"{escalation_id}.json"
    with open(msg_file, "w") as f:
        json.dump(message, f, indent=2)

    return escalation_id


def wait_for_approval(request_id: str, timeout_seconds: int = 300) -> Optional[Dict]:
    """
    Wait for approval response to a request (cost/security/escalation).

    Returns the approval message or None if timed out.
    """
    start_time = time.time()

    while time.time() - start_time < timeout_seconds:
        # Look for corresponding approval/denial message
        for response_file in INBOX_DIR.glob(f"*approval*.json"):
            try:
                with open(response_file) as f:
                    msg = json.load(f)
                    if msg.get("source_request") == request_id:
                        return msg
            except Exception:
                pass

        # Also check for direct responses
        for response_file in INBOX_DIR.glob(f"*response*.json"):
            try:
                with open(response_file) as f:
                    msg = json.load(f)
                    if msg.get("source_request") == request_id or msg.get("response_to") == request_id:
                        return msg
            except Exception:
                pass

        time.sleep(5)  # Poll every 5 seconds

    return None


def is_approved(response: Dict) -> bool:
    """Check if response is an approval."""
    msg_type = response.get("type", "")
    decision = response.get("decision", "").upper()

    return (
        ("APPROVAL" in msg_type and "DENIED" not in msg_type) or
        (decision == "APPROVED")
    )


def is_denied(response: Dict) -> bool:
    """Check if response is a denial."""
    msg_type = response.get("type", "")
    decision = response.get("decision", "").upper()

    return (
        ("DENIAL" in msg_type or "REJECTION" in msg_type) or
        (decision == "DENIED" or decision == "REJECTED")
    )


def estimate_cost(tokens: int, model: str = "claude-opus-4-7") -> float:
    """Estimate USD cost for token usage."""
    # Pricing (per million tokens)
    model_rates = {
        "claude-opus-4-7": {"input": 0.015, "output": 0.075},
        "claude-sonnet-4-6": {"input": 0.003, "output": 0.015},
        "claude-haiku-4-5-20251001": {"input": 0.00080, "output": 0.0024},
    }
    rates = model_rates.get(model, model_rates["claude-sonnet-4-6"])

    # Rough split: 70% input, 30% output
    input_tokens = int(tokens * 0.7)
    output_tokens = int(tokens * 0.3)
    cost = (input_tokens * rates["input"] + output_tokens * rates["output"]) / 1_000_000

    return round(cost, 4)


# Example usage pattern for agents
def agent_workflow_with_approval(
    agent_id: str,
    supervisor: str,
    task: str,
    estimated_tokens: int,
    model: str = "claude-opus-4-7"
):
    """
    Example agent workflow showing cost-consultation protocol:

    1. Agent checks if task is expensive
    2. If yes, request approval from supervisor
    3. Wait for response
    4. Only proceed if approved
    5. Execute task
    6. Log actual cost
    """
    cost = estimate_cost(estimated_tokens, model)

    print(f"🔍 Estimating cost for '{task}'")
    print(f"   Tokens: {estimated_tokens}, Cost: ${cost:.4f}")

    # Expensive tasks need approval
    if estimated_tokens > 5000:
        print(f"💰 Cost exceeds 5K tokens, requesting {supervisor} approval...")

        request_id = send_cost_estimate_request(
            sender=agent_id,
            task=task,
            estimated_tokens=estimated_tokens,
            estimated_cost_usd=cost,
            priority="HIGH"
        )

        approval = wait_for_approval(request_id, timeout_seconds=60)

        if not approval:
            print(f"❌ Approval timed out after 60 seconds")
            return False

        if is_denied(approval):
            print(f"❌ Request denied: {approval.get('reason', 'No reason given')}")
            return False

        print(f"✅ Approved! Notes: {approval.get('notes', '')}")

    else:
        print(f"✅ Cost is acceptable, proceeding without approval")

    # Now execute the task
    print(f"▶️  Executing task: {task}")
    return True
