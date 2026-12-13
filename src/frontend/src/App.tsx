import { useState, useEffect } from 'react'
import { LayoutDashboard, Pizza, Kanban, MessageSquare, BarChart3, Settings, Activity, Zap, Network, Flame, X } from 'lucide-react'
import { usePolling } from './hooks/usePolling'
import { fetchStatusBar } from './api/client'
import { MachinePanel } from './components/MachinePanel'
import DashboardPage from './pages/DashboardPage'
import SessionsPage from './pages/SessionsPage'
import PizzaforgePage from './pages/PizzaforgePage'
import KanbanPage from './pages/KanbanPage'
import MessagesPage from './pages/MessagesPage'
import UsagePage from './pages/UsagePage'
import SettingsPage from './pages/SettingsPage'
import ArchitecturePage from './pages/ArchitecturePage'
import BakeSimPage from './pages/BakeSimPage'

type Tab = 'dashboard' | 'architecture' | 'bake' | 'pizzaforge' | 'sessions' | 'kanban' | 'messages' | 'usage' | 'settings'

const TABS = [
  { id: 'dashboard' as Tab, label: 'Command', hint: 'Iron triangle', icon: LayoutDashboard },
  { id: 'architecture' as Tab, label: 'Architecture', hint: 'Web & wiring', icon: Network },
  { id: 'bake' as Tab, label: 'Bake Sim', hint: 'Operation hot oven', icon: Flame },
  { id: 'pizzaforge' as Tab, label: 'Forge', hint: 'PizzaForge', icon: Pizza },
  { id: 'sessions' as Tab, label: 'Ops Log', hint: 'Sessions', icon: Activity },
  { id: 'kanban' as Tab, label: 'Missions', hint: 'Kanban', icon: Kanban },
  { id: 'messages' as Tab, label: 'Comms', hint: 'Messages', icon: MessageSquare },
  { id: 'usage' as Tab, label: 'Logistics', hint: 'Usage', icon: BarChart3 },
  { id: 'settings' as Tab, label: 'Config', hint: 'Settings', icon: Settings },
]

function Insignia() {
  return (
    <svg width="30" height="30" viewBox="0 0 32 32" aria-hidden>
      <rect x="1" y="1" width="30" height="30" fill="#0a0a09" stroke="#d4af37" strokeWidth="1.5" />
      <path d="M8 13 L16 8 L24 13" fill="none" stroke="#d4af37" strokeWidth="2.2" strokeLinejoin="miter" />
      <path d="M8 19 L16 14 L24 19" fill="none" stroke="#d4af37" strokeWidth="2.2" strokeLinejoin="miter" />
      <path d="M8 25 L16 20 L24 25" fill="none" stroke="#e5c766" strokeWidth="2.2" strokeLinejoin="miter" />
    </svg>
  )
}

function Pill({ label, value, tone }: { label: string; value: string; tone: 'ok' | 'warn' | 'bad' | 'idle' }) {
  const dot = { ok: 'bg-emerald-400', warn: 'bg-yellow-400', bad: 'bg-red-500', idle: 'bg-slate-500' }[tone]
  const txt = { ok: 'text-emerald-300', warn: 'text-yellow-300', bad: 'text-red-400', idle: 'text-slate-300' }[tone]
  return (
    <span className="flex items-center gap-2 h-7 px-2.5 border border-slate-700 bg-slate-950">
      <span className={`w-2 h-2 rounded-full ${dot}`} />
      <span className="hud-title text-2xs text-slate-400">{label}</span>
      <span className={`hud-title text-xs ${txt}`}>{value}</span>
    </span>
  )
}

