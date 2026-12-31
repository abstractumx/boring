import { useEffect, useRef, useState } from 'react'
import { DIVIDE, EDGES, EDGE_KINDS, KITCHEN_RING, NODES, TABLE_RING, TEAMS, nodeById, type Flow, type V3, type WebNode } from './web'

// The Command Web drawn as one sphere, turned by hand. Canvas 2D with a hand-rolled perspective
// projection: about fifty nodes and a hundred lines do not need a 3D engine.
//   left of the brass ring   BoringDAO, around the Orchestrator DAO
//   right of it              PizzaForge, around the Orchestrator Forge
// A text alternative for every node and flow is in the side panel (WebSpherePage).

const CAM = 4.2                              // camera distance, in sphere radii
const HOME = { rotY: -0.44, rotX: 0.3 }
const TOKENS = ['canvas', 'surface', 'line', 'line-strong', 'ink', 'ink-2', 'ink-3', 'brass', 'brass-hi', 'warn']
const RANK: Record<string, number> = { core: 50, founder: 45, table: 30 }
const TAU = Math.PI * 2

interface Pt { x: number; y: number; z: number; k: number }
interface Props {
  focus: string | null; onFocus: (id: string | null) => void
  flow: Flow | null; step: number | null; rotate: boolean; view: number
}

const lerp = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
const len = (v: V3) => Math.hypot(v[0], v[1], v[2])
function slerp(a: V3, b: V3, t: number): V3 {
  const w = Math.acos(Math.min(1, Math.max(-1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])))
  if (w < 1e-4) return a
  const s = Math.sin(w), k1 = Math.sin((1 - t) * w) / s, k2 = Math.sin(t * w) / s
  return [a[0] * k1 + b[0] * k2, a[1] * k1 + b[1] * k2, a[2] * k1 + b[2] * k2]
}
// Lines between two points on the surface follow the sphere; every other line is a straight chord.
const onSurface = (p: V3) => Math.abs(len(p) - 1) < 0.02
const along = (a: V3, b: V3, t: number): V3 => (onSurface(a) && onSurface(b) ? slerp(a, b, t) : lerp(a, b, t))
const hexTriplet = (hex: string) => `${parseInt(hex.slice(1, 3), 16)} ${parseInt(hex.slice(3, 5), 16)} ${parseInt(hex.slice(5, 7), 16)}`

