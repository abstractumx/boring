import { useEffect, useMemo, useRef, useState } from 'react'
import { Play, Radio, Route, Link2, MessageSquare, Gauge } from 'lucide-react'
import type { Agent, Family, Flows, FlowEvent, Roster, TeamId } from './types'
import { FAMILY_COLOR, FAMILY_LABEL, TEAM_COLOR, fmtTime } from './types'

// ── Geometry ────────────────────────────────────────────────────────────────
type V3 = [number, number, number]
const DEG = Math.PI / 180

// Team "continents": DAO on the near hemisphere, the PizzaForge kitchen on the far side,
// so every DAO ↔ kitchen message visibly travels across the globe.
const TEAM_SITE: Record<TeamId, { lat: number; lon: number; spread: number }> = {
  founder: { lat: 46, lon: -20, spread: 0 },
  council: { lat: 20, lon: 12, spread: 24 },
  ops: { lat: -14, lon: -62, spread: 22 },
  security: { lat: -34, lon: 46, spread: 20 },
  economist: { lat: 14, lon: -118, spread: 13 },
  kitchen: { lat: 4, lon: 168, spread: 26 },
}

function toV(lat: number, lon: number): V3 {
  return [Math.cos(lat * DEG) * Math.sin(lon * DEG), Math.sin(lat * DEG), Math.cos(lat * DEG) * Math.cos(lon * DEG)]
}
function norm(v: V3): V3 { const l = Math.hypot(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l] }
function slerp(a: V3, b: V3, t: number): V3 {
  const d = Math.min(1, Math.max(-1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))
  const w = Math.acos(d)
  if (w < 1e-4) return a
  const s = Math.sin(w), k1 = Math.sin((1 - t) * w) / s, k2 = Math.sin(t * w) / s
  return [a[0] * k1 + b[0] * k2, a[1] * k1 + b[1] * k2, a[2] * k1 + b[2] * k2]
}

function layout(agents: Agent[]): Record<string, V3> {
  const out: Record<string, V3> = {}
  const byTeam: Record<string, Agent[]> = {}
  agents.forEach(a => (byTeam[a.team] ||= []).push(a))
  Object.entries(byTeam).forEach(([team, list]) => {
    const site = TEAM_SITE[team as TeamId]
    list.forEach((a, i) => {
      // golden-angle spiral inside the team's cap
      const r = site.spread * Math.sqrt((i + 0.5) / list.length)
      const th = i * 2.39996
      out[a.id] = norm(toV(site.lat + r * Math.sin(th), site.lon + (r * Math.cos(th)) / Math.max(0.35, Math.cos(site.lat * DEG))))
    })
  })
  return out
}

// ── Simulated golden path (PROJECT_PLAN_BETA §3.1) ─────────────────────────
const GOLDEN: [string, string[], string, Family, string][] = [
  ['founder', ['orchestrator'], 'FEATURE_REQUEST', 'chat', 'Feature request: repo, goal, budget, priority'],
  ['orchestrator', ['cfo', 'ciso', 'cro', 'legal'], 'GOVERNANCE_CHECK', 'governance', 'Rules gate: budget cap · repo allow-list · risk tier'],
  ['cfo', ['orchestrator'], 'GOVERNANCE_DECISION', 'governance', 'CFO: within per-bake cap'],
  ['ciso', ['orchestrator'], 'GOVERNANCE_DECISION', 'governance', 'CISO: repo allow-listed'],
  ['cro', ['orchestrator'], 'GOVERNANCE_DECISION', 'governance', 'CRO: risk tier 2, approve'],
  ['orchestrator', ['maestro'], 'PIZZA_REQUEST', 'pizza', 'Approved: budget attached → PizzaForge'],
  ['maestro', ['prep', 'crust', 'probe', 'clock'], 'CONSULT', 'task', 'Maestro consults specialists'],
  ['prep', ['maestro'], 'CONSULT_REPLY', 'task', 'Prep: token plan'],
  ['crust', ['maestro'], 'CONSULT_REPLY', 'task', 'Crust: quality bar 0.90'],
  ['maestro', ['cfo'], 'COST_ESTIMATE_REQUEST', 'governance', 'CFO gate before spawning devs'],
  ['cfo', ['maestro'], 'COST_APPROVAL', 'governance', 'Approved'],
  ['maestro', ['leonardo', 'donatello', 'raphael', 'michelangelo'], 'SLICE_ASSIGN', 'task', 'Slices → isolated worktrees'],
  ['leonardo', ['maestro'], 'SLICE_DONE', 'task', 'slice_0 baked'],
  ['raphael', ['maestro'], 'SLICE_DONE', 'task', 'slice_2 baked'],
  ['donatello', ['maestro'], 'SLICE_DONE', 'task', 'slice_1 baked'],
  ['michelangelo', ['maestro'], 'SLICE_DONE', 'task', 'slice_3 baked'],
  ['maestro', ['orchestrator'], 'PIZZA_STATUS', 'pizza', 'Merged · tests + lint + secret scan'],
  ['maestro', ['qa_verifier'], 'PIZZA_COMPLETED', 'pizza', 'Branch, cost, quality, AAR'],
  ['qa_verifier', ['legal'], 'LEGAL_REVIEW', 'legal', 'License check on new deps'],
  ['legal', ['qa_verifier'], 'LEGAL_CLEARANCE', 'legal', 'Cleared'],
  ['qa_verifier', ['founder'], 'PIZZA_VERIFIED', 'pizza', 'Ready to accept → delivered/'],
]

