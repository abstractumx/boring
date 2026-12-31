import { useCallback } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchCycle, fetchOrch, fetchStatusBar, fetchUtil } from '../api/client'
import { fmtTime } from '../comms/types'
import { Card, Empty, KeyVal, Meter, Stat, Status, type Tone } from '../ui/kit'
import { StatusBadge } from '../components/StatusBadge'

const HEALTH: Record<string, Tone> = { healthy: 'good', busy: 'warn', degraded: 'warn', critical: 'bad' }
const num = (v: unknown) => (typeof v === 'number' ? v.toLocaleString() : '—')

export default function OverviewPage({ tab }: { tab: string }) {
  return tab === 'workload' ? <Workload /> : <Pulse />
}

/* ── Pulse: the iron triangle, the budget, the Orchestrator ────────────────── */

function Pulse() {
  const cycleF = useCallback(() => fetchCycle(), [])
  const orchF = useCallback(() => fetchOrch(), [])
  const sbF = useCallback(() => fetchStatusBar(), [])
  const { data: cycle } = usePolling(cycleF, 5000, {} as any)
  const { data: orch } = usePolling(orchF, 5000, {} as any)
  const { data: sb } = usePolling(sbF, 5000, {} as any)

  const it = cycle?.iron_triangle ?? {}
  const cost = it.cost ?? {}, time = it.time ?? {}, done = it.done ?? {}
  const pct = sb?.tokens_pct ?? 0
  const health = String(orch?.health?.status ?? '').toLowerCase()
  const inbox = orch?.inbox_status ?? {}
  const mon = orch?.agent_monitoring ?? {}
  const poll = orch?.polling_cycles ?? {}
  const dir = orch?.directives ?? {}
  const directives = [dir.budget_pause_active && 'budget pause', dir.risk_alert_active && 'risk alert', dir.security_alert_active && 'security alert'].filter(Boolean)
  const issues: string[] = orch?.health?.issues ?? []
  const notes: string[] = orch?.health?.recommendations ?? []

  return (
    <div className="flex-1 overflow-y-auto p-phi-5 space-y-phi-5">
      <div className="grid grid-cols-golden gap-phi-5">
        <div className="grid grid-cols-3 gap-phi-5">
          <Stat label="Cost" value={num(cost.current?.tokens_used)} unit="tokens"
            sub={`$${(cost.current?.estimated_usd ?? 0).toFixed(2)} this cycle`} />
          <Stat label="Time" value={num(time.current?.elapsed_seconds)} unit="s"
            sub={`wait-to-work ratio ${time.wait_to_work_ratio ?? '—'}`} />
          <Stat label="Done" value={num(done.current?.units_processed)} unit="units"
            sub={`quality ${done.current?.quality_score ?? '—'} · target ${done.target?.quality_threshold ?? '—'}`} />
        </div>
        <Card title="Daily budget">
          <div className="flex items-baseline gap-phi-3">
            <span className="text-xl font-semibold tracking-tight text-ink tabular-nums">{num(sb?.tokens_used)}</span>
            <span className="text-sm text-ink-3">of {sb?.tokens_cap ? `${Math.round(sb.tokens_cap / 1000)}K` : '—'} tokens</span>
          </div>
          <div className="mt-phi-4"><Meter label="Daily token budget used" value={pct} tone={pct >= 100 ? 'bad' : pct >= 75 ? 'warn' : 'brass'} /></div>
          <p className="text-xs text-ink-3 mt-phi-3">{pct}% used · {num(cost.budget?.daily_remaining)} left · resets at 00:00 UTC</p>
        </Card>
      </div>

      <div className="grid grid-cols-golden gap-phi-5 items-start">
        <Card title="Orchestrator DAO" hint="From workflow_state/orchestrator_status.json">
          <div className="grid grid-cols-2 gap-x-phi-6">
            <div>
              <KeyVal k="Health">{health ? <Status tone={HEALTH[health] ?? 'idle'}><span className="capitalize">{health}</span></Status> : '—'}</KeyVal>
              <KeyVal k="Inbox waiting">{num(inbox.pending_messages)}</KeyVal>
              <KeyVal k="Inbox processed">{num(inbox.processed_messages)}</KeyVal>
              <KeyVal k="Inbox failed">{num(inbox.failed_messages)}</KeyVal>
              <KeyVal k="Directives in force">{directives.length ? directives.join(', ') : 'none'}</KeyVal>
            </div>
            <div>
              <KeyVal k="Agents active">{num(mon.active_agents)} of {num(mon.total_agents)}</KeyVal>
              <KeyVal k="Inbox cycle">{poll.inbox_polling?.interval_seconds ? `every ${poll.inbox_polling.interval_seconds} s` : '—'}</KeyVal>
              <KeyVal k="Agent ping">{poll.agent_pinging?.interval_seconds ? `every ${poll.agent_pinging.interval_seconds / 60} min` : '—'}</KeyVal>
              <KeyVal k="Daily report">{poll.daily_reporting?.interval ?? '—'}</KeyVal>
              <KeyVal k="Status written">{fmtTime(orch?.timestamp)}</KeyVal>
            </div>
          </div>
        </Card>

        <div className="space-y-phi-5">
          <Card title="Needs attention">
            {issues.length + notes.length === 0 ? <Status tone="good">Nothing is flagged.</Status> : (
              <ul className="space-y-phi-3">
                {issues.map((t, i) => <li key={`i${i}`}><Status tone="bad"><span className="whitespace-normal text-ink">{t}</span></Status></li>)}
                {notes.map((t, i) => <li key={`n${i}`}><Status tone="warn"><span className="whitespace-normal text-ink">{t}</span></Status></li>)}
              </ul>
            )}
            <p className="text-xs text-ink-3 mt-phi-4">{sb?.alerts ?? 0} file{sb?.alerts === 1 ? '' : 's'} in <span className="font-mono">.claude/alerts/</span></p>
          </Card>
          <Card title="Cycle">
            <KeyVal k="Cycle">{cycle?.cycle_id ?? '—'}</KeyVal>
            <KeyVal k="State"><span className="capitalize">{String(cycle?.status ?? '—').replace(/_/g, ' ')}</span></KeyVal>
            <KeyVal k="Scope">{done.task_scope ?? '—'}</KeyVal>
            <KeyVal k="Updated">{fmtTime(cycle?.timestamp_updated)}</KeyVal>
          </Card>
        </div>
      </div>
    </div>
  )
}

