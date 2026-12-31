import { useEffect, useState } from 'react'
import { Activity, CircleDot, Flame, Gauge, Network, X, type LucideIcon } from 'lucide-react'
import { usePolling } from './hooks/usePolling'
import { fetchStatusBar } from './api/client'
import { MachinePanel } from './components/MachinePanel'
import { Brand, Meter, Status, Tabs, cx, type TabDef, type Tone } from './ui/kit'
import { go, useHashPath } from './ui/route'
import OverviewPage from './pages/OverviewPage'
import TableSection from './table/TableSection'
import PizzaforgePage from './pages/PizzaforgePage'
import JournalPage from './pages/JournalPage'
import KanbanPage from './pages/KanbanPage'
import SessionsPage from './pages/SessionsPage'
import UsagePage from './pages/UsagePage'
import WebSpherePage from './system/WebSpherePage'
import WiringPage from './system/WiringPage'
import AuditPage from './pages/AuditPage'
import SettingsPage from './pages/SettingsPage'

// Five sections, each with its own tabs. The URL hash is #/section/tab/arg.
interface Section { id: string; label: string; blurb: string; icon: LucideIcon; tabs: TabDef[] }

const SECTIONS: Section[] = [
  { id: 'overview', label: 'Overview', blurb: 'How the organization is doing right now', icon: Gauge,
    tabs: [{ id: 'pulse', label: 'Pulse' }, { id: 'workload', label: 'Workload' }] },
  { id: 'table', label: 'Round Table', blurb: 'You, the Orchestrator DAO and the C-level', icon: CircleDot,
    tabs: [{ id: 'table', label: 'The Table' }, { id: 'orchestrator', label: 'Orchestrator DAO' },
      { id: 'executives', label: 'Executives' }, { id: 'decisions', label: 'Decisions' }] },
  { id: 'forge', label: 'Forge', blurb: 'PizzaForge: what is baking and what was delivered', icon: Flame,
    tabs: [{ id: 'kitchen', label: 'Kitchen' }, { id: 'journal', label: 'Journal' }] },
  { id: 'ops', label: 'Operations', blurb: 'Missions, sessions and spend', icon: Activity,
    tabs: [{ id: 'missions', label: 'Missions' }, { id: 'log', label: 'Ops Log' }, { id: 'usage', label: 'Usage' }] },
  { id: 'system', label: 'System', blurb: 'How it is wired, and whether the wiring holds', icon: Network,
    tabs: [{ id: 'web', label: 'Command Web' }, { id: 'wiring', label: 'DAO ⇄ Forge' },
      { id: 'audit', label: 'Protocol Audit' }, { id: 'config', label: 'Config' }] },
]

function View({ section, tab, arg }: { section: string; tab: string; arg?: string }) {
  if (section === 'overview') return <OverviewPage tab={tab} />
  if (section === 'table') return <TableSection tab={tab} arg={arg} />
  if (section === 'forge') return tab === 'journal' ? <JournalPage /> : <PizzaforgePage />
  if (section === 'ops') return tab === 'missions' ? <KanbanPage /> : tab === 'log' ? <SessionsPage /> : <UsagePage />
  return tab === 'web' ? <WebSpherePage /> : tab === 'wiring' ? <WiringPage /> : tab === 'audit' ? <AuditPage /> : <SettingsPage />
}

