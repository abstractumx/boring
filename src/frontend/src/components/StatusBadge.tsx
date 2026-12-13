const MAP: Record<string, string> = {
  active: 'bg-indigo-400/15 text-indigo-300 border-indigo-400/40',
  baking: 'bg-indigo-400/15 text-indigo-300 border-indigo-400/40',
  consulting: 'bg-yellow-400/15 text-yellow-300 border-yellow-400/40',
  done: 'bg-emerald-400/15 text-emerald-300 border-emerald-400/40',
  preheating: 'bg-slate-500/15 text-slate-200 border-slate-500/40',
  burnt: 'bg-red-500/15 text-red-300 border-red-500/40',
  idle: 'bg-slate-800 text-slate-300 border-slate-700',
  healthy: 'bg-emerald-400/15 text-emerald-300 border-emerald-400/40',
  degraded: 'bg-yellow-400/15 text-yellow-300 border-yellow-400/40',
  critical: 'bg-red-500/15 text-red-300 border-red-500/40',
}
export function StatusBadge({ status }: { status: string }) {
  const cls = MAP[status?.toLowerCase()] ?? 'bg-slate-800 text-slate-200 border-slate-700'
  return <span className={`hud-title text-2xs px-1.5 py-px border ${cls}`}>{status}</span>
}
