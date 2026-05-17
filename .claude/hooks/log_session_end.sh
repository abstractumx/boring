#!/bin/bash
# Log session end event to status directory for audit trail

BASE_DIR="/Users/ss777/Desktop/template-setup"
mkdir -p "$BASE_DIR/.claude/status"

TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
SESSION_ID="${CLAUDE_SESSION_ID:-$(uuidgen)}"
STATUS_FILE="$BASE_DIR/.claude/status/session_end_${TIMESTAMP}.json"

# Write session end record
python3 << EOF
import json
import os

record = {
    "event": "SESSION_END",
    "timestamp": "$TIMESTAMP",
    "session_id": "$SESSION_ID",
    "status": "clean_stop",
    "notes": "Agent session completed normally."
}

# Write to status file
with open("$STATUS_FILE", "w") as f:
    json.dump(record, f, indent=2)
EOF

exit 0
