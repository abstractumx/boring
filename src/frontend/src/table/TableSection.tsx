import { useCallback, useEffect, useState } from 'react'
import { ArrowRight, Play } from 'lucide-react'
import { usePolling } from '../hooks/usePolling'
import { fetchTable } from '../api/client'
import { ago, fmtTime } from '../comms/types'
import { Card, Empty, KeyVal, Status } from '../ui/kit'
import { go } from '../ui/route'
import type { CycleState, RoundTableData } from './types'
import { nameOf, usd } from './types'
import { runBlocker, useCycle } from './useCycle'
import Diagram from './Diagram'
import Minutes, { ThreadList } from './Minutes'
import Executives from './Executives'
import Decisions from './Decisions'

// Round Table: the Founder's whole messaging scope. Data: /api/table (comms.round_table)
// and /api/cycle/state (the Orchestrator DAO cycle that produces the replies).
//   The Table        what the C-level say, and questions the Orchestrator DAO carries to them
//   Orchestrator DAO the Founder's single point of contact, one to one, and the cycle controls
//   Executives       one panel per seat
//   Decisions        the decision log
export default function TableSection({ tab, arg }: { tab: string; arg?: string }) {
  const tableF = useCallback(() => fetchTable(), [])
  const { cycle, run, busy, runError, refresh: refreshCycle } = useCycle()
  // Replies are filed while a cycle runs: read the table faster then.
  const { data, error, refresh } = usePolling<RoundTableData | null>(tableF, cycle?.running ? 1500 : 4000, null)
  const running = !!cycle?.running
  useEffect(() => { refresh() }, [running, refresh])   // pick up the last replies the moment a cycle ends

  if (!data) {
    return <div className="flex-1"><Empty title={error ? 'The table is out of reach' : 'Setting the table'}>
      {error ? 'The API on :8765 did not answer. It is retried every 4 seconds.' : 'Reading the message bus.'}</Empty></div>
  }
  const sent = () => { refresh(); refreshCycle() }
  const ctl: Ctl = { cycle, run, busy, runError }
  if (tab === 'orchestrator') return <Line data={data} threadId={arg} refresh={sent} ctl={ctl} />
  if (tab === 'executives') return <Executives seats={data.seats} seatId={arg} />
  if (tab === 'decisions') return <Decisions />
  return <Table data={data} threadId={arg} refresh={sent} ctl={ctl} />
}

interface Ctl { cycle: CycleState | null; run: () => void; busy: boolean; runError: string | null }

function Table({ data, threadId, refresh, ctl }: { data: RoundTableData; threadId?: string; refresh: () => void; ctl: Ctl }) {
  const [seat, setSeat] = useState<string | null>(null)
  const all = data.threads.filter(t => t.channel === 'table')
  const threads = seat ? all.filter(t => t.participants.includes(seat)) : all
  const active = all.find(t => t.thread_id === threadId) ?? null
  const picked = data.seats.find(s => s.id === seat)

  return (
    <div className="flex-1 min-h-0 grid grid-cols-golden-r gap-phi-5 p-phi-5">
      <div className="min-h-0 flex flex-col gap-phi-5">
        <section className="card shrink-0">
          <div className="mx-auto w-full max-w-[46vh] aspect-square p-phi-3">
            <Diagram seats={data.seats} orchestrator={data.orchestrator} selected={seat} onSelect={setSeat}
              onOrchestrator={() => go('table/orchestrator')} />
          </div>
          <div className="h-phi-7 px-phi-5 flex items-center gap-phi-4 border-t border-line">
            {picked ? (
              <>
                <p className="min-w-0 flex-1 text-xs text-ink-2 truncate">
                  <span className="font-semibold text-ink">{picked.name}</span> · {picked.title}{picked.veto && ` · ${picked.veto} veto`}
                </p>
                <button className="btn" onClick={() => go(`table/executives/${picked.id}`)}>Open panel<ArrowRight size={14} /></button>
              </>
            ) : (
              <p className="text-xs text-ink-3">Select a seat to follow one executive. A diamond marks a veto holder.</p>
            )}
          </div>
        </section>

        <Card flush className="flex-1" title={picked ? `Threads with ${picked.name}` : 'Threads at the table'}
          action={<span className="text-2xs text-ink-3">{threads.length}</span>}>
          <div className="h-full flex flex-col">
            <div className="flex-1 min-h-0 overflow-y-auto border-t border-line">
              <ThreadList threads={threads} activeId={active?.thread_id ?? null} onPick={t => go(`table/table/${encodeURIComponent(t.thread_id)}`)}
                empty={picked ? `${picked.name} has not taken part in any thread.` : 'Put a question to the table to open the first thread.'} />
            </div>
            <p className="shrink-0 px-phi-5 py-phi-3 border-t border-line text-2xs text-ink-3">
              {data.off_table_messages
                ? `${data.off_table_messages} message${data.off_table_messages === 1 ? '' : 's'} below the C-level ${data.off_table_messages === 1 ? 'is' : 'are'} kept off this table.`
                : 'Only the Orchestrator DAO and the C-level speak here.'}
            </p>
          </div>
        </Card>
      </div>

      <Minutes channel="table" thread={active} filing={!!threadId && !active} seats={data.seats}
        cycle={ctl.cycle} onRun={ctl.run} running={ctl.busy}
        onNew={() => go('table/table')}
        onSent={id => { refresh(); go(`table/table/${encodeURIComponent(id)}`) }} />
    </div>
  )
}

