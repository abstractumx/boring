import { useCallback, useState } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchSeat } from '../api/client'
import { ago, fmtTime } from '../comms/types'
import type { Envelope } from '../comms/types'
import { Card, Empty, KeyVal, Medallion, Meter, RichText, Segmented, Status, cx } from '../ui/kit'
import { go } from '../ui/route'
import type { Member, SeatDetail } from './types'
import { nameOf } from './types'

// One panel per C-level seat: mandate, what it said and heard at the table, what it still owes.
export default function Executives({ seats, seatId }: { seats: Member[]; seatId?: string }) {
  const seat = seats.find(s => s.id === seatId) ?? seats[0]
  const seatF = useCallback(() => fetchSeat(seat.id), [seat.id])
  const { data } = usePolling<SeatDetail | null>(seatF, 8000, null)
  const detail = data?.id === seat.id ? data : null
  const [side, setSide] = useState<'said' | 'heard'>('said')

  return (
    <div className="flex-1 min-h-0 flex flex-col">
      <nav aria-label="Seats" className="shrink-0 flex gap-phi-3 px-phi-5 pt-phi-5 overflow-x-auto">
        {seats.map(s => {
          const on = s.id === seat.id
          return (
            <button key={s.id} onClick={() => go(`table/executives/${s.id}`)} aria-current={on ? 'page' : undefined}
              className={cx('shrink-0 flex items-center gap-phi-3 h-phi-7 pl-phi-3 pr-phi-5 rounded-lg border transition-colors',
                on ? 'border-brass bg-surface-2' : 'border-line hover:border-line-strong hover:bg-surface')}>
              <Medallion id={s.id} size={34} active={on} />
              <span className="text-left leading-tight">
                <span className={cx('block text-sm', on ? 'text-ink font-semibold' : 'text-ink-2')}>{s.name}</span>
                <span className="block text-2xs text-ink-3">{s.awaiting ? 'reply owed' : s.said ? `${s.said} said` : 'silent'}</span>
              </span>
            </button>
          )
        })}
      </nav>

      <div className="flex-1 min-h-0 grid grid-cols-golden gap-phi-5 p-phi-5">
        {/* left: the record */}
        <div className="min-h-0 flex flex-col gap-phi-5">
          <header className="shrink-0 flex items-center gap-phi-5">
            <Medallion id={seat.id} size={55} active />
            <div className="min-w-0 flex-1">
              <h2 className="display text-xl text-ink">{seat.name}</h2>
              <p className="text-sm text-ink-2 truncate">{detail?.brief.title ?? seat.title}</p>
            </div>
            <div className="shrink-0 flex flex-col items-end gap-phi-2">
              {seat.veto && <span className="chip border-brass text-ink capitalize">{seat.veto} veto</span>}
              {seat.last_spoke && <span className="text-2xs text-ink-3">Last spoke {ago(seat.last_spoke)}</span>}
            </div>
          </header>

          <Card flush className="flex-1" title="At the table"
            action={<Segmented label="Direction" value={side} onChange={setSide}
              options={[{ id: 'said', label: `Said ${detail?.said_count ?? ''}` }, { id: 'heard', label: `Heard ${detail?.heard_count ?? ''}` }]} />}>
            <div className="h-full overflow-y-auto border-t border-line px-phi-5">
              {!detail ? <Empty title="Reading the record" />
                : detail[side].length === 0
                  ? <Empty title={side === 'said' ? `${seat.name} has not spoken` : `Nothing addressed to ${seat.name}`}>
                      Only what is exchanged with the Founder, the Orchestrator and the other seats is recorded here.
                    </Empty>
                  : detail[side].map(m => <Entry key={m.id} m={m} side={side} />)}
            </div>
          </Card>
        </div>

        {/* right: the mandate */}
        <div className="min-h-0 overflow-y-auto space-y-phi-5">
          <Card title="Mandate">
            <KeyVal k="Reports to">{detail?.brief.reports_to ?? '—'}</KeyVal>
            <KeyVal k="Authority">{detail?.brief.authority ?? '—'}</KeyVal>
            <KeyVal k="Mandate">{detail?.brief.mandate ?? '—'}</KeyVal>
            <KeyVal k="Status file">
              {detail?.live.timestamp
                ? <Status tone={detail.live.status === 'idle' ? 'idle' : 'brass'}><span className="capitalize">{detail.live.status}</span> · {fmtTime(detail.live.timestamp)}</Status>
                : 'none'}
            </KeyVal>
          </Card>

          <Card title={`Owed by ${seat.name}`} flush>
            {detail && detail.awaiting.length > 0 ? (
              <ul className="border-t border-line">
                {detail.awaiting.map(w => (
                  <li key={w.thread_id} className="border-b border-line last:border-0">
                    <button onClick={() => go(`table/table/${encodeURIComponent(w.thread_id)}`)}
                      className="w-full text-left px-phi-5 py-phi-3 hover:bg-surface-2/60 transition-colors">
                      <span className="block text-sm text-ink truncate">{w.subject}</span>
                      <span className="block text-2xs text-ink-3">asked {ago(w.since)}</span>
                    </button>
                  </li>
                ))}
              </ul>
            ) : <p className="px-phi-5 pb-phi-5 text-xs text-ink-3">No reply is owed.</p>}
          </Card>

          <Card title="Exchanges" hint="Messages exchanged with each member of the table">
            {detail && detail.peers.length > 0 ? (
              <ul className="space-y-phi-3">
                {detail.peers.map(p => (
                  <li key={p.id} className="grid grid-cols-[89px_1fr_21px] items-center gap-phi-4 text-xs">
                    <span className="text-ink-2 truncate">{nameOf(p.id)}</span>
                    <Meter label={`Messages with ${nameOf(p.id)}`} value={p.count} max={detail.peers[0].count} />
                    <span className="text-ink text-right tabular-nums">{p.count}</span>
                  </li>
                ))}
              </ul>
            ) : <p className="text-xs text-ink-3">No exchange recorded.</p>}
          </Card>

          <Card title="Decisions taken part in" flush>
            {detail && detail.decisions.length > 0 ? (
              <ul className="border-t border-line">
                {detail.decisions.map(d => (
                  <li key={d.id} className="px-phi-5 py-phi-3 border-b border-line last:border-0">
                    <p className="text-sm text-ink">{d.title}</p>
                    <p className="text-2xs text-ink-3">{d.id} · {d.date} · <span className="capitalize">{d.status}</span></p>
                  </li>
                ))}
              </ul>
            ) : <p className="px-phi-5 pb-phi-5 text-xs text-ink-3">None in the decision log.</p>}
          </Card>
        </div>
      </div>
    </div>
  )
}

function Entry({ m, side }: { m: Envelope; side: 'said' | 'heard' }) {
  const [open, setOpen] = useState(false)
  const long = m.body.length > 610
  const others = side === 'said' ? m.receivers.map(r => (r === 'founder' ? 'the Founder' : nameOf(r))).join(', ') : nameOf(m.sender)
  return (
    <article className="py-phi-4 border-b border-line last:border-0">
      <div className="flex flex-wrap items-center gap-phi-3 mb-phi-3 text-xs text-ink-3">
        <span>{side === 'said' ? 'To' : 'From'} <span className="text-ink-2">{others}</span></span>
        {m.type !== 'AGENT_RESPONSE' && <span className="chip font-mono">{m.type}</span>}
        <time className="ml-auto text-2xs tabular-nums">{fmtTime(m.timestamp)}</time>
      </div>
      <RichText text={long && !open ? `${m.body.slice(0, 610).trimEnd()}…` : m.body || '(no text)'} />
      {long && <button onClick={() => setOpen(o => !o)} className="mt-phi-3 text-xs text-brass hover:text-brass-hi">{open ? 'Show less' : 'Show all'}</button>}
    </article>
  )
}
