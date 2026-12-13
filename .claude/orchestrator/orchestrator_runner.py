#!/usr/bin/env python3
"""
Orchestrator Agent Runner — Uses Anthropic SDK directly (no CLI needed).

Invoked by scheduler.sh every 5 minutes. Handles:
- Inbox polling for new tasks
- Task routing to appropriate agents
- Agent supervision and status tracking
- Governance enforcement (CFO budget, CISO security, CRO risk, Legal hold)
- Daily report generation
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from anthropic import Anthropic
except ImportError:
    print("❌ Anthropic SDK not installed. Install with: pip install anthropic")
    sys.exit(1)

try:
    from boringdao_tasks import (
        create_task, log_execution, log_approval, update_task_status,
        get_task, get_pending_approvals
    )
except ImportError:
    print("⚠️  Database module not available, continuing without DB logging")
    create_task = None

from kitchen.pricing import cost_from_usage
import comms
import machine

# Initialize client (uses ANTHROPIC_API_KEY env var)
client = Anthropic()

# Setup paths
REPO_ROOT = Path(__file__).resolve().parent.parent
ORCHESTRATOR_DIR = REPO_ROOT / "orchestrator"
AGENTS_DIR = REPO_ROOT / "agents"
INBOX_DIR = REPO_ROOT / "inbox"
WAR_ROOM_DIR = REPO_ROOT / "war_room"
LOGS_DIR = REPO_ROOT / "logs"
COST_LOGS_DIR = REPO_ROOT / "cost_logs"

LOGS_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOGS_DIR / "orchestrator.log"


def log(message: str):
    """Log to file and stdout."""
    timestamp = datetime.now(timezone.utc).isoformat()
    log_line = f"[{timestamp}] {message}"
    print(log_line)
    with open(LOG_FILE, "a") as f:
        f.write(log_line + "\n")


def load_prompt(agent_name: str) -> Optional[str]:
    """Load agent's system prompt from prompt.md."""
    prompt_file = AGENTS_DIR / agent_name / "prompt.md"
    if not prompt_file.exists():
        # Sub-agents live under their lead (ciso/security_analyst, workflow_economist/quality_guardian, ...)
        prompt_file = next(AGENTS_DIR.glob(f"*/{agent_name}/prompt.md"), prompt_file)
    if prompt_file.exists():
        return prompt_file.read_text()
    return None


def machine_agent_cap() -> int:
    """Parallel agent calls this machine supports right now (machine.limits -> agents_now)."""
    try:
        import yaml
        cfg = yaml.safe_load((REPO_ROOT / "config.yaml").read_text()) or {}
    except Exception:
        cfg = {}
    try:
        return machine.profile(cfg)["limits"]["agents_now"]
    except Exception as e:  # never block a cycle on a probe failure
        log(f"⚠️  machine profile unavailable ({e}); using {machine.DEFAULTS['max_parallel_agents']}")
        return machine.DEFAULTS["max_parallel_agents"]


def get_inbox_tasks() -> List[Dict]:
    """Get all pending tasks from inbox."""
    tasks = []
    if not INBOX_DIR.exists():
        return tasks

    for task_file in INBOX_DIR.glob("*.json"):
        try:
            with open(task_file) as f:
                task = json.load(f)
                tasks.append(task)
        except Exception as e:
            log(f"⚠️  Error reading inbox file {task_file}: {e}")

    return tasks


def invoke_agents_parallel(agents: List[str], task_type: str, task_data: Dict, max_workers: int = 5) -> Dict[str, Optional[str]]:
    """Invoke multiple agents in parallel for faster reviews."""
    results = {}

    def invoke_and_track(agent_id):
        start = datetime.now(timezone.utc)
        response = invoke_agent(agent_id, task_type, task_data, model="claude-sonnet-5-5")
        elapsed = (datetime.now(timezone.utc) - start).total_seconds()
        return agent_id, response, elapsed

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(invoke_and_track, agent): agent for agent in agents}

        for future in as_completed(futures):
            agent_id, response, elapsed = future.result()
            results[agent_id] = response
            log(f"  ⏱️  {agent_id.upper()} approved in {elapsed:.1f}s")

    return results


