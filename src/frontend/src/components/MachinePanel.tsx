import { usePolling } from '../hooks/usePolling'
import { fetchMachine } from '../api/client'

interface Machine {
  specs: { chip: string; cores_logical: number; cores_perf: number; cores_eff: number; ram_total_gb: number }
  usage: { load_1m: number; cpu_pct: number; ram_available_gb: number; ram_used_pct: number }
  limits: { dev_loops_max: number; dev_loops_now: number; agents_max: number; agents_now: number; state: 'ok' | 'busy' | 'critical' }
}

const STATE = {
  ok: { label: 'OK', dot: 'bg-emerald-400', text: 'text-emerald-300' },
  busy: { label: 'Busy', dot: 'bg-yellow-400', text: 'text-yellow-300' },
  critical: { label: 'Critical', dot: 'bg-red-500', text: 'text-red-400' },
}

function Meter({ label, pct, detail }: { label: string; pct: number; detail: string }) {
  const bar = pct >= 95 ? 'bg-red-500' : pct >= 85 ? 'bg-yellow-400' : 'bg-indigo-400'
  return (
    <div title={detail}>
      <div className="flex justify-between"><span className="hud-title">{label}</span><span className="text-slate-100 tabular-nums">{Math.round(pct)}%</span></div>
      <div className="h-1.5 mt-1 bg-slate-800"><div className={`h-full ${bar}`} style={{ width: `${Math.min(100, pct)}%` }} /></div>
    </div>
  )
}

// What this computer can run in parallel. Tokens are a spending limit (config.yaml cost_policy),
// not a hardware one; CPU and RAM decide how many agents and dev loops run at the same time.
export function MachinePanel() {
  const { data: m, error } = usePolling<Machine | null>(fetchMachine, 10000, null)
  if (!m) {
    return (
      <div className="m-2 p-2.5 border border-slate-800 bg-slate-950 text-2xs text-slate-500">
        <span className="hud-title">Machine</span> · {error ? 'unavailable' : 'reading…'}
      </div>
    )
  }
  const st = STATE[m.limits.state] ?? STATE.ok
  const { specs: s, usage: u, limits: l } = m
  const cores = s.cores_eff ? `${s.cores_perf}P+${s.cores_eff}E` : `${s.cores_logical} cores`
  return (
    <div className="m-2 p-2.5 border border-slate-800 bg-slate-950 text-2xs text-slate-400 space-y-2"
      title="Parallel work this machine supports. Token spending limits stay in Config → cost_policy.">
      <div className="flex items-center justify-between">
        <span className="hud-title text-slate-300">Machine</span>
        <span className={`flex items-center gap-1.5 hud-title ${st.text}`}><span className={`w-2 h-2 rounded-full ${st.dot}`} />{st.label}</span>
      </div>
      <div className="text-slate-200 leading-snug">{s.chip}<br /><span className="text-slate-400">{cores} · {s.ram_total_gb} GB</span></div>
      <Meter label="CPU" pct={u.cpu_pct} detail={`Load ${u.load_1m} on ${s.cores_logical} cores`} />
      <Meter label="RAM" pct={u.ram_used_pct} detail={`${u.ram_available_gb} GB available of ${s.ram_total_gb} GB`} />
      <div className="pt-1 border-t border-slate-800 space-y-1">
        <div className="flex justify-between" title="Agent calls the orchestrator runs at once (council fan-out)">
          <span>Parallel agents</span><span className="text-slate-100 tabular-nums">{l.agents_now}{l.agents_now < l.agents_max && <span className="text-slate-500"> / {l.agents_max}</span>}</span>
        </div>
        <div className="flex justify-between" title="PizzaForge dev loops (code + tests) this machine can run at once: now / max">
          <span>Dev loops now / max</span><span className="text-slate-100 tabular-nums">{l.dev_loops_now} / {l.dev_loops_max}</span>
        </div>
      </div>
    </div>
  )
}
