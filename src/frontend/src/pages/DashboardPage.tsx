import { useCallback } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell
} from 'recharts'
import { usePolling } from '../hooks/usePolling'
import { fetchCycle, fetchUtil, fetchOrch } from '../api/client'
import { MetricCard } from '../components/MetricCard'
import { StatusBadge } from '../components/StatusBadge'
import { SectionTitle } from '../components/SectionTitle'
import { Panel } from '../components/Panel'
import { AlertTriangle, CheckCircle, RefreshCw } from 'lucide-react'

const TOOLTIP_STYLE = {
  contentStyle: {
    background: '#0a1119',
    border: '1px solid #1e3247',
    borderRadius: '6px',
    fontSize: '11px',
  },
}

const AGENT_COLORS: Record<string, string> = {
  ceo: '#38e1ff',
  cto: '#38e1ff',
  cfo: '#10b981',
  ciso: '#ef4444',
  coo: '#38e1ff',
  cio: '#38e1ff',
  cro: '#f59e0b',
  legal: '#a78bfa',
  orchestrator: '#38e1ff',
  dev: '#10b981',
  pm: '#38e1ff',
  marketing: '#f59e0b',
  qa: '#10b981',
  security_analyst: '#ef4444',
  security_architect: '#ef4444',
  incident_responder: '#ef4444',
  grc_specialist: '#f59e0b',
}