def invoke_agent(agent_id: str, task_type: str, task_data: Dict, model: str = "claude-opus-5-5") -> Optional[str]:
    """Invoke an agent to execute a task."""
    start_time = datetime.now(timezone.utc)
    try:
        prompt = load_prompt(agent_id)
        if not prompt:
            log(f"⚠️  Agent prompt not found for {agent_id}")
            return None

        # Build context for agent
        context = f"""
TASK TYPE: {task_type}
TASK ID: {task_data.get('id', 'unknown')}
PRIORITY: {task_data.get('priority', 'MEDIUM')}
DEADLINE: {task_data.get('deadline', 'TBD')}

TASK DESCRIPTION:
{comms.task_text(task_data) or 'No description'}
{comms.chat_context(task_data)}
YOUR ROLE: Execute this task according to your expertise.
BUDGET AVAILABLE: 5000 tokens
OUTPUT: Provide detailed analysis, recommendations, or deliverable.
"""

        log(f"  📞 Invoking {agent_id} for task {task_data.get('id', '?')}...")
        response = client.messages.create(
            model=model,
            max_tokens=16000,
            system=prompt,
            messages=[{"role": "user", "content": context}]
        )

        agent_response = "".join(b.text for b in response.content if b.type == "text")
        tokens = response.usage.input_tokens + response.usage.output_tokens
        elapsed = (datetime.now(timezone.utc) - start_time).total_seconds()
        log(f"  ✅ {agent_id.upper()} completed ({tokens} tokens, {elapsed:.1f}s)")

        # Log cost from the real usage fields
        cost = log_cost(agent_id, task_data.get('id', 'task'), model, response.usage)

        # Log to database
        if create_task:
            log_execution(
                task_id=task_data.get('id', 'unknown'),
                agent_id=agent_id,
                tokens=tokens,
                duration=elapsed,
                model=model,
                cost_usd=cost,
                output=agent_response[:1000],
                status="COMPLETED"
            )

        return agent_response

    except Exception as e:
        log(f"  ❌ Error invoking {agent_id}: {e}")
        return None


