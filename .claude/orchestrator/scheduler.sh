#!/bin/bash
# Orchestrator scheduler — called by launchd every 5 minutes.
# Invokes Orchestrator via Python SDK (no CLI needed)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_FILE="$REPO_ROOT/.claude/logs/orchestrator.log"
PROMPT_FILE="$REPO_ROOT/.claude/agents/orchestrator/prompt.md"

mkdir -p "$REPO_ROOT/.claude/logs"

TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
CURRENT_MIN=$(date +%M | sed 's/^0*//')   # strip leading zero for arithmetic
CURRENT_HOUR=$(date -u +%H | sed 's/^0*//')
CURRENT_DAY=$(date +%Y-%m-%d)

# Default all cycles off
INBOX_CYCLE=true
PING_CYCLE=false
DAILY_REPORT_CYCLE=false

# 30-minute cycle: trigger at minute 0 or 30
if [[ -z "$CURRENT_MIN" || "$CURRENT_MIN" -eq 0 || "$CURRENT_MIN" -eq 30 ]]; then
  PING_CYCLE=true
fi

# 17:00 UTC daily report: trigger in the 17:00–17:04 UTC window
if [[ "$CURRENT_HOUR" -eq 17 && ( -z "$CURRENT_MIN" || "$CURRENT_MIN" -lt 5 ) ]]; then
  DAILY_REPORT_CYCLE=true
fi

echo "[$TIMESTAMP] scheduler: inbox=$INBOX_CYCLE ping=$PING_CYCLE daily_report=$DAILY_REPORT_CYCLE" >> "$LOG_FILE"

# Update resource utilization based on actual agent activity
python3 "$SCRIPT_DIR/update_resource_utilization.py" >> "$LOG_FILE" 2>&1

# Update orchestrator status (daemon health, polling cycles, inbox metrics)
python3 "$SCRIPT_DIR/update_orchestrator_status.py" >> "$LOG_FILE" 2>&1

# Dispatch pending tasks to Maestro (if any CEO/CTO requests are in inbox)
python3 "$SCRIPT_DIR/dispatch_to_maestro.py" >> "$LOG_FILE" 2>&1

# Enforce governance constraints on running pizzas
python3 "$SCRIPT_DIR/cfo_budget_enforcement.py" >> "$LOG_FILE" 2>&1
python3 "$SCRIPT_DIR/ciso_security_enforcement.py" >> "$LOG_FILE" 2>&1
python3 "$SCRIPT_DIR/cro_risk_enforcement.py" >> "$LOG_FILE" 2>&1

# Build the task message
TASK_MSG=$(cat <<EOF
Run your scheduled polling cycle for $TIMESTAMP:
- Inbox cycle: $INBOX_CYCLE
- Ping cycle: $PING_CYCLE
- Daily report cycle: $DAILY_REPORT_CYCLE

If daily_report is true, write the report to:
  $REPO_ROOT/.claude/orchestrator_reports/daily_${CURRENT_DAY}.md
EOF
)

# Invoke Orchestrator via Claude CLI if available; log outcome either way
if command -v claude &>/dev/null; then
  SESSION_ID="orchestrator-$(date +%s)"
  claude \
    --session-id "$SESSION_ID" \
    --system-prompt-file "$PROMPT_FILE" \
    --no-attach \
    "$TASK_MSG" >> "$LOG_FILE" 2>&1
  EXIT_CODE=$?
  echo "[$TIMESTAMP] scheduler: claude exited with code $EXIT_CODE" >> "$LOG_FILE"
else
  echo "[$TIMESTAMP] scheduler: claude CLI not found — skipping agent invocation" >> "$LOG_FILE"
  EXIT_CODE=0
fi

exit $EXIT_CODE
