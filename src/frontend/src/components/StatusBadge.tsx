import { Status, type Tone } from '../ui/kit'

const TONE: Record<string, Tone> = {
  active: 'brass', baking: 'brass', busy: 'brass', consulting: 'warn', degraded: 'warn',
  done: 'good', healthy: 'good', delivered: 'good', burnt: 'bad', critical: 'bad', failed: 'bad',
  preheating: 'idle', idle: 'idle',
}
export function StatusBadge({ status }: { status: string }) {
  const s = status ?? ''
  return <Status tone={TONE[s.toLowerCase()] ?? 'idle'}><span className="capitalize">{s.toLowerCase().replace(/_/g, ' ') || 'unknown'}</span></Status>
}
