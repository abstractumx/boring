import { useMemo, useState } from 'react'
import { ArrowLeft, ArrowRight, ChevronLeft, ChevronRight, Pause, Play, RotateCcw, X } from 'lucide-react'
import { Card, Status, cx, type Tone } from '../ui/kit'
import WebSphere from './WebSphere'
import { EDGES, EDGE_KINDS, FLOWS, NODES, TEAMS, nodeById, type EdgeKind, type Flow, type TeamId, type WebNode } from './web'

// Command Web: the whole organization inside one sphere, plus the flows that run across it.
// The sphere is the picture; this column is the same content as text.

const STATE_TONE: Record<Flow['state'], Tone> = { Built: 'good', 'Partly built': 'warn', Target: 'idle' }
const TEAM_ORDER: TeamId[] = ['founder', 'core', 'table', 'delivery', 'security', 'economy', 'records', 'kitchen', 'forgeStore']
const css = (c: string) => (c.startsWith('#') ? c : `rgb(var(--${c}))`)

// "CFO, CISO, CRO" for a few; "C-level table · 8" for a whole team.
function who(ids: string[]) {
  if (ids.length <= 4) return ids.map(i => nodeById[i].label).join(', ')
  return `${TEAMS[nodeById[ids[0]].team].name} · ${ids.length}`
}

function Swatch({ team }: { team: TeamId }) {
  const c = css(TEAMS[team].color)
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden className="shrink-0">
      {team === 'core' ? <><circle cx="8" cy="8" r="6" fill="none" stroke={c} strokeWidth="1.5" /><circle cx="8" cy="8" r="2.3" fill={c} /></>
        : team === 'table' ? <circle cx="8" cy="8" r="5" fill="none" stroke={c} strokeWidth="1.5" />
        : <circle cx="8" cy="8" r={team === 'founder' ? 6 : 4} fill={c} />}
    </svg>
  )
}

function Line({ kind }: { kind: EdgeKind }) {
  const k = EDGE_KINDS[kind]
  return (
    <svg width="34" height="8" viewBox="0 0 34 8" aria-hidden className="shrink-0">
      <line x1="1" y1="4" x2="33" y2="4" stroke={css(k.color)} strokeWidth={k.width} strokeDasharray={k.dash?.join(' ')} strokeLinecap="round" />
    </svg>
  )
}

