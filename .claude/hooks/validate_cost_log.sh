#!/bin/bash
# Validate cost log entries against schema when written

set -e

# Only process files inside .claude/cost_logs/
if [[ ! "$CLAUDE_TOOL_INPUT_FILE_PATH" =~ \.claude/cost_logs/ ]]; then
  exit 0
fi

COST_LOG_FILE="$CLAUDE_TOOL_INPUT_FILE_PATH"
BASE_DIR="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

# Check file exists
if [ ! -f "$COST_LOG_FILE" ]; then
  exit 0
fi

# Validate JSON is parseable
if ! python3 -c "import json; json.load(open('$COST_LOG_FILE'))" 2>/dev/null; then
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_cost_log_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | cost_log_validator | invalid_json
File: $COST_LOG_FILE
Error: JSON is not valid or parseable.
Action required: Fix JSON syntax and retry write.
EOF
  exit 2
fi

# Validate required fields exist (date, agent, task_id, model, input_tokens, output_tokens, cost_usd)
REQUIRED_FIELDS=("date" "agent" "task_id" "model" "input_tokens" "output_tokens" "cost_usd")
for field in "${REQUIRED_FIELDS[@]}"; do
  if ! python3 -c "import json; data = json.load(open('$COST_LOG_FILE')); assert '$field' in data" 2>/dev/null; then
    mkdir -p "$BASE_DIR/.claude/alerts"
    TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_cost_log_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | cost_log_validator | missing_field_$field
File: $COST_LOG_FILE
Error: Required field '$field' is missing.
Required fields: date, agent, task_id, model, input_tokens, output_tokens, cost_usd
Action required: Add missing field and retry write.
EOF
    exit 2
  fi
done

# Validate model is one of the approved models
if ! python3 -c "
import json
data = json.load(open('$COST_LOG_FILE'))
approved_models = ['claude-opus-5-5', 'claude-sonnet-5-5', 'claude-haiku-4-5-20251001', 'claude-haiku-4-5']
assert data.get('model') in approved_models, f\"Model {data.get('model')} not in approved set\"
" 2>/dev/null; then
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  MODEL=$(python3 -c "import json; print(json.load(open('$COST_LOG_FILE')).get('model', 'unknown'))" 2>/dev/null || echo "unknown")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_cost_log_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | cost_log_validator | invalid_model
File: $COST_LOG_FILE
Error: Model '$MODEL' is not in the approved set.
Approved models: claude-opus-5-5, claude-sonnet-5-5, claude-haiku-4-5-20251001, claude-haiku-4-5
Action required: Use an approved model and retry write.
EOF
  exit 2
fi

# Validate numeric fields are non-negative
if ! python3 -c "
import json
data = json.load(open('$COST_LOG_FILE'))
assert data.get('input_tokens', 0) >= 0, 'input_tokens must be non-negative'
assert data.get('output_tokens', 0) >= 0, 'output_tokens must be non-negative'
assert data.get('cost_usd', 0) >= 0, 'cost_usd must be non-negative'
" 2>/dev/null; then
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_cost_log_validation_fail.txt" << EOF
HOOK_VALIDATION_FAIL | $TIMESTAMP | cost_log_validator | negative_numeric_values
File: $COST_LOG_FILE
Error: Numeric fields (input_tokens, output_tokens, cost_usd) must be non-negative.
Action required: Correct negative values and retry write.
EOF
  exit 2
fi

exit 0
