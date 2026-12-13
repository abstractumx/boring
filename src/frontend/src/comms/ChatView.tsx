import { useEffect, useMemo, useRef, useState } from 'react'
import { Send, Plus, Search, CornerDownRight, Clock, CheckCheck, AlertTriangle, AtSign, X, Info } from 'lucide-react'
import type { Agent, Envelope, PizzaJournal, Roster, Thread } from './types'
import { TEAM_COLOR, FAMILY_COLOR, ago, fmtTime } from './types'
import { sendChat } from '../api/client'

const INTENT_META: Record<string, { label: string; hint: string; color: string }> = {
  ask: { label: 'Ask', hint: 'Question: answer from your role', color: '#7feaff' },
  directive: { label: 'Directive', hint: 'Instruction: confirm plan + ETA', color: '#9fb86a' },
  decision: { label: 'Decision', hint: 'Recommend + options with cost/risk', color: '#ffb020' },
  escalate: { label: 'Escalate', hint: 'Severity, impact, immediate action', color: '#ff3b3b' },
  fyi: { label: 'FYI', hint: 'No reply required', color: '#8aa4b8' },
}
const PRIORITY_COLOR: Record<string, string> = { low: '#5f7d96', normal: '#8aa4b8', high: '#ffb020', critical: '#ff3b3b' }
const QUICK = ['council', 'cfo', 'ciso', 'cro', 'legal', 'cto', 'orchestrator']

// Sonnet 5.5 per-MTok rates from config.yaml; a typical council answer is ~2.5K in / ~0.8K out.
const EST_PER_AGENT_USD = 2500 * 2e-6 + 800 * 10e-6

interface Props {
  roster: Roster | null
  threads: Thread[]
  pizzas: PizzaJournal[]
  presetTo: string | null
  onSent: () => void
}

