# Dashboard API reference

The Flask API behind the Founder console: [`founder_dashboard_server.py`](founder_dashboard_server.py), on
`http://127.0.0.1:8765` (`BORING_API_PORT`). The console (Vite, `:5173`) proxies `/api` to it.

**Updated 2026-12-31.** This page replaces the May 2026 description of a three-panel dashboard; the endpoints it
listed no longer exist. Start the stack with `make up` or `make console` (see the [README](../../README.md#quick-start)).

The API is a local tool for one person and has no login. Because a message can spend money, it answers only
this machine: it listens on `127.0.0.1`, and every request is refused with 403 when its `Host` is not
`localhost` / `127.0.0.1` or when it carries an `Origin` from another site (a web page calling it from the
browser). Tools that send no `Origin` (curl, the command line) pass.

## The Round Table (the Founder's scope, D-021)

| Method | Path | Returns |
|---|---|---|
| GET | `/api/table` | The eight seats and the Orchestrator DAO, the threads at the table with their state (`queued`, `running`, `closed`), who still owes a reply, and why a seat failed in the last cycle that tried |
| GET | `/api/table/seats/<seat_id>` | One seat: what it said, what it owes, the decisions it took part in. 404 below the C-level |
| GET | `/api/table/decisions` | Decisions from `memory/decisions.log` with their participants |
| POST | `/api/comms/send` | Writes a Founder message. Body: `text` (max 8,000 characters), `receivers` (`orchestrator`, `council` or seats), optional `intent`, `priority`, `thread_id`, `in_reply_to`. 400 for a receiver below the C-level. The answer carries `cycle`: `started`, `behind` (a cycle is running; this message is next), `queued` (reason `no_api_key`) or `none` (FYI: no reply asked) |

## Cycles and spend

| Method | Path | Returns |
|---|---|---|
| GET | `/api/cycle/state` | `running`, `scope`, `can_run` and `reason` (`no_api_key`), `model`, `effort`; `queue` (messages waiting, seats that owe, failures); `last` (the last cycle: calls, spend, outcome per message); `spend` (today against the daily and per-cycle caps, per seat) |
| POST | `/api/cycle/run` | Starts a cycle over every Founder message still waiting. 409 when the API has no key |
| GET | `/api/status-bar` | Header and footer of the console: `status` (`running`, `ready`, `no api key`), today's spend and cap, calls, messages waiting, alerts |
| GET | `/api/cost-logs` | Every entry of the cost ledger |

## Organization and messages

| Method | Path | Returns |
|---|---|---|
| GET | `/api/comms/roster` | Teams, agents, groups, intents, priorities, message families |
| GET | `/api/comms/messages` | The message bus, normalized (`?limit=`, default 200) |
| GET | `/api/comms/threads` | The bus grouped in threads |
| GET | `/api/comms/flows` | Who wrote to whom, counted |
| GET | `/api/comms/audit` | Protocol audit: messages against the roster, the inbox README and the validator |
| GET | `/api/messages` | Operations feed inside the Founder's scope: table talk and pizza bridge events |
| POST | `/api/messages` | Older compose box; writes a valid envelope to a table receiver |
| GET | `/api/agents` | Agent status files (`status/*_status.json`) |
| GET | `/api/decisions` | Last 20 lines of `decisions.log` |
| GET | `/api/kanban` | Task board from `tasks/` |

## PizzaForge

| Method | Path | Returns |
|---|---|---|
| GET | `/api/pizzas`, `/api/pizzas/<name>` | Pizzas (features) and their state files |
| GET | `/api/archive` | Delivered, recycled and trashed pizzas |
| GET | `/api/journal` | Per-pizza delivery journal |

## System

| Method | Path | Returns |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/machine` | CPU/RAM load and how much work can run in parallel (not a token limit) |
| GET | `/api/config` | `config.yaml` |

## Not live

These still answer, with constants or with state files last written in May 2026. The console no longer relies on
the last three; all are due for removal in Phase 5 (gap G-42):

| Method | Path | Note |
|---|---|---|
| GET | `/api/governance` | Constant figures |
| GET | `/api/pizzaforge` | Constant figures |
| GET | `/api/cycle`, `/api/utilization`, `/api/orchestrator-status` | Old `workflow_state/` files |
| GET | `/` | The inline HTML page that predates the React console |

## How the key reaches the API

Only through the environment of the process, exported by `make up`. `serve()` starts Flask with
`load_dotenv=False`: with `python-dotenv` installed Flask would otherwise read the nearest `.env` by itself, and
any API started from the repository would hold the key (found and fixed on 2026-12-31, gap G-74).