export default function WebSpherePage() {
  const [focus, setFocus] = useState<string | null>(null)
  const [flowId, setFlowId] = useState<string | null>(null)
  const [step, setStep] = useState<number | null>(null)
  const [rotate, setRotate] = useState(true)
  const [view, setView] = useState(0)

  const flow = FLOWS.find(f => f.id === flowId) ?? null
  const node = focus ? nodeById[focus] : null
  const counts = useMemo(() => {
    const c = {} as Record<TeamId, number>
    NODES.forEach(n => { c[n.team] = (c[n.team] ?? 0) + 1 })
    return c
  }, [])
  const pickFlow = (id: string | null) => { setFlowId(id); setStep(null) }
  const move = (d: number) => flow && setStep(s => (s == null ? (d > 0 ? 0 : flow.steps.length - 1) : (s + d + flow.steps.length) % flow.steps.length))
  const current = flow && step != null ? flow.steps[step] : null

  return (
    <div className="flex-1 min-h-0 grid grid-cols-golden gap-phi-5 p-phi-5">
      {/* the sphere */}
      <section className="card min-h-0 flex flex-col">
        <header className="shrink-0 h-phi-7 px-phi-5 flex items-center justify-between gap-phi-4 border-b border-line">
          <div className="min-w-0">
            <h2 className="eyebrow">Command Web</h2>
            <p className="text-2xs text-ink-3 truncate">{NODES.length} agents and stores · {EDGES.length} lines</p>
          </div>
          <div className="flex items-center gap-phi-3 shrink-0">
            <label className="sr-only" htmlFor="trace">Trace a node</label>
            <select id="trace" className="field h-[30px] w-[178px] text-xs" value={focus ?? ''} onChange={e => setFocus(e.target.value || null)}>
              <option value="">Trace a node…</option>
              {TEAM_ORDER.map(t => (
                <optgroup key={t} label={TEAMS[t].name}>
                  {NODES.filter(n => n.team === t).map(n => <option key={n.id} value={n.id}>{n.label}</option>)}
                </optgroup>
              ))}
            </select>
            <button className="btn h-[30px]" aria-pressed={rotate} onClick={() => setRotate(r => !r)}>
              {rotate ? <Pause size={13} /> : <Play size={13} />}{rotate ? 'Hold' : 'Turn'}
            </button>
            <button className="btn h-[30px]" onClick={() => setView(v => v + 1)}><RotateCcw size={13} />Reset</button>
          </div>
        </header>

        <div className="relative flex-1 min-h-0">
          <WebSphere focus={focus} onFocus={setFocus} flow={flow} step={step} rotate={rotate} view={view} />
        </div>

        {/* what the sphere is showing right now */}
        <footer className="shrink-0 min-h-[55px] px-phi-5 py-phi-3 flex items-center gap-phi-4 border-t border-line">
          {flow ? (
            <>
              <div className="flex items-center gap-phi-2 shrink-0">
                <button className="btn h-[30px] w-[30px] px-0 justify-center" onClick={() => move(-1)} aria-label="Previous step"><ChevronLeft size={15} /></button>
                <span className="w-[55px] text-center font-mono text-xs text-ink-2 tabular-nums">{step == null ? 'all' : step + 1} / {flow.steps.length}</span>
                <button className="btn h-[30px] w-[30px] px-0 justify-center" onClick={() => move(1)} aria-label="Next step"><ChevronRight size={15} /></button>
              </div>
              <div className="min-w-0 flex-1" aria-live="polite">
                <p className="text-sm text-ink truncate">
                  {current ? <>{who(current.from)} <span className="text-brass">→</span> {who(current.to)}</> : flow.name}
                </p>
                <p className="text-2xs text-ink-3 truncate">{current ? current.note : flow.summary}</p>
              </div>
              <button className="btn h-[30px] shrink-0" onClick={() => pickFlow(null)}><X size={13} />Clear flow</button>
            </>
          ) : (
            <p className="text-xs text-ink-3">
              Drag to turn the sphere, or use the arrow keys. Select a node to trace its wiring, or pick a flow to watch it run step by step.
              BoringDAO is left of the brass ring, PizzaForge right of it.
            </p>
          )}
        </footer>
      </section>

      {/* the same content as text */}
      <div className="min-h-0 overflow-y-auto flex flex-col gap-phi-5 pr-phi-1">
        {node && <NodeCard node={node} onFocus={setFocus} onFlow={pickFlow} />}

        <Card className="shrink-0" title="Flows" hint="How a message travels. Pick one to light it up on the sphere." flush>
          <ul className="border-t border-line">
            {FLOWS.map(f => {
              const on = f.id === flowId
              return (
                <li key={f.id} className="border-b border-line last:border-b-0">
                  <button onClick={() => pickFlow(on ? null : f.id)} aria-expanded={on}
                    className={cx('w-full flex items-center justify-between gap-phi-4 px-phi-5 py-phi-3 text-left transition-colors', on ? 'bg-surface-2' : 'hover:bg-surface-2')}>
                    <span className={cx('text-sm', on ? 'text-ink font-medium' : 'text-ink-2')}>{f.name}</span>
                    <Status tone={STATE_TONE[f.state]}>{f.state}</Status>
                  </button>
                  {on && (
                    <div className="px-phi-5 pb-phi-4 bg-surface-2">
                      <p className="text-xs text-ink-2 pb-phi-3">{f.summary}</p>
                      <ol className="flex flex-col gap-phi-1">
                        {f.steps.map((s, i) => (
                          <li key={i}>
                            <button onClick={() => setStep(step === i ? null : i)} aria-pressed={step === i}
                              className={cx('w-full flex gap-phi-4 px-phi-3 py-phi-3 rounded-md text-left border transition-colors',
                                step === i ? 'border-brass bg-surface-3' : 'border-transparent hover:bg-surface-3')}>
                              <span className={cx('shrink-0 w-[21px] h-[21px] rounded-full grid place-items-center text-2xs font-semibold',
                                step === i ? 'bg-brass text-canvas' : 'border border-line-strong text-ink-2')}>{i + 1}</span>
                              <span className="min-w-0">
                                <span className="block text-xs text-ink">{who(s.from)} <span className="text-brass">→</span> {who(s.to)}</span>
                                <span className="block font-mono text-2xs text-ink-2 break-words">{s.msg}</span>
                                <span className="block text-2xs text-ink-3 mt-phi-1">{s.note}</span>
                              </span>
                            </button>
                          </li>
                        ))}
                      </ol>
                    </div>
                  )}
                </li>
              )
            })}
          </ul>
        </Card>

        <Card className="shrink-0" title="Legend">
          <div className="grid grid-cols-2 gap-x-phi-5 gap-y-phi-2">
            {TEAM_ORDER.map(t => (
              <p key={t} className="flex items-center gap-phi-3 text-xs text-ink-2">
                <Swatch team={t} /><span className="min-w-0 truncate">{TEAMS[t].name}</span>
                <span className="ml-auto text-ink-3 tabular-nums">{counts[t]}</span>
              </p>
            ))}
            <p className="flex items-center gap-phi-3 text-xs text-ink-2">
              <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden className="shrink-0"><path d="M8 3 L13 8 L8 13 L3 8 Z" fill="rgb(var(--brass))" /></svg>
              Holds a veto
            </p>
          </div>
          <div className="mt-phi-4 pt-phi-4 border-t border-line flex flex-col gap-phi-2">
            {(Object.keys(EDGE_KINDS) as EdgeKind[]).map(k => (
              <p key={k} className="flex items-center gap-phi-4 text-xs text-ink-2"><Line kind={k} />{EDGE_KINDS[k].name}</p>
            ))}
          </div>
        </Card>
      </div>
    </div>
  )
}