// ── Animation state (kept in refs, not React state) ────────────────────────
interface Arc { from: string; to: string; color: string; born: number; dur: number; lift: number }
interface Ripple { at: string; color: string; born: number }

type Mode = 'replay' | 'live' | 'golden'

export default function Globe({ roster, flows, onChat }: { roster: Roster | null; flows: Flows | null; onChat: (agent: string) => void }) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const wrapRef = useRef<HTMLDivElement>(null)
  const agents = roster?.agents ?? []
  const pos = useMemo(() => layout(agents), [agents])
  const agentById = useMemo(() => Object.fromEntries(agents.map(a => [a.id, a])), [agents])

  const [mode, setMode] = useState<Mode>('replay')
  const [speed, setSpeed] = useState(1)
  const [showLinks, setShowLinks] = useState(true)
  const [famOff, setFamOff] = useState<Set<Family>>(new Set())
  const [selected, setSelected] = useState<string | null>(null)
  const [hover, setHover] = useState<{ id: string; x: number; y: number } | null>(null)
  const [ticker, setTicker] = useState<(FlowEvent & { sim?: boolean })[]>([])

  const s = useRef({
    rotY: 0.35, tilt: -0.32, vel: 0, dragging: false, lastX: 0, lastY: 0, targetRotY: null as number | null,
    arcs: [] as Arc[], ripples: [] as Ripple[], traffic: {} as Record<string, number>,
    proj: {} as Record<string, { x: number; y: number; z: number }>,
    w: 0, h: 0, R: 0,
  })
  const live = useRef({ mode, speed, showLinks, famOff, selected, pos, flows })
  live.current = { mode, speed, showLinks, famOff, selected, pos, flows }

  const reduced = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

  // spawn arcs for one event
  function emit(ev: FlowEvent, sim = false) {
    const st = s.current
    if (live.current.famOff.has(ev.family)) return
    const now = performance.now()
    ev.to.slice(0, 40).forEach((t, i) => {
      if (!live.current.pos[ev.from] || !live.current.pos[t]) return
      st.arcs.push({ from: ev.from, to: t, color: FAMILY_COLOR[ev.family] ?? FAMILY_COLOR.other,
        born: now + i * 70, dur: 1500 / Math.sqrt(live.current.speed), lift: 0 })
      st.traffic[ev.from] = (st.traffic[ev.from] ?? 0) + 1
      st.traffic[t] = (st.traffic[t] ?? 0) + 1
    })
    setTicker(tk => [{ ...ev, sim }, ...tk].slice(0, 7))
  }

  // ── Event schedulers per mode ──
  useEffect(() => {
    let timer: number | undefined
    let i = 0
    const st = s.current
    st.arcs = []; st.ripples = []
    if (mode === 'replay') {
      const evs = (flows?.events ?? []).filter(e => e.to.length)
      if (!evs.length) return
      const tick = () => { emit(evs[i % evs.length]); i++; timer = window.setTimeout(tick, 900 / speed) }
      tick()
    } else if (mode === 'golden') {
      const tick = () => {
        const [from, to, type, family, body] = GOLDEN[i % GOLDEN.length]
        emit({ id: `sim-${i}`, ts: new Date().toISOString(), from, to, type, family, body }, true)
        i++
        timer = window.setTimeout(tick, (i % GOLDEN.length === 0 ? 2600 : 1050) / speed)
      }
      tick()
    }
    return () => window.clearTimeout(timer)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, speed, flows === null, agents.length])

  // live mode: emit only events that arrive after we started watching
  const seen = useRef<Set<string> | null>(null)
  useEffect(() => {
    if (!flows) return
    if (seen.current === null || mode !== 'live') {
      seen.current = new Set(flows.events.map(e => e.id))
      return
    }
    flows.events.forEach(e => { if (!seen.current!.has(e.id)) { seen.current!.add(e.id); emit(e) } })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [flows, mode])

  // bring the selected agent to the front
  useEffect(() => {
    if (!selected || !pos[selected]) return
    const [x, , z] = pos[selected]
    s.current.targetRotY = -Math.atan2(x, z)
  }, [selected, pos])

  // ── Render loop ──
  useEffect(() => {
    const canvas = canvasRef.current!, wrap = wrapRef.current!
    const ctx = canvas.getContext('2d')!
    const st = s.current
    const ro = new ResizeObserver(() => {
      const r = wrap.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1)
      canvas.width = r.width * dpr; canvas.height = r.height * dpr
      canvas.style.width = `${r.width}px`; canvas.style.height = `${r.height}px`
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      st.w = r.width; st.h = r.height; st.R = Math.min(r.width, r.height) * 0.36
    })
    ro.observe(wrap)

    const D = 3.4
    function project(v: V3, lift = 1) {
      const cy = Math.cos(st.rotY), sy = Math.sin(st.rotY), cx = Math.cos(st.tilt), sx = Math.sin(st.tilt)
      let x = v[0] * cy + v[2] * sy, z = -v[0] * sy + v[2] * cy, y = v[1]
      const y2 = y * cx - z * sx; z = y * sx + z * cx; y = y2
      x *= lift; y *= lift; z *= lift
      const p = D / (D - z)
      return { x: st.w / 2 + x * st.R * p, y: st.h / 2 - y * st.R * p, z }
    }

    let raf = 0, last = performance.now()
    const frame = (now: number) => {
      const dt = Math.min(50, now - last); last = now
      const { selected, showLinks, pos, flows } = live.current
      if (!st.dragging) {
        if (st.targetRotY !== null) {
          let d = st.targetRotY - st.rotY
          d = Math.atan2(Math.sin(d), Math.cos(d))
          st.rotY += d * 0.06
          if (Math.abs(d) < 0.002) st.targetRotY = null
        } else {
          st.rotY += st.vel + (reduced ? 0 : 0.00006 * dt)
          st.vel *= 0.95
        }
      }
      const { w, h, R } = st
      ctx.clearRect(0, 0, w, h)
      if (!R) { raf = requestAnimationFrame(frame); return }
      const cx = w / 2, cy = h / 2

      // atmosphere + body
      const glow = ctx.createRadialGradient(cx, cy, R * 0.9, cx, cy, R * 1.35)
      glow.addColorStop(0, 'rgba(56,225,255,0.18)'); glow.addColorStop(1, 'rgba(56,225,255,0)')
      ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(cx, cy, R * 1.35, 0, Math.PI * 2); ctx.fill()
      const body = ctx.createRadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.1, cx, cy, R * 1.05)
      body.addColorStop(0, 'rgba(19,48,66,0.95)'); body.addColorStop(0.7, 'rgba(8,20,30,0.95)'); body.addColorStop(1, 'rgba(5,8,13,0.98)')
      ctx.fillStyle = body; ctx.beginPath(); ctx.arc(cx, cy, (R * D) / Math.sqrt(D * D - 1), 0, Math.PI * 2); ctx.fill()

      // graticule (dots, depth-faded)
      for (let lat = -75; lat <= 75; lat += 15) {
        for (let lon = 0; lon < 360; lon += 4) {
          const p = project(toV(lat, lon))
          if (p.z < -0.05) continue
          ctx.fillStyle = `rgba(56,225,255,${0.06 + 0.2 * p.z})`
          ctx.fillRect(p.x, p.y, 1.1, 1.1)
        }
      }
      for (let lon = 0; lon < 360; lon += 20) {
        for (let lat = -84; lat <= 84; lat += 3) {
          const p = project(toV(lat, lon))
          if (p.z < -0.05) continue
          ctx.fillStyle = `rgba(56,225,255,${0.04 + 0.14 * p.z})`
          ctx.fillRect(p.x, p.y, 1, 1)
        }
      }

      // team continents: soft halos
      ;(Object.keys(TEAM_SITE) as TeamId[]).forEach(team => {
        const site = TEAM_SITE[team]
        const p = project(toV(site.lat, site.lon))
        if (p.z < -0.2) return
        const rad = (site.spread + 10) * DEG * R * (0.6 + 0.4 * p.z)
        const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, rad)
        g.addColorStop(0, hexA(TEAM_COLOR[team], 0.16 * (0.4 + p.z))); g.addColorStop(1, hexA(TEAM_COLOR[team], 0))
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, rad, 0, Math.PI * 2); ctx.fill()
      })

      // persistent link web (aggregate edges)
      if (showLinks && flows) {
        flows.edges.forEach(e => {
          const a = pos[e.from], b = pos[e.to]
          if (!a || !b) return
          const touches = !selected || e.from === selected || e.to === selected
          const fam = Object.entries(e.families).sort((x, y) => y[1] - x[1])[0]?.[0] as Family
          drawArc(a, b, 1, hexA(FAMILY_COLOR[fam] ?? '#8aa4b8', touches ? Math.min(0.35, 0.08 + e.count * 0.03) : 0.03), touches && selected ? 1.4 : 0.8)
        })
      }

      // flying messages
      st.arcs = st.arcs.filter(arc => {
        const t = (now - arc.born) / arc.dur
        if (t < 0) return true
        const a = pos[arc.from], b = pos[arc.to]
        if (!a || !b) return false
        const dim = selected && arc.from !== selected && arc.to !== selected
        const head = Math.min(1, t), tail = Math.max(0, t - 0.35)
        if (t <= 1.35) drawArc(a, b, 1, hexA(arc.color, dim ? 0.12 : 0.9), dim ? 1 : 2, tail, head, true)
        if (t <= 1) {
          const hp = arcPoint(a, b, head)
          if (hp.z > -0.1 || !dim) {
            ctx.shadowColor = arc.color; ctx.shadowBlur = 12
            ctx.fillStyle = dim ? hexA(arc.color, 0.3) : '#ffffff'
            ctx.beginPath(); ctx.arc(hp.x, hp.y, 2.6, 0, Math.PI * 2); ctx.fill()
            ctx.shadowBlur = 0
          }
        } else if (!(arc as any).rippled) {
          (arc as any).rippled = true
          st.ripples.push({ at: arc.to, color: arc.color, born: now })
        }
        return t <= 1.35
      })

      // arrival ripples
      st.ripples = st.ripples.filter(r => {
        const t = (now - r.born) / 700
        const p = st.proj[r.at]
        if (!p || t > 1) return t <= 1
        ctx.strokeStyle = hexA(r.color, (1 - t) * (p.z > 0 ? 0.9 : 0.25))
        ctx.lineWidth = 1.5
        ctx.beginPath(); ctx.arc(p.x, p.y, 4 + t * 16, 0, Math.PI * 2); ctx.stroke()
        return true
      })

      // nodes (back to front)
      const nodes = Object.entries(pos).map(([id, v]) => ({ id, ...project(v) }))
      nodes.sort((a, b) => a.z - b.z)
      st.proj = Object.fromEntries(nodes.map(n => [n.id, n]))
      nodes.forEach(n => {
        const ag = agentById[n.id]
        if (!ag) return
        const col = TEAM_COLOR[ag.team]
        const front = n.z > 0
        const isSel = n.id === selected
        const heat = Math.min(6, Math.log2(1 + (st.traffic[n.id] ?? 0)))
        const r = (ag.team === 'founder' ? 6 : ag.id === 'orchestrator' || ag.id === 'maestro' ? 5 : 3.4) + heat * 0.5
        const alpha = front ? 0.55 + 0.45 * n.z : 0.18
        if (isSel) {
          ctx.strokeStyle = col; ctx.lineWidth = 1.2
          ctx.beginPath(); ctx.arc(n.x, n.y, r + 7 + Math.sin(now / 250) * 1.5, 0, Math.PI * 2); ctx.stroke()
        }
        ctx.shadowColor = col; ctx.shadowBlur = front ? 10 : 0
        ctx.fillStyle = hexA(col, alpha)
        ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, Math.PI * 2); ctx.fill()
        ctx.shadowBlur = 0
        if (ag.veto && front) {
          ctx.strokeStyle = hexA('#ff3b3b', alpha); ctx.lineWidth = 1
          ctx.beginPath(); ctx.arc(n.x, n.y, r + 2.5, 0, Math.PI * 2); ctx.stroke()
        }
        if (front && (n.z > 0.35 || isSel)) {
          ctx.font = `${isSel ? 600 : 500} ${isSel ? 12 : 10}px "JetBrains Mono", monospace`
          ctx.fillStyle = `rgba(227,238,245,${isSel ? 1 : 0.35 + 0.6 * n.z})`
          ctx.fillText(ag.name, n.x + r + 4, n.y + 3)
        }
      })

      raf = requestAnimationFrame(frame)

      function arcPoint(a: V3, b: V3, t: number) {
        const ang = Math.acos(Math.min(1, Math.max(-1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])))
        const lift = 1 + (0.06 + 0.32 * (ang / Math.PI)) * Math.sin(Math.PI * t)
        return project(slerp(a, b, t), lift)
      }
      function drawArc(a: V3, b: V3, _l: number, color: string, width: number, t0 = 0, t1 = 1, fadeTail = false) {
        const steps = 28
        let prev = arcPoint(a, b, t0)
        for (let k = 1; k <= steps; k++) {
          const t = t0 + ((t1 - t0) * k) / steps
          const p = arcPoint(a, b, t)
          const depth = Math.max(0.15, Math.min(1, 0.55 + (p.z + prev.z) / 2))
          const tailFade = fadeTail ? k / steps : 1
          ctx.strokeStyle = color.replace(/[\d.]+\)$/, m => `${parseFloat(m) * depth * tailFade})`)
          ctx.lineWidth = width
          ctx.beginPath(); ctx.moveTo(prev.x, prev.y); ctx.lineTo(p.x, p.y); ctx.stroke()
          prev = p
        }
      }
    }
    raf = requestAnimationFrame(frame)
    return () => { cancelAnimationFrame(raf); ro.disconnect() }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [agentById])

  // ── Pointer: drag to spin, hover/click nodes ──
  function nodeAt(x: number, y: number) {
    let best: string | null = null, bd = 14
    Object.entries(s.current.proj).forEach(([id, p]) => {
      if (p.z < 0) return
      const d = Math.hypot(p.x - x, p.y - y)
      if (d < bd) { bd = d; best = id }
    })
    return best
  }
  function local(e: React.PointerEvent) {
    const r = canvasRef.current!.getBoundingClientRect()
    return { x: e.clientX - r.left, y: e.clientY - r.top }
  }
  const downAt = useRef({ x: 0, y: 0 })

  const sel = selected ? agentById[selected] : null
  const selStats = useMemo(() => {
    if (!selected || !flows) return null
    const out = flows.edges.filter(e => e.from === selected).reduce((n, e) => n + e.count, 0)
    const inn = flows.edges.filter(e => e.to === selected).reduce((n, e) => n + e.count, 0)
    const peers = new Set(flows.edges.flatMap(e => e.from === selected ? [e.to] : e.to === selected ? [e.from] : []))
    return { out, inn, peers: peers.size }
  }, [selected, flows])

  return (
    <div className="relative flex-1 overflow-hidden hud-grid">
      <div ref={wrapRef} className="absolute inset-0">
        <canvas
          ref={canvasRef}
          className={`block ${hover ? 'cursor-pointer' : 'cursor-grab active:cursor-grabbing'}`}
          role="img"
          aria-label="Globe of agents; arcs show messages flowing between teams"
          onPointerDown={e => {
            const p = local(e); downAt.current = p
            s.current.dragging = true; s.current.lastX = p.x; s.current.lastY = p.y; s.current.targetRotY = null
            ;(e.target as Element).setPointerCapture(e.pointerId)
          }}
          onPointerMove={e => {
            const p = local(e), st = s.current
            if (st.dragging) {
              const dx = p.x - st.lastX, dy = p.y - st.lastY
              st.rotY += dx * 0.006; st.vel = dx * 0.0006
              st.tilt = Math.max(-1.1, Math.min(1.1, st.tilt + dy * 0.004))
              st.lastX = p.x; st.lastY = p.y
            }
            const id = nodeAt(p.x, p.y)
            setHover(id ? { id, x: p.x, y: p.y } : null)
          }}
          onPointerUp={e => {
            const p = local(e)
            s.current.dragging = false
            if (Math.hypot(p.x - downAt.current.x, p.y - downAt.current.y) < 4) setSelected(nodeAt(p.x, p.y))
          }}
          onPointerLeave={() => { s.current.dragging = false; setHover(null) }}
        />
      </div>

      {/* hover tooltip */}
      {hover && agentById[hover.id] && (
        <div className="absolute pointer-events-none hud-panel px-2 py-1.5 text-[11px] z-10" style={{ left: hover.x + 14, top: hover.y + 10 }}>
          <div className="font-semibold text-slate-100">{agentById[hover.id].name}</div>
          <div className="text-slate-400">{agentById[hover.id].title}</div>
          <div className="font-mono text-[9px]" style={{ color: TEAM_COLOR[agentById[hover.id].team] }}>{roster?.teams[agentById[hover.id].team]?.label}</div>
        </div>
      )}

      {/* controls */}
      <div className="absolute top-3 left-3 flex flex-col gap-2 z-10">
        <div className="hud-panel flex p-1 gap-1">
          {([['replay', 'Replay bus', Play], ['live', 'Live', Radio], ['golden', 'Golden path', Route]] as const).map(([m, label, Icon]) => (
            <button key={m} onClick={() => setMode(m)}
              className={`flex items-center gap-1.5 px-2.5 py-1 text-[11px] font-mono uppercase tracking-wider transition-colors ${mode === m ? 'bg-indigo-500/20 text-indigo-300' : 'text-slate-500 hover:text-slate-200'}`}>
              <Icon size={12} />{label}
            </button>
          ))}
        </div>
        <div className="hud-panel flex items-center gap-3 px-2.5 py-1.5 text-[11px] text-slate-400">
          <Gauge size={12} />
          {[0.5, 1, 2, 4].map(x => (
            <button key={x} onClick={() => setSpeed(x)} className={`font-mono ${speed === x ? 'text-indigo-300' : 'hover:text-slate-200'}`}>{x}×</button>
          ))}
          <span className="w-px h-3 bg-slate-700" />
          <button onClick={() => setShowLinks(v => !v)} className={`flex items-center gap-1 ${showLinks ? 'text-indigo-300' : ''}`}><Link2 size={12} />web</button>
        </div>
        {mode === 'golden' && (
          <div className="hud-panel px-2.5 py-1.5 text-[10px] text-hazard max-w-[230px] leading-snug">
            Simulation of the Beta-1 golden path (PROJECT_PLAN_BETA §3.1). It isn't live traffic.
          </div>
        )}
        {mode === 'replay' && !flows?.events.length && (
          <div className="hud-panel px-2.5 py-1.5 text-[10px] text-slate-500 max-w-[230px]">The bus is empty. Try Golden path.</div>
        )}
      </div>

      {/* legends */}
      <div className="absolute bottom-3 left-3 hud-panel p-2.5 z-10 text-[10px] space-y-2 max-w-[260px]">
        <div className="font-mono uppercase tracking-wider text-slate-500">Message families: click to mute</div>
        <div className="flex flex-wrap gap-x-2.5 gap-y-1">
          {(Object.keys(FAMILY_COLOR) as Family[]).map(f => (
            <button key={f} onClick={() => setFamOff(prev => { const n = new Set(prev); n.has(f) ? n.delete(f) : n.add(f); return n })}
              className={`flex items-center gap-1 ${famOff.has(f) ? 'opacity-30 line-through' : ''}`}>
              <span className="inline-block w-2 h-2 rounded-full" style={{ background: FAMILY_COLOR[f], boxShadow: `0 0 6px ${FAMILY_COLOR[f]}` }} />
              <span className="text-slate-300">{FAMILY_LABEL[f]}</span>
            </button>
          ))}
        </div>
        <div className="font-mono uppercase tracking-wider text-slate-500 pt-1">Teams</div>
        <div className="flex flex-wrap gap-x-2.5 gap-y-1">
          {roster && (Object.keys(roster.teams) as TeamId[]).map(t => (
            <span key={t} className="flex items-center gap-1 text-slate-300">
              <span className="inline-block w-2 h-2" style={{ background: TEAM_COLOR[t] }} />{roster.teams[t].label}
            </span>
          ))}
          <span className="flex items-center gap-1 text-slate-300"><span className="inline-block w-2.5 h-2.5 rounded-full border border-alert" />veto</span>
        </div>
      </div>

      {/* ticker */}
      <div className="absolute top-3 right-3 w-[300px] max-w-[45%] hud-panel p-2.5 z-10">
        <div className="font-mono text-[10px] uppercase tracking-wider text-slate-500 mb-1.5 flex items-center gap-1.5">
          <span className={`inline-block w-1.5 h-1.5 rounded-full ${mode === 'live' ? 'bg-emerald-400 animate-pulse' : mode === 'golden' ? 'bg-hazard' : 'bg-indigo-400'}`} />
          {mode === 'live' ? 'Live traffic' : mode === 'golden' ? 'Simulated flow' : 'Bus replay'}
        </div>
        <div className="space-y-1.5">
          {ticker.length === 0 && <div className="text-[11px] text-slate-600">{mode === 'live' ? 'Waiting for new messages…' : '—'}</div>}
          {ticker.map((t, i) => (
            <div key={`${t.id}-${i}`} className="text-[11px] leading-tight" style={{ opacity: 1 - i * 0.12 }}>
              <div className="flex items-center gap-1.5">
                <span className="inline-block w-1.5 h-1.5 rounded-full shrink-0" style={{ background: FAMILY_COLOR[t.family] }} />
                <span className="font-mono text-[10px] truncate" style={{ color: FAMILY_COLOR[t.family] }}>{t.type}</span>
                {!t.sim && <span className="ml-auto text-[9px] text-slate-600 font-mono shrink-0">{fmtTime(t.ts)}</span>}
              </div>
              <div className="text-slate-300 truncate">{agentById[t.from]?.name ?? t.from} → {t.to.length > 3 ? `${t.to.length} agents` : t.to.map(x => agentById[x]?.name ?? x).join(', ')}</div>
              {t.body && <div className="text-slate-500 truncate">{t.body}</div>}
            </div>
          ))}
        </div>
      </div>

      {/* selected agent card */}
      {sel && (
        <div className="absolute bottom-3 right-3 w-[260px] hud-panel p-3 z-10">
          <div className="flex items-center gap-2">
            <span className="inline-block w-2.5 h-2.5 rounded-full" style={{ background: TEAM_COLOR[sel.team], boxShadow: `0 0 8px ${TEAM_COLOR[sel.team]}` }} />
            <span className="hud-title text-sm text-slate-100">{sel.name}</span>
            <button onClick={() => setSelected(null)} className="ml-auto text-slate-500 hover:text-slate-200 text-xs">esc</button>
          </div>
          <div className="text-[11px] text-slate-400 mt-0.5">{sel.title}{sel.veto ? ` · ${sel.veto} veto` : ''}</div>
          <div className="text-[10px] font-mono mt-0.5" style={{ color: TEAM_COLOR[sel.team] }}>{roster?.teams[sel.team]?.label} · {sel.side === 'forge' ? 'PizzaForge' : 'BoringDAO'}</div>
          {selStats && (
            <div className="grid grid-cols-3 gap-2 mt-2.5 text-center">
              {[['sent', selStats.out], ['received', selStats.inn], ['peers', selStats.peers]].map(([k, v]) => (
                <div key={k as string} className="bg-slate-900/70 border border-slate-800 py-1">
                  <div className="text-sm text-slate-100 font-mono">{v}</div>
                  <div className="text-[9px] uppercase tracking-wider text-slate-500">{k}</div>
                </div>
              ))}
            </div>
          )}
          <button disabled={!sel.chat} onClick={() => onChat(sel.id)}
            className="mt-2.5 w-full flex items-center justify-center gap-1.5 text-[11px] py-1.5 bg-indigo-600/80 hover:bg-indigo-500 disabled:bg-slate-800 disabled:text-slate-500 text-white transition-colors">
            <MessageSquare size={12} />{sel.chat ? `Open channel to ${sel.name}` : 'No prompt: chat not routable'}
          </button>
        </div>
      )}
    </div>
  )
}

function hexA(hex: string, a: number) {
  const n = parseInt(hex.slice(1), 16)
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${Math.max(0, Math.min(1, a)).toFixed(3)})`
}