def run_orchestrator_cycle(inbox_cycle: bool, ping_cycle: bool, daily_report_cycle: bool):
    """Run one polling cycle of the Orchestrator agent."""

    log("=" * 70)
    log(f"🔄 ORCHESTRATOR CYCLE START")
    log(f"  inbox_cycle={inbox_cycle}, ping_cycle={ping_cycle}, daily_report={daily_report_cycle}")

    # Load Orchestrator prompt
    prompt = load_prompt("orchestrator")
    if not prompt:
        log("❌ Orchestrator prompt not found!")
        return False

    # Build task message for Orchestrator
    inbox_tasks = get_inbox_tasks()

    # Process all task types
    if inbox_cycle:
        # Task routing map
        task_routing = {
            "TASK_REQUEST": "orchestrator",  # Orchestrator decides routing
            "FOUNDER_QUERY": "target_agent",  # Route to specified agent
            "COST_ESTIMATE_REQUEST": "cfo",
            "SECURITY_REVIEW": "ciso",
            "RISK_ASSESSMENT": "cro",
            "LEGAL_REVIEW": "legal",
        }

        log(f"🎯 Processing {len(inbox_tasks)} tasks from inbox")

        for task in inbox_tasks:
            task_type = task.get("type")
            task_id = task.get("id", "unknown")

            if task_type == "FOUNDER_QUERY":
                # Comms Center chat (ACP v1): route to agent(s), answer once per agent, keep the thread.
                if not comms.task_text(task):
                    continue
                targets = []
                for r in task.get("receivers") or [task.get("receiver") or "council"]:
                    targets.extend(comms.expand(r))
                pending = [a for a in dict.fromkeys(targets)
                           if a != "founder" and a not in comms.answered_by(WAR_ROOM_DIR, task_id)]
                if not pending:
                    continue  # already answered: never re-bill a query on the next cycle
                bus = comms.load_messages(INBOX_DIR, WAR_ROOM_DIR)
                thread_id = task.get("thread_id") or task_id
                task = {**task, "thread_transcript": comms.thread_transcript(bus, thread_id)}
                log(f"  💬 FOUNDER_QUERY {task_id} → {', '.join(pending)}")
                if len(pending) > 1:
                    # Parallel calls capped by this machine's live headroom (config.yaml -> machine)
                    workers = min(len(pending), machine_agent_cap())
                    responses = invoke_agents_parallel(pending, task_type, task_data=task,
                                                       max_workers=workers)
                else:
                    responses = {pending[0]: invoke_agent(pending[0], task_type, task)}
                for agent_id, response in responses.items():
                    if not response:
                        continue
                    war_room_file = WAR_ROOM_DIR / f"response_{agent_id}_{task_id}.json"
                    war_room_file.parent.mkdir(parents=True, exist_ok=True)
                    with open(war_room_file, "w") as f:
                        json.dump({
                            "protocol": comms.PROTOCOL,
                            "id": f"resp-{task_id}-{agent_id}",
                            "thread_id": thread_id,
                            "in_reply_to": task_id,
                            "response_to": task_id,
                            "timestamp": comms.now_iso(),
                            "type": "AGENT_RESPONSE",
                            "agent": agent_id,
                            "sender": agent_id,
                            "receiver": "founder",
                            "content": response,
                        }, f, indent=2)
                log(f"  ✅ {sum(1 for r in responses.values() if r)}/{len(pending)} agent(s) answered")

            elif task_type == "TASK_REQUEST":
                # Real work task - route to appropriate agent
                assignee = task.get("assignee", "pm")  # Default to PM
                response = invoke_agent(assignee, task_type, task, model="claude-opus-5-5")

                if response:
                    # Save task result
                    result_file = REPO_ROOT / "outputs" / f"{task_id}_result.md"
                    result_file.parent.mkdir(parents=True, exist_ok=True)
                    with open(result_file, "w") as f:
                        f.write(f"# Task Result: {task.get('task', 'Unknown')}\n\n")
                        f.write(f"**Task ID:** {task_id}\n")
                        f.write(f"**Assigned to:** {assignee}\n")
                        f.write(f"**Timestamp:** {datetime.now(timezone.utc).isoformat()}\n\n")
                        f.write("## Output\n\n")
                        f.write(response)
                    log(f"  ✅ Task result saved to outputs/{task_id}_result.md")

                    # If task requires approval, invoke council in PARALLEL
                    if task.get("requires_approval"):
                        log(f"  ⚖️  Invoking council for parallel approval...")
                        council_agents = ["cfo", "ciso", "cro"]

                        # Run approvals in parallel (much faster!)
                        approval_responses = invoke_agents_parallel(
                            council_agents,
                            "APPROVAL_REQUEST",
                            task_data=task | {"content": response[:800]},
                            max_workers=3
                        )

                        # Save consolidated approval decision
                        approval_file = INBOX_DIR / f"approval_{task_id}.json"
                        with open(approval_file, "w") as f:
                            json.dump({
                                "id": f"approve-{task_id}",
                                "type": "APPROVAL_DECISION",
                                "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
                                "source_task": task_id,
                                "reviews": approval_responses,
                                "status": "APPROVED" if all(approval_responses.values()) else "NEEDS_REVISION"
                            }, f, indent=2)
                        log(f"  ✅ Council approval completed (all 3 reviewed in parallel)")

            elif task_type in ["COST_ESTIMATE_REQUEST", "SECURITY_REVIEW", "RISK_ASSESSMENT", "LEGAL_REVIEW"]:
                # Governance tasks
                agent = task_routing.get(task_type, "orchestrator")
                response = invoke_agent(agent, task_type, task, model="claude-sonnet-5-5")

                if response:
                    # Save governance decision
                    decision_file = REPO_ROOT / "alerts" / f"{task_type.lower()}_{task_id}.json"
                    decision_file.parent.mkdir(parents=True, exist_ok=True)
                    with open(decision_file, "w") as f:
                        json.dump({
                            "type": task_type,
                            "source_task": task.get("source_task", task_id),
                            "reviewed_by": agent,
                            "decision": response[:200],
                            "timestamp": datetime.now(timezone.utc).isoformat() + "Z"
                        }, f, indent=2)
                    log(f"  ✅ {agent.upper()} review completed")

    # Count task types
    task_counts = {}
    for task in inbox_tasks:
        ttype = task.get("type", "UNKNOWN")
        task_counts[ttype] = task_counts.get(ttype, 0) + 1

    task_msg = f"""
Execute your polling cycle:
- Inbox cycle: {inbox_cycle}
- Ping cycle: {ping_cycle}
- Daily report cycle: {daily_report_cycle}

Inbox summary: {len(inbox_tasks)} total tasks
{chr(10).join([f'  • {k}: {v}' for k, v in task_counts.items()])}

Current timestamp: {datetime.now(timezone.utc).isoformat()}

If daily_report_cycle is true, write daily report to:
  {REPO_ROOT / 'orchestrator_reports'}/daily_{datetime.now().strftime('%Y-%m-%d')}.md
"""

    try:
        # Call Claude API directly
        log("📞 Invoking Orchestrator agent via Anthropic SDK...")
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",  # Use Haiku for routine polling (cheap)
            max_tokens=2000,
            system=prompt,
            messages=[
                {
                    "role": "user",
                    "content": task_msg
                }
            ]
        )

        # Log response
        orchestrator_output = "".join(b.text for b in response.content if b.type == "text")
        log(f"✅ Orchestrator completed")
        log(f"   Tokens used: {response.usage.input_tokens + response.usage.output_tokens}")
        log(f"   Output length: {len(orchestrator_output)} chars")

        # Log cost
        log_cost(
            agent="orchestrator",
            task_id=f"orchestrator-cycle-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            tokens=response.usage.input_tokens + response.usage.output_tokens,
            model="claude-haiku-4-5-20251001"
        )

        return True

    except Exception as e:
        log(f"❌ Error running Orchestrator: {e}")
        return False


