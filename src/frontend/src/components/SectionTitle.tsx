export function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <h3 className="hud-title flex items-center gap-2 text-xs text-indigo-300 mb-2.5">
      <span className="inline-block w-[3px] h-3.5 bg-indigo-400" />
      <span>{children}</span>
      <span className="flex-1 h-px bg-slate-700" />
    </h3>
  )
}
