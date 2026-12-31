import { useCallback, useState } from 'react'
import { ArrowRight } from 'lucide-react'
import { usePolling } from '../hooks/usePolling'
import { fetchOrch, fetchTable } from '../api/client'
import { fmtTime } from '../comms/types'
import { Card, Empty, KeyVal, Status, type Tone } from '../ui/kit'
import { go } from '../ui/route'
import type { RoundTableData } from './types'
import Diagram from './Diagram'
import Minutes, { ThreadList } from './Minutes'
import Executives from './Executives'
import Decisions from './Decisions'

// Round Table: the Founder's whole messaging scope. Data: /api/table (comms.round_table).
//   The Table        what the C-level say, and questions the Orchestrator DAO carries to them
//   Orchestrator DAO the Founder's single point of contact, one to one
//   Executives     one panel per seat
//   Decisions      the decision log
export default function TableSection({ tab, arg }: { tab: string; arg?: string }) {
  const tableF = useCallback(() => fetchTable(), [])
  const { data, error, refresh } = usePolling<RoundTableData | null>(tableF, 4000, null)

  if (!data) {
    return <div className="flex-1"><Empty title={error ? 'The table is out of reach' : 'Setting the table'}>
      {error ? 'The API on :8765 did not answer. It is retried every 4 seconds.' : 'Reading the message bus.'}</Empty></div>
  }
  if (tab === 'orchestrator') return <Line data={data} threadId={arg} refresh={refresh} />
  if (tab === 'executives') return <Executives seats={data.seats} seatId={arg} />
  if (tab === 'decisions') return <Decisions />
  return <Table data={data} threadId={arg} refresh={refresh} />
}

function Table({ data, threadId, refresh }: { data: RoundTableData; threadId?: string; refresh: () => void }) {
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
              {data.off_table_messages} message{data.off_table_messages === 1 ? '' : 's'} below the C-level {data.off_table_messages === 1 ? 'is' : 'are'} kept off this table.
            </p>
          </div>
        </Card>
      </div>

      <Minutes channel="table" thread={active} filing={!!threadId && !active} seats={data.seats}
        onNew={() => go('table/table')}
        onSent={id => { refresh(); go(`table/table/${encodeURIComponent(id)}`) }} />
    </div>
  )
}

const HEALTH: Record<string, Tone> = { healthy: 'good', busy: 'warn', degraded: 'warn', critical: 'bad' }

function Line({ data, threadId, refresh }: { data: RoundTableData; threadId?: string; refresh: () => void }) {
  const orchF = useCallback(() => fetchOrch(), [])
  const { data: orch } = usePolling(orchF, 8000, {} as any)
  const threads = data.threads.filter(t => t.channel === 'orchestrator')
  const active = threads.find(t => t.thread_id === threadId) ?? null
  const health = String(orch?.health?.status ?? '').toLowerCase()
  const inbox = orch?.inbox_status
  const every = orch?.polling_cycles?.inbox_polling?.interval_seconds

  return (
    <div className="flex-1 min-h-0 grid grid-cols-golden-r gap-phi-5 p-phi-5">
      <div className="min-h-0 flex flex-col gap-phi-5">
        <Card title="Your point of contact" className="shrink-0"
          hint="The Orchestrator DAO carries your questions to the table and, once the C-level have decided, hands the work to the Orchestrator Forge (Maestro in the code). You never address PizzaForge yourself.">
          <KeyVal k="Health">{health ? <Status tone={HEALTH[health] ?? 'idle'}><span className="capitalize">{health}</span></Status> : '—'}</KeyVal>
          <KeyVal k="Inbox">{inbox ? `${inbox.pending_messages} waiting · ${inbox.processed_messages} processed` : '—'}</KeyVal>
          <KeyVal k="Owes you">{data.orchestrator.awaiting ? `${data.orchestrator.awaiting} repl${data.orchestrator.awaiting === 1 ? 'y' : 'ies'}` : 'nothing'}</KeyVal>
          <KeyVal k="Last cycle">{orch?.orchestrator_status?.last_cycle ? fmtTime(orch.orchestrator_status.last_cycle) : 'never'}</KeyVal>
          <KeyVal k="Status written">{fmtTime(orch?.timestamp)}</KeyVal>
          <p className="text-2xs text-ink-3 mt-phi-4">
            No daemon runs{every ? ` (the ${every} s cycle is switched off)` : ''}: replies are produced when a cycle is started by hand.
          </p>
          <code className="block mt-phi-2 text-2xs text-ink-2 break-all">python .claude/orchestrator/orchestrator_runner.py --inbox-cycle</code>
        </Card>
        <Card flush className="flex-1" title="Direct line" action={<span className="text-2xs text-ink-3">{threads.length}</span>}>
          <div className="h-full overflow-y-auto border-t border-line">
            <ThreadList threads={threads} activeId={active?.thread_id ?? null} onPick={t => go(`table/orchestrator/${encodeURIComponent(t.thread_id)}`)}
              empty="Nothing has been said on the direct line yet." />
          </div>
        </Card>
      </div>

      <Minutes channel="orchestrator" thread={active} filing={!!threadId && !active} seats={[data.orchestrator]}
        onNew={() => go('table/orchestrator')}
        onSent={id => { refresh(); go(`table/orchestrator/${encodeURIComponent(id)}`) }} />
    </div>
  )
}