export default function DashboardPage() {
  const cycleF = useCallback(() => fetchCycle(), [])
  const utilF = useCallback(() => fetchUtil(), [])
  const orchF = useCallback(() => fetchOrch(), [])

  const { data: cycle, loading: cycleLoading } = usePolling(cycleF, 5000, {} as any)
  const { data: util, loading: utilLoading } = usePolling(utilF, 5000, {} as any)
  const { data: orch, loading: orchLoading } = usePolling(orchF, 5000, {} as any)

  const it = cycle?.iron_triangle ?? {}
  const cost = it?.cost ?? {}
  const time = it?.time ?? {}
  const done = it?.done ?? {}

  const metrics = [
    {
      label: 'Tokens Used',
      value: cost?.current?.tokens_used?.toLocaleString() ?? '—',
      sub: 'iron triangle · cost',
      color: 'text-indigo-400',
    },
    {
      label: 'Daily Remaining',
      value: cost?.budget?.daily_remaining?.toLocaleString() ?? '—',
      sub: 'budget remaining',
      color: 'text-emerald-400',
    },
    {
      label: 'Elapsed (s)',
      value: time?.current?.elapsed_seconds ?? '—',
      sub: 'iron triangle · time',
      color: 'text-slate-300',
    },
    {
      label: 'W/W Ratio',
      value: time?.wait_to_work_ratio ?? '—',
      sub: 'wait-to-work',
      color: 'text-yellow-400',
    },
    {
      label: 'Units Done',
      value: done?.current?.units_processed ?? '—',
      sub: 'iron triangle · done',
      color: 'text-emerald-400',
    },
    {
      label: 'Quality Score',
      value: done?.current?.quality_score ?? '—',
      sub: 'current quality',
      color: 'text-indigo-400',
    },
  ]

  // Build agent utilization rows — API returns { agents: [...], summary: {...} }
  const agents: Array<{ name: string; pct: number; status: string }> = (
    (util?.agents ?? []) as any[]
  ).map((a: any) => ({
    name: a.agent_name ?? '—',
    pct: a.utilization_pct ?? 0,
    status: a.status ?? 'idle',
  }))

  // Build utilization bar chart data
  const chartData = agents.map(a => ({ name: a.name, pct: a.pct }))

  // Budget gauge values
  const tokensUsed = cost?.current?.tokens_used ?? 0
  const budgetTotal = 100000
  const budgetPct = Math.min(100, Math.round((tokensUsed / budgetTotal) * 100))
  const gaugeColor =
    budgetPct < 75 ? 'bg-emerald-500' : budgetPct < 100 ? 'bg-yellow-400' : 'bg-red-500'
  const gaugeTextColor =
    budgetPct < 75 ? 'text-emerald-400' : budgetPct < 100 ? 'text-yellow-400' : 'text-red-400'

  // Orchestrator
  const orchStatus = orch?.health?.status ?? 'unknown'
  const orchDaemon = orch?.orchestrator_status?.daemon_running ? 'Running' : 'Stopped'
  const orchCycles = orch?.polling_cycles?.inbox_polling?.interval_seconds
    ? `${orch.polling_cycles.inbox_polling.interval_seconds}s`
    : '—'

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* CENTER */}
      <main className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Iron Triangle 2×3 grid */}
        <div>
          <SectionTitle>Iron Triangle</SectionTitle>
          {cycleLoading ? (
            <div className="text-slate-500 text-sm">Loading...</div>
          ) : (
            <div className="grid grid-cols-3 gap-3">
              {metrics.map(m => (
                <MetricCard key={m.label} label={m.label} value={m.value} sub={m.sub} color={m.color} />
              ))}
            </div>
          )}
        </div>

        {/* Agent Utilization Bar Chart */}
        <Panel>
          <SectionTitle>Agent Utilization</SectionTitle>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={140}>
              <BarChart data={chartData} margin={{ top: 4, right: 4, left: -20, bottom: 40 }}>
                <XAxis
                  dataKey="name"
                  tick={{ fill: '#5f7d96', fontSize: 10 }}
                  angle={-35}
                  textAnchor="end"
                  interval={0}
                />
                <YAxis tick={{ fill: '#5f7d96', fontSize: 10 }} domain={[0, 100]} />
                <Tooltip {...TOOLTIP_STYLE} formatter={(v: any) => [`${v}%`, 'Utilization']} />
                <Bar dataKey="pct" radius={[3, 3, 0, 0]}>
                  {chartData.map((entry, i) => (
                    <Cell key={`cell-${i}`} fill={AGENT_COLORS[entry.name] ?? '#38e1ff'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-slate-500 text-sm text-center py-6">
              {utilLoading ? 'Loading...' : 'No utilization data'}
            </div>
          )}
        </Panel>

        {/* Agent Utilization Table */}
        <Panel>
          <SectionTitle>Agent Detail</SectionTitle>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-800">
                  <th className="text-left text-slate-500 pb-2 pr-4">Agent</th>
                  <th className="text-left text-slate-500 pb-2 pr-4">Status</th>
                  <th className="text-left text-slate-500 pb-2 w-32">Utilization</th>
                </tr>
              </thead>
              <tbody>
                {agents.length === 0 ? (
                  <tr>
                    <td colSpan={3} className="text-slate-600 text-center py-4">
                      {utilLoading ? 'Loading...' : 'No agent data available'}
                    </td>
                  </tr>
                ) : (
                  agents.map(a => {
                    const barColor = AGENT_COLORS[a.name] ?? '#38e1ff'
                    return (
                      <tr key={a.name} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                        <td className="py-1.5 pr-4 font-mono text-slate-300">{a.name}</td>
                        <td className="py-1.5 pr-4">
                          <StatusBadge status={a.status} />
                        </td>
                        <td className="py-1.5">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                              <div
                                className="h-full rounded-full transition-all"
                                style={{ width: `${Math.min(100, a.pct)}%`, background: barColor }}
                              />
                            </div>
                            <span className="text-slate-500 w-8 text-right">{a.pct}%</span>
                          </div>
                        </td>
                      </tr>
                    )
                  })
                )}
              </tbody>
            </table>
          </div>
        </Panel>
      </main>

      {/* RIGHT */}
      <aside className="w-[280px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        {/* Budget Gauge */}
        <Panel>
          <SectionTitle>Budget Gauge</SectionTitle>
          <div className="flex flex-col items-center gap-2 py-2">
            {/* Vertical progress bar */}
            <div className="relative w-10 h-40 bg-slate-800 rounded-full overflow-hidden flex flex-col-reverse">
              <div
                className={`${gaugeColor} rounded-full transition-all duration-700`}
                style={{ height: `${budgetPct}%` }}
              />
            </div>
            <span className={`text-2xl font-bold ${gaugeTextColor}`}>{budgetPct}%</span>
            <span className="text-xs text-slate-500">
              {tokensUsed.toLocaleString()} / 100K tokens
            </span>
            <div className="w-full mt-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
              <div
                className={`${gaugeColor} h-full rounded-full transition-all duration-700`}
                style={{ width: `${budgetPct}%` }}
              />
            </div>
          </div>
        </Panel>

        {/* Orchestrator Health */}
        <Panel>
          <SectionTitle>Orchestrator</SectionTitle>
          {orchLoading ? (
            <div className="text-slate-500 text-sm">Loading...</div>
          ) : (
            <div className="space-y-2 text-xs">
              <div className="flex items-center justify-between">
                <span className="text-slate-400">Health</span>
                <StatusBadge status={orchStatus} />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-400">Daemon</span>
                <span className="text-slate-300 font-mono">{orchDaemon}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-400">Poll Cycles</span>
                <span className="text-slate-300 font-mono">{orchCycles}</span>
              </div>
              {orch?.last_cycle && (
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Last Cycle</span>
                  <span className="text-slate-300 font-mono text-[10px]">{orch.last_cycle}</span>
                </div>
              )}
            </div>
          )}
        </Panel>

        {/* Recent Alerts */}
        <Panel>
          <SectionTitle>Recent Alerts</SectionTitle>
          {(() => {
            const alerts: any[] = orch?.alerts ?? cycle?.alerts ?? []
            if (alerts.length === 0) {
              return (
                <div className="flex items-center gap-2 text-emerald-400 text-xs">
                  <CheckCircle size={13} />
                  No active alerts
                </div>
              )
            }
            return (
              <div className="space-y-1.5">
                {alerts.slice(0, 6).map((a: any, i: number) => (
                  <div key={i} className="flex items-start gap-2 text-xs">
                    <AlertTriangle size={12} className="text-yellow-400 mt-0.5 shrink-0" />
                    <span className="text-slate-300 break-words">
                      {typeof a === 'string' ? a : a?.message ?? JSON.stringify(a)}
                    </span>
                  </div>
                ))}
              </div>
            )
          })()}
        </Panel>

        {/* System Info */}
        <Panel>
          <SectionTitle>System Info</SectionTitle>
          <div className="space-y-1.5 text-xs">
            {cycle?.cycle_id && (
              <div className="flex justify-between">
                <span className="text-slate-500">Cycle ID</span>
                <span className="text-slate-300 font-mono">{cycle.cycle_id}</span>
              </div>
            )}
            {cycle?.timestamp && (
              <div className="flex justify-between">
                <span className="text-slate-500">Updated</span>
                <span className="text-slate-400 font-mono text-[10px]">
                  {new Date(cycle.timestamp).toLocaleTimeString()}
                </span>
              </div>
            )}
            <div className="flex items-center gap-1.5 text-slate-500 mt-1">
              <RefreshCw size={10} />
              <span>Auto-refresh every 5s</span>
            </div>
          </div>
        </Panel>
      </aside>
    </div>
  )
}
