export function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <h3 className="hud-title flex items-center gap-2 text-[11px] text-indigo-400 mb-2">
      <span className="inline-block w-1 h-3 bg-indigo-400 shadow-[0_0_6px_#38e1ff]" />
      <span>{children}</span>
      <span className="flex-1 h-px bg-gradient-to-r from-indigo-400/40 to-transparent" />
    </h3>
  )
}
