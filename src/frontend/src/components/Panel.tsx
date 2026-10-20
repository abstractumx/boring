export function Panel({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return <div className={`hud-panel p-3 ${className}`}>{children}</div>
}
