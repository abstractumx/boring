import type { KeyboardEvent } from 'react'
import type { Member } from './types'

// Geometry on Fibonacci radii: hub and seats 21, inner ring 55, table 89, seats on 144. The box is 377 wide,
// close to its size on screen, so 12px type stays 12px.
const C = 188.5, R = 144, SEAT = 21, HUB = 21
const rad = (d: number) => (d * Math.PI) / 180
const at = (deg: number, r = R) => ({ x: C + r * Math.cos(rad(deg)), y: C + r * Math.sin(rad(deg)) })
// The Founder sits at six o'clock; the eight seats take the other positions, 40° apart, clockwise.
const seatAngle = (i: number) => 90 + 40 * (i + 1)

const BRASS = 'rgb(var(--brass))'
const label = { fontFamily: 'var(--font-sans)', fontWeight: 600, fontStretch: '87%', letterSpacing: '0.09em' } as const
const small = { fontFamily: 'var(--font-sans)', fontSize: 12 } as const
// Text that sits over a line gets a halo in the colour behind it.
const halo = (surface: string) => ({ paintOrder: 'stroke', stroke: `rgb(var(--${surface}))`, strokeWidth: 5, strokeLinejoin: 'round' }) as const
const marching = { animation: 'aurea-orbit 1.6s linear infinite' } as const

const onKey = (fn: () => void) => (e: KeyboardEvent) => {
  if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn() }
}

export default function Diagram({ seats, orchestrator, selected, onSelect, onOrchestrator }: {
  seats: Member[]; orchestrator: Member; selected: string | null
  onSelect: (id: string | null) => void; onOrchestrator: () => void
}) {
  const founder = at(90)
  return (
    <svg viewBox="0 0 377 377" className="w-full h-full" role="group"
      aria-label="Round table: the Founder, the Orchestrator DAO at the centre and eight C-level seats">
      <circle cx={C} cy={C} r={R} fill="none" stroke="rgb(var(--line))" strokeDasharray="2 6" />
      <circle cx={C} cy={C} r={89} fill="rgb(var(--surface-2))" stroke="rgb(var(--line-strong))" />
      <circle cx={C} cy={C} r={55} fill="none" stroke="rgb(var(--line))" />

      {/* the Founder's line to the Orchestrator DAO */}
      <line x1={C} y1={C + HUB} x2={founder.x} y2={founder.y - SEAT} stroke={BRASS} strokeWidth={1.5} />

      {/* the Orchestrator DAO's line to each seat: marching dashes while a reply is owed */}
      {seats.map((m, i) => {
        const a = seatAngle(i), p1 = at(a, HUB), p2 = at(a, R - SEAT)
        const on = selected === m.id, waiting = m.awaiting > 0
        return (
          <line key={m.id} x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y}
            stroke={on || waiting ? BRASS : 'rgb(var(--line-strong))'} strokeWidth={on ? 1.5 : 1}
            strokeDasharray={waiting && !on ? '4 9' : undefined} style={waiting && !on ? marching : undefined} />
        )
      })}

      {/* hub */}
      <g role="button" tabIndex={0} aria-label="Orchestrator DAO: open the direct line" className="group cursor-pointer outline-none"
        onClick={onOrchestrator} onKeyDown={onKey(onOrchestrator)}>
        <circle cx={C} cy={C} r={HUB + 5} fill="none" stroke="rgb(var(--brass-hi))" className="opacity-0 group-focus-visible:opacity-100" />
        <circle cx={C} cy={C} r={HUB} fill="rgb(var(--surface))" stroke={BRASS} strokeWidth={1.5} />
        <circle cx={C} cy={C} r={8} fill="none" stroke={BRASS} strokeWidth={1.2} />
        <circle cx={C} cy={C} r={3} fill={BRASS} />
        <text x={C} y={C + HUB + 18} textAnchor="middle" fill="rgb(var(--ink))" style={{ ...label, ...halo('surface-2'), fontSize: 12 }}>ORCHESTRATOR DAO</text>
        <text x={C} y={C + HUB + 34} textAnchor="middle" fill="rgb(var(--ink-2))" style={{ ...small, ...halo('surface-2') }}>
          {orchestrator.awaiting ? `${orchestrator.awaiting} waiting on it` : 'carries every message'}
        </text>
      </g>

      {/* seats */}
      {seats.map((m, i) => {
        const p = at(seatAngle(i))
        const on = selected === m.id, waiting = m.awaiting > 0
        const toggle = () => onSelect(on ? null : m.id)
        return (
          <g key={m.id} transform={`translate(${p.x},${p.y})`} role="button" tabIndex={0} aria-pressed={on}
            aria-label={`${m.name}, ${m.title}${m.veto ? `, ${m.veto} veto` : ''}. ${waiting ? 'A reply is owed.' : `${m.said} said at the table.`}`}
            className="group cursor-pointer outline-none" onClick={toggle} onKeyDown={onKey(toggle)}>
            <circle r={SEAT + 4} fill="none" stroke="rgb(var(--brass-hi))" className="opacity-0 group-focus-visible:opacity-100" />
            <circle r={SEAT} fill={on ? 'rgb(var(--surface-3))' : 'rgb(var(--surface))'}
              stroke={on || waiting ? BRASS : 'rgb(var(--line-strong))'} strokeWidth={on ? 2 : 1} />
            <text y={4} textAnchor="middle" fill="rgb(var(--ink))" style={{ ...label, fontSize: 12, letterSpacing: '0.04em' }}>{m.name.toUpperCase()}</text>
            {m.veto && (
              <path d="M0,-5L5,0L0,5L-5,0Z" transform={`translate(${SEAT * 0.707},${-SEAT * 0.707})`}
                fill={BRASS} stroke="rgb(var(--surface))" strokeWidth={2}><title>{m.veto} veto</title></path>
            )}
            <text y={SEAT + 16} textAnchor="middle" fill={waiting ? 'rgb(var(--ink))' : 'rgb(var(--ink-3))'} style={small}>
              {waiting ? 'reply owed' : m.said ? `${m.said} said` : 'silent'}
            </text>
          </g>
        )
      })}

      {/* the Founder */}
      <g transform={`translate(${founder.x},${founder.y})`}>
        <circle r={SEAT} fill={BRASS} />
        <text y={6.5} textAnchor="middle" fill="rgb(var(--canvas))" style={{ fontFamily: 'var(--font-sans)', fontWeight: 600, fontSize: 19 }}>φ</text>
        <text y={SEAT + 16} textAnchor="middle" fill="rgb(var(--ink))" style={{ ...label, fontSize: 12 }}>FOUNDER</text>
      </g>
    </svg>
  )
}