export default function App() {
  const [s, t, arg] = useHashPath()
  const section = SECTIONS.find(x => x.id === s) ?? SECTIONS[0]
  const tab = section.tabs.find(x => x.id === t) ?? section.tabs[0]

  const [now, setNow] = useState(new Date())
  const [offlineDismissed, setOfflineDismissed] = useState(false)
  const { data: sb, error: sbErr, loading: sbLoading } = usePolling(fetchStatusBar, 5000, {} as any)

  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(id)
  }, [])

  const online = !sbErr && !sbLoading
  const offline = !!sbErr
  useEffect(() => { if (online) setOfflineDismissed(false) }, [online])

  const state = String(sb?.status ?? '').toLowerCase()
  const tokenPct = sb?.tokens_pct ?? 0
  const readiness: { tone: Tone; label: string } =
    offline ? { tone: 'bad', label: 'No signal' }
      : !state ? { tone: 'idle', label: 'Reading' }
        : state !== 'healthy' ? { tone: 'warn', label: state }
          : tokenPct >= 90 ? { tone: 'warn', label: 'Budget tight' } : { tone: 'good', label: 'Ready' }

  return (
    <div className="flex h-screen bg-canvas text-ink overflow-hidden">
      {/* rail: 233px */}
      <aside className="w-phi-10 shrink-0 flex flex-col border-r border-line">
        <div className="h-phi-8 shrink-0 flex items-center px-phi-5 border-b border-line"><Brand /></div>
        <nav aria-label="Sections" className="p-phi-3 space-y-phi-1">
          {SECTIONS.map(x => {
            const on = x.id === section.id
            return (
              <button key={x.id} onClick={() => go(x.id)} aria-current={on ? 'page' : undefined}
                className={cx('relative w-full h-phi-6 flex items-center gap-phi-4 px-phi-4 rounded-md text-sm transition-colors',
                  on ? 'bg-surface-2 text-ink font-medium' : 'text-ink-2 hover:bg-surface hover:text-ink')}>
                {on && <span className="absolute left-0 top-phi-3 bottom-phi-3 w-[2px] rounded-full bg-brass" />}
                <x.icon size={16} strokeWidth={1.6} className={on ? 'text-brass' : 'text-ink-3'} />
                {x.label}
              </button>
            )
          })}
        </nav>
        <div className="flex-1" />
        <MachinePanel />
      </aside>

      <div className="flex-1 min-w-0 flex flex-col">
        {/* header: 55px title row + 34px tabs = 89px */}
        <header className="shrink-0 h-phi-8 px-phi-6 flex flex-col border-b border-line">
          <div className="h-phi-7 flex items-center justify-between gap-phi-5">
            <div className="flex items-baseline gap-phi-4 min-w-0">
              <h1 className="display text-lg text-ink shrink-0">{section.label}</h1>
              <p className="text-xs text-ink-3 truncate">{section.blurb}</p>
            </div>
            <div className="flex items-center gap-phi-5 shrink-0">
              <Status tone={readiness.tone}><span className="capitalize">{readiness.label}</span></Status>
              <Status tone={online ? 'good' : offline ? 'bad' : 'idle'}>{online ? 'Uplink' : offline ? 'Uplink lost' : 'Connecting'}</Status>
              <span className="font-mono text-xs text-ink-2 tabular-nums" title={`Local ${now.toLocaleTimeString([], { hour12: false })}`}>
                {now.toISOString().slice(11, 19)} <span className="text-ink-3">UTC</span>
              </span>
            </div>
          </div>
          <Tabs label={`${section.label} views`} tabs={section.tabs} value={tab.id} onChange={id => go(`${section.id}/${id}`)} />
        </header>

        {offline && !offlineDismissed && (
          <div role="alert" className="shrink-0 flex items-center justify-between gap-phi-5 px-phi-6 py-phi-3 border-b border-bad/40 bg-bad/10 text-sm">
            <Status tone="bad">Backend unreachable on :8765. Showing the last data received; retrying every 5 s.</Status>
            <button onClick={() => setOfflineDismissed(true)} className="text-ink-3 hover:text-ink" aria-label="Dismiss"><X size={14} /></button>
          </div>
        )}

        <main className="flex-1 min-h-0 flex overflow-hidden">
          <View section={section.id} tab={tab.id} arg={arg} />
        </main>

        {/* status bar: 34px */}
        <footer className="shrink-0 h-phi-6 px-phi-6 flex items-center gap-phi-6 border-t border-line text-xs text-ink-3 tabular-nums">
          <span className="flex items-center gap-phi-4">
            Tokens today
            <span className="w-phi-8"><Meter label="Daily token budget used" value={tokenPct} tone={tokenPct >= 90 ? 'bad' : tokenPct >= 75 ? 'warn' : 'brass'} /></span>
            <span><span className="text-ink">{sb?.tokens_used?.toLocaleString() ?? '—'}</span> / {sb?.tokens_cap ? `${Math.round(sb.tokens_cap / 1000)}K` : '—'}</span>
          </span>
          <span><span className="text-ink">{sb?.pending ?? '—'}</span> in the inbox</span>
          <span><span className="text-ink">{sb?.alerts ?? '—'}</span> alerts</span>
          <span><span className="text-ink">{sb?.active_agents ?? '—'}</span> agents active</span>
          <span className="ml-auto hidden lg:inline">Founder → Orchestrator DAO → C-level → Orchestrator Forge</span>
        </footer>
      </div>
    </div>
  )
}