export default function WebSphere(props: Props) {
  const wrap = useRef<HTMLDivElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const live = useRef(props)
  live.current = props
  const s = useRef({
    ...HOME, w: 0, h: 0, hover: null as string | null,
    drag: null as { x: number; y: number; moved: number } | null,
    at: {} as Record<string, Pt & { r: number }>,
  })
  const [tip, setTip] = useState<{ node: WebNode; x: number; y: number } | null>(null)

  useEffect(() => { Object.assign(s.current, HOME) }, [props.view])

  useEffect(() => {
    const cv = canvas.current!, box = wrap.current!
    const ctx = cv.getContext('2d')!
    const st = s.current
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    const css = getComputedStyle(document.documentElement)
    const token = Object.fromEntries(TOKENS.map(t => [t, css.getPropertyValue(`--${t}`).trim()]))
    const paint = (c: string, a = 1) => `rgb(${c.startsWith('#') ? hexTriplet(c) : token[c]} / ${Math.max(0, Math.min(1, a)).toFixed(3)})`
    const fontFamily = css.getPropertyValue('--font-sans').trim()
    document.fonts?.load(`600 12px ${fontFamily}`)

    const fit = () => {
      const dpr = window.devicePixelRatio || 1
      st.w = box.clientWidth; st.h = box.clientHeight
      cv.width = Math.round(st.w * dpr); cv.height = Math.round(st.h * dpr)
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    const ro = new ResizeObserver(fit)
    ro.observe(box); fit()

    let raf = 0
    const draw = (now: number) => {
      const { focus, flow, step, rotate } = live.current
      if (rotate && !reduced && !st.drag && !st.hover && !focus && !flow) st.rotY += 0.0016
      const { w, h } = st
      const R = Math.min(w, h) * 0.39, cx = w / 2, cy = h / 2
      const cosY = Math.cos(st.rotY), sinY = Math.sin(st.rotY), cosX = Math.cos(st.rotX), sinX = Math.sin(st.rotX)
      const P = (p: V3): Pt => {
        const x = p[0] * cosY + p[2] * sinY, z1 = -p[0] * sinY + p[2] * cosY
        const y = p[1] * cosX - z1 * sinX, z = p[1] * sinX + z1 * cosX
        const k = CAM / (CAM - z)
        return { x: cx + R * x * k, y: cy - R * y * k, z, k }
      }
      const depth = (z: number) => 0.32 + 0.68 * (z + 1) / 2    // far side recedes
      ctx.clearRect(0, 0, w, h)
      ctx.lineCap = 'round'; ctx.lineJoin = 'round'

      // a closed curve in 3D, stroked segment by segment so the far side recedes
      const loop = (f: (t: number) => V3, color: string, alpha: number, width: number, n = 60) => {
        ctx.lineWidth = width; ctx.setLineDash([])
        let prev = P(f(0))
        for (let i = 1; i <= n; i++) {
          const cur = P(f((i / n) * TAU))
          ctx.strokeStyle = paint(color, alpha * depth((prev.z + cur.z) / 2))
          ctx.beginPath(); ctx.moveTo(prev.x, prev.y); ctx.lineTo(cur.x, cur.y); ctx.stroke()
          prev = cur
        }
      }
      const circleAt = (c: V3, r: number) => (t: number): V3 => [c[0], c[1] + r * Math.cos(t), c[2] + r * Math.sin(t)]

      // sphere: silhouette, graticule, the boundary between the two sides, the two rings
      ctx.strokeStyle = paint('line-strong'); ctx.lineWidth = 1; ctx.setLineDash([])
      ctx.beginPath(); ctx.arc(cx, cy, (R * CAM) / Math.sqrt(CAM * CAM - 1), 0, TAU); ctx.stroke()
      for (let i = 0; i < 6; i++) {
        const L = (i * Math.PI) / 6
        loop(t => [Math.sin(t) * Math.cos(L), Math.cos(t), Math.sin(t) * Math.sin(L)], 'line', 0.9, 1)
      }
      for (const lat of [-0.7, 0, 0.7]) loop(t => [Math.cos(lat) * Math.cos(t), Math.sin(lat), Math.cos(lat) * Math.sin(t)], 'line', 0.9, 1)
      loop(circleAt([DIVIDE, 0, 0], Math.sqrt(1 - DIVIDE * DIVIDE)), 'brass', 0.75, 1.3, 72)
      loop(circleAt(TABLE_RING.c, TABLE_RING.r), 'brass', 0.4, 1)
      loop(circleAt(KITCHEN_RING.c, KITCHEN_RING.r), 'brass', 0.4, 1)

      // what is highlighted: a flow, or one node and its neighbours
      const hot = new Set<string>()
      const segs: { a: string; b: string; i: number }[] = []
      if (flow) flow.steps.forEach((sp, i) => sp.from.forEach(a => sp.to.forEach(b => { segs.push({ a, b, i }); hot.add(a); hot.add(b) })))
      else if (focus) {
        hot.add(focus)
        EDGES.forEach(e => { if (e.from === focus) hot.add(e.to); if (e.to === focus) hot.add(e.from) })
      }
      const context = !!flow || !!focus

      const stroke = (a: V3, b: V3, n = 14) => {
        ctx.beginPath()
        for (let i = 0; i <= n; i++) { const p = P(along(a, b, i / n)); i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y) }
        ctx.stroke()
      }
      const arrow = (a: V3, b: V3, size: number) => {     // the head sits at the golden section of the line
        const p1 = P(along(a, b, 0.618)), p0 = P(along(a, b, 0.588))
        const ang = Math.atan2(p1.y - p0.y, p1.x - p0.x)
        ctx.beginPath()
        ctx.moveTo(p1.x + size * Math.cos(ang), p1.y + size * Math.sin(ang))
        ctx.lineTo(p1.x + size * Math.cos(ang + 2.5), p1.y + size * Math.sin(ang + 2.5))
        ctx.lineTo(p1.x + size * Math.cos(ang - 2.5), p1.y + size * Math.sin(ang - 2.5))
        ctx.closePath(); ctx.fill()
      }

      // structural lines
      for (const e of EDGES) {
        const a = nodeById[e.from].p, b = nodeById[e.to].p, kind = EDGE_KINDS[e.kind]
        const lit = !flow && !!focus && (e.from === focus || e.to === focus)
        const alpha = (context ? (lit ? 1 : 0.14) : 0.8) * depth(P(along(a, b, 0.5)).z)
        ctx.setLineDash(kind.dash ?? []); ctx.lineWidth = kind.width + (lit ? 0.6 : 0)
        ctx.strokeStyle = ctx.fillStyle = paint(kind.color, alpha)
        stroke(a, b)
        if (lit) arrow(a, b, 6)
      }

      // the selected flow: each step in order, the current one carrying a marker
      ctx.setLineDash([])
      const badged = new Set<number>()
      for (const g of segs) {
        const a = nodeById[g.a].p, b = nodeById[g.b].p
        const current = step == null || g.i === step
        const alpha = (current ? 1 : 0.3) * (0.5 + 0.5 * depth(P(along(a, b, 0.5)).z))
        ctx.lineWidth = current ? 2 : 1.2
        ctx.strokeStyle = ctx.fillStyle = paint('brass-hi', alpha)
        stroke(a, b); arrow(a, b, current ? 7 : 5)
        if (current && step != null && !reduced) {
          const m = P(along(a, b, (now / 1600) % 1))
          ctx.beginPath(); ctx.arc(m.x, m.y, 3, 0, TAU); ctx.fill()
        }
        if (!badged.has(g.i)) {
          badged.add(g.i)
          const m = P(along(a, b, 0.382))
          ctx.fillStyle = paint('brass', current ? 1 : 0.45)
          ctx.beginPath(); ctx.arc(m.x, m.y, 8, 0, TAU); ctx.fill()
          ctx.fillStyle = paint('canvas'); ctx.font = `700 10px ${fontFamily}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'
          ctx.fillText(String(g.i + 1), m.x, m.y + 0.5)
        }
      }

      // nodes, far to near
      const pts = NODES.map(n => ({ n, ...P(n.p) })).sort((a, b) => a.z - b.z)
      st.at = {}
      for (const { n, x, y, z, k } of pts) {
        const isHot = hot.has(n.id), dim = context && !isHot
        const alpha = dim ? 0.18 + 0.12 * depth(z) : depth(z)
        const r = (n.team === 'core' ? 9 : n.team === 'founder' ? 8 : n.team === 'table' ? 6.5 : n.lead ? 5 : 3.8) * k
        st.at[n.id] = { x, y, z, k, r }
        ctx.setLineDash([])
        if (n.id === focus || n.id === st.hover) {
          ctx.strokeStyle = paint('brass-hi'); ctx.lineWidth = 1.2
          ctx.beginPath(); ctx.arc(x, y, r + 4.5, 0, TAU); ctx.stroke()
        }
        const color = TEAMS[n.team].color
        ctx.beginPath(); ctx.arc(x, y, r, 0, TAU)
        if (n.team === 'core' || n.team === 'table') {
          ctx.fillStyle = paint('surface'); ctx.fill()
          ctx.strokeStyle = paint('brass', alpha); ctx.lineWidth = 1.5; ctx.stroke()
          if (n.team === 'core') { ctx.fillStyle = paint('brass', alpha); ctx.beginPath(); ctx.arc(x, y, r * 0.38, 0, TAU); ctx.fill() }
          if (n.veto) {                                   // veto holders carry a diamond
            const d = 3.2 * k, vx = x + r * 0.8, vy = y - r * 0.8
            ctx.fillStyle = paint('brass', alpha)
            ctx.beginPath(); ctx.moveTo(vx, vy - d); ctx.lineTo(vx + d, vy); ctx.lineTo(vx, vy + d); ctx.lineTo(vx - d, vy); ctx.closePath(); ctx.fill()
          }
        } else {
          ctx.fillStyle = paint('canvas'); ctx.fill()
          ctx.fillStyle = paint(color, alpha); ctx.fill()
          ctx.strokeStyle = paint('canvas'); ctx.lineWidth = 2; ctx.stroke()     // surface ring keeps overlapping marks apart
          if (n.team === 'founder') {
            ctx.fillStyle = paint('canvas'); ctx.font = `600 ${11 * k}px ${fontFamily}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'
            ctx.fillText('φ', x, y + 0.5)
          }
        }
      }

      // labels: the most important first, skipping any that would land on one already placed
      const placed: [number, number, number, number][] = []
      const hits = (b: [number, number, number, number]) => placed.some(p => b[0] < p[0] + p[2] && b[0] + b[2] > p[0] && b[1] < p[1] + p[3] && b[1] + b[3] > p[1])
      const order = pts.filter(q => hot.has(q.n.id) || (!context && q.z > -0.3))
        .sort((a, b) => (RANK[b.n.team] ?? (b.n.lead ? 20 : 10)) + b.z * 10 - ((RANK[a.n.team] ?? (a.n.lead ? 20 : 10)) + a.z * 10))
      ctx.textBaseline = 'middle'
      for (const { n, x, y, z } of order) {
        const major = n.team === 'core' || n.team === 'founder' || n.team === 'table'
        const text = major ? n.label.toUpperCase() : n.label
        ctx.font = `${major ? 600 : 500} ${major ? 12 : 11.5}px ${fontFamily}`
        if ('letterSpacing' in ctx) (ctx as any).letterSpacing = major ? '0.9px' : '0.2px'
        const tw = ctx.measureText(text).width, r = st.at[n.id].r
        const sides: [number, number, number, number][] = [
          [x + r + 6, y - 8, tw, 16], [x - r - 6 - tw, y - 8, tw, 16],            // right, left
          [x - tw / 2, y + r + 4, tw, 16], [x - tw / 2, y - r - 20, tw, 16],      // below, above
        ]
        const box = sides.find(b => !hits(b)) ?? (hot.has(n.id) ? sides[0] : null)
        if (!box) continue
        placed.push(box)
        ctx.textAlign = 'left'
        ctx.lineWidth = 3; ctx.strokeStyle = paint('canvas', 0.85); ctx.strokeText(text, box[0], box[1] + 8.5)   // halo over the lines
        ctx.fillStyle = paint(major || hot.has(n.id) ? 'ink' : 'ink-2', 0.45 + 0.55 * depth(z)); ctx.fillText(text, box[0], box[1] + 8.5)
      }

      // the two sides, named where the sphere's top edge is
      if ('letterSpacing' in ctx) (ctx as any).letterSpacing = '1.6px'
      ctx.font = `600 11px ${fontFamily}`; ctx.textAlign = 'center'
      for (const [label, px] of [['BORINGDAO', -0.4], ['PIZZAFORGE', 0.63]] as const) {
        const q = P([px * 1.17, Math.sqrt(1 - px * px) * 1.17, 0])
        if (q.z > -0.45) { ctx.fillStyle = paint('ink-3', 0.5 + 0.5 * depth(q.z)); ctx.fillText(label, q.x, q.y) }
      }
      raf = requestAnimationFrame(draw)
    }
    raf = requestAnimationFrame(draw)
    return () => { cancelAnimationFrame(raf); ro.disconnect() }
  }, [])

  const hit = (mx: number, my: number) => {
    let best: string | null = null, bestZ = -Infinity
    for (const [id, p] of Object.entries(s.current.at)) {
      if (Math.hypot(p.x - mx, p.y - my) <= Math.max(11, p.r + 6) && p.z > bestZ) { best = id; bestZ = p.z }
    }
    return best
  }
  const local = (e: React.PointerEvent) => {
    const b = canvas.current!.getBoundingClientRect()
    return [e.clientX - b.left, e.clientY - b.top] as const
  }
  const hover = (id: string | null) => {
    if (id === s.current.hover) return
    s.current.hover = id
    const p = id ? s.current.at[id] : null
    setTip(id && p ? { node: nodeById[id], x: p.x, y: p.y } : null)
  }

  return (
    <div ref={wrap} className="absolute inset-0">
      <canvas ref={canvas} tabIndex={0} role="img" style={{ width: '100%', height: '100%', touchAction: 'none' }}
        className={tip ? 'cursor-pointer' : 'cursor-grab active:cursor-grabbing'}
        aria-label="Three-dimensional map of every agent and store. Drag, or use the arrow keys, to turn it. The Trace a node list and the Flows panel give the same content as text."
        onPointerDown={e => { const [x, y] = local(e); s.current.drag = { x, y, moved: 0 }; e.currentTarget.setPointerCapture(e.pointerId) }}
        onPointerMove={e => {
          const [x, y] = local(e), d = s.current.drag
          if (!d) return hover(hit(x, y))
          s.current.rotY += (x - d.x) * 0.008
          s.current.rotX = Math.max(-1.2, Math.min(1.2, s.current.rotX + (y - d.y) * 0.006))
          d.moved += Math.abs(x - d.x) + Math.abs(y - d.y); d.x = x; d.y = y
          if (d.moved > 4) hover(null)
        }}
        onPointerUp={e => {
          const d = s.current.drag
          s.current.drag = null
          if (d && d.moved <= 4) { const [x, y] = local(e), id = hit(x, y); props.onFocus(id === props.focus ? null : id) }
        }}
        onPointerLeave={() => { if (!s.current.drag) hover(null) }}
        onKeyDown={e => {
          const turn: Record<string, [number, number]> = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }
          if (turn[e.key]) {
            e.preventDefault()
            s.current.rotY += turn[e.key][0]
            s.current.rotX = Math.max(-1.2, Math.min(1.2, s.current.rotX + turn[e.key][1]))
          } else if (e.key === 'Escape') props.onFocus(null)
        }} />
      {tip && (
        <div role="tooltip" className="pointer-events-none absolute z-10 w-[233px] card bg-surface-2 px-phi-4 py-phi-3 shadow-lg shadow-black/40"
          style={{ left: Math.min(tip.x + 14, (wrap.current?.clientWidth ?? 0) - 245), top: tip.y + 14 }}>
          <p className="text-sm font-semibold text-ink">{tip.node.label}</p>
          <p className="text-2xs text-ink-3 mb-phi-2">{TEAMS[tip.node.team].name}{tip.node.veto && ` · ${tip.node.veto} veto`}</p>
          <p className="text-xs text-ink-2">{tip.node.role}</p>
        </div>
      )}
    </div>
  )
}
