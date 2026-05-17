#!/bin/bash
# Orchestrator scheduler — called by launchd every 5 minutes.
# Invokes Orchestrator via Python SDK (no CLI needed)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_FILE="$REPO_ROOT/.claude/logs/orchestrator.log"
PROMPT_FILE="$REPO_ROOT/.claude/agents/orchestrator/prompt.md"
ENV_FILE="$REPO_ROOT/.env"

mkdir -p "$REPO_ROOT/.claude/logs"

# Load .env if it exists (for ANTHROPIC_API_KEY and other env vars)
if [ -f "$ENV_FILE" ]; then
  set -a  # Export all sourced vars
  source "$ENV_FILE"
  set +a  # Stop exporting
fi

# Ensure ANTHROPIC_API_KEY is exported (critical for agent authentication)
if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
  echo "⚠️  WARNING: ANTHROPIC_API_KEY not set! Agents will fail to authenticate." >> "$LOG_FILE"
fi

export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-}"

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

# Invoke Orchestrator via Python SDK (Anthropic SDK)
echo "[$TIMESTAMP] scheduler: invoking orchestrator_runner.py" >> "$LOG_FILE"
python3 "$SCRIPT_DIR/orchestrator_runner.py" \
  --inbox-cycle \
  --ping-cycle \
  --daily-report >> "$LOG_FILE" 2>&1
EXIT_CODE=$?
echo "[$TIMESTAMP] scheduler: orchestrator_runner.py exited with code $EXIT_CODE" >> "$LOG_FILE"

exit $EXIT_CODE
