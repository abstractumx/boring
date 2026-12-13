import { useState, useEffect } from 'react'
import { LayoutDashboard, Pizza, Kanban, MessageSquare, BarChart3, Settings, Activity, Zap, Network, Flame, X } from 'lucide-react'
import { usePolling } from './hooks/usePolling'
import { fetchStatusBar } from './api/client'
import DashboardPage from './pages/DashboardPage'
import SessionsPage from './pages/SessionsPage'
import PizzaforgePage from './pages/PizzaforgePage'
import KanbanPage from './pages/KanbanPage'
import MessagesPage from './pages/MessagesPage'
import UsagePage from './pages/UsagePage'
import SettingsPage from './pages/SettingsPage'
import ArchitecturePage from './pages/ArchitecturePage'
import BakeSimPage from './pages/BakeSimPage'
import BakeRunner from './components/BakeRunner'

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
    <svg width="34" height="34" viewBox="0 0 40 40" aria-hidden>
      <circle cx="20" cy="20" r="18" fill="none" stroke="#38e1ff" strokeOpacity="0.4" />
      <circle cx="20" cy="20" r="13" fill="none" stroke="#38e1ff" strokeWidth="2" strokeDasharray="5 3">
        <animateTransform attributeName="transform" type="rotate" from="0 20 20" to="360 20 20" dur="14s" repeatCount="indefinite" />
      </circle>
      <polygon points="20,10 28.7,25 11.3,25" fill="none" stroke="#7feaff" strokeWidth="1.5" />
      <circle cx="20" cy="20" r="3.5" fill="#7feaff" style={{ filter: 'drop-shadow(0 0 4px #38e1ff)' }} />
    </svg>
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
  const readinessCls = readiness === 'GREEN' ? 'text-emerald-400 border-emerald-500/40' : readiness === 'AMBER' ? 'text-yellow-300 border-yellow-500/40' : 'text-red-400 border-red-500/50'

  return (
    <div className="relative flex flex-col h-screen bg-slate-950 text-slate-100 overflow-hidden">
      <div className="hud-scanlines fixed inset-0 z-50" />

      {/* classification banner */}
      <div className="shrink-0 flex items-center justify-between px-4 h-5 bg-[#1a1203] border-b border-hazard/30 font-mono text-[10px] tracking-[0.25em] text-hazard">
        <span>// RESTRICTED · FOUNDER EYES ONLY</span>
        <span className="hidden md:inline">BORING INDUSTRIES · ADVANCED SYSTEMS DIVISION</span>
        <span>CLEARANCE: OMEGA</span>
      </div>

      {/* header */}
      <header className="shrink-0 flex items-center justify-between px-4 py-2 bg-slate-900/90 border-b border-slate-800">
        <div className="flex items-center gap-3">
          <Insignia />
          <div className="leading-none">
            <div className="hud-title text-lg text-slate-50 hud-glow tracking-[0.3em]">BORING INDUSTRIES</div>
            <div className="font-mono text-[10px] text-slate-500 tracking-widest mt-1">
              BORINGDAO <span className="text-hazard">◆</span> PIZZAFORGE · COMMAND CONSOLE
            </div>
          </div>
        </div>
        <div className="flex items-center gap-3 font-mono text-[11px]">
          <span className={`px-2 py-0.5 border ${readinessCls}`}>READINESS {readiness}</span>
          <span className={`flex items-center gap-1.5 px-2 py-0.5 border ${online ? 'border-emerald-500/40 text-emerald-400' : offline ? 'border-red-500/50 text-red-400' : 'border-slate-700 text-slate-400'}`}>
            <span className={`w-1.5 h-1.5 rounded-full ${online ? 'bg-emerald-400 animate-pulse' : offline ? 'bg-red-500 animate-blink' : 'bg-slate-500'}`} />
            UPLINK {online ? 'NOMINAL' : offline ? 'LOST' : 'ACQUIRING'}
          </span>
          <span className="hidden sm:flex flex-col items-end leading-tight">
            <span className="text-indigo-300 tabular-nums">{zulu}</span>
            <span className="text-[9px] text-slate-600 tabular-nums">LOCAL {now.toLocaleTimeString([], { hour12: false })}</span>
          </span>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* nav */}
        <aside className="w-[210px] shrink-0 flex flex-col bg-slate-900/80 border-r border-slate-800 overflow-y-auto">
          <p className="px-4 pt-3 pb-1 font-mono text-[9px] tracking-[0.3em] text-slate-600">SECTORS</p>
          <nav className="px-2 space-y-0.5">
            {TABS.map((t, i) => {
              const Icon = t.icon
              const active = tab === t.id
              return (
                <button key={t.id} onClick={() => setTab(t.id)}
                  className={`group relative w-full flex items-center gap-3 px-3 py-2 text-left transition-colors border-l-2
                    ${active ? 'border-indigo-400 bg-indigo-400/10 text-indigo-200' : 'border-transparent text-slate-400 hover:bg-slate-800/60 hover:text-slate-200'}`}>
                  <span className={`font-mono text-[9px] ${active ? 'text-indigo-400' : 'text-slate-600'}`}>{String(i + 1).padStart(2, '0')}</span>
                  <Icon size={14} className={active ? 'text-indigo-400' : ''} />
                  <span className="flex flex-col leading-tight">
                    <span className="hud-title text-[12px] tracking-[0.14em]">{t.label}</span>
                    <span className="font-mono text-[9px] text-slate-600">{t.hint}</span>
                  </span>
                  {active && <span className="absolute right-2 text-indigo-400 text-[10px]">◂</span>}
                </button>
              )
            })}
          </nav>
          <div id="left-secondary" className="flex-1 overflow-y-auto" />
          <div className="m-2 p-2 border border-slate-800 font-mono text-[9px] text-slate-500 space-y-0.5">
            <div className="flex justify-between"><span>DAILY CAP</span><span className="text-slate-300">100K TOK</span></div>
            <div className="h-1 bg-slate-800"><div className={`h-full ${tokenPct >= 90 ? 'bg-red-500' : tokenPct >= 75 ? 'bg-yellow-400' : 'bg-indigo-400'}`} style={{ width: `${Math.min(100, tokenPct)}%` }} /></div>
            <div className="flex justify-between"><span>CFO GATE</span><span className="text-slate-300">&gt; 5K TOK</span></div>
          </div>
        </aside>

        {/* workspace */}
        <div className="flex flex-col flex-1 overflow-hidden hud-grid">
          {offline && !offlineDismissed && tab !== 'bake' && (
            <div className="shrink-0 border-b border-red-500/40 bg-red-500/5">
              <div className="flex items-center justify-between px-4 py-1 font-mono text-[11px]">
                <span className="text-red-400 animate-pulse">▲ UPLINK LOST · backend :8765 unreachable</span>
                <span className="text-slate-500">simulating a bake while we wait — tap to jump</span>
                <button onClick={() => setOfflineDismissed(true)} className="text-slate-500 hover:text-slate-200" aria-label="Dismiss"><X size={13} /></button>
              </div>
              <BakeRunner compact keyboard={false} />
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
      <footer className="shrink-0 flex items-center justify-between px-4 py-1 bg-slate-900 border-t border-slate-800 font-mono text-[10px] text-slate-500 tracking-wider">
        <span className={`flex items-center gap-1.5 ${offline ? 'text-red-400' : healthy ? 'text-emerald-400' : 'text-yellow-400'}`}>
          <Zap size={10} /> SYS {offline ? 'NO SIGNAL' : sb?.status ?? 'UNKNOWN'}
        </span>
        <span>TOKENS {sb?.tokens_used?.toLocaleString() ?? '—'} / 100K ({tokenPct}%)</span>
        <span>{sb?.pending ?? 0} PENDING</span>
        <span className={sb?.alerts ? 'text-red-400' : ''}>{sb?.alerts ?? 0} ALERTS</span>
        <span>{sb?.active_agents ?? 0} AGENTS ACTIVE</span>
        <span className="hidden lg:inline text-slate-600">MATRIX COMMAND · FOUNDER → COUNCIL → ORCHESTRATOR → FORGE</span>
      </footer>
    </div>
  )
}