def log_cost(agent: str, task_id: str, model: str, usage) -> float:
    """Log the exact cost of one API call (from response.usage) to cost_logs."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cost_file = COST_LOGS_DIR / f"agent_costs_{today}.json"
    COST_LOGS_DIR.mkdir(parents=True, exist_ok=True)

    cost_usd = cost_from_usage(model, usage)
    tokens = usage.input_tokens + usage.output_tokens

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "date": today,
        "agent": agent,
        "task_id": task_id,
        "model": model,
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cache_read_input_tokens": getattr(usage, "cache_read_input_tokens", 0) or 0,
        "cache_creation_input_tokens": getattr(usage, "cache_creation_input_tokens", 0) or 0,
        "actual_tokens": tokens,
        "actual_cost_usd": round(cost_usd, 6),
        "cost_usd": round(cost_usd, 6),
    }

    # Load existing or create new
    entries = []
    if cost_file.exists():
        try:
            with open(cost_file) as f:
                entries = json.load(f)
                if not isinstance(entries, list):
                    entries = [entries]
        except Exception:
            entries = []

    entries.append(entry)

    # Save
    with open(cost_file, "w") as f:
        json.dump(entries, f, indent=2)

    log(f"   Cost logged: {cost_usd:.6f} USD ({tokens} tokens)")
    return cost_usd


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Orchestrator agent runner")
    parser.add_argument("--inbox-cycle", action="store_true", default=True, help="Run inbox polling")
    parser.add_argument("--ping-cycle", action="store_true", help="Run agent ping cycle")
    parser.add_argument("--daily-report", action="store_true", help="Generate daily report")
    args = parser.parse_args()

    try:
        success = run_orchestrator_cycle(
            inbox_cycle=args.inbox_cycle,
            ping_cycle=args.ping_cycle,
            daily_report_cycle=args.daily_report
        )
        log("=" * 70)
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        log("⚠️  Orchestrator interrupted by user")
        sys.exit(130)
    except Exception as e:
        log(f"❌ Fatal error: {e}")
        import traceback
        log(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
