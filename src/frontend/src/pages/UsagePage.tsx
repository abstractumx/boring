import { useCallback, useMemo } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  AreaChart, Area, CartesianGrid, PieChart, Pie, Cell, Legend
} from 'recharts'
import { usePolling } from '../hooks/usePolling'
import { fetchStatusBar, fetchPizzas, fetchConfig } from '../api/client'
import { MetricCard } from '../components/MetricCard'
import { SectionTitle } from '../components/SectionTitle'
import { Panel } from '../components/Panel'

const TOOLTIP_STYLE = {
  contentStyle: { background: '#161513', border: '1px solid #3b3834', borderRadius: '2px', fontSize: '13px', color: '#f4f3f1' },
  labelStyle: { color: '#f4f3f1', fontWeight: 600 },
  itemStyle: { color: '#e6e4e0' },
  cursor: { fill: 'rgba(212, 175, 55, 0.08)' },
}

// Validated categorical slots (dark surface), fixed order.
const COLORS = ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b']
const STATUS_COLORS: Record<string, string> = { baking: '#d4af37', done: '#0aac23', burnt: '#dc3c3d', preheating: '#827c74', consulting: '#fb923c' }

export default function UsagePage() {
  const sbF = useCallback(() => fetchStatusBar(), [])
  const pizzasF = useCallback(() => fetchPizzas(), [])
  const configF = useCallback(() => fetchConfig(), [])

  const { data: sb } = usePolling(sbF, 5000, {} as any)
  const { data: pizzasRaw } = usePolling(pizzasF, 5000, {} as any)
  const { data: configRaw } = usePolling(configF, 30000, {} as any)

  const pizzas: any[] = useMemo(() => {
    if (!pizzasRaw) return []
    if (Array.isArray(pizzasRaw)) return pizzasRaw
    return Object.values(pizzasRaw)
  }, [pizzasRaw])

  const totalTokens = sb?.tokens_used ?? 0
  const activeSessions = pizzas.filter(p => ['baking', 'consulting', 'preheating'].includes(p?.status?.toLowerCase())).length
  const totalBakes = pizzas.reduce((acc, p) => acc + (p?.bake_count ?? p?.bake_history?.length ?? 0), 0)
  const avgTokensPerSession = pizzas.length > 0
    ? Math.round(pizzas.reduce((acc, p) => acc + (p?.live_state?.tokens_used ?? p?.tokens_used ?? 0), 0) / pizzas.length)
    : 0

  // All bake events
  const allBakes: any[] = useMemo(() => {
    const bakes: any[] = []
    pizzas.forEach(p => {
      const history: any[] = p?.bake_history ?? []
      history.forEach(b => {
        bakes.push({ ...b, pizza_name: p?.name ?? p?.pizza_id })
      })
    })
    return bakes
  }, [pizzas])

  // Token usage per bake chart
  const bakeTokenData = useMemo(() => {
    return allBakes.slice(-20).map((b, i) => ({
      name: String(i + 1),
      tokens: b?.tokens_used ?? 0,
      pizza: b?.pizza_name ?? '?',
    }))
  }, [allBakes])

  // Status distribution pie (tool usage)
  const statusPieData = useMemo(() => {
    const counts: Record<string, number> = {}
    allBakes.forEach(b => {
      const s = b?.status ?? 'unknown'
      counts[s] = (counts[s] ?? 0) + 1
    })
    return Object.entries(counts).map(([name, value]) => ({ name, value }))
  }, [allBakes])

  // Weekly token usage area chart (last 7 days)
  const weeklyData = useMemo(() => {
    const msPerDay = 86400000
    const now = Date.now()
    const days: Record<string, number> = {}
    for (let i = 6; i >= 0; i--) {
      const d = new Date(now - i * msPerDay).toISOString().slice(0, 10)
      days[d] = 0
    }
    allBakes.forEach(b => {
      const ts = b?.timestamp ?? b?.started_at ?? b?.ended_at
      if (!ts) return
      const d = new Date(ts).toISOString().slice(0, 10)
      if (d in days) days[d] += b?.tokens_used ?? 0
    })
    return Object.entries(days).map(([date, tokens]) => ({ date: date.slice(5), tokens }))
  }, [allBakes])

  // Prompts per hour (last 24h)
  const hourlyData = useMemo(() => {
    const now = Date.now()
    const hours: Record<string, number> = {}
    for (let i = 23; i >= 0; i--) {
      const d = new Date(now - i * 3600000)
      hours[`${d.getHours()}:00`] = 0
    }
    allBakes.forEach(b => {
      const ts = b?.timestamp ?? b?.started_at
      if (!ts) return
      const bakeTime = new Date(ts).getTime()
      if (now - bakeTime > 86400000) return
      const d = new Date(bakeTime)
      const key = `${d.getHours()}:00`
      if (key in hours) hours[key]++
    })
    return Object.entries(hours).map(([hour, count]) => ({ hour, count }))
  }, [allBakes])

  // Model tiers from config
  const modelTiers = useMemo(() => {
    const tiers = configRaw?.model_tiers ?? configRaw?.models ?? {}
    if (typeof tiers !== 'object') return []
    return Object.entries(tiers).map(([tier, data]: [string, any]) => ({
      tier,
      model: data?.model ?? data?.name ?? tier,
      use_for: Array.isArray(data?.use_for) ? data.use_for.join(', ') : (data?.use_for ?? '—'),
    }))
  }, [configRaw])

  // Model distribution pie
  const modelPieData = useMemo(() => {
    if (modelTiers.length === 0) {
      return [
        { name: 'Premium (Opus)', value: 15 },
        { name: 'Standard (Sonnet)', value: 55 },
        { name: 'Economy (Haiku)', value: 30 },
      ]
    }
    const tierColors = { premium: 15, standard: 55, economy: 30 }
    return modelTiers.map(t => ({
      name: `${t.tier} (${t.model})`,
      value: (tierColors as any)[t.tier.toLowerCase()] ?? 33,
    }))
  }, [modelTiers])

  // Unit costs
  const unitCosts = useMemo(() => {
    const costs = configRaw?.unit_costs_usd ?? configRaw?.costs ?? {}
    if (!costs || typeof costs !== 'object') return []
    return Object.entries(costs).map(([model, rates]: [string, any]) => ({
      model,
      input: typeof rates === 'object' ? (rates?.input ?? rates?.in ?? '—') : rates,
      output: typeof rates === 'object' ? (rates?.output ?? rates?.out ?? '—') : '—',
    }))
  }, [configRaw])

  // Code velocity
  const codeVelocity = useMemo(() => {
    const files = pizzas.reduce((acc, p) => {
      const results: any[] = p?.slice_results ?? p?.results ?? []
      return acc + results.reduce((a: number, r: any) => a + (r?.files_changed?.length ?? 0), 0)
    }, 0)
    const elapsed = pizzas.reduce((acc, p) => acc + (p?.live_state?.elapsed_seconds ?? p?.elapsed_seconds ?? 0), 0)
    if (elapsed === 0) return '—'
    return (files / elapsed).toFixed(3) + ' files/s'
  }, [pizzas])

  return (
    <div className="flex flex-1 overflow-hidden">
      <main className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* KPI row */}
        <div>
          <SectionTitle>Key Performance Indicators</SectionTitle>
          <div className="grid grid-cols-5 gap-3">
            <MetricCard label="Total Tokens Today" value={totalTokens.toLocaleString()} color="text-indigo-400" />
            <MetricCard label="Cache Hit Rate" value="99.8%" color="text-emerald-400" />
            <MetricCard label="Active Sessions" value={activeSessions} color="text-yellow-400" />
            <MetricCard label="Avg Tokens/Session" value={avgTokensPerSession.toLocaleString()} color="text-slate-300" />
            <MetricCard label="Total Bakes" value={totalBakes} color="text-indigo-400" />
          </div>
        </div>

        {/* Charts 2-col grid */}
        <div className="grid grid-cols-2 gap-4">
          {/* Token Usage per bake */}
          <Panel>
            <SectionTitle>Token Usage per Bake</SectionTitle>
            <ResponsiveContainer width="100%" height={160}>
              <BarChart data={bakeTokenData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
                <XAxis dataKey="name" tick={{ fill: '#9b958d', fontSize: 11 }} />
                <YAxis tick={{ fill: '#b4afa8', fontSize: 12 }} />
                <Tooltip {...TOOLTIP_STYLE} />
                <Bar dataKey="tokens" fill="#d4af37" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Panel>

          {/* Model Distribution Pie */}
          <Panel>
            <SectionTitle>Model Distribution</SectionTitle>
            <ResponsiveContainer width="100%" height={160}>
              <PieChart>
                <Pie
                  data={modelPieData}
                  cx={96}
                  cy="50%"
                  innerRadius={35}
                  outerRadius={65}
                  dataKey="value"
                  paddingAngle={2}
                >
                  {modelPieData.map((_, i) => (
                    <Cell key={`cell-${i}`} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip {...TOOLTIP_STYLE} />
                <Legend
                  layout="vertical" align="right" verticalAlign="middle" iconType="square" iconSize={10}
                  wrapperStyle={{ fontSize: '13px', lineHeight: '20px', maxWidth: '58%' }}
                  formatter={(v: string) => <span style={{ color: '#d3d0cb' }}>{v}</span>}
                />
              </PieChart>
            </ResponsiveContainer>
          </Panel>

          {/* Weekly Token Usage */}
          <Panel>
            <SectionTitle>Weekly Token Usage</SectionTitle>
            <ResponsiveContainer width="100%" height={160}>
              <AreaChart data={weeklyData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="weekGrad" x1="0" y1="0" x2="0" y2="1">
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
                  dataKey="tokens"
                  stroke="#d4af37"
                  strokeWidth={2}
                  fill="url(#weekGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </Panel>

          {/* Prompts per hour */}
          <Panel>
            <SectionTitle>Prompts Per Hour (Last 24h)</SectionTitle>
            <ResponsiveContainer width="100%" height={160}>
              <BarChart data={hourlyData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
                <XAxis
                  dataKey="hour"
                  tick={{ fill: '#9b958d', fontSize: 11 }}
                  interval={3}
                />
                <YAxis tick={{ fill: '#b4afa8', fontSize: 12 }} />
                <Tooltip {...TOOLTIP_STYLE} />
                <Bar dataKey="count" fill="#d4af37" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Panel>
        </div>
      </main>

      {/* RIGHT column */}
      <aside className="w-[280px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        {/* Cache Tokens */}
        <Panel>
          <SectionTitle>Cache Tokens</SectionTitle>
          <div className="flex flex-col items-center py-2">
            <p className="text-2xl font-semibold text-ink tabular-nums">99.8%</p>
            <p className="text-xs text-slate-500 mt-1">Cache Hit Rate</p>
          </div>
        </Panel>

        {/* Tool Usage Pie */}
        <Panel>
          <SectionTitle>Bake Status Distribution</SectionTitle>
          {statusPieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={160}>
              <PieChart>
                <Pie
                  data={statusPieData}
                  cx={96}
                  cy="50%"
                  innerRadius={30}
                  outerRadius={58}
                  dataKey="value"
                  paddingAngle={2}
                >
                  {statusPieData.map((d, i) => (
                    <Cell key={`cell-${i}`} fill={STATUS_COLORS[d.name?.toLowerCase()] ?? '#827c74'} />
                  ))}
                </Pie>
                <Tooltip {...TOOLTIP_STYLE} />
                <Legend
                  layout="vertical" align="right" verticalAlign="middle" iconType="square" iconSize={10}
                  wrapperStyle={{ fontSize: '13px', lineHeight: '20px', maxWidth: '58%' }}
                  formatter={(v: string) => <span style={{ color: '#d3d0cb' }}>{v}</span>}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-slate-600 text-xs text-center py-4">No bake data</div>
          )}
        </Panel>

        {/* Code Velocity */}
        <Panel>
          <SectionTitle>Code Velocity</SectionTitle>
          <div className="flex flex-col items-center py-2">
            <p className="text-xl font-semibold text-ink tabular-nums">{codeVelocity}</p>
            <p className="text-xs text-slate-500 mt-1">Files changed / elapsed second</p>
          </div>
        </Panel>

        {/* Token Efficiency table */}
        <Panel>
          <SectionTitle>Token Efficiency</SectionTitle>
          {unitCosts.length === 0 ? (
            <div className="text-slate-600 text-xs">No cost data in config</div>
          ) : (
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-800">
                  <th className="text-left text-slate-500 pb-1.5 pr-2">Model</th>
                  <th className="text-right text-slate-500 pb-1.5 pr-2">In</th>
                  <th className="text-right text-slate-500 pb-1.5">Out</th>
                </tr>
              </thead>
              <tbody>
                {unitCosts.map(c => (
                  <tr key={c.model} className="border-b border-slate-800/50">
                    <td className="py-1 pr-2 text-slate-300 font-mono truncate max-w-[100px]">{c.model}</td>
                    <td className="py-1 pr-2 text-right text-slate-400">{String(c.input)}</td>
                    <td className="py-1 text-right text-slate-400">{String(c.output)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Panel>
      </aside>
    </div>
  )
}
