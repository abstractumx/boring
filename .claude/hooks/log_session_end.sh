#!/bin/bash
# Log session end event to status directory for audit trail
# Captures agent name, session duration, and outcome

BASE_DIR="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"
mkdir -p "$BASE_DIR/.claude/status"

TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
SESSION_ID="${CLAUDE_SESSION_ID:-$(uuidgen)}"
AGENT_NAME="${CLAUDE_AGENT_NAME:-unknown}"

# Try to extract agent name from active agent's prompt file if not set
if [ "$AGENT_NAME" = "unknown" ]; then
  if [ -f "$BASE_DIR/.claude/active_agent.txt" ]; then
    AGENT_NAME=$(cat "$BASE_DIR/.claude/active_agent.txt" 2>/dev/null || echo "unknown")
  fi
fi

# Generate unique filename (avoid collisions on fast sessions)
COUNTER=0
STATUS_FILE="$BASE_DIR/.claude/status/session_end_${TIMESTAMP}_${AGENT_NAME}.json"
while [ -f "$STATUS_FILE" ] && [ $COUNTER -lt 100 ]; do
  COUNTER=$((COUNTER + 1))
  STATUS_FILE="$BASE_DIR/.claude/status/session_end_${TIMESTAMP}_${AGENT_NAME}_${COUNTER}.json"
done

# Write session end record with agent metadata
python3 << EOF
import json
import os
from datetime import datetime

record = {
    "event": "SESSION_END",
    "timestamp": "$TIMESTAMP",
    "session_id": "$SESSION_ID",
    "agent_name": "$AGENT_NAME",
    "status": "clean_stop",
    "notes": "Agent session completed normally."
}

# Write to status file
with open("$STATUS_FILE", "w") as f:
    json.dump(record, f, indent=2)
EOF

exit 0
