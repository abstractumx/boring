import { useCallback } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchStatusBar, fetchTable } from '../api/client'
import { ago, fmtTime } from '../comms/types'
import { Card, Empty, KeyVal, Meter, Stat, Status } from '../ui/kit'
import type { Member, RoundTableData } from '../table/types'
import { nameOf, usd } from '../table/types'
import { useCycle } from '../table/useCycle'

// Overview: everything here is computed live (G-42) from three sources:
//   /api/cycle/state  the Orchestrator DAO cycle and today's cost ledger
//   /api/table        the message bus, in the Founder's scope
//   /api/status-bar   the count of files in .claude/alerts/
export default function OverviewPage({ tab }: { tab: string }) {
  return tab === 'workload' ? <Workload /> : <Pulse />
}

const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`

/* ── Pulse: what was spent, what is waiting, what the last cycle did ────────── */

function Pulse() {
  const { cycle, offline } = useCycle(4000)
  const tableF = useCallback(() => fetchTable(), [])
  const sbF = useCallback(() => fetchStatusBar(), [])
  const { data: table } = usePolling<RoundTableData | null>(tableF, 5000, null)
  const { data: sb } = usePolling(sbF, 5000, {} as any)

  if (!cycle) {
    return <div className="flex-1"><Empty title={offline ? 'The API is out of reach' : 'Reading the cycle state'}>
      {offline ? 'The API on :8765 did not answer. It is retried every 4 seconds.' : 'One moment.'}</Empty></div>
  }
  const { spend, queue: q, last } = cycle
  const left = Math.max(0, spend.daily_cap_usd - spend.today_usd)
  const tone = spend.pct >= 100 ? 'bad' : spend.pct >= 75 ? 'warn' : 'brass'
  const alerts: number = sb?.alerts ?? 0

  // Subject of the thread each message belongs to, so outcomes read as questions, not ids.
  const subjects: Record<string, string> = {}
  for (const t of table?.threads ?? []) for (const m of t.messages) subjects[m.id] = t.subject
  const outcomes = Object.entries(last?.messages ?? {})
  const failures = Object.entries(q.failed).flatMap(([id, seats]) => Object.entries(seats).map(([seat, why]) => ({ id, seat, why })))
  const flagged = failures.length + (cycle.can_run ? 0 : 1) + (last?.error ? 1 : 0) + (alerts ? 1 : 0)

  return (
    <div className="flex-1 overflow-y-auto p-phi-5 space-y-phi-5">
      <div className="grid grid-cols-golden gap-phi-5">
        <div className="grid grid-cols-3 gap-phi-5">
          <Stat label="Spent today" value={usd(spend.today_usd)}
            sub={`${plural(spend.calls_today, 'model call')} · ${spend.tokens_today.toLocaleString()} tokens`} />
          <Stat label="Waiting" value={q.open} unit={q.open === 1 ? 'message' : 'messages'}
            sub={q.open ? `reply owed by ${q.owed_by.map(nameOf).join(', ')}` : 'every message is answered'} />
          <Stat label="Last cycle" value={last?.finished ? last.calls ?? 0 : '—'} unit={last?.finished ? (last.calls === 1 ? 'call' : 'calls') : undefined}
            sub={cycle.running ? 'a cycle is running now' : last?.finished ? `${ago(last.finished)} · ${usd(last.spent_usd)}` : 'no cycle has run yet'} />
        </div>
        <Card title="Daily cap">
          <div className="flex items-baseline gap-phi-3">
            <span className="text-xl font-semibold tracking-tight text-ink tabular-nums">{usd(spend.today_usd)}</span>
            <span className="text-sm text-ink-3">of {usd(spend.daily_cap_usd, 2)}</span>
          </div>
          <div className="mt-phi-4"><Meter label="Daily spend cap used" value={spend.pct} tone={tone} /></div>
          <p className="text-xs text-ink-3 mt-phi-3">
            {spend.pct}% used · {usd(left, 2)} left · resets at 00:00 UTC · one cycle may spend at most {usd(spend.cycle_cap_usd, 2)}
          </p>
        </Card>
      </div>

      <div className="grid grid-cols-golden gap-phi-5 items-start">
        <div className="space-y-phi-5">
          <Card title="Orchestrator DAO" hint="Live: the message bus, the cycle state and today's cost ledger">
            <div className="grid grid-cols-2 gap-x-phi-6">
              <div>
                <KeyVal k="Cycle">
                  {cycle.running ? <Status tone="brass" pulse>Running</Status>
                    : cycle.can_run ? <Status tone="good">Ready</Status> : <Status tone="warn">No API key</Status>}
                </KeyVal>
                <KeyVal k="Starts">when you send a message</KeyVal>
                <KeyVal k="Last started">{fmtTime(last?.started ?? null)}</KeyVal>
                <KeyVal k="Last finished">{fmtTime(last?.finished ?? null)}</KeyVal>
                <KeyVal k="Last scope">{!last?.finished ? '—' : last.scope ? plural(last.scope.length, 'message') : 'everything waiting'}</KeyVal>
              </div>
              <div>
                <KeyVal k="Model">{cycle.model ? <span className="font-mono text-xs">{cycle.model}</span> : '—'}</KeyVal>
                <KeyVal k="Effort">{cycle.effort ?? '—'}</KeyVal>
                <KeyVal k="Seats">8 and the Orchestrator DAO</KeyVal>
                <KeyVal k="Cycle cap">{usd(spend.cycle_cap_usd, 2)}</KeyVal>
                <KeyVal k="Other inbox files">{q.other ? `${q.other} left untouched` : 'none'}</KeyVal>
              </div>
            </div>
          </Card>

          <Card flush title="Last cycle, message by message" hint={last?.finished ? `Finished ${fmtTime(last.finished)}` : undefined}>
            {outcomes.length === 0 ? <Empty title="Nothing to show">A cycle lists here what it did with each message.</Empty> : (
              <ul className="border-t border-line">
                {outcomes.map(([id, o]) => {
                  const failed = Object.entries(o.failed ?? {})
                  return (
                    <li key={id} className="px-phi-5 py-phi-4 border-b border-line last:border-0">
                      <p className="text-sm text-ink truncate">{subjects[id] ?? id}</p>
                      <p className="mt-phi-1 text-xs text-ink-2">
                        {o.answered.length ? `Answered by ${o.answered.map(nameOf).join(', ')}`
                          : o.note === 'nothing owed' ? 'Closed without a call: a later message in the thread covers it, or no reply was asked'
                            : 'No reply filed'}
                      </p>
                      {failed.map(([seat, why]) => (
                        <p key={seat} className="mt-phi-1"><Status tone="bad"><span className="whitespace-normal"><span className="text-ink">{nameOf(seat)}</span>: {why}</span></Status></p>
                      ))}
                    </li>
                  )
                })}
              </ul>
            )}
          </Card>
        </div>

        <Card title="Needs attention">
          {flagged === 0 ? <Status tone="good">Nothing is flagged.</Status> : (
            <ul className="space-y-phi-3">
              {!cycle.can_run && (
                <li><Status tone="warn"><span className="whitespace-normal text-ink">The console is running without an API key, so no seat can answer. In a terminal, in the project folder, run <span className="font-mono">make up</span>.</span></Status></li>
              )}
              {last?.error && <li><Status tone="bad"><span className="whitespace-normal text-ink">Last cycle: {last.error}</span></Status></li>}
              {failures.map(f => (
                <li key={`${f.id}${f.seat}`}><Status tone="bad"><span className="whitespace-normal text-ink">{nameOf(f.seat)} did not answer “{subjects[f.id] ?? f.id}”: {f.why}</span></Status></li>
              ))}
              {alerts > 0 && <li><Status tone="warn"><span className="whitespace-normal text-ink">{plural(alerts, 'file')} in <span className="font-mono">.claude/alerts/</span></span></Status></li>}
            </ul>
          )}
        </Card>
      </div>
    </div>
  )
}

/* ── Workload: one row per seat, from the bus and today's ledger ───────────── */

function Workload() {
  const { cycle } = useCycle(4000)
  const tableF = useCallback(() => fetchTable(), [])
  const { data: table, loading } = usePolling<RoundTableData | null>(tableF, 5000, null)
  const members: Member[] = table ? [table.orchestrator, ...table.seats] : []
  const by = cycle?.spend.by_agent ?? {}
  const owing = members.filter(m => m.awaiting > 0).length
  const calls = Object.values(by).reduce((n, r) => n + r.calls, 0)

  return (
    <div className="flex-1 overflow-y-auto p-phi-5 space-y-phi-5">
      <div className="grid grid-cols-[repeat(3,minmax(0,233px))] gap-phi-5">
        <Stat label="At the table" value={members.length} sub="Orchestrator DAO + 8 seats" />
        <Stat label="Owing a reply" value={owing} sub={owing ? 'answered at the next cycle' : 'nobody owes you anything'} />
        <Stat label="Calls today" value={calls} sub={`${usd(cycle?.spend.today_usd)} spent`} />
      </div>
      <Card flush title="Workload by seat" hint="Today's model calls from the cost ledger; replies and threads from the message bus">
        {members.length === 0 ? <Empty title={loading ? 'Reading the table' : 'The table is out of reach'} /> : (
          <table className="w-full text-sm border-t border-line">
            <thead>
              <tr className="text-left">
                {['Seat', 'Owes you', 'Said at the table', 'Last spoke', 'Calls today', 'Tokens today', 'Spent today'].map((h, i) => (
                  <th key={h} className={`eyebrow font-semibold px-phi-5 py-phi-3 border-b border-line ${i >= 4 ? 'text-right' : ''}`}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {members.map(m => {
                const row = by[m.id]
                return (
                  <tr key={m.id} className="border-b border-line last:border-0 hover:bg-surface-2/60">
                    <td className="px-phi-5 py-phi-3">
                      <span className="text-ink font-medium">{m.name}</span>
                      <span className="block text-xs text-ink-3">{m.title}</span>
                    </td>
                    <td className="px-phi-5 py-phi-3">
                      {m.awaiting ? <Status tone="warn">{plural(m.awaiting, 'reply', 'replies')}</Status> : <span className="text-xs text-ink-3">nothing</span>}
                    </td>
                    <td className="px-phi-5 py-phi-3 text-xs text-ink-2 tabular-nums">{plural(m.said, 'message')}</td>
                    <td className="px-phi-5 py-phi-3 text-xs text-ink-3 tabular-nums whitespace-nowrap">{m.last_spoke ? fmtTime(m.last_spoke) : 'never'}</td>
                    <td className="px-phi-5 py-phi-3 text-right text-xs text-ink tabular-nums">{row?.calls ?? 0}</td>
                    <td className="px-phi-5 py-phi-3 text-right text-xs text-ink-2 tabular-nums">{(row?.tokens ?? 0).toLocaleString()}</td>
                    <td className="px-phi-5 py-phi-3 text-right text-xs text-ink tabular-nums">{usd(row?.usd ?? 0)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  )
}
