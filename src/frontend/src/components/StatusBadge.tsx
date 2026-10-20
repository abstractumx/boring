const MAP: Record<string, string> = {
  active: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30',
  baking: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30',
  consulting: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
  done: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
  preheating: 'bg-slate-500/20 text-slate-300 border-slate-500/30',
  burnt: 'bg-red-500/20 text-red-300 border-red-500/30',
  idle: 'bg-slate-500/20 text-slate-400 border-slate-600/30',
  healthy: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
  degraded: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
  critical: 'bg-red-500/20 text-red-300 border-red-500/30',
}
export function StatusBadge({ status }: { status: string }) {
  const cls = MAP[status?.toLowerCase()] ?? 'bg-slate-700 text-slate-300'
  return <span className={`font-mono uppercase tracking-wider text-[10px] font-medium px-1.5 py-0.5 border ${cls}`}>{status}</span>
}
