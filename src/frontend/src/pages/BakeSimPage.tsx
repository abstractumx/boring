import { useCallback, useState } from 'react'
import BakeRunner, { BAKE_STAGES, type BakeStage, type RunStatus } from '../components/BakeRunner'
import { Panel } from '../components/Panel'
import { SectionTitle } from '../components/SectionTitle'

const OWNER_CLS: Record<string, string> = {
  DAO: 'text-hazard border-hazard/50',
  BRIDGE: 'text-olive border-olive/50',
  FORGE: 'text-indigo-400 border-indigo-400/50',
}

interface LogLine { ts: string; bake: number; text: string; tone: 'msg' | 'node' | 'ok' | 'bad' }

export default function BakeSimPage() {
  const [idx, setIdx] = useState(0)
  const [bake, setBake] = useState(1)
  const [status, setStatus] = useState<RunStatus>('running')
  const [log, setLog] = useState<LogLine[]>([])
  const [stats, setStats] = useState({ delivered: 0, burnt: 0 })

  const push = (l: Omit<LogLine, 'ts'>) =>
    setLog(prev => [{ ...l, ts: new Date().toLocaleTimeString([], { hour12: false }) }, ...prev].slice(0, 60))

  const onStage = useCallback((i: number, s: BakeStage, b: number) => {
    setIdx(i); setBake(b)
    push({ bake: b, tone: 'node', text: `${s.owner.padEnd(6)} ${s.node}` })
    if (s.msg) push({ bake: b, tone: 'msg', text: `INBOX  ⇄ ${s.msg}` })
  }, [])
  const onStatus = useCallback((st: RunStatus, b: number) => {
    setStatus(st); setBake(b)
    if (st === 'delivered') { setStats(x => ({ ...x, delivered: x.delivered + 1 })); push({ bake: b, tone: 'ok', text: 'DELIVERED · product plugged into BoringDAO' }) }
    if (st === 'burnt') { setStats(x => ({ ...x, burnt: x.burnt + 1 })); push({ bake: b, tone: 'bad', text: 'BURNT · bug reached the oven → AAR' }) }
  }, [])

  const stage = BAKE_STAGES[idx]

  return (
    <main className="flex-1 overflow-y-auto p-4 space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <p className="font-mono text-[10px] text-slate-600 tracking-widest">OPERATION // HOT OVEN</p>
          <h1 className="hud-title text-2xl text-slate-100 hud-glow">Bake Sequence Simulator</h1>
          <p className="text-sm text-slate-400 max-w-2xl">
            One pizza, end to end: BoringDAO orders it, the bridge carries it, PizzaForge bakes it, and it comes back verified.
            Every signpost is a real node in <span className="font-mono text-indigo-300">bake_graph.py</span>. Switch to manual and
            press <kbd className="font-mono px-1 border border-slate-600 text-slate-300">SPACE</kbd> to jump the bugs.
          </p>
        </div>
        <div className="flex gap-2 font-mono text-xs">
          <span className="hud-panel px-3 py-1.5">BAKE <b className="text-slate-100">#{bake}</b></span>
          <span className="hud-panel px-3 py-1.5 text-emerald-400">DELIVERED {stats.delivered}</span>
          <span className="hud-panel px-3 py-1.5 text-red-400">BURNT {stats.burnt}</span>
        </div>
      </div>

      <Panel className="p-0 overflow-hidden">
        <BakeRunner onStage={onStage} onStatus={onStatus} />
      </Panel>

      {/* Stage track */}
      <Panel>
        <SectionTitle>Pipeline Track</SectionTitle>
        <div className="flex items-stretch gap-1 overflow-x-auto pb-1">
          {BAKE_STAGES.map((s, i) => {
            const done = i < idx || status === 'delivered'
            const now = i === idx && status === 'running'
            const burnt = i === idx && status === 'burnt'
            return (
              <div key={s.id} className="flex items-center gap-1 shrink-0">
                <div className={`min-w-[84px] px-2 py-1.5 border font-mono text-[10px] leading-tight transition-colors
                  ${burnt ? 'border-red-500 bg-red-500/15 text-red-300'
                    : now ? 'border-indigo-400 bg-indigo-400/15 text-indigo-200 shadow-[0_0_12px_-2px_#38e1ff]'
                    : done ? 'border-slate-700 text-slate-400' : 'border-slate-800 text-slate-600'}
                  ${s.unwired ? 'border-dashed' : ''}`}>
                  <div className={`text-[9px] ${OWNER_CLS[s.owner].split(' ')[0]}`}>{String(i).padStart(2, '0')} · {s.owner}</div>
                  <div className="font-bold">{done && !now ? '✓ ' : ''}{s.label}</div>
                </div>
                {i < BAKE_STAGES.length - 1 && <span className={done ? 'text-indigo-500' : 'text-slate-700'}>›</span>}
              </div>
            )
          })}
        </div>
      </Panel>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <Panel className="lg:col-span-2">
          <SectionTitle>Stage Intel</SectionTitle>
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <span className={`font-mono text-[10px] px-1.5 py-0.5 border ${OWNER_CLS[stage.owner]}`}>{stage.owner}</span>
              <span className="hud-title text-lg text-slate-100">{stage.label}</span>
              {stage.unwired && <span className="font-mono text-[10px] px-1.5 py-0.5 border border-dashed border-yellow-500/60 text-yellow-300">NOT WIRED</span>}
            </div>
            <p className="text-sm text-slate-300">{stage.desc}</p>
            <dl className="grid grid-cols-[90px_1fr] gap-y-1 font-mono text-[11px]">
              <dt className="text-slate-500">NODE</dt><dd className="text-indigo-300">{stage.node}</dd>
              <dt className="text-slate-500">MESSAGE</dt><dd className="text-olive">{stage.msg ?? '—'}</dd>
              <dt className="text-slate-500">PIZZA</dt><dd className="text-slate-300">{['dough', 'sauced', 'cheesed', 'topped', 'baked', 'boxed'][stage.pizza]}</dd>
            </dl>
            <div className="pt-2 border-t border-slate-800 grid grid-cols-3 gap-2 font-mono text-[10px]">
              <span className="text-hazard">■ DAO governance</span>
              <span className="text-olive">■ Inbox bridge</span>
              <span className="text-indigo-400">■ PizzaForge</span>
            </div>
          </div>
        </Panel>

        <Panel className="lg:col-span-3">
          <SectionTitle>Mission Log</SectionTitle>
          <div className="h-56 overflow-y-auto font-mono text-[11px] space-y-0.5">
            {log.length === 0 && <div className="text-slate-600">Awaiting first order…</div>}
            {log.map((l, i) => (
              <div key={i} className="flex gap-2">
                <span className="text-slate-600">{l.ts}</span>
                <span className="text-slate-500">#{String(l.bake).padStart(3, '0')}</span>
                <span className={l.tone === 'msg' ? 'text-olive' : l.tone === 'ok' ? 'text-emerald-400' : l.tone === 'bad' ? 'text-red-400' : 'text-slate-300'}>
                  {l.text}
                </span>
              </div>
            ))}
          </div>
        </Panel>
      </div>
    </main>
  )
}