/* ── Workload: one row per agent ───────────────────────────────────────────── */

interface Row { agent_name: string; status: string; utilization_pct: number; last_activity: string | null; capacity_note: string | null; current_task: string | null }

function Workload() {
  const utilF = useCallback(() => fetchUtil(), [])
  const { data: util, loading } = usePolling(utilF, 5000, {} as any)
  const rows: Row[] = (util?.agents ?? []).slice().sort((a: Row, b: Row) => (b.utilization_pct ?? 0) - (a.utilization_pct ?? 0))
  const working = rows.filter(r => (r.utilization_pct ?? 0) > 0 || (r.status ?? 'idle').toLowerCase() !== 'idle').length
  const avg = rows.length ? Math.round(rows.reduce((n, r) => n + (r.utilization_pct ?? 0), 0) / rows.length) : 0

  return (
    <div className="flex-1 overflow-y-auto p-phi-5 space-y-phi-5">
      <div className="grid grid-cols-[repeat(3,minmax(0,233px))] gap-phi-5">
        <Stat label="Agents" value={rows.length} sub="reporting utilization" />
        <Stat label="Working now" value={working} sub={`${rows.length - working} idle`} />
        <Stat label="Average load" value={avg} unit="%" sub="of capacity in use" />
      </div>
      <Card flush title="Workload by agent" hint="From workflow_state/resource_utilization.json, highest load first">
        {rows.length === 0 ? <Empty title={loading ? 'Reading utilization' : 'No utilization reported'} /> : (
          <table className="w-full text-sm border-t border-line">
            <thead>
              <tr className="text-left">
                {['Agent', 'Status', 'Load', 'Doing', 'Last activity'].map(h => (
                  <th key={h} className="eyebrow font-semibold px-phi-5 py-phi-3 border-b border-line">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(r => (
                <tr key={r.agent_name} className="border-b border-line last:border-0 hover:bg-surface-2/60">
                  <td className="px-phi-5 py-phi-3 text-ink font-medium">{r.agent_name}</td>
                  <td className="px-phi-5 py-phi-3"><StatusBadge status={r.status ?? 'idle'} /></td>
                  <td className="px-phi-5 py-phi-3 w-[233px]">
                    <div className="flex items-center gap-phi-4">
                      <div className="flex-1"><Meter label={`${r.agent_name} load`} value={r.utilization_pct ?? 0} /></div>
                      <span className="w-phi-6 text-right text-xs text-ink tabular-nums">{r.utilization_pct ?? 0}%</span>
                    </div>
                  </td>
                  <td className="px-phi-5 py-phi-3 text-xs text-ink-2">{r.current_task ?? r.capacity_note ?? '—'}</td>
                  <td className="px-phi-5 py-phi-3 text-xs text-ink-3 tabular-nums whitespace-nowrap">{fmtTime(r.last_activity)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  )
}
