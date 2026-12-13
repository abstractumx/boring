import { useMemo, useState } from 'react'
import { ClipboardList, Flame, Layers, PackageCheck, Recycle, Trash2, AlertOctagon, MessageSquare, CheckCircle2, GitCommit } from 'lucide-react'
import type { JournalEvent, PizzaJournal } from './types'
import { fmtTime } from './types'

const KIND: Record<string, { color: string; label: string; Icon: any }> = {
  ordered: { color: '#38e1ff', label: 'Ordered', Icon: ClipboardList },
  bake: { color: '#ffb020', label: 'Bake', Icon: Flame },
  slice: { color: '#3ddc84', label: 'Slice baked', Icon: Layers },
  slice_failed: { color: '#ff7a7a', label: 'Slice failed', Icon: Layers },
  baked: { color: '#9fb86a', label: 'Baked', Icon: CheckCircle2 },
  delivered: { color: '#3ddc84', label: 'Delivered', Icon: PackageCheck },
  recycled: { color: '#b48cff', label: 'Recycled', Icon: Recycle },
  trashed: { color: '#5f7d96', label: 'Trashed', Icon: Trash2 },
  burnt: { color: '#ff3b3b', label: 'Burnt', Icon: AlertOctagon },
  message: { color: '#7feaff', label: 'Message', Icon: MessageSquare },
}
const STATUS_COLOR: Record<string, string> = {
  delivered: '#3ddc84', recycled: '#b48cff', trashed: '#5f7d96', burnt: '#ff3b3b', done: '#9fb86a', baking: '#ffb020',
}

