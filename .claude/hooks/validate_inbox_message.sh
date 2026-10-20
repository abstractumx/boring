#!/bin/bash
# Validate inbox messages against schema when written

set -e

# Only process files inside .claude/inbox/
if [[ ! "$CLAUDE_TOOL_INPUT_FILE_PATH" =~ \.claude/inbox/ ]]; then
  exit 0
fi

INBOX_FILE="$CLAUDE_TOOL_INPUT_FILE_PATH"
BASE_DIR="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

# Check file exists
if [ ! -f "$INBOX_FILE" ]; then
  exit 0
fi

# Validate JSON is parseable
if ! python3 -c "import json; json.load(open('$INBOX_FILE'))" 2>/dev/null; then
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_inbox_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | inbox_validator | invalid_json
File: $INBOX_FILE
Error: JSON is not valid or parseable.
Action required: Fix JSON syntax and retry write.
EOF
  exit 2
fi

# Validate required fields exist
REQUIRED_FIELDS=("id" "timestamp" "sender" "receiver" "type")
for field in "${REQUIRED_FIELDS[@]}"; do
  if ! python3 -c "import json; data = json.load(open('$INBOX_FILE')); assert '$field' in data" 2>/dev/null; then
    mkdir -p "$BASE_DIR/.claude/alerts"
    TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_inbox_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | inbox_validator | missing_field_$field
File: $INBOX_FILE
Error: Required field '$field' is missing.
Required fields: id, timestamp, sender, receiver, type
Action required: Add missing field and retry write.
EOF
    exit 2
  fi
done

# Validate message type is in allowed set
ALLOWED_TYPES=("COST_ESTIMATE_REQUEST" "COST_APPROVAL" "COST_DENIAL" "TASK_REQUEST" "TASK_CLAIM" "TASK_CLAIM_CONFIRM" "TASK_COMPLETION" "TASK_PROGRESS_UPDATE" "TASK_HANDOFF" "TASK_REVIEW_REQUEST" "TASK_COMPLETE" "COLLABORATION_REQUEST" "COLLABORATION_ACCEPT" "STATUS_PING" "STATUS_PONG" "DECISION_LOG_ENTRY" "PAUSE_DIRECTIVE" "RESUME_DIRECTIVE" "BUDGET_ALERT" "PIZZA_COMPLETED" "PIZZA_VERIFIED" "PIZZA_REJECTED" "PIZZA_CANCELLED" "ECONOMIST_TRADEOFF_DECISION" "FOUNDER_MESSAGE" "PIZZA_REQUEST" "PIZZA_STATUS" "PIZZA_ALERT")
if ! python3 -c "
import json
data = json.load(open('$INBOX_FILE'))
allowed = ['COST_ESTIMATE_REQUEST', 'COST_APPROVAL', 'COST_DENIAL', 'TASK_REQUEST', 'TASK_CLAIM', 'TASK_CLAIM_CONFIRM', 'TASK_COMPLETION', 'TASK_PROGRESS_UPDATE', 'TASK_HANDOFF', 'TASK_REVIEW_REQUEST', 'TASK_COMPLETE', 'COLLABORATION_REQUEST', 'COLLABORATION_ACCEPT', 'STATUS_PING', 'STATUS_PONG', 'DECISION_LOG_ENTRY', 'PAUSE_DIRECTIVE', 'RESUME_DIRECTIVE', 'BUDGET_ALERT', 'PIZZA_COMPLETED', 'PIZZA_VERIFIED', 'PIZZA_REJECTED', 'PIZZA_CANCELLED', 'ECONOMIST_TRADEOFF_DECISION', 'FOUNDER_MESSAGE', 'PIZZA_REQUEST', 'PIZZA_STATUS', 'PIZZA_ALERT']
assert data.get('type') in allowed, f\"Message type {data.get('type')} not in allowed set\"
" 2>/dev/null; then
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  MSG_TYPE=$(python3 -c "import json; print(json.load(open('$INBOX_FILE')).get('type', 'unknown'))" 2>/dev/null || echo "unknown")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_inbox_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | inbox_validator | invalid_message_type
File: $INBOX_FILE
Error: Message type '$MSG_TYPE' is not in the allowed set.
Allowed types: COST_ESTIMATE_REQUEST, COST_APPROVAL, COST_DENIAL, TASK_REQUEST, TASK_CLAIM, TASK_CLAIM_CONFIRM, TASK_COMPLETION, TASK_PROGRESS_UPDATE, TASK_HANDOFF, TASK_REVIEW_REQUEST, TASK_COMPLETE, COLLABORATION_REQUEST, COLLABORATION_ACCEPT, STATUS_PING, STATUS_PONG, DECISION_LOG_ENTRY, PAUSE_DIRECTIVE, RESUME_DIRECTIVE, BUDGET_ALERT, PIZZA_COMPLETED, PIZZA_VERIFIED, PIZZA_REJECTED, PIZZA_CANCELLED, ECONOMIST_TRADEOFF_DECISION, FOUNDER_MESSAGE, PIZZA_REQUEST, PIZZA_STATUS, PIZZA_ALERT
Action required: Use correct message type and retry write.
EOF
  exit 2
fi

exit 0
