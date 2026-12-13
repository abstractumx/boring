import { useCallback, useState } from 'react'
import { Globe2, MessagesSquare, BookOpenCheck, ShieldCheck } from 'lucide-react'
import { usePolling } from '../hooks/usePolling'
import { fetchAudit, fetchFlows, fetchJournal, fetchRoster, fetchThreads } from '../api/client'
import type { Audit, Flows, PizzaJournal, Roster, Thread } from '../comms/types'
import Globe from '../comms/Globe'
import ChatView from '../comms/ChatView'
import JournalView from '../comms/JournalView'
import AuditView from '../comms/AuditView'

type View = 'globe' | 'chat' | 'journal' | 'audit'

// Comms Center: one bus, four lenses. Data: /api/comms/* and /api/journal (comms.py).
export default function MessagesPage() {
  const [view, setView] = useState<View>('globe')
  const [presetTo, setPresetTo] = useState<string | null>(null)

  const rosterF = useCallback(() => fetchRoster(), [])
  const threadsF = useCallback(() => fetchThreads(), [])
  const flowsF = useCallback(() => fetchFlows(), [])
  const journalF = useCallback(() => fetchJournal(), [])
  const auditF = useCallback(() => fetchAudit(), [])

  const { data: roster } = usePolling<Roster | null>(rosterF, 60000, null)
  const { data: threads, refresh: refreshThreads } = usePolling<Thread[]>(threadsF, 4000, [])
  const { data: flows } = usePolling<Flows | null>(flowsF, 4000, null)
  const { data: journal } = usePolling<PizzaJournal[]>(journalF, 15000, [])
  const { data: audit, error: auditErr } = usePolling<Audit | null>(auditF, 30000, null)

  const awaiting = threads.reduce((n, t) => n + (t.awaiting.length ? 1 : 0), 0)
  const tabs: { id: View; label: string; Icon: any; badge?: number | string; badgeColor?: string }[] = [
    { id: 'globe', label: 'Globe', Icon: Globe2, badge: flows?.events.length },
    { id: 'chat', label: 'Agent Chat', Icon: MessagesSquare, badge: awaiting || undefined, badgeColor: '#ffb020' },
    { id: 'journal', label: 'Journal', Icon: BookOpenCheck, badge: journal.length || undefined },
    { id: 'audit', label: 'Audit', Icon: ShieldCheck, badge: audit ? audit.summary.high + audit.summary.medium || undefined : undefined, badgeColor: audit?.summary.high ? '#ff3b3b' : '#ffb020' },
  ]

  return (
    <div className="flex flex-col flex-1 overflow-hidden">
      <nav className="shrink-0 flex items-center gap-1 px-3 h-10 border-b border-slate-800 bg-slate-900/70">
        <span className="hud-title text-[11px] text-indigo-400 mr-3">Comms Center</span>
        {tabs.map(t => (
          <button key={t.id} onClick={() => setView(t.id)}
            className={`relative flex items-center gap-1.5 px-3 h-full text-xs transition-colors ${view === t.id ? 'text-indigo-300' : 'text-slate-500 hover:text-slate-200'}`}>
            <t.Icon size={13} />{t.label}
            {t.badge != null && <span className="font-mono text-[9px] px-1 rounded-sm" style={{ color: t.badgeColor ?? '#8aa4b8', background: `${t.badgeColor ?? '#8aa4b8'}1f` }}>{t.badge}</span>}
            {view === t.id && <span className="absolute bottom-0 left-2 right-2 h-px bg-indigo-400 shadow-[0_0_6px_#38e1ff]" />}
          </button>
        ))}
        <span className="ml-auto text-[10px] font-mono text-slate-600">
          {roster ? `${roster.agents.length} agents · ${Object.keys(roster.teams).length} teams` : 'connecting…'}
          {auditErr && <span className="text-red-400 ml-2">API offline</span>}
        </span>
      </nav>
      {view === 'globe' && <Globe roster={roster} flows={flows} onChat={a => { setPresetTo(a); setView('chat') }} />}
      {view === 'chat' && <ChatView roster={roster} threads={threads} pizzas={journal} presetTo={presetTo} onSent={refreshThreads} />}
      {view === 'journal' && <JournalView pizzas={journal} />}
      {view === 'audit' && <AuditView audit={audit} />}
    </div>
  )
}
