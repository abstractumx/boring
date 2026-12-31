import { useEffect, useMemo, useRef, useState } from 'react'
import { ArrowUp, Play, Plus } from 'lucide-react'
import type { Envelope } from '../comms/types'
import { ago, fmtTime } from '../comms/types'
import { sendChat } from '../api/client'
import { Empty, Medallion, RichText, Segmented, Status, cx } from '../ui/kit'
import type { CycleState, Member, TableThread } from './types'
import { nameOf } from './types'
import { runBlocker } from './useCycle'

const INTENTS = [
  { id: 'ask', label: 'Ask' }, { id: 'directive', label: 'Directive' }, { id: 'decision', label: 'Decision' },
  { id: 'escalate', label: 'Escalate' }, { id: 'fyi', label: 'FYI' },
]
const INTENT_HINT: Record<string, string> = {
  ask: 'A question. Each recipient answers from its own role.',
  directive: 'An instruction. Expect a plan, a date and any blocker.',
  decision: 'A decision to take. Expect a recommendation with options, cost and risk.',
  escalate: 'An escalation. Expect severity, impact and the immediate action.',
  fyi: 'For information. No reply required.',
}
const PRIORITIES = ['low', 'normal', 'high', 'critical']
// Rough figure for one reply on the table model ($2 / $10 per million tokens): ~2.5K tokens in, ~0.8K out.
// The real cost is logged from the API's usage after every call and shown in the footer.
const EST_PER_AGENT_USD = 2500 * 2e-6 + 800 * 10e-6

// What happened to a message after "Send", from the `cycle` field of POST /api/comms/send.
function sentNote(cycle: { mode: string; reason?: string } | undefined, n: number, direct: boolean): string {
  const who = n === 1 ? 'one seat' : `${n} seats`
  if (cycle?.mode === 'started') return direct ? 'Sent. The Orchestrator DAO is answering now.' : `Sent. The Orchestrator DAO is asking ${who} now.`
  if (cycle?.mode === 'behind') return 'Sent. It is answered as soon as the cycle that is running ends.'
  if (cycle?.mode === 'none') return 'Sent for information. No reply is asked and nothing is spent.'
  if (cycle?.reason === 'no_api_key') return 'Sent and queued. The console is running without an API key, so no seat can answer yet. Run "make up" in a terminal, then "Run cycle".'
  return 'Sent and queued for the next cycle.'
}