export default function JournalView({ pizzas }: { pizzas: PizzaJournal[] }) {
  const [sel, setSel] = useState<string>('__all__')
  const [kinds, setKinds] = useState<Set<string>>(new Set())

  const totals = useMemo(() => ({
    delivered: pizzas.filter(p => p.status === 'delivered').length,
    recycled: pizzas.filter(p => p.status === 'recycled').length,
    burnt: pizzas.filter(p => p.status === 'burnt').length,
    slices: pizzas.reduce((n, p) => n + p.events.filter(e => e.kind === 'slice').length, 0),
    tokens: pizzas.reduce((n, p) => n + (p.tokens ?? 0), 0),
  }), [pizzas])

  const events = useMemo(() => {
    const src = sel === '__all__' ? pizzas : pizzas.filter(p => p.name === sel)
    const all = src.flatMap(p => p.events.map(e => ({ ...e, pizza: p.name })))
    return all.filter(e => !kinds.size || kinds.has(e.kind)).sort((a, b) => (b.ts ?? '').localeCompare(a.ts ?? ''))
  }, [pizzas, sel, kinds])

  // group by day for the timeline spine
  const byDay = useMemo(() => {
    const g: [string, typeof events][] = []
    events.forEach(e => {
      const day = e.ts ? new Date(e.ts).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' }) : 'Undated'
      const last = g[g.length - 1]
      last && last[0] === day ? last[1].push(e) : g.push([day, [e]])
    })
    return g
  }, [events])

  const pizza = pizzas.find(p => p.name === sel)

  return (
    <div className="flex flex-1 overflow-hidden">
      <aside className="w-[270px] shrink-0 flex flex-col border-r border-slate-800 bg-slate-900/40 overflow-y-auto">
        <div className="grid grid-cols-3 gap-1.5 p-2.5 border-b border-slate-800">
          {[['delivered', totals.delivered, '#3ddc84'], ['recycled', totals.recycled, '#b48cff'], ['burnt', totals.burnt, '#ff3b3b']].map(([k, v, c]) => (
            <div key={k as string} className="bg-slate-950/70 border border-slate-800 py-1.5 text-center">
              <div className="font-mono text-base" style={{ color: c as string }}>{v}</div>
              <div className="text-[9px] uppercase tracking-wider text-slate-500">{k}</div>
            </div>
          ))}
          <div className="col-span-3 text-[10px] text-slate-500 font-mono text-center pt-0.5">{totals.slices} slices baked · {totals.tokens.toLocaleString()} tokens</div>
        </div>
        <PizzaRow active={sel === '__all__'} onClick={() => setSel('__all__')} title="All pizzas" sub={`${pizzas.length} pizzas · unified journal`} color="#38e1ff" />
        {pizzas.map(p => (
          <PizzaRow key={p.name} active={sel === p.name} onClick={() => setSel(p.name)}
            title={p.name} sub={`${p.project} · ${p.bake_count} bake${p.bake_count === 1 ? '' : 's'}`}
            color={STATUS_COLOR[p.status] ?? '#8aa4b8'} status={p.status} quality={p.quality} target={p.quality_target} />
        ))}
      </aside>

      <main className="flex-1 overflow-y-auto">
        {/* header */}
        <div className="sticky top-0 z-10 bg-slate-950/95 backdrop-blur border-b border-slate-800 px-5 py-3">
          <div className="flex items-start gap-4 flex-wrap">
            <div className="min-w-0">
              <div className="hud-title text-sm text-slate-100">{pizza ? pizza.name : 'Delivery journal'}</div>
              <div className="text-[11px] text-slate-500">{pizza ? pizza.project : 'Every order, bake, slice and delivery from PizzaForge to BoringDAO'}</div>
            </div>
            {pizza && (
              <div className="flex gap-4 ml-auto text-[11px] font-mono">
                <Gauge label="quality" value={pizza.quality} target={pizza.quality_target} fmt={v => v.toFixed(2)} />
                <Gauge label="tokens" value={pizza.tokens} target={pizza.budget} fmt={v => v.toLocaleString()} invert />
              </div>
            )}
          </div>
          <div className="flex flex-wrap gap-1.5 mt-2.5">
            {Object.entries(KIND).map(([k, v]) => (
              <button key={k} onClick={() => setKinds(prev => { const n = new Set(prev); n.has(k) ? n.delete(k) : n.add(k); return n })}
                className={`flex items-center gap-1 text-[10px] px-1.5 py-0.5 border transition-colors ${kinds.has(k) ? 'text-slate-950' : 'text-slate-400 border-slate-800 hover:border-slate-600'}`}
                style={kinds.has(k) ? { background: v.color, borderColor: v.color } : undefined}>
                <v.Icon size={10} />{v.label}
              </button>
            ))}
            {kinds.size > 0 && <button onClick={() => setKinds(new Set())} className="text-[10px] text-slate-500 hover:text-slate-200 px-1">clear</button>}
          </div>
        </div>

        <div className="px-5 py-4">
          {byDay.length === 0 && <div className="text-xs text-slate-600 text-center py-16">No events</div>}
          {byDay.map(([day, evs]) => (
            <section key={day} className="mb-5">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-[10px] font-mono uppercase tracking-wider text-indigo-300">{day}</span>
                <span className="flex-1 h-px bg-gradient-to-r from-indigo-400/30 to-transparent" />
              </div>
              <ol className="relative ml-3 border-l border-slate-800">
                {evs.map((e, i) => <EventRow key={`${e.pizza}-${i}-${e.kind}`} e={e} showPizza={sel === '__all__'} onPizza={() => setSel(e.pizza)} />)}
              </ol>
            </section>
          ))}
          <p className="text-[10px] text-slate-600 mt-6 max-w-xl">
            Events marked <span className="text-hazard">≈</span> carry no timestamp of their own in pizza-state.json, so they're placed at the pizza's last update.
            Per-slice timestamps come with the M2 bake engine.
          </p>
        </div>
      </main>
    </div>
  )
}

function PizzaRow({ active, onClick, title, sub, color, status, quality, target }: {
  active: boolean; onClick: () => void; title: string; sub: string; color: string; status?: string; quality?: number | null; target?: number | null
}) {
  return (
    <button onClick={onClick}
      className={`text-left px-3 py-2.5 border-b border-slate-800/60 border-l-2 transition-colors ${active ? 'bg-indigo-500/10' : 'hover:bg-slate-800/40'}`}
      style={{ borderLeftColor: active ? color : 'transparent' }}>
      <div className="flex items-center gap-2">
        <span className="w-2 h-2 rounded-full shrink-0" style={{ background: color, boxShadow: `0 0 6px ${color}` }} />
        <span className="text-xs text-slate-200 truncate font-mono">{title}</span>
        {status && <span className="ml-auto text-[9px] uppercase tracking-wider shrink-0" style={{ color }}>{status}</span>}
      </div>
      <div className="text-[10px] text-slate-500 truncate mt-0.5 pl-4">{sub}</div>
      {quality != null && (
        <div className="mt-1.5 ml-4 h-1 bg-slate-800 relative">
          <div className="h-full" style={{ width: `${Math.min(100, quality * 100)}%`, background: color }} />
          {target != null && <div className="absolute top-[-2px] w-px h-[8px] bg-slate-300" style={{ left: `${target * 100}%` }} title={`target ${target}`} />}
        </div>
      )}
    </button>
  )
}

