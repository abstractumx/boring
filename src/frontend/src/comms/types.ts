// Comms Center types: mirror .claude/orchestrator/comms.py (ACP v1).

export type TeamId = 'founder' | 'council' | 'ops' | 'security' | 'economist' | 'kitchen'
export type Family = 'chat' | 'governance' | 'task' | 'pizza' | 'escalation' | 'economist' | 'health' | 'legal' | 'other'

export interface Agent {
  id: string; name: string; team: TeamId; title: string
  veto: string | null; side: 'dao' | 'forge'; chat: boolean
}

export interface Roster {
  teams: Record<TeamId, { label: string; side: string }>
  agents: Agent[]
  groups: Record<string, string[]>
  intents: string[]
  priorities: string[]
  families: Family[]
}

export interface Envelope {
  id: string; thread_id: string; in_reply_to: string | null
  timestamp: string | null; ts_ok: boolean
  sender: string; receivers: string[]
  type: string; family: Family
  intent: string | null; priority: string | null
  body: string; refs: Record<string, string>; source: string; protocol: string | null
}

export interface Thread {
  thread_id: string; subject: string; started: string | null; updated: string | null
  participants: string[]; awaiting: string[]; answered: string[]
  priority: string | null; intent: string | null; messages: Envelope[]
}

export interface FlowEvent { id: string; ts: string | null; from: string; to: string[]; type: string; family: Family; body: string }
export interface Flows { edges: { from: string; to: string; count: number; families: Record<string, number> }[]; events: FlowEvent[] }

export interface Finding { severity: 'high' | 'medium' | 'low'; area: string; title: string; detail: string; fix: string; items: string[] }
export interface Audit {
  generated: string; summary: Record<'high' | 'medium' | 'low', number>; message_count: number
  findings: Finding[]
  registry: { type: string; family: Family; seen: number; documented: boolean; validated: boolean; senders: string[]; receivers: string[]; retired: boolean }[]
}

export interface JournalEvent { ts: string | null; kind: string; title: string; detail: string; approx: boolean; metrics: Record<string, any> }
export interface PizzaJournal {
  name: string; pizza_id: string | null; project: string; status: string; lifecycle: string | null
  bake_count: number; quality: number | null; quality_target: number | null
  tokens: number | null; budget: number | null; started: string | null; updated: string | null
  events: JournalEvent[]
}

export const TEAM_COLOR: Record<TeamId, string> = {
  founder: '#ffb020', council: '#38e1ff', ops: '#7feaff', security: '#ff7a7a', economist: '#b48cff', kitchen: '#3ddc84',
}

export const FAMILY_COLOR: Record<Family, string> = {
  chat: '#7feaff', governance: '#ffb020', task: '#9fb86a', pizza: '#3ddc84', escalation: '#ff3b3b',
  economist: '#b48cff', health: '#5f7d96', legal: '#e9d36b', other: '#8aa4b8',
}

export const FAMILY_LABEL: Record<Family, string> = {
  chat: 'Chat', governance: 'Governance', task: 'Tasks', pizza: 'Pizza bridge', escalation: 'Escalation',
  economist: 'Economist', health: 'Health', legal: 'Legal', other: 'Other',
}

export function fmtTime(ts: string | null | undefined, withDate = true) {
  if (!ts) return '—'
  const d = new Date(ts)
  if (isNaN(d.getTime())) return ts
  return withDate
    ? d.toLocaleString(undefined, { month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit' })
    : d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

export function ago(ts: string | null | undefined) {
  if (!ts) return ''
  const s = (Date.now() - new Date(ts).getTime()) / 1000
  if (s < 60) return 'just now'
  if (s < 3600) return `${Math.floor(s / 60)}m ago`
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`
  return `${Math.floor(s / 86400)}d ago`
}