export default function App() {
  const [tab, setTab] = useState<Tab>('dashboard')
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

  const healthy = sb?.status === 'HEALTHY' || sb?.status === 'healthy'
  const tokenPct = sb?.tokens_pct ?? 0
  const zulu = now.toISOString().slice(11, 19) + 'Z'
  const readiness = offline ? 'RED' : !healthy ? 'AMBER' : tokenPct >= 90 ? 'AMBER' : 'GREEN'
  const readinessTone = readiness === 'GREEN' ? 'ok' : readiness === 'AMBER' ? 'warn' : 'bad'

  return (
    <div className="relative flex flex-col h-screen bg-slate-950 text-slate-100 overflow-hidden">
      {/* header */}
      <header className="shrink-0 flex items-center justify-between h-12 px-4 bg-black border-b border-indigo-700/60">
        <div className="flex items-center gap-3">
          <Insignia />
          <div className="hud-title text-base text-slate-50 tracking-wider">Boring Industries</div>
          <span className="w-px h-5 bg-slate-700" />
          <div className="text-xs text-slate-400">BoringDAO · PizzaForge — Command Console</div>
        </div>
        <div className="flex items-center gap-2">
          <Pill label="Readiness" value={readiness} tone={readinessTone} />
          <Pill label="Uplink" value={online ? 'Nominal' : offline ? 'Lost' : 'Acquiring'} tone={online ? 'ok' : offline ? 'bad' : 'idle'} />
          <span className="hidden sm:flex items-baseline gap-2 h-7 px-2.5 border border-slate-700 bg-slate-950">
            <span className="font-mono text-sm text-indigo-300 tabular-nums">{zulu}</span>
            <span className="text-2xs text-slate-500 tabular-nums">Local {now.toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit' })}</span>
          </span>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* nav */}
        <aside className="w-[200px] shrink-0 flex flex-col bg-black border-r border-slate-800 overflow-y-auto">
          <p className="px-4 pt-3 pb-1.5 hud-title text-2xs text-slate-500">Sectors</p>
          <nav className="px-2 space-y-px">
            {TABS.map(t => {
              const Icon = t.icon
              const active = tab === t.id
              return (
                <button key={t.id} onClick={() => setTab(t.id)}
                  className={`w-full flex items-center gap-3 px-3 py-1.5 text-left transition-colors border-l-2
                    ${active ? 'border-indigo-400 bg-indigo-400/10 text-indigo-300' : 'border-transparent text-slate-300 hover:bg-slate-900 hover:text-slate-50'}`}>
                  <Icon size={16} className={active ? 'text-indigo-400' : 'text-slate-500'} />
                  <span className="flex flex-col leading-tight">
                    <span className="hud-title text-sm">{t.label}</span>
                    <span className="text-2xs text-slate-500">{t.hint}</span>
                  </span>
                </button>
              )
            })}
          </nav>
          <div id="left-secondary" className="flex-1 overflow-y-auto" />
          <MachinePanel />
        </aside>

        {/* workspace */}
        <div className="flex flex-col flex-1 overflow-hidden hud-grid">
          {offline && !offlineDismissed && tab !== 'bake' && (
            <div className="shrink-0 flex items-center justify-between gap-4 px-4 py-2 border-b border-red-500/50 bg-red-500/10 text-sm">
              <span className="flex items-center gap-2 text-red-300"><X size={14} className="text-red-400" />Backend unreachable on :8765. Showing last known data; retrying every 5 s.</span>
              <button onClick={() => setOfflineDismissed(true)} className="text-slate-400 hover:text-slate-100" aria-label="Dismiss"><X size={14} /></button>
            </div>
          )}
          <div className="flex flex-1 overflow-hidden">
            {tab === 'dashboard' && <DashboardPage />}
            {tab === 'architecture' && <ArchitecturePage />}
            {tab === 'bake' && <BakeSimPage />}
            {tab === 'sessions' && <SessionsPage />}
            {tab === 'pizzaforge' && <PizzaforgePage />}
            {tab === 'kanban' && <KanbanPage />}
            {tab === 'messages' && <MessagesPage />}
            {tab === 'usage' && <UsagePage />}
            {tab === 'settings' && <SettingsPage />}
          </div>
        </div>
      </div>

      {/* status bar */}
      <footer className="shrink-0 flex items-center gap-5 h-7 px-4 bg-black border-t border-slate-800 text-2xs text-slate-400 tabular-nums">
        <span className={`flex items-center gap-1.5 hud-title ${offline ? 'text-red-400' : healthy ? 'text-emerald-400' : 'text-yellow-400'}`}>
          <Zap size={12} /> System {offline ? 'no signal' : sb?.status ?? 'unknown'}
        </span>
        <span>Tokens <span className="text-slate-100">{sb?.tokens_used?.toLocaleString() ?? '—'}</span> / {sb?.tokens_cap ? `${Math.round(sb.tokens_cap / 1000)}K` : '—'} ({tokenPct}%)</span>
        <span><span className="text-slate-100">{sb?.pending ?? 0}</span> pending</span>
        <span className={sb?.alerts ? 'text-red-400' : ''}><span className={sb?.alerts ? '' : 'text-slate-100'}>{sb?.alerts ?? 0}</span> alerts</span>
        <span><span className="text-slate-100">{sb?.active_agents ?? 0}</span> agents active</span>
        <span className="ml-auto hidden lg:inline text-slate-500">Founder → Council → Orchestrator → Forge</span>
      </footer>
    </div>
  )
}
