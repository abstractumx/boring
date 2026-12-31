// Round table read model: mirrors comms.round_table() / comms.seat() and /api/table/*.
import type { Envelope } from '../comms/types'

export interface Live { status: string; activity: string; timestamp: string | null }

export interface Member {
  id: string; name: string; title: string; veto: string | null; chat: boolean
  said: number; last_spoke: string | null; awaiting: number; live?: Live
}

export interface TableThread {
  thread_id: string; subject: string; started: string | null; updated: string | null
  participants: string[]; awaiting: string[]; answered: string[]
  priority: string | null; intent: string | null; messages: Envelope[]
  channel: 'orchestrator' | 'table'
  // running: a cycle is asking the seats now · queued: waiting for a cycle · closed: nothing owed
  state: 'running' | 'queued' | 'closed'
  open_ids: string[]
  failures: Record<string, string>   // seat -> why the last cycle could not get its reply
}

export interface CycleOutcome {
  type: string; at: string; answered: string[]; failed: Record<string, string>; state: string; note?: string
}

// Mirrors GET /api/cycle/state.
export interface CycleState {
  running: boolean; scope: string[] | null
  can_run: boolean; reason: 'no_api_key' | null
  model: string | null; effort: string | null
  queue: { open: number; owed_by: string[]; failed: Record<string, Record<string, string>>; other: number }
  last: {
    started: string | null; finished: string | null; ok: boolean | null; error: string | null
    scope: string[] | null; calls: number | null; spent_usd: number | null; left: number | null
    messages: Record<string, CycleOutcome> | null
  } | null
  spend: {
    today_usd: number; daily_cap_usd: number; cycle_cap_usd: number; calls_today: number; tokens_today: number; pct: number
    by_agent: Record<string, { calls: number; tokens: number; usd: number }>
  }
}

export const usd = (v: number | null | undefined, digits = 4) => (typeof v === 'number' ? `$${v.toFixed(digits)}` : '—')

export interface RoundTableData {
  seats: Member[]; orchestrator: Member; threads: TableThread[]
  shown_messages: number; off_table_messages: number
}

export interface Decision {
  date: string; id: string; category: string; title: string; rationale: string; status: string; participants: string[]
}

export interface SeatDetail {
  id: string; name: string; title: string; veto: string | null
  brief: { title?: string; reports_to?: string; authority?: string; mandate?: string }
  said: Envelope[]; heard: Envelope[]; said_count: number; heard_count: number
  awaiting: { thread_id: string; subject: string; since: string | null }[]
  peers: { id: string; count: number }[]
  live: Live; decisions: Decision[]
}

export const NAMES: Record<string, string> = {
  founder: 'Founder', orchestrator: 'Orchestrator DAO', council: 'the whole table',
  ceo: 'CEO', coo: 'COO', cto: 'CTO', cio: 'CIO', ciso: 'CISO', cro: 'CRO', cfo: 'CFO', legal: 'Legal',
}
export const nameOf = (id: string) => NAMES[id] ?? id
