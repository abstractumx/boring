import { useState, useCallback, useMemo } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  AreaChart, Area, CartesianGrid, Cell
} from 'recharts'
import { usePolling } from '../hooks/usePolling'
import { fetchPizzas, fetchMessages, fetchArchive } from '../api/client'
import { MetricCard } from '../components/MetricCard'
import { StatusBadge } from '../components/StatusBadge'
import { SectionTitle } from '../components/SectionTitle'
import { Panel } from '../components/Panel'
import { ChevronDown, ChevronRight, Clock, FileText } from 'lucide-react'

const TOOLTIP_STYLE = {
  contentStyle: { background: '#161513', border: '1px solid #3b3834', borderRadius: '2px', fontSize: '13px', color: '#f4f3f1' },
  labelStyle: { color: '#f4f3f1', fontWeight: 600 },
  itemStyle: { color: '#e6e4e0' },
  cursor: { fill: 'rgba(212, 175, 55, 0.08)' },
}

// Status palette: gold = in progress, green = done, orange = waiting, red = failed, grey = queued.
const STATUS_BAR_COLORS: Record<string, string> = {
  baking: '#d4af37',
  done: '#0aac23',
  burnt: '#dc3c3d',
  preheating: '#827c74',
  consulting: '#fb923c',
}

type FilterType = 'all' | 'active' | 'needs_review' | 'completed' | 'archived'

function timeAgo(ts: string | undefined): string {
  if (!ts) return '—'
  const diff = Date.now() - new Date(ts).getTime()
  if (isNaN(diff)) return '—'
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hrs = Math.floor(mins / 60)
  if (hrs < 24) return `${hrs}h ago`
  return `${Math.floor(hrs / 24)}d ago`
}

