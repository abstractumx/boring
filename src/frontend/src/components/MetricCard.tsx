interface Props { label: string; value: string | number; sub?: string; color?: string }
export function MetricCard({ label, value, sub, color = 'text-white' }: Props) {
  return (
    <div className="hud-panel p-3">
      <p className="hud-title text-[10px] text-slate-500 mb-1">{label}</p>
      <p className={`font-mono text-2xl font-bold tabular-nums hud-glow ${color}`}>{value ?? '—'}</p>
      {sub && <p className="font-mono text-[10px] text-slate-600 mt-0.5 uppercase">// {sub}</p>}
    </div>
  )
}
