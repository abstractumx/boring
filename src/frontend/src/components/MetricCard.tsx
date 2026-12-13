interface Props { label: string; value: string | number; sub?: string; color?: string }
export function MetricCard({ label, value, sub, color = 'text-slate-50' }: Props) {
  return (
    <div className="hud-panel px-3.5 py-3">
      <p className="hud-title text-2xs text-slate-400 mb-1">{label}</p>
      <p className={`font-mono text-2xl font-semibold tabular-nums ${color}`}>{value ?? '—'}</p>
      {sub && <p className="text-2xs text-slate-500 mt-1">{sub}</p>}
    </div>
  )
}
