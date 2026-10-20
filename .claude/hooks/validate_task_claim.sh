#!/bin/bash
# Validate task claims - prevent duplicate claims via atomic check

set -e

# Only process TASK_CLAIM messages in inbox
if [[ ! "$CLAUDE_TOOL_INPUT_FILE_PATH" =~ \.claude/inbox/ ]] || [[ ! "$CLAUDE_TOOL_INPUT_FILE_PATH" =~ TASK_CLAIM ]]; then
  exit 0
fi

CLAIM_FILE="$CLAUDE_TOOL_INPUT_FILE_PATH"
BASE_DIR="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

# Check file exists
if [ ! -f "$CLAIM_FILE" ]; then
  exit 0
fi

# Extract task_id from the claim message
TASK_ID=$(python3 -c "import json; data = json.load(open('$CLAIM_FILE')); print(data.get('task_id', ''))" 2>/dev/null)

if [ -z "$TASK_ID" ]; then
  # If no task_id in claim, that's a validation error
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_task_claim_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | task_claim_validator | missing_task_id
File: $CLAIM_FILE
Error: TASK_CLAIM message must include 'task_id' field.
Action required: Add task_id to the claim message and retry.
EOF
  exit 2
fi

# Check if task file exists in in_progress/ (would indicate already claimed)
if [ -f "$BASE_DIR/.claude/tasks/in_progress/${TASK_ID}_"* ] 2>/dev/null || [ -f "$BASE_DIR/.claude/tasks/in_progress/${TASK_ID}.json" ] 2>/dev/null; then
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  CLAIMING_AGENT=$(python3 -c "import json; data = json.load(open('$CLAIM_FILE')); print(data.get('sender', 'unknown'))" 2>/dev/null || echo "unknown")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_task_claim_collision.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | task_claim_validator | duplicate_claim
Task: $TASK_ID
Claiming agent: $CLAIMING_AGENT
Error: Task $TASK_ID is already claimed by another agent.
Action required: Choose a different unclaimed task or wait for this task to be released.
EOF
  exit 2
fi

exit 0
