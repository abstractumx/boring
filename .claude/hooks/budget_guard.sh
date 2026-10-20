#!/bin/bash
# Budget guard: warn/block Bash commands when approaching daily token cap

BASE_DIR="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

# Daily token cap from config (100K tokens)
DAILY_CAP=100000
WARN_THRESHOLD=75000      # 75% of cap
BLOCK_THRESHOLD=100000    # 100% of cap (hard limit)

# Determine if this is a read-only/safe command
COMMAND="$CLAUDE_TOOL_INPUT_COMMAND"

# List of safe commands that should never be blocked
SAFE_PATTERNS=(
  "^ls"
  "^cat"
  "^grep"
  "^find"
  "^pwd"
  "^date"
  "^head"
  "^tail"
  "^wc"
  "^du"
  "^df"
  "^stat"
  "^file"
  "^which"
  "^echo"
)

# Check if command is safe (read-only)
IS_SAFE=0
for pattern in "${SAFE_PATTERNS[@]}"; do
  if [[ "$COMMAND" =~ $pattern ]]; then
    IS_SAFE=1
    break
  fi
done

# If it's a safe command, always allow through
if [ $IS_SAFE -eq 1 ]; then
  exit 0
fi

# Calculate current daily spend from cost logs
CURRENT_SPEND=0
TODAY=$(date -u +"%Y-%m-%d")

# Sum all tokens from today's cost logs
if [ -d "$BASE_DIR/.claude/cost_logs" ]; then
  for cost_file in "$BASE_DIR/.claude/cost_logs"/*"$TODAY"*.json; do
    if [ -f "$cost_file" ]; then
      tokens=$(python3 -c "
import json
try:
  data = json.load(open('$cost_file'))
  tokens = data.get('input_tokens', 0) + data.get('output_tokens', 0)
  print(tokens)
except:
  print(0)
" 2>/dev/null || echo "0")
      CURRENT_SPEND=$((CURRENT_SPEND + tokens))
    fi
  done
fi

# Check against thresholds
if [ $CURRENT_SPEND -ge $BLOCK_THRESHOLD ]; then
  # Hard block at 100%
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_budget_guard_block.txt" << EOF
BUDGET_GUARD_BLOCK | $TIMESTAMP | budget_guard | daily_cap_exceeded
Current spend: $CURRENT_SPEND tokens
Daily cap: $DAILY_CAP tokens
Requested command: $COMMAND
Status: BLOCKED (hard limit reached)
Action required: Wait until next UTC day or get Founder override via .claude/alerts/
EOF
  exit 2
elif [ $CURRENT_SPEND -ge $WARN_THRESHOLD ]; then
  # Soft warning at 75% but allow through
  mkdir -p "$BASE_DIR/.claude/alerts"
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  REMAINING=$((DAILY_CAP - CURRENT_SPEND))
  cat > "$BASE_DIR/.claude/alerts/${TIMESTAMP}_budget_guard_warn.txt" << EOF
BUDGET_GUARD_WARN | $TIMESTAMP | budget_guard | approaching_daily_cap
Current spend: $CURRENT_SPEND tokens
Daily cap: $DAILY_CAP tokens
Remaining: $REMAINING tokens ($(echo "scale=1; $REMAINING * 100 / $DAILY_CAP" | bc)% of cap)
Requested command: $COMMAND
Status: ALLOWED (soft warning)
Note: Approaching daily budget limit. Consider deferring non-critical work.
EOF
  exit 0
fi

# Under threshold, allow through
exit 0