export default function ChatView({ roster, threads, pizzas, presetTo, onSent }: Props) {
  const agents = roster?.agents ?? []
  const byId = useMemo(() => Object.fromEntries(agents.map(a => [a.id, a])), [agents])
  const chatable = useMemo(() => agents.filter(a => a.chat), [agents])

  const [activeId, setActiveId] = useState<string | null>(null)
  const [query, setQuery] = useState('')
  const [to, setTo] = useState<string[]>(['council'])
  const [intent, setIntent] = useState('ask')
  const [priority, setPriority] = useState('normal')
  const [pizza, setPizza] = useState('')
  const [text, setText] = useState('')
  const [replyTo, setReplyTo] = useState<Envelope | null>(null)
  const [mention, setMention] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [optimistic, setOptimistic] = useState<Envelope[]>([])
  const scroller = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    if (presetTo) { setActiveId(null); setTo([presetTo]); setReplyTo(null); input.current?.focus() }
  }, [presetTo])

  const active = threads.find(t => t.thread_id === activeId) ?? null
  useEffect(() => {
    // reconcile optimistic messages once the server has them
    setOptimistic(o => o.filter(m => !threads.some(t => t.messages.some(x => x.id === m.id))))
  }, [threads])

  const shownMessages = useMemo(() => {
    const own = activeId ? optimistic.filter(m => m.thread_id === activeId) : []
    return [...(active?.messages ?? []), ...own]
  }, [active, activeId, optimistic])

  useEffect(() => { scroller.current?.scrollTo({ top: 1e9, behavior: 'smooth' }) }, [shownMessages.length, activeId])

  const filtered = threads.filter(t => !query || t.subject.toLowerCase().includes(query.toLowerCase())
    || t.participants.some(p => p.includes(query.toLowerCase())))

  const recipients = useMemo(() => {
    const set = new Set<string>()
    to.forEach(r => (roster?.groups[r] ?? [r]).forEach(a => set.add(a)))
    set.delete('founder')
    return [...set]
  }, [to, roster])
  const estUsd = recipients.length * EST_PER_AGENT_USD
  const unroutable = recipients.filter(r => byId[r] && !byId[r].chat)

  function openThread(t: Thread) {
    setActiveId(t.thread_id)
    const last = [...t.messages].reverse().find(m => m.sender !== 'founder')
    const root = t.messages[0]
    setTo(root?.sender === 'founder' ? root.receivers : last ? [last.sender] : to)
    setReplyTo(last ?? null)
    setErr(null)
  }

  function newThread() {
    setActiveId(null); setReplyTo(null); setTo(['council']); setIntent('ask'); setPriority('normal'); setText('')
    input.current?.focus()
  }

  // @mention autocomplete
  function onText(v: string) {
    setText(v)
    const m = /(^|\s)@([a-z_]*)$/i.exec(v)
    setMention(m ? m[2].toLowerCase() : null)
  }
  const mentionOptions = mention === null ? [] : [
    ...Object.keys(roster?.groups ?? {}).filter(g => g.startsWith(mention)).map(g => ({ id: g, label: g, sub: `${roster!.groups[g].length} agents`, color: '#38e1ff' })),
    ...chatable.filter(a => a.id.startsWith(mention) || a.name.toLowerCase().startsWith(mention)).map(a => ({ id: a.id, label: a.name, sub: a.title, color: TEAM_COLOR[a.team] })),
  ].slice(0, 7)
  function pickMention(id: string) {
    setText(t => t.replace(/@([a-z_]*)$/i, '').replace(/\s+$/, ' '))
    setTo(prev => (activeId || prev.join() !== 'council') ? Array.from(new Set([...prev.filter(p => p !== 'council' || id === 'council'), id])) : [id])
    setMention(null)
    input.current?.focus()
  }

  async function send() {
    const body = text.trim()
    if (!body || busy || !to.length) return
    setBusy(true); setErr(null)
    try {
      const refs = pizza ? { pizza_name: pizza, pizza_id: pizzas.find(p => p.name === pizza)?.pizza_id ?? '' } : undefined
      const res = await sendChat({
        text: body, receivers: to, intent, priority,
        thread_id: active?.thread_id, in_reply_to: replyTo?.id ?? active?.messages.slice(-1)[0]?.id, refs,
      })
      const env = res.envelope
      setOptimistic(o => [...o, {
        id: env.id, thread_id: env.thread_id, in_reply_to: env.in_reply_to, timestamp: env.timestamp, ts_ok: true,
        sender: 'founder', receivers: env.receivers, type: 'FOUNDER_QUERY', family: 'chat', intent, priority,
        body, refs: env.refs, source: 'pending', protocol: 'acp/1',
      }])
      setActiveId(env.thread_id)
      setText(''); setReplyTo(null)
      onSent()
    } catch (e: any) {
      setErr(e?.response?.data?.error ?? e?.message ?? 'send failed')
    } finally {
      setBusy(false)
    }
  }

  const awaiting = active?.awaiting ?? []
  const pendingNew = optimistic.filter(m => m.thread_id === activeId).flatMap(m => m.receivers.flatMap(r => roster?.groups[r] ?? [r]))
  const waitingOn = Array.from(new Set([...awaiting, ...pendingNew])).filter(a => a !== 'founder')

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* thread list */}
      <aside className="w-[290px] shrink-0 flex flex-col border-r border-slate-800 bg-slate-900/40">
        <div className="p-2.5 space-y-2 border-b border-slate-800">
          <button onClick={newThread} className="w-full flex items-center justify-center gap-1.5 bg-indigo-600/80 hover:bg-indigo-500 text-white text-xs py-1.5 transition-colors">
            <Plus size={13} /> New channel
          </button>
          <label className="flex items-center gap-1.5 bg-slate-900 border border-slate-800 px-2 py-1 focus-within:border-indigo-500">
            <Search size={12} className="text-slate-500" />
            <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search threads or agents"
              className="bg-transparent text-xs text-slate-200 placeholder:text-slate-600 outline-none w-full" />
          </label>
        </div>
        <div className="flex-1 overflow-y-auto">
          {filtered.length === 0 && <div className="text-xs text-slate-600 p-4 text-center">No threads yet</div>}
          {filtered.map(t => {
            const isActive = t.thread_id === activeId
            const done = t.awaiting.length === 0
            return (
              <button key={t.thread_id} onClick={() => openThread(t)}
                className={`w-full text-left px-3 py-2.5 border-b border-slate-800/60 transition-colors ${isActive ? 'bg-indigo-500/10 border-l-2 border-l-indigo-400' : 'hover:bg-slate-800/40 border-l-2 border-l-transparent'}`}>
                <div className="flex items-center gap-1.5">
                  {t.priority && t.priority !== 'normal' && <span className="w-1.5 h-1.5 rounded-full shrink-0" style={{ background: PRIORITY_COLOR[t.priority] }} />}
                  <span className="text-xs text-slate-200 truncate flex-1">{t.subject}</span>
                  <span className="text-[9px] text-slate-600 font-mono shrink-0">{ago(t.updated)}</span>
                </div>
                <div className="flex items-center gap-1 mt-1.5">
                  <div className="flex -space-x-1">
                    {t.participants.slice(0, 6).map(p => <Avatar key={p} agent={byId[p]} id={p} size={16} />)}
                  </div>
                  {t.participants.length > 6 && <span className="text-[9px] text-slate-500 ml-1">+{t.participants.length - 6}</span>}
                  <span className={`ml-auto text-[9px] font-mono flex items-center gap-1 ${done ? 'text-emerald-400' : 'text-hazard'}`}>
                    {done ? <><CheckCheck size={10} />{t.answered.length} replied</> : <><Clock size={10} />{t.answered.length}/{t.answered.length + t.awaiting.length}</>}
                  </span>
                </div>
              </button>
            )
          })}
        </div>
      </aside>

      {/* conversation */}
      <section className="flex-1 flex flex-col min-w-0">
        <header className="px-4 py-2.5 border-b border-slate-800 flex items-center gap-3 bg-slate-900/40">
          <div className="min-w-0 flex-1">
            <div className="text-sm text-slate-100 truncate">{active ? active.subject : 'New channel'}</div>
            <div className="text-[10px] text-slate-500 font-mono truncate">
              {active ? `thread ${active.thread_id} · started ${fmtTime(active.started)}` : 'Pick recipients, an intent and a priority, then write. Use @ to mention agents.'}
            </div>
          </div>
          {waitingOn.length > 0 && (
            <div className="flex items-center gap-1.5 text-[10px] text-hazard font-mono shrink-0">
              <span className="w-1.5 h-1.5 rounded-full bg-hazard animate-pulse" /> awaiting {waitingOn.length}
            </div>
          )}
        </header>

        <div ref={scroller} className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
          {shownMessages.length === 0 && (
            <div className="max-w-md mx-auto mt-10 hud-panel p-4 text-xs text-slate-400 space-y-2">
              <div className="hud-title text-indigo-300 text-[11px]">Agent Chat Protocol · ACP/1</div>
              <p>Each message is a typed envelope: <span className="font-mono text-slate-300">id · thread_id · in_reply_to · receivers · intent · priority · refs</span>.</p>
              <p>The orchestrator routes it on its next inbox cycle. Groups fan out in parallel. Each agent answers <b>once</b> per message and sees the whole thread as context.</p>
              <p className="text-slate-500">Intents tell the agent the expected shape of the answer: Ask, Directive, Decision, Escalate, FYI.</p>
            </div>
          )}
          {shownMessages.map(m => <Bubble key={m.id} m={m} byId={byId} onReply={() => { setReplyTo(m); if (m.sender !== 'founder') setTo([m.sender]); input.current?.focus() }} />)}
          {waitingOn.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 pl-9">
              {waitingOn.slice(0, 10).map(a => (
                <span key={a} className="flex items-center gap-1.5 text-[10px] text-slate-500 bg-slate-900/70 border border-slate-800 px-2 py-0.5">
                  <Avatar agent={byId[a]} id={a} size={12} />{byId[a]?.name ?? a}
                  <span className="flex gap-0.5">{[0, 1, 2].map(i => <span key={i} className="w-1 h-1 rounded-full bg-slate-500 animate-pulse" style={{ animationDelay: `${i * 0.2}s` }} />)}</span>
                </span>
              ))}
              <span className="text-[10px] text-slate-600 flex items-center gap-1"><Info size={10} />replies land on the next orchestrator inbox cycle</span>
            </div>
          )}
        </div>

        {/* composer */}
        <div className="border-t border-slate-800 bg-slate-900/60 p-3 space-y-2">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[10px] uppercase tracking-wider text-slate-500 mr-1">To</span>
            {to.map(r => (
              <span key={r} className="flex items-center gap-1 text-[11px] pl-1 pr-1.5 py-0.5 bg-slate-800 border border-slate-700 text-slate-200">
                <Avatar agent={byId[r]} id={r} size={14} />{byId[r]?.name ?? r}
                {roster?.groups[r] && <span className="text-slate-500 font-mono text-[9px]">×{roster.groups[r].length}</span>}
                <button onClick={() => setTo(to.filter(x => x !== r))} className="text-slate-500 hover:text-slate-200" aria-label={`remove ${r}`}><X size={10} /></button>
              </span>
            ))}
            <span className="w-px h-4 bg-slate-700 mx-1" />
            {QUICK.filter(q => !to.includes(q)).map(q => (
              <button key={q} onClick={() => setTo(q === 'council' ? ['council'] : [...to.filter(x => x !== 'council'), q])}
                className="text-[10px] font-mono text-slate-500 hover:text-indigo-300 px-1">+{q}</button>
            ))}
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            {Object.entries(INTENT_META).map(([k, v]) => (
              <button key={k} onClick={() => setIntent(k)} title={v.hint}
                className={`text-[10px] px-2 py-0.5 border transition-colors ${intent === k ? 'text-slate-950 font-semibold' : 'text-slate-400 border-slate-700 hover:border-slate-500'}`}
                style={intent === k ? { background: v.color, borderColor: v.color } : undefined}>
                {v.label}
              </button>
            ))}
            <span className="w-px h-4 bg-slate-700 mx-1" />
            <select value={priority} onChange={e => setPriority(e.target.value)} aria-label="priority"
              className="bg-slate-900 border border-slate-700 text-[10px] px-1.5 py-0.5 outline-none" style={{ color: PRIORITY_COLOR[priority] }}>
              {(roster?.priorities ?? ['low', 'normal', 'high', 'critical']).map(p => <option key={p} value={p}>{p}</option>)}
            </select>
            <select value={pizza} onChange={e => setPizza(e.target.value)} aria-label="link pizza"
              className="bg-slate-900 border border-slate-700 text-[10px] text-slate-300 px-1.5 py-0.5 outline-none max-w-[170px]">
              <option value="">no pizza ref</option>
              {pizzas.map(p => <option key={p.name} value={p.name}>🍕 {p.name}</option>)}
            </select>
            <span className="ml-auto text-[10px] font-mono text-slate-500" title="Rough estimate: Sonnet 5.5, ~2.5K in / 0.8K out per agent">
              {recipients.length} agent{recipients.length === 1 ? '' : 's'} · ≈${estUsd.toFixed(3)}
            </span>
          </div>
          {replyTo && (
            <div className="flex items-center gap-1.5 text-[10px] text-slate-500 pl-1">
              <CornerDownRight size={11} />replying to <span className="text-slate-300">{byId[replyTo.sender]?.name ?? replyTo.sender}</span>
              <span className="truncate max-w-[300px]">“{replyTo.body.slice(0, 80)}”</span>
              <button onClick={() => setReplyTo(null)} className="hover:text-slate-200"><X size={10} /></button>
            </div>
          )}
          <div className="relative">
            {mentionOptions.length > 0 && (
              <div className="absolute bottom-full mb-1 left-0 w-[260px] hud-panel bg-slate-950 py-1 z-20 shadow-xl shadow-black/60">
                {mentionOptions.map(o => (
                  <button key={o.id} onMouseDown={e => { e.preventDefault(); pickMention(o.id) }}
                    className="w-full flex items-center gap-2 px-2 py-1 text-left hover:bg-indigo-500/15">
                    <AtSign size={11} style={{ color: o.color }} />
                    <span className="text-xs text-slate-200">{o.label}</span>
                    <span className="text-[10px] text-slate-500 truncate">{o.sub}</span>
                  </button>
                ))}
              </div>
            )}
            <div className="flex gap-2 items-end">
              <textarea ref={input} value={text} onChange={e => onText(e.target.value)} rows={3}
                onKeyDown={e => {
                  if (mentionOptions.length && (e.key === 'Enter' || e.key === 'Tab')) { e.preventDefault(); pickMention(mentionOptions[0].id) }
                  else if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); send() }
                  else if (e.key === 'Escape') setMention(null)
                }}
                placeholder={`${INTENT_META[intent].hint}…   (@ to mention · ⌘↵ to send)`}
                className="flex-1 bg-slate-950 border border-slate-700 focus:border-indigo-500 text-slate-100 text-xs px-3 py-2 resize-none outline-none placeholder:text-slate-600" />
              <button onClick={send} disabled={busy || !text.trim() || !to.length}
                className="h-9 px-4 flex items-center gap-1.5 bg-indigo-600 hover:bg-indigo-500 disabled:bg-indigo-600/30 disabled:cursor-not-allowed text-white text-xs transition-colors">
                <Send size={13} />{busy ? 'Sending' : 'Send'}
              </button>
            </div>
          </div>
          {unroutable.length > 0 && (
            <div className="text-[10px] text-hazard flex items-center gap-1"><AlertTriangle size={11} />No prompt for {unroutable.join(', ')}. The orchestrator will skip them.</div>
          )}
          {err && <div className="text-[11px] text-red-400 flex items-center gap-1"><AlertTriangle size={12} />{err}</div>}
        </div>
      </section>
    </div>
  )
}