/* ── The cycle, as the Founder needs to see it ─────────────────────────────── */

function CycleCard({ data, ctl }: { data: RoundTableData; ctl: Ctl }) {
  const { cycle, run, busy, runError } = ctl
  const blocker = runBlocker(cycle)
  const q = cycle?.queue
  const last = cycle?.last
  const failed = Object.values(q?.failed ?? {}).reduce((n, seats) => n + Object.keys(seats).length, 0)
  const state = !cycle ? <Status tone="idle">Reading</Status>
    : cycle.running ? <Status tone="brass" pulse>Running{cycle.scope ? ` on ${cycle.scope.length} message${cycle.scope.length === 1 ? '' : 's'}` : ' on everything waiting'}</Status>
      : !cycle.can_run ? <Status tone="warn">No API key</Status>
        : <Status tone="good">Ready</Status>

  return (
    <Card title="Your point of contact" className="shrink-0"
      hint="The Orchestrator DAO carries your questions to the table and, once the C-level have decided, hands the work to the Orchestrator Forge (Maestro in the code). You never address PizzaForge yourself.">
      <KeyVal k="Cycle">{state}</KeyVal>
      <KeyVal k="Waiting">
        {q?.open ? `${q.open} message${q.open === 1 ? '' : 's'} · ${q.owed_by.map(nameOf).join(', ')}` : 'nothing'}
      </KeyVal>
      <KeyVal k="Owes you">{data.orchestrator.awaiting ? `${data.orchestrator.awaiting} repl${data.orchestrator.awaiting === 1 ? 'y' : 'ies'}` : 'nothing'}</KeyVal>
      <KeyVal k="Last cycle">
        {cycle?.running ? 'running now'
          : last?.finished ? `${ago(last.finished)} · ${last.calls ?? 0} call${last.calls === 1 ? '' : 's'} · ${usd(last.spent_usd)}` : 'never'}
      </KeyVal>
      <KeyVal k="Spent today">{cycle ? `${usd(cycle.spend.today_usd)} of ${usd(cycle.spend.daily_cap_usd, 2)}` : '—'}</KeyVal>
      <KeyVal k="Model">{cycle?.model ? <span className="font-mono text-xs">{cycle.model}</span> : '—'}{cycle?.effort ? ` · effort ${cycle.effort}` : ''}</KeyVal>

      <div className="mt-phi-4 flex items-center gap-phi-4">
        <button className="btn btn-primary" onClick={run} disabled={!!blocker || busy}><Play size={14} />{busy ? 'Starting' : 'Run cycle'}</button>
        <p className="text-2xs text-ink-3 flex-1">
          {blocker ?? `Answers the ${q!.open} message${q!.open === 1 ? '' : 's'} still waiting. One cycle may spend at most ${usd(cycle!.spend.cycle_cap_usd, 2)}.`}
        </p>
      </div>
      {runError && <p role="alert" className="mt-phi-3 text-xs text-bad-ink">{runError}</p>}
      {last?.error && !cycle?.running && (
        <p className="mt-phi-3"><Status tone="bad"><span className="whitespace-normal">Last cycle ({fmtTime(last.finished)}): {last.error}</span></Status></p>
      )}
      {failed > 0 && !cycle?.running && (
        <p className="mt-phi-3"><Status tone="bad"><span className="whitespace-normal">{failed} repl{failed === 1 ? 'y' : 'ies'} could not be produced. Open the thread to see why, or run a cycle to ask again.</span></Status></p>
      )}
    </Card>
  )
}

function Line({ data, threadId, refresh, ctl }: { data: RoundTableData; threadId?: string; refresh: () => void; ctl: Ctl }) {
  const threads = data.threads.filter(t => t.channel === 'orchestrator')
  const active = threads.find(t => t.thread_id === threadId) ?? null

  return (
    <div className="flex-1 min-h-0 grid grid-cols-golden-r gap-phi-5 p-phi-5">
      <div className="min-h-0 flex flex-col gap-phi-5">
        <CycleCard data={data} ctl={ctl} />
        <Card flush className="flex-1" title="Direct line" action={<span className="text-2xs text-ink-3">{threads.length}</span>}>
          <div className="h-full overflow-y-auto border-t border-line">
            <ThreadList threads={threads} activeId={active?.thread_id ?? null} onPick={t => go(`table/orchestrator/${encodeURIComponent(t.thread_id)}`)}
              empty="Nothing has been said on the direct line yet." />
          </div>
        </Card>
      </div>

      <Minutes channel="orchestrator" thread={active} filing={!!threadId && !active} seats={[data.orchestrator]}
        cycle={ctl.cycle} onRun={ctl.run} running={ctl.busy}
        onNew={() => go('table/orchestrator')}
        onSent={id => { refresh(); go(`table/orchestrator/${encodeURIComponent(id)}`) }} />
    </div>
  )
}
