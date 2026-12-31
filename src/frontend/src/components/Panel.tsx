export function Panel({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return <div className={`card p-phi-5 ${className}`}>{children}</div>
}