function NodeCard({ node, onFocus, onFlow }: { node: WebNode; onFocus: (id: string | null) => void; onFlow: (id: string) => void }) {
  const wires = EDGES.filter(e => e.from === node.id || e.to === node.id)
  const flows = FLOWS.filter(f => f.steps.some(s => s.from.includes(node.id) || s.to.includes(node.id)))
  return (
    <Card className="shrink-0" title={node.label} hint={`${TEAMS[node.team].name}${node.veto ? ` · ${node.veto} veto` : ''}`}
      action={<button className="btn h-[30px] shrink-0" onClick={() => onFocus(null)}><X size={13} />Clear</button>}>
      <p className="text-sm text-ink-2">{node.role}</p>
      {node.path && <p className="mt-phi-3 font-mono text-2xs text-ink-3 break-all">{node.path}</p>}

      <h4 className="eyebrow mt-phi-5 mb-phi-2">Wired to · {wires.length}</h4>
      <ul className="flex flex-col">
        {wires.map((e, i) => {
          const out = e.from === node.id, other = nodeById[out ? e.to : e.from]
          return (
            <li key={i}>
              <button onClick={() => onFocus(other.id)} className="w-full flex items-center gap-phi-3 py-phi-2 text-left text-xs hover:text-ink text-ink-2">
                {out ? <ArrowRight size={13} className="shrink-0 text-ink-3" aria-label="to" /> : <ArrowLeft size={13} className="shrink-0 text-ink-3" aria-label="from" />}
                <span className="font-medium text-ink">{other.label}</span>
                <span className="ml-auto text-2xs text-ink-3 truncate">{EDGE_KINDS[e.kind].name}</span>
              </button>
            </li>
          )
        })}
        {!wires.length && <li className="text-xs text-ink-3">No structural line. It appears only inside a flow.</li>}
      </ul>

      {flows.length > 0 && (
        <>
          <h4 className="eyebrow mt-phi-5 mb-phi-3">Takes part in</h4>
          <div className="flex flex-wrap gap-phi-2">
            {flows.map(f => <button key={f.id} className="chip hover:border-brass" onClick={() => onFlow(f.id)}>{f.name}</button>)}
          </div>
        </>
      )}
    </Card>
  )
}