export default function SessionsPage() {
  const [filter, setFilter] = useState<FilterType>('all')
  const [selectedPizza, setSelectedPizza] = useState<string | null>(null)
  const [archiveOpen, setArchiveOpen] = useState(false)

  const pizzasF = useCallback(() => fetchPizzas(), [])
  const messagesF = useCallback(() => fetchMessages(), [])
  const archiveF = useCallback(() => fetchArchive(), [])

  const { data: pizzasRaw } = usePolling(pizzasF, 5000, {} as any)
  const { data: messagesRaw } = usePolling(messagesF, 5000, [] as any)
  const { data: archiveRaw } = usePolling(archiveF, 30000, {} as any)

  // Normalize pizzas into array
  const pizzas: any[] = useMemo(() => {
    if (!pizzasRaw) return []
    if (Array.isArray(pizzasRaw)) return pizzasRaw
    return Object.values(pizzasRaw)
  }, [pizzasRaw])

  // Normalize messages into array
  const messages: any[] = useMemo(() => {
    if (!messagesRaw) return []
    if (Array.isArray(messagesRaw)) return messagesRaw
    return Object.values(messagesRaw)
  }, [messagesRaw])

  // Filter counts
  const filterCounts = useMemo(() => {
    const active = pizzas.filter(p => ['baking', 'consulting', 'preheating'].includes(p?.status?.toLowerCase()))
    const needsReview = messages.filter(m => m?.type === 'PIZZA_COMPLETED')
    const completed = pizzas.filter(p => p?.status?.toLowerCase() === 'done')
    const archived = pizzas.filter(p => p?.status?.toLowerCase() === 'archived')
    return {
      all: pizzas.length,
      active: active.length,
      needs_review: needsReview.length,
      completed: completed.length,
      archived: archived.length,
    }
  }, [pizzas, messages])

  const filteredPizzas = useMemo(() => {
    switch (filter) {
      case 'active':
        return pizzas.filter(p => ['baking', 'consulting', 'preheating'].includes(p?.status?.toLowerCase()))
      case 'needs_review':
        return pizzas.filter(p =>
          messages.some(m => m?.type === 'PIZZA_COMPLETED' && (m?.pizza_name === p?.name || m?.body?.includes(p?.name)))
        )
      case 'completed':
        return pizzas.filter(p => p?.status?.toLowerCase() === 'done')
      case 'archived':
        return pizzas.filter(p => p?.status?.toLowerCase() === 'archived')
      default:
        return pizzas
    }
  }, [filter, pizzas, messages])

  // Summary metrics
  const totalTokens = useMemo(() =>
    pizzas.reduce((acc, p) => acc + (p?.live_state?.tokens_used ?? p?.tokens_used ?? 0), 0),
    [pizzas]
  )
  const activeBakes = useMemo(() =>
    pizzas.filter(p => ['baking', 'consulting'].includes(p?.status?.toLowerCase())).length,
    [pizzas]
  )
  const avgQuality = useMemo(() => {
    const scores = pizzas.map(p => p?.live_state?.quality_score ?? p?.quality_score).filter(Boolean)
    if (scores.length === 0) return '—'
    return (scores.reduce((a: number, b: number) => a + b, 0) / scores.length).toFixed(2)
  }, [pizzas])
  const filesModified = useMemo(() => {
    const files = new Set<string>()
    pizzas.forEach(p => {
      const results: any[] = p?.slice_results ?? p?.results ?? []
      results.forEach((r: any) => {
        const changed: string[] = r?.files_changed ?? []
        changed.forEach((f: string) => files.add(f))
      })
    })
    return files.size
  }, [pizzas])
  const totalBakes = useMemo(() =>
    pizzas.reduce((acc, p) => acc + (p?.bake_count ?? p?.bake_history?.length ?? 0), 0),
    [pizzas]
  )

  // Token bar chart per pizza
  const tokenChartData = useMemo(() =>
    pizzas.map(p => ({
      name: p?.name ?? p?.pizza_id ?? 'unknown',
      tokens: p?.live_state?.tokens_used ?? p?.tokens_used ?? 0,
      status: p?.status ?? 'idle',
    })),
    [pizzas]
  )

  // Session activity area chart — bake events by date (last 14 days)
  const activityData = useMemo(() => {
    const now = Date.now()
    const msPerDay = 86400000
    const days: Record<string, number> = {}
    for (let i = 13; i >= 0; i--) {
      const d = new Date(now - i * msPerDay).toISOString().slice(0, 10)
      days[d] = 0
    }
    pizzas.forEach(p => {
      const history: any[] = p?.bake_history ?? []
      history.forEach(bake => {
        const ts = bake?.timestamp ?? bake?.started_at ?? bake?.ended_at
        if (!ts) return
        const d = new Date(ts).toISOString().slice(0, 10)
        if (d in days) days[d]++
      })
    })
    return Object.entries(days).map(([date, count]) => ({ date: date.slice(5), count }))
  }, [pizzas])

  // Recent activity feed
  const recentMessages = useMemo(() =>
    [...messages]
      .sort((a, b) => {
        const ta = new Date(a?.timestamp ?? 0).getTime()
        const tb = new Date(b?.timestamp ?? 0).getTime()
        return tb - ta
      })
      .slice(0, 8),
    [messages]
  )

  // Review queue
  const reviewQueue = useMemo(() =>
    messages.filter(m => m?.type === 'PIZZA_COMPLETED'),
    [messages]
  )

  // All modified files across active pizzas (deduplicated)
  const modifiedFiles = useMemo(() => {
    const files = new Set<string>()
    pizzas
      .filter(p => ['baking', 'consulting', 'preheating'].includes(p?.status?.toLowerCase()))
      .forEach(p => {
        const results: any[] = p?.slice_results ?? p?.results ?? []
        results.forEach((r: any) => {
          const changed: string[] = r?.files_changed ?? []
          changed.forEach((f: string) => files.add(f))
        })
      })
    return Array.from(files)
  }, [pizzas])

  const archiveCounts = useMemo(() => {
    if (!archiveRaw || typeof archiveRaw !== 'object') return { delivered: 0, recycled: 0, trashed: 0 }
    const items: any[] = Array.isArray(archiveRaw) ? archiveRaw : Object.values(archiveRaw)
    return {
      delivered: items.filter(i => i?.status === 'delivered' || i?.outcome === 'delivered').length,
      recycled: items.filter(i => i?.status === 'recycled' || i?.outcome === 'recycled').length,
      trashed: items.filter(i => i?.status === 'trashed' || i?.outcome === 'trashed').length,
    }
  }, [archiveRaw])

  const FILTERS: Array<{ id: FilterType; label: string }> = [
    { id: 'all', label: 'All' },
    { id: 'active', label: 'Active' },
    { id: 'needs_review', label: 'Needs Review' },
    { id: 'completed', label: 'Completed' },
    { id: 'archived', label: 'Archived' },
  ]

  const msgTypeBg: Record<string, string> = {
    PIZZA_COMPLETED: 'bg-emerald-500/20 text-emerald-300',
    COST_ESTIMATE_REQUEST: 'bg-yellow-500/20 text-yellow-300',
    COST_APPROVAL: 'bg-indigo-500/20 text-indigo-300',
    ESCALATION: 'bg-red-500/20 text-red-300',
    STATUS_UPDATE: 'bg-slate-500/20 text-slate-300',
  }

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* LEFT secondary — filter buttons + session list */}
      <aside className="w-[200px] shrink-0 flex flex-col border-r border-slate-800 bg-slate-900/50 overflow-y-auto">
        <div className="p-2 space-y-0.5">
          {FILTERS.map(f => (
            <button
              key={f.id}
              onClick={() => setFilter(f.id)}
              className={`w-full flex items-center justify-between px-3 py-1.5 rounded text-xs transition-colors ${
                filter === f.id ? 'bg-indigo-400/15 text-indigo-300' : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-200'
              }`}
            >
              <span>{f.label}</span>
              <span className="text-slate-500">{filterCounts[f.id]}</span>
            </button>
          ))}
        </div>
        <div className="border-t border-slate-800 p-2 space-y-0.5 flex-1 overflow-y-auto">
          {filteredPizzas.map(p => {
            const id = p?.name ?? p?.pizza_id ?? 'unknown'
            const lastBake = p?.bake_history?.slice(-1)[0]
            const ago = timeAgo(lastBake?.timestamp ?? p?.created_at)
            return (
              <button
                key={id}
                onClick={() => setSelectedPizza(id === selectedPizza ? null : id)}
                className={`w-full text-left px-2 py-1.5 rounded text-xs transition-colors ${
                  selectedPizza === id ? 'bg-indigo-400/15 text-indigo-300' : 'text-slate-400 hover:bg-slate-800/60'
                }`}
              >
                <div className="font-medium text-slate-300 truncate">{id}</div>
                <div className="flex items-center justify-between mt-0.5">
                  <StatusBadge status={p?.status ?? 'idle'} />
                  <span className="text-slate-600 text-2xs">{ago}</span>
                </div>
              </button>
            )
          })}
          {filteredPizzas.length === 0 && (
            <div className="text-slate-600 text-xs text-center py-4">No sessions</div>
          )}
        </div>
      </aside>

      {/* CENTER */}
      <main className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Info cards */}
        <div>
          <SectionTitle>Overview</SectionTitle>
          <div className="grid grid-cols-3 gap-3">
            <MetricCard label="Total Tokens" value={totalTokens.toLocaleString()} color="text-indigo-400" />
            <MetricCard label="Total Sessions" value={pizzas.length} color="text-slate-300" />
            <MetricCard label="Active Bakes" value={activeBakes} color="text-yellow-400" />
            <MetricCard label="Avg Quality" value={avgQuality} color="text-emerald-400" />
            <MetricCard label="Files Modified" value={filesModified} color="text-slate-300" />
            <MetricCard label="Total Bakes" value={totalBakes} color="text-indigo-400" />
          </div>
        </div>

        {/* Token usage bar chart */}
        <Panel>
          <SectionTitle>Token Usage per Session</SectionTitle>
          {tokenChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={160}>
              <BarChart data={tokenChartData} margin={{ top: 4, right: 4, left: -10, bottom: 40 }}>
                <XAxis
                  dataKey="name"
                  tick={{ fill: '#b4afa8', fontSize: 12 }}
                  angle={-35}
                  textAnchor="end"
                  interval={0}
                />
                <YAxis tick={{ fill: '#b4afa8', fontSize: 12 }} />
                <Tooltip {...TOOLTIP_STYLE} />
                <Bar dataKey="tokens" radius={[3, 3, 0, 0]}>
                  {tokenChartData.map((entry, i) => (
                    <Cell key={`cell-${i}`} fill={STATUS_BAR_COLORS[entry.status?.toLowerCase()] ?? '#d4af37'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center text-slate-600 text-sm py-8">No token data</div>
          )}
        </Panel>

        {/* Session Activity area chart */}
        <Panel>
          <SectionTitle>Session Activity (Last 14 Days)</SectionTitle>
          <ResponsiveContainer width="100%" height={140}>
            <AreaChart data={activityData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="actGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#d4af37" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#d4af37" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#262421" />
              <XAxis dataKey="date" tick={{ fill: '#9b958d', fontSize: 11 }} />
              <YAxis tick={{ fill: '#b4afa8', fontSize: 12 }} />
              <Tooltip {...TOOLTIP_STYLE} />
              <Area
                type="monotone"
                dataKey="count"
                stroke="#d4af37"
                strokeWidth={2}
                fill="url(#actGrad)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </Panel>

        {/* Recent Activity feed */}
        <Panel>
          <SectionTitle>Recent Activity</SectionTitle>
          {recentMessages.length === 0 ? (
            <div className="text-slate-600 text-xs text-center py-4">No messages</div>
          ) : (
            <div className="space-y-2">
              {recentMessages.map((m, i) => {
                const typeCls = msgTypeBg[m?.type] ?? 'bg-slate-700 text-slate-300'
                const ts = m?.timestamp ? new Date(m.timestamp).toLocaleTimeString() : '—'
                const sender = m?.sender ?? m?.from ?? '?'
                const receiver = m?.receiver ?? m?.to ?? '?'
                const body = (m?.body ?? m?.message ?? '').toString().slice(0, 60)
                return (
                  <div key={i} className="border-b border-slate-800/60 pb-2 last:border-0 last:pb-0">
                    <div className="flex items-center gap-2 mb-0.5">
                      <span className={`text-2xs px-1.5 py-0.5 rounded font-medium ${typeCls}`}>
                        {m?.type ?? 'MSG'}
                      </span>
                      <span className="text-xs text-slate-400">
                        {sender} <span className="text-slate-600">→</span> {receiver}
                      </span>
                      <span className="ml-auto text-2xs text-slate-600">{ts}</span>
                    </div>
                    <p className="text-xs text-slate-500 truncate">{body}</p>
                  </div>
                )
              })}
            </div>
          )}
        </Panel>
      </main>

      {/* RIGHT */}
      <aside className="w-[280px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        {/* Review Queue */}
        <Panel>
          <SectionTitle>Review Queue</SectionTitle>
          {reviewQueue.length === 0 ? (
            <div className="text-slate-600 text-xs text-center py-3">Nothing to review</div>
          ) : (
            <div className="space-y-2">
              {reviewQueue.map((m, i) => {
                const pizzaName = m?.pizza_name ?? m?.body?.split(' ')[0] ?? 'unknown'
                return (
                  <div key={i} className="flex items-center justify-between">
                    <span className="text-xs text-slate-300 truncate flex-1 mr-2">{pizzaName}</span>
                    <button className="text-2xs bg-yellow-500/20 text-yellow-300 border border-yellow-500/30 px-2 py-0.5 rounded hover:bg-yellow-500/30 transition-colors">
                      Review
                    </button>
                  </div>
                )
              })}
            </div>
          )}
        </Panel>

        {/* Modified Files */}
        <Panel>
          <SectionTitle>Modified Files</SectionTitle>
          {modifiedFiles.length === 0 ? (
            <div className="flex items-center gap-2 text-slate-600 text-xs">
              <FileText size={12} />
              No files modified in active sessions
            </div>
          ) : (
            <div className="space-y-0.5 max-h-48 overflow-y-auto">
              {modifiedFiles.map((f, i) => (
                <div key={i} className="text-2xs font-mono text-slate-400 truncate hover:text-slate-200 transition-colors" title={f}>
                  {f.length > 36 ? '...' + f.slice(-33) : f}
                </div>
              ))}
            </div>
          )}
        </Panel>

        {/* Archive Drawer */}
        <Panel>
          <button
            onClick={() => setArchiveOpen(v => !v)}
            className="w-full flex items-center justify-between text-xs font-semibold text-slate-500 uppercase tracking-wider"
          >
            <span>Archive</span>
            {archiveOpen ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
          </button>
          {archiveOpen && (
            <div className="mt-2 space-y-1.5 text-xs">
              <div className="flex items-center justify-between">
                <span className="text-slate-400 flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                  Delivered
                </span>
                <span className="text-slate-300">{archiveCounts.delivered}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-400 flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-yellow-500" />
                  Recycled
                </span>
                <span className="text-slate-300">{archiveCounts.recycled}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-400 flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-red-500" />
                  Trashed
                </span>
                <span className="text-slate-300">{archiveCounts.trashed}</span>
              </div>
            </div>
          )}
        </Panel>

        {/* Selected session detail */}
        {selectedPizza && (() => {
          const pizza = pizzas.find(p => (p?.name ?? p?.pizza_id) === selectedPizza)
          if (!pizza) return null
          return (
            <Panel>
              <SectionTitle>Session: {selectedPizza}</SectionTitle>
              <div className="space-y-1.5 text-xs">
                <div className="flex justify-between">
                  <span className="text-slate-500">Status</span>
                  <StatusBadge status={pizza.status ?? 'idle'} />
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Bake Count</span>
                  <span className="text-slate-300">{pizza.bake_count ?? pizza.bake_history?.length ?? 0}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Tokens</span>
                  <span className="text-slate-300">
                    {(pizza.live_state?.tokens_used ?? pizza.tokens_used ?? 0).toLocaleString()}
                  </span>
                </div>
                {pizza.live_state?.quality_score != null && (
                  <div className="flex justify-between">
                    <span className="text-slate-500">Quality</span>
                    <span className="text-emerald-400">{pizza.live_state.quality_score}</span>
                  </div>
                )}
                {pizza.project && (
                  <div className="flex justify-between">
                    <span className="text-slate-500">Project</span>
                    <span className="text-slate-300 truncate max-w-[140px]">{pizza.project}</span>
                  </div>
                )}
                {pizza.created_at && (
                  <div className="flex items-center gap-1 text-slate-500 mt-1">
                    <Clock size={10} />
                    <span>{new Date(pizza.created_at).toLocaleDateString()}</span>
                  </div>
                )}
              </div>
            </Panel>
          )
        })()}
      </aside>
    </div>
  )
}
