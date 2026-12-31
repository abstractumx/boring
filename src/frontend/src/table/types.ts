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
}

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