function Avatar({ agent, id, size = 22 }: { agent?: Agent; id: string; size?: number }) {
  const color = agent ? TEAM_COLOR[agent.team] : id === 'founder' ? TEAM_COLOR.founder : '#5f7d96'
  const label = (agent?.name ?? id).replace(/[^A-Za-z0-9]/g, '').slice(0, 2).toUpperCase()
  return (
    <span className="inline-flex items-center justify-center rounded-full font-mono font-semibold shrink-0 ring-1 ring-slate-950"
      style={{ width: size, height: size, fontSize: size * 0.38, background: `${color}26`, color, boxShadow: `inset 0 0 0 1px ${color}80` }}>
      {label}
    </span>
  )
}

function Bubble({ m, byId, onReply }: { m: Envelope; byId: Record<string, Agent>; onReply: () => void }) {
  const mine = m.sender === 'founder'
  const agent = byId[m.sender]
  const color = mine ? TEAM_COLOR.founder : agent ? TEAM_COLOR[agent.team] : '#8aa4b8'
  const pending = m.source === 'pending'
  return (
    <div className={`group flex gap-2.5 ${mine ? 'flex-row-reverse' : ''}`}>
      <Avatar agent={agent} id={m.sender} size={26} />
      <div className={`max-w-[78%] min-w-0 ${mine ? 'items-end' : ''} flex flex-col`}>
        <div className={`flex items-center gap-2 mb-1 text-[10px] ${mine ? 'flex-row-reverse' : ''}`}>
          <span className="font-semibold" style={{ color }}>{mine ? 'Founder' : agent?.name ?? m.sender}</span>
          {!mine && agent && <span className="text-slate-600">{agent.title}</span>}
          <span className="font-mono px-1 border" style={{ color: FAMILY_COLOR[m.family], borderColor: `${FAMILY_COLOR[m.family]}40` }}>{m.type}</span>
          {m.intent && <span className="font-mono text-slate-500">{m.intent}</span>}
          {m.priority && m.priority !== 'normal' && <span className="font-mono" style={{ color: PRIORITY_COLOR[m.priority] }}>{m.priority}</span>}
          <span className="text-slate-600 font-mono">{fmtTime(m.timestamp)}</span>
        </div>
        <div className={`text-xs leading-relaxed px-3 py-2 border ${mine ? 'bg-hazard/10 border-hazard/30 text-slate-100' : 'bg-slate-900/80 border-slate-800 text-slate-300'} ${pending ? 'opacity-70' : ''}`}
          style={!mine ? { borderLeft: `2px solid ${color}` } : undefined}>
          {mine && m.receivers.length > 0 && <div className="text-[10px] text-slate-500 mb-1 font-mono">→ {m.receivers.join(', ')}</div>}
          <RichText text={m.body || '(empty)'} />
          {Object.keys(m.refs || {}).length > 0 && (
            <div className="mt-1.5 flex flex-wrap gap-1">
              {Object.entries(m.refs).filter(([, v]) => v).map(([k, v]) => <span key={k} className="text-[9px] font-mono text-slate-400 bg-slate-800 px-1">{k}:{v}</span>)}
            </div>
          )}
        </div>
        <div className={`flex items-center gap-2 mt-0.5 text-[9px] font-mono text-slate-600 ${mine ? 'flex-row-reverse' : ''}`}>
          {pending ? <span className="flex items-center gap-1"><Clock size={9} />queued in inbox</span> : <span>{m.id}</span>}
          {!m.ts_ok && !pending && <span className="text-hazard" title="Malformed timestamp in the source file">ts!</span>}
          {!mine && <button onClick={onReply} className="opacity-0 group-hover:opacity-100 text-indigo-400 hover:text-indigo-300">reply</button>}
        </div>
      </div>
    </div>
  )
}

