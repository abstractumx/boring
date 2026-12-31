interface Props { label: string; value: string | number; sub?: string; color?: string }
// Figures stay in ink; `color` is accepted for older call sites and ignored on purpose.
export function MetricCard({ label, value, sub }: Props) {
  return (
    <div className="card px-phi-5 py-phi-4">
      <p className="eyebrow mb-phi-3">{label}</p>
      <p className="text-xl font-semibold tabular-nums tracking-tight text-ink">{value ?? '—'}</p>
      {sub && <p className="text-xs text-ink-3">{sub}</p>}
    </div>
  )
}
