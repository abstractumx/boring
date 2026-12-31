#!/usr/bin/env bash
# Local stack for BoringDAO × PizzaForge: the API (:8765) and the Founder console (:5173).
#
#   scripts/stack.sh up       start both (or restart them); loads .env into this shell only
#   scripts/stack.sh console  start both without reading .env: no key, nothing can be spent
#   scripts/stack.sh down     stop what `up` or `console` started
#   scripts/stack.sh status   what is running
#   scripts/stack.sh cycle    run one Orchestrator DAO cycle from the terminal
#
# The API key is read from .env by this shell and inherited by the API process.
# It is never printed, logged or written anywhere else.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUN="$ROOT/.local/run"                      # .local/ is gitignored
PY="$ROOT/.venv/bin/python"
VITE="$ROOT/src/frontend/node_modules/.bin/vite"
API_PORT="${BORING_API_PORT:-8765}"
WEB_PORT="${BORING_WEB_PORT:-5173}"

die() { echo "✗ $*" >&2; exit 1; }

load_env() {
  if [ -f "$ROOT/.env" ]; then
    # A line the shell cannot read must not stop the start: load what can be loaded and say so.
    set -a; set +eu
    # shellcheck disable=SC1091
    . "$ROOT/.env" || echo "· .env has a line the shell could not read; the rest was loaded."
    set -eu; set +a
    if [ "${ANTHROPIC_API_KEY:-}" = "sk-ant-your-key-here" ]; then
      echo "· .env still holds the placeholder key from env.example: starting without a key."
      unset ANTHROPIC_API_KEY
    fi
  else
    echo "· No .env file here: starting without an API key (messages will wait in the queue)."
    echo "  To add one:  cp env.example .env   and set ANTHROPIC_API_KEY"
  fi
  API_PORT="${BORING_API_PORT:-8765}"
  if [ -n "${CAP:-}" ]; then export BORING_DAILY_USD_CAP="$CAP"; fi
}

port_busy() { lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1; }

alive() { [ -f "$RUN/$1.pid" ] && kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null; }

stop_one() {
  local name="$1" file="$RUN/$1.pid"
  if alive "$name"; then
    kill "$(cat "$file")" 2>/dev/null || true
    echo "· stopped $name"
  fi
  if [ -f "$file" ]; then rm -f "$file"; fi
}

no_env() {   # console only: reads no secrets and makes sure the API process has none
  unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
  API_PORT="${BORING_API_PORT:-8765}"
}

up() {   # up key: with .env (the Founder's command).  up console: without it.
  local mode="${1:-key}"
  [ -x "$PY" ] || die "No virtualenv. Create it:  python3.11 -m venv .venv && .venv/bin/python -m pip install -e '.[dev]'"
  [ -x "$VITE" ] || die "Console dependencies are missing. Run:  (cd src/frontend && npm install)"
  if [ "$mode" = key ]; then load_env; else no_env; fi
  if alive api || alive web; then
    echo "· The stack is already running: restarting it."
    stop_one api
    stop_one web
    for _ in $(seq 1 20); do
      if port_busy "$API_PORT" || port_busy "$WEB_PORT"; then sleep 0.25; else break; fi
    done
  fi
  if port_busy "$API_PORT"; then die "Port $API_PORT is in use by another program. Stop it, then run 'make up' again."; fi
  if port_busy "$WEB_PORT"; then die "Port $WEB_PORT is in use by another program. Stop it, then run 'make up' again."; fi
  mkdir -p "$RUN"

  ( cd "$ROOT" && exec nohup "$PY" .claude/orchestrator/founder_dashboard_server.py ) >"$RUN/api.log" 2>&1 &
  echo $! >"$RUN/api.pid"
  ( cd "$ROOT/src/frontend" && exec nohup "$VITE" --port "$WEB_PORT" --strictPort ) >"$RUN/web.log" 2>&1 &
  echo $! >"$RUN/web.pid"

  local ok=""
  for _ in $(seq 1 40); do
    if curl -sf "http://127.0.0.1:$API_PORT/api/health" >/dev/null 2>&1; then ok=1; break; fi
    sleep 0.25
  done
  [ -n "$ok" ] || { stop_one api; stop_one web; die "The API did not start. See $RUN/api.log"; }

  echo "✓ API      http://127.0.0.1:$API_PORT   (log: .local/run/api.log)"
  echo "✓ Console  http://localhost:$WEB_PORT      (log: .local/run/web.log)"
  if [ "$mode" != key ]; then
    echo "· API key  not loaded (console only): messages wait in the queue, nothing is spent"
    echo "  To let the seats answer, run:  make up     (it restarts this stack with the key from .env)"
  elif [ -n "${ANTHROPIC_API_KEY:-}${ANTHROPIC_AUTH_TOKEN:-}" ]; then
    echo "✓ API key  present: sending a message starts a cycle and spends real money"
  else
    echo "· API key  missing: messages wait in the queue, nothing is spent"
  fi
  if [ -n "${BORING_DAILY_USD_CAP:-}" ]; then
    echo "✓ Cap      no model call may take today's spend over \$${BORING_DAILY_USD_CAP}"
  else
    echo "· Cap      daily and per-cycle caps from .claude/config.yaml (make up CAP=1 to lower the daily one)"
  fi
  echo "  Stop with:  make down"
}

down() {
  stop_one api
  stop_one web
  echo "✓ stack is down"
}

status() {   # reads no secrets: .env is not loaded here
  for name in api web; do
    if alive "$name"; then echo "✓ $name running (pid $(cat "$RUN/$name.pid"))"; else echo "· $name not started by make up"; fi
  done
  if port_busy "$API_PORT"; then echo "  port $API_PORT: listening"; else echo "  port $API_PORT: free"; fi
  if port_busy "$WEB_PORT"; then echo "  port $WEB_PORT: listening"; else echo "  port $WEB_PORT: free"; fi
}

cycle() {
  [ -x "$PY" ] || die "No virtualenv at .venv"
  load_env
  cd "$ROOT" && exec "$PY" .claude/orchestrator/orchestrator_runner.py "$@"
}

cmd="${1:-}"
shift || true
case "$cmd" in
  up) up key ;;
  console) up console ;;
  down) down ;;
  status) status ;;
  cycle) cycle "$@" ;;
  *) die "usage: scripts/stack.sh up|console|down|status|cycle" ;;
esac