const list = (names: string[]) => names.length <= 1 ? names.join('') : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`

function routeLine(m: Envelope) {
  if (m.sender === 'founder') {
    if (m.receivers.length === 1 && m.receivers[0] === 'orchestrator') return 'To the Orchestrator DAO'
    return `Through the Orchestrator DAO to ${list(m.receivers.map(nameOf))}`
  }
  return `To ${list(m.receivers.map(r => (r === 'founder' ? 'the Founder' : nameOf(r))))}`
}

/* ── Thread list ───────────────────────────────────────────────────────────── */

export function ThreadState({ t }: { t: TableThread }) {
  const expected = t.answered.length + t.awaiting.length
  const progress = t.answered.length ? ` · ${t.answered.length} of ${expected} replied` : ''
  if (t.state === 'running') return <Status tone="brass" pulse>Being answered{progress}</Status>
  if (t.state === 'queued' && Object.keys(t.failures ?? {}).length) return <Status tone="bad">Not answered{progress}</Status>
  if (t.state === 'queued') return <Status tone="warn">Waiting for a cycle{progress}</Status>
  if (t.answered.length) return <Status tone="good">{t.answered.length === 1 ? 'Replied' : `${t.answered.length} replied`}</Status>
  return <span className="text-xs text-ink-3">{t.messages.length} message{t.messages.length === 1 ? '' : 's'}</span>
}

export function ThreadList({ threads, activeId, onPick, empty }: {
  threads: TableThread[]; activeId: string | null; onPick: (t: TableThread) => void; empty: string
}) {
  if (!threads.length) return <Empty title="Nothing here yet">{empty}</Empty>
  return (
    <ul>
      {threads.map(t => {
        const on = t.thread_id === activeId
        return (
          <li key={t.thread_id} className="border-b border-line last:border-0">
            <button onClick={() => onPick(t)} aria-current={on ? 'true' : undefined}
              className={cx('relative w-full text-left px-phi-5 py-phi-4 transition-colors', on ? 'bg-surface-2' : 'hover:bg-surface-2/60')}>
              {on && <span className="absolute left-0 top-phi-4 bottom-phi-4 w-[2px] rounded-full bg-brass" />}
              <span className="flex items-baseline gap-phi-4">
                <span className="text-sm text-ink truncate flex-1">{t.subject}</span>
                <span className="text-2xs text-ink-3 shrink-0">{ago(t.updated)}</span>
              </span>
              <span className="block mt-phi-1"><ThreadState t={t} /></span>
            </button>
          </li>
        )
      })}
    </ul>
  )
}

/* ── One entry of the minutes ──────────────────────────────────────────────── */

export function Minute({ m, role }: { m: Envelope; role?: string }) {
  const typed = m.type !== 'AGENT_RESPONSE' && m.type !== 'FOUNDER_QUERY'
  return (
    <article className="flex gap-phi-4 py-phi-5 border-b border-line last:border-0">
      <Medallion id={m.sender} size={34} />
      <div className="min-w-0 flex-1">
        <div className="flex items-baseline gap-phi-3">
          <span className="text-sm font-semibold text-ink">{nameOf(m.sender)}</span>
          {role && <span className="text-xs text-ink-3 truncate">{role}</span>}
          <time className="ml-auto shrink-0 text-2xs text-ink-3 tabular-nums">{fmtTime(m.timestamp)}</time>
        </div>
        <div className="flex flex-wrap items-center gap-phi-3 mt-phi-1 mb-phi-3 text-xs text-ink-3">
          <span>{routeLine(m)}</span>
          {typed && <span className="chip font-mono">{m.type}</span>}
          {m.intent && m.intent !== 'ask' && <span className="chip capitalize">{m.intent}</span>}
          {m.priority && m.priority !== 'normal' && <span className="chip capitalize">{m.priority} priority</span>}
        </div>
        <RichText text={m.body || '(no text)'} />
      </div>
    </article>
  )
}

/* ── Composer: every message goes to the Orchestrator DAO ──────────────────── */

function Composer({ channel, thread, seats, onSent }: {
  channel: 'table' | 'orchestrator'; thread: TableThread | null; seats: Member[]; onSent: (threadId: string) => void
}) {
  const [picked, setPicked] = useState<string[]>([])
  const [intent, setIntent] = useState('ask')
  const [priority, setPriority] = useState('normal')
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [note, setNote] = useState<{ id: string; text: string } | null>(null)

  // A reply goes to the seats the thread was opened with.
  const threadId = thread?.thread_id
  useEffect(() => {
    const root = thread?.messages.find(m => m.sender === 'founder')
    setPicked((root?.receivers ?? []).filter(r => seats.some(s => s.id === r)))
    setErr(null)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [threadId])

  const n = channel === 'orchestrator' ? 1 : picked.length || seats.length
  const toggle = (id: string) => setPicked(p => (p.includes(id) ? p.filter(x => x !== id) : [...p, id]))

  async function send() {
    const body = text.trim()
    if (!body || busy) return
    setBusy(true); setErr(null); setNote(null)
    try {
      const receivers = channel === 'orchestrator' ? ['orchestrator'] : picked.length ? picked : ['council']
      const last = thread?.messages[thread.messages.length - 1]
      const res = await sendChat({ text: body, receivers, intent, priority, thread_id: thread?.thread_id, in_reply_to: last?.id })
      setText('')
      setNote({ id: res.envelope.thread_id, text: sentNote(res.cycle, n, channel === 'orchestrator') })
      onSent(res.envelope.thread_id)
    } catch (e: any) {
      setErr(e?.response?.data?.error ?? e?.message ?? 'The message could not be sent.')
    } finally {
      setBusy(false)
    }
  }

  const chip = (on: boolean) => cx('chip h-[26px] px-phi-4 transition-colors', on ? 'border-brass bg-brass/10 text-ink' : 'hover:border-ink-3 hover:text-ink')
  return (
    <div className="shrink-0 border-t border-line p-phi-5 space-y-phi-4">
      {channel === 'table' && (
        <div className="flex flex-wrap items-center gap-phi-3">
          <span className="eyebrow mr-phi-2">Put to</span>
          <button className={chip(!picked.length)} aria-pressed={!picked.length} onClick={() => setPicked([])}>Whole table</button>
          {seats.map(s => (
            <button key={s.id} className={chip(picked.includes(s.id))} aria-pressed={picked.includes(s.id)} onClick={() => toggle(s.id)}>{s.name}</button>
          ))}
        </div>
      )}
      <div className="flex items-end gap-phi-4">
        <textarea value={text} onChange={e => setText(e.target.value)} rows={3} aria-label="Message"
          onKeyDown={e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); send() } }}
          placeholder={INTENT_HINT[intent]} className="field flex-1 px-phi-4 py-phi-3 resize-none" />
        <button onClick={send} disabled={busy || !text.trim()} className="btn btn-primary h-[42px] px-phi-5" title="Send (⌘↵)">
          <ArrowUp size={15} strokeWidth={2.2} />{busy ? 'Sending' : 'Send'}
        </button>
      </div>
      <div className="flex flex-wrap items-center gap-phi-4">
        <Segmented label="Intent" options={INTENTS} value={intent} onChange={setIntent} />
        <label className="flex items-center gap-phi-3 text-xs text-ink-3">
          Priority
          <select value={priority} onChange={e => setPriority(e.target.value)} className="field h-[30px] px-phi-3 text-xs capitalize">
            {PRIORITIES.map(p => <option key={p} value={p}>{p}</option>)}
          </select>
        </label>
        <span className="ml-auto text-xs text-ink-3" title="Rough estimate: about 2.5K tokens in and 0.8K out per reply on the table model. The cycle starts when you send; the real cost is logged after every call.">
          {channel === 'table' ? `${n} seat${n === 1 ? '' : 's'}` : 'Orchestrator DAO only'} · {intent === 'fyi' ? 'no reply asked, nothing spent' : `about $${(n * EST_PER_AGENT_USD).toFixed(2)}`}
        </span>
      </div>
      {err && <p role="alert" className="text-xs text-bad-ink">{err}</p>}
      {note && note.id === threadId && !err && <p role="status" className="text-xs text-ink-2">{note.text}</p>}
    </div>
  )
}

/* ── Minutes: one thread, read top to bottom, with the composer under it ───── */

/* ── What a thread is still owed, and how to get it ────────────────────────── */

function Owed({ thread, cycle, onRun, running }: {
  thread: TableThread; cycle: CycleState | null; onRun: () => void; running: boolean
}) {
  const failures = Object.entries(thread.failures ?? {})
  const blocker = runBlocker(cycle)
  return (
    <div className="py-phi-5">
      <div className="flex flex-wrap items-center gap-phi-3">
        <span className="eyebrow mr-phi-2">Reply owed by</span>
        {thread.awaiting.map(id => <span key={id} className="chip">{nameOf(id)}</span>)}
      </div>
      {thread.state === 'running' ? (
        <p className="mt-phi-3"><Status tone="brass" pulse>{thread.awaiting.length === 1 && thread.awaiting[0] === 'orchestrator'
          ? 'The Orchestrator DAO is answering now. The reply appears here as soon as it is filed.'
          : 'The Orchestrator DAO is asking them now. Replies appear here as they are filed.'}</Status></p>
      ) : (
        <>
          {failures.length > 0 && (
            <ul className="mt-phi-3 space-y-phi-1">
              {failures.map(([seat, why]) => (
                <li key={seat}><Status tone="bad"><span className="whitespace-normal"><span className="text-ink">{nameOf(seat)}</span>: {why}</span></Status></li>
              ))}
            </ul>
          )}
          <div className="mt-phi-4 flex flex-wrap items-center gap-phi-4">
            <button className="btn" onClick={onRun} disabled={!!blocker || running}><Play size={13} />{failures.length ? 'Try again' : 'Run cycle'}</button>
            <p className="text-2xs text-ink-3 flex-1 min-w-[233px]">
              {blocker && !cycle?.running ? blocker : 'Runs one cycle over every message still waiting. Seats that already answered are not asked again.'}
            </p>
          </div>
        </>
      )}
    </div>
  )
}

export default function Minutes({ channel, thread, filing, seats, cycle, onRun, running, onSent, onNew }: {
  channel: 'table' | 'orchestrator'; thread: TableThread | null; filing: boolean; seats: Member[]
  cycle: CycleState | null; onRun: () => void; running: boolean
  onSent: (threadId: string) => void; onNew: () => void
}) {
  const scroller = useRef<HTMLDivElement>(null)
  const count = thread?.messages.length ?? 0
  const threadId = thread?.thread_id
  useEffect(() => { scroller.current?.scrollTo({ top: scroller.current.scrollHeight }) }, [threadId, count])
  const roles = useMemo(() => Object.fromEntries(seats.map(s => [s.id, s.title])), [seats])

  return (
    <section className="card min-h-0 flex flex-col">
      <header className="shrink-0 h-phi-7 px-phi-5 flex items-center gap-phi-4 border-b border-line">
        <div className="min-w-0 flex-1">
          <h2 className="text-sm font-medium text-ink truncate">
            {thread ? thread.subject : channel === 'table' ? 'New question for the table' : 'New message to the Orchestrator DAO'}
          </h2>
          <p className="text-2xs text-ink-3 truncate">
            {thread ? `Opened ${fmtTime(thread.started)} · ${count} message${count === 1 ? '' : 's'}`
              : channel === 'table' ? 'The Orchestrator DAO carries it to the seats you choose.' : 'A direct line. Nobody else is copied.'}
          </p>
        </div>
        {thread && <button className="btn" onClick={onNew}><Plus size={14} />New</button>}
      </header>

      <div ref={scroller} className="flex-1 min-h-0 overflow-y-auto px-phi-5">
        {!thread && (filing
          ? <Empty title="Filing your message">It is being written to the Orchestrator DAO's inbox.</Empty>
          : channel === 'table'
            ? <Empty title="The table is listening">Write below to put a question to the C-level, or open a thread on the left to read what was said.</Empty>
            : <Empty title="Direct line">Write below to speak to the Orchestrator DAO alone, or open an earlier exchange on the left.</Empty>)}
        {thread?.messages.map(m => <Minute key={m.id} m={m} role={m.sender === 'founder' ? undefined : roles[m.sender]} />)}
        {thread && thread.awaiting.length > 0 && <Owed thread={thread} cycle={cycle} onRun={onRun} running={running} />}
      </div>

      <Composer channel={channel} thread={thread} seats={seats} onSent={onSent} />
    </section>
  )
}