// Minimal, safe markdown: headings, bold, inline code, bullets, rules. No HTML injection.
function RichText({ text }: { text: string }) {
  const lines = text.split('\n')
  return (
    <div className="space-y-1">
      {lines.map((line, i) => {
        if (/^\s*---+\s*$/.test(line)) return <hr key={i} className="border-slate-800 my-1.5" />
        const h = /^(#{1,4})\s+(.*)$/.exec(line)
        if (h) return <div key={i} className={`${h[1].length <= 2 ? 'text-[13px]' : 'text-xs'} font-semibold text-slate-100 pt-1`}>{inline(h[2])}</div>
        const li = /^(\s*)[-*]\s+(.*)$/.exec(line) || /^(\s*)\d+\.\s+(.*)$/.exec(line)
        if (li) return <div key={i} className="flex gap-1.5" style={{ paddingLeft: li[1].length * 6 }}><span className="text-slate-600">•</span><span>{inline(li[2])}</span></div>
        if (!line.trim()) return <div key={i} className="h-1" />
        return <div key={i} className="whitespace-pre-wrap break-words">{inline(line)}</div>
      })}
    </div>
  )
}
function inline(s: string) {
  const parts = s.split(/(\*\*[^*]+\*\*|`[^`]+`)/g)
  return parts.map((p, i) =>
    p.startsWith('**') && p.endsWith('**') ? <b key={i} className="text-slate-100">{p.slice(2, -2)}</b>
      : p.startsWith('`') && p.endsWith('`') ? <code key={i} className="font-mono text-[11px] text-indigo-300 bg-slate-950 px-1">{p.slice(1, -1)}</code>
        : <span key={i}>{p}</span>)
}