function Gauge({ label, value, target, fmt, invert }: { label: string; value: number | null; target: number | null; fmt: (v: number) => string; invert?: boolean }) {
  if (value == null) return null
  const ok = target == null ? true : invert ? value <= target : value >= target
  return (
    <div className="text-right">
      <div className={ok ? 'text-emerald-400' : 'text-red-400'}>{fmt(value)}{target != null && <span className="text-slate-600"> / {fmt(target)}</span>}</div>
      <div className="text-[9px] uppercase tracking-wider text-slate-500">{label}{target != null ? (invert ? ' / budget' : ' / target') : ''}</div>
    </div>
  )
}

function EventRow({ e, showPizza, onPizza }: { e: JournalEvent & { pizza: string }; showPizza: boolean; onPizza: () => void }) {
  const k = KIND[e.kind] ?? KIND.message
  const m = e.metrics || {}
  const files: string[] = m.files || (e.kind.startsWith('slice') && e.detail ? e.detail.split(', ') : [])
  return (
    <li className="ml-5 mb-3 relative">
      <span className="absolute -left-[29px] top-1 w-[18px] h-[18px] rounded-full flex items-center justify-center bg-slate-950"
        style={{ boxShadow: `0 0 0 1px ${k.color}, 0 0 10px ${k.color}55` }}>
        <k.Icon size={10} style={{ color: k.color }} />
      </span>
      <div className="hud-panel px-3 py-2">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-xs font-semibold" style={{ color: k.color }}>{e.title}</span>
          {showPizza && <button onClick={onPizza} className="text-[10px] font-mono text-slate-400 hover:text-indigo-300 bg-slate-800/80 px-1.5">🍕 {e.pizza}</button>}
          <span className="ml-auto text-[10px] font-mono text-slate-500">{e.approx && <span className="text-hazard mr-1" title="approximate time">≈</span>}{fmtTime(e.ts)}</span>
        </div>
        {e.detail && !files.length && <div className="text-[11px] text-slate-400 mt-1 break-words">{e.detail}</div>}
        {files.length > 0 && (
          <div className="flex flex-wrap gap-1 mt-1.5">
            {files.map(f => <span key={f} className="text-[10px] font-mono text-slate-300 bg-slate-900 border border-slate-800 px-1.5">{f}</span>)}
          </div>
        )}
        <div className="flex flex-wrap gap-3 mt-1.5 text-[10px] font-mono text-slate-500">
          {m.quality != null && <span>quality <b className="text-slate-300">{Number(m.quality).toFixed(2)}</b>{m.quality_target != null && ` / ${m.quality_target}`}</span>}
          {m.quality == null && m.quality_target != null && <span>target quality <b className="text-slate-300">{m.quality_target}</b></span>}
          {m.tokens != null && <span>tokens <b className="text-slate-300">{Number(m.tokens).toLocaleString()}</b></span>}
          {m.budget != null && <span>budget <b className="text-slate-300">{Number(m.budget).toLocaleString()}</b></span>}
          {m.iterations != null && <span>iterations <b className="text-slate-300">{m.iterations}</b></span>}
          {m.completeness != null && <span>complete <b className="text-slate-300">{m.completeness}%</b></span>}
          {m.retries != null && <span>retries <b className="text-slate-300">{m.retries}</b></span>}
          {m.sender && <span>{m.sender} → {(m.receivers || []).join(', ')}</span>}
          {(m.commits || []).map((c: string) => <span key={c} className="flex items-center gap-0.5 text-indigo-300"><GitCommit size={10} />{c.slice(0, 7)}</span>)}
        </div>
      </div>
    </li>
  )
}
