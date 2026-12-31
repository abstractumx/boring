import { usePolling } from '../hooks/usePolling'
import { fetchMachine } from '../api/client'
import { Meter, Status, type Tone } from '../ui/kit'

interface Machine {
  specs: { chip: string; cores_logical: number; cores_perf: number; cores_eff: number; ram_total_gb: number }
  usage: { load_1m: number; cpu_pct: number; ram_available_gb: number; ram_used_pct: number }
  limits: { dev_loops_max: number; dev_loops_now: number; agents_max: number; agents_now: number; state: 'ok' | 'busy' | 'critical' }
}

const STATE: Record<string, { label: string; tone: Tone }> = {
  ok: { label: 'OK', tone: 'good' }, busy: { label: 'Busy', tone: 'warn' }, critical: { label: 'Critical', tone: 'bad' },
}
const tone = (pct: number): Tone => (pct >= 95 ? 'bad' : pct >= 85 ? 'warn' : 'brass')

function Load({ label, pct, detail }: { label: string; pct: number; detail: string }) {
  return (
    <div title={detail}>
      <div className="flex justify-between text-2xs mb-phi-1"><span className="text-ink-3">{label}</span><span className="text-ink tabular-nums">{Math.round(pct)}%</span></div>
      <Meter label={`${label} load`} value={pct} tone={tone(pct)} />
    </div>
  )
}

// What this computer can run in parallel. Tokens are a spending limit (config.yaml cost_policy),
// not a hardware one; CPU and RAM decide how many agents and dev loops run at the same time.
export function MachinePanel() {
  const { data: m, error } = usePolling<Machine | null>(fetchMachine, 10000, null)
  if (!m) return <div className="m-phi-3 p-phi-4 card text-2xs text-ink-3">Machine · {error ? 'unavailable' : 'reading…'}</div>
  const st = STATE[m.limits.state] ?? STATE.ok
  const { specs: s, usage: u, limits: l } = m
  const cores = s.cores_eff ? `${s.cores_perf}P+${s.cores_eff}E` : `${s.cores_logical} cores`
  return (
    <div className="m-phi-3 p-phi-4 card space-y-phi-3"
      title="Parallel work this machine supports. Token spending limits stay in System → Config → cost_policy.">
      <div className="flex items-center justify-between"><span className="eyebrow">Machine</span><Status tone={st.tone}>{st.label}</Status></div>
      <p className="text-2xs text-ink-2">{s.chip}<br /><span className="text-ink-3">{cores} · {s.ram_total_gb} GB</span></p>
      <Load label="CPU" pct={u.cpu_pct} detail={`Load ${u.load_1m} on ${s.cores_logical} cores`} />
      <Load label="RAM" pct={u.ram_used_pct} detail={`${u.ram_available_gb} GB available of ${s.ram_total_gb} GB`} />
      <div className="pt-phi-3 border-t border-line space-y-phi-1 text-2xs text-ink-3">
        <div className="flex justify-between" title="Agent calls the orchestrator runs at once (table fan-out)">
          <span>Parallel agents</span><span className="text-ink tabular-nums">{l.agents_now}{l.agents_now < l.agents_max && <span className="text-ink-3"> / {l.agents_max}</span>}</span>
        </div>
        <div className="flex justify-between" title="PizzaForge dev loops (code + tests) this machine can run at once: now / max">
          <span>Dev loops now / max</span><span className="text-ink tabular-nums">{l.dev_loops_now} / {l.dev_loops_max}</span>
        </div>
      </div>
    </div>
  )
}
