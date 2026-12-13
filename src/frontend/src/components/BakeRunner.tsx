import { useEffect, useRef, useState } from 'react'

// A dino-style side-scroller that walks one pizza through the real bake pipeline
// (src/backend/pizzaforge/kitchen/bake_graph.py). Space / ↑ / tap = jump over bugs.

export type Owner = 'DAO' | 'BRIDGE' | 'FORGE'
export interface BakeStage {
  id: string
  label: string
  owner: Owner
  node: string          // bake_graph.py node or org component
  desc: string
  msg?: string          // inbox message emitted at this step
  pizza: number         // 0 dough · 1 sauce · 2 cheese · 3 toppings · 4 baked · 5 boxed
  kind?: 'hq' | 'oven' | 'gate'
  unwired?: boolean
}

export const BAKE_STAGES: BakeStage[] = [
  { id: 'request', label: 'DAO HQ', owner: 'DAO', node: 'orchestrator_runner.py', kind: 'hq', pizza: 0,
    msg: 'PIZZA_REQUEST', desc: 'Governance approved the feature. Orchestrator drops a PIZZA_REQUEST into .claude/inbox/.' },
  { id: 'maestro_start', label: 'MAESTRO', owner: 'FORGE', node: 'maestro_start', pizza: 0,
    msg: 'PIZZA_STATUS · decomposed', desc: 'Maestro picks up the order and decomposes it into subtasks.' },
  { id: 'prep', label: 'PREP', owner: 'FORGE', node: 'prep', pizza: 1,
    desc: 'Resource allocator: tokens used, remaining budget, cost-overrun warnings.' },
  { id: 'crust', label: 'CRUST', owner: 'FORGE', node: 'crust', pizza: 1,
    desc: 'Quality guardian: testing strategy and code-quality threshold.' },
  { id: 'probe', label: 'PROBE', owner: 'FORGE', node: 'probe', pizza: 2,
    desc: 'Bottleneck scout: what blocks progress, severity, mitigation.' },
  { id: 'clock', label: 'CLOCK', owner: 'FORGE', node: 'clock', pizza: 2,
    desc: 'Forecaster: predicted bake duration and token cost.' },
  { id: 'maestro_score', label: 'IRON △', owner: 'FORGE', node: 'maestro_score', kind: 'gate', pizza: 2,
    desc: 'Maestro scores cost / time / done. Score < 60 → burnt, route to AAR.' },
  { id: 'cfo_gate', label: 'CFO GATE', owner: 'FORGE', node: 'cfo_gate', kind: 'gate', pizza: 2, unwired: true,
    desc: 'Budget gate (>5K tokens → CFO approval). Defined, but the router currently skips it.' },
  { id: 'spawn_devs', label: 'SPAWN DEVS', owner: 'FORGE', node: 'spawn_devs', pizza: 2,
    msg: 'PIZZA_STATUS · baking', desc: 'Ninja Turtles assigned: Leonardo, Donatello, Raphael, Michelangelo.' },
  { id: 'dev_loop', label: 'DEV LOOP', owner: 'FORGE', node: 'dev_loop', pizza: 3,
    desc: 'Turtles code in parallel inside the pizzaslice/ workspace.' },
  { id: 'merge_work', label: 'MERGE', owner: 'FORGE', node: 'merge_work', pizza: 3,
    desc: 'Dev branches merged into one deliverable.' },
  { id: 'oven', label: 'OVEN', owner: 'FORGE', node: 'aar', kind: 'oven', pizza: 4,
    desc: 'The bake: build + tests. After-action review scores the result.' },
  { id: 'dao_report', label: 'DAO REPORT', owner: 'BRIDGE', node: 'dao_report → finalize_bake', pizza: 5,
    msg: 'PIZZA_COMPLETED', desc: 'Final metrics sent back across the bridge to the DAO inbox.' },
  { id: 'delivered', label: 'DAO HQ', owner: 'DAO', node: 'QA verifier', kind: 'hq', pizza: 5,
    msg: 'PIZZA_VERIFIED', desc: 'QA verifies the pizza; BoringDAO plugs the product in.' },
]

export type RunStatus = 'running' | 'burnt' | 'delivered'

interface Props {
  compact?: boolean
  keyboard?: boolean
  onStage?: (index: number, stage: BakeStage, bake: number) => void
  onStatus?: (status: RunStatus, bake: number) => void
}

const OWNER_COLOR: Record<Owner, string> = { DAO: '#fb923c', BRIDGE: '#9fb86a', FORGE: '#d4af37' }

const CHEF_A = [
  '...WWWW....', '..WWWWWW...', '..WWWWWW...', '...SSSS....', '...SSKS....', '...SSSS....',
  '..CCCCCC...', '.CCCCCCCSS.', '.CCCCCC.SS.', '..CCCCC....', '..PPPPP....', '..PP..PP...',
  '.PP....PP..', '.BB....BB..',
]
const CHEF_B = [
  ...CHEF_A.slice(0, 11), '...PPPP....', '...PP.PP...', '...BB.BB...',
]
const CHEF_PAL: Record<string, string> = {
  W: '#f4f3f1', S: '#f2c9a0', K: '#0a0a09', C: '#d4af37', P: '#827c74', B: '#262421',
}
const BUG_A = ['..K..K..', '...KK...', '.RRRRRR.', 'RRKRRKRR', '.RRRRRR.', 'K.K..K.K']
const BUG_B = ['.K....K.', '...KK...', '.RRRRRR.', 'RRKRRKRR', '.RRRRRR.', '.K.KK.K.']
const BUG_PAL = { K: '#0a0a09', R: '#ef4444' }
const TURTLE = ['..GGGG.', '.GXXXXG', '..GGKG.', '.SSSSS.', 'GSSSSSG', '..G..G.']
const TURTLE_BANDS = ['#3b82f6', '#a855f7', '#ef4444', '#f97316']

const SPACING = 520
const CHEF_X = 96

function sprite(ctx: CanvasRenderingContext2D, rows: string[], pal: Record<string, string>, x: number, y: number, p: number) {
  for (let r = 0; r < rows.length; r++) {
    const row = rows[r]
    for (let c = 0; c < row.length; c++) {
      const col = pal[row[c]]
      if (!col) continue
      ctx.fillStyle = col
      ctx.fillRect(Math.round(x + c * p), Math.round(y + r * p), p, p)
    }
  }
}

function drawPizza(ctx: CanvasRenderingContext2D, cx: number, cy: number, r: number, level: number, burnt: boolean) {
  if (burnt) {
    ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill()
    ctx.fillStyle = '#555'; ctx.fillRect(cx - 2, cy - r - 6, 2, 4); ctx.fillRect(cx + 3, cy - r - 9, 2, 5)
    return
  }
  if (level >= 5) {
    ctx.fillStyle = '#b98a54'; ctx.fillRect(cx - r - 2, cy - r + 1, (r + 2) * 2, r * 2 - 2)
    ctx.fillStyle = '#8a6238'; ctx.fillRect(cx - r - 2, cy - r + 1, (r + 2) * 2, 2)
    ctx.fillStyle = '#0a0a09'; ctx.font = `700 ${Math.max(7, r - 1)}px "IBM Plex Mono", monospace`
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('PF', cx, cy + 1)
    return
  }
  ctx.fillStyle = level >= 4 ? '#c98a3c' : '#e8d3a8'
  ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill()
  if (level >= 1) { ctx.fillStyle = level >= 4 ? '#b5401f' : '#d8432f'; ctx.beginPath(); ctx.arc(cx, cy, r - 2, 0, Math.PI * 2); ctx.fill() }
  if (level >= 2) {
    ctx.fillStyle = level >= 4 ? '#e9a93a' : '#f7d154'
    for (const [dx, dy] of [[-2, -1], [2, 1], [0, -3], [-1, 2], [3, -2]]) ctx.fillRect(cx + dx * r / 5 - 2, cy + dy * r / 5 - 2, 4, 4)
  }
  if (level >= 3) {
    ctx.fillStyle = '#7a1414'
    for (const [dx, dy] of [[-3, 0], [2, -3], [1, 3]]) { ctx.beginPath(); ctx.arc(cx + dx * r / 6, cy + dy * r / 6, 1.8, 0, Math.PI * 2); ctx.fill() }
    ctx.fillStyle = '#34d399'; ctx.fillRect(cx + 1, cy, 2, 2)
  }
}

interface Obstacle { x: number }

function buildCourse(rand: () => number): Obstacle[] {
  const obs: Obstacle[] = []
  for (let i = 1; i < BAKE_STAGES.length - 1; i++) {
    const from = i * SPACING + 130
    const to = (i + 1) * SPACING - 130
    const n = Math.floor(rand() * 3)
    let last = from - 200
    for (let k = 0; k < n; k++) {
      const x = Math.max(last + 170, from + rand() * (to - from))
      if (x > to) break
      obs.push({ x }); last = x
    }
  }
  return obs
}

function readHi(): number {
  try { return Number(localStorage.getItem('bakerun.hi') ?? 0) || 0 } catch { return 0 }
}
function writeHi(v: number) {
  try { localStorage.setItem('bakerun.hi', String(v)) } catch { /* storage unavailable */ }
}

export default function BakeRunner({ compact = false, keyboard = true, onStage, onStatus }: Props) {
  const wrapRef = useRef<HTMLDivElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [autopilot, setAutopilot] = useState(true)
  const autoRef = useRef(autopilot)
  const jumpReq = useRef(false)
  const cbRef = useRef({ onStage, onStatus })
  cbRef.current = { onStage, onStatus }
  autoRef.current = autopilot

  useEffect(() => {
    const canvas = canvasRef.current!
    const wrap = wrapRef.current!
    const ctx = canvas.getContext('2d')!
    const H = compact ? 150 : 240
    const P = compact ? 2 : 3
    const groundY = H - (compact ? 22 : 34)
    let W = wrap.clientWidth
    const dpr = window.devicePixelRatio || 1
    const resize = () => {
      W = wrap.clientWidth
      canvas.width = W * dpr; canvas.height = H * dpr
      canvas.style.width = `${W}px`; canvas.style.height = `${H}px`
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    const ro = new ResizeObserver(resize); ro.observe(wrap)

    let seed = 7
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646 }
    const stars = Array.from({ length: 60 }, () => ({ x: rand() * 2000, y: rand() * (groundY - 50), b: rand() }))
    const skyline = Array.from({ length: 40 }, (_, i) => ({ x: i * 46, w: 30 + rand() * 18, h: 14 + rand() * (compact ? 30 : 60), lit: rand() }))

    let bake = 1
    let d = 0
    let jy = 0, vy = 0
    let stageIdx = -1
    let status: RunStatus = 'running'
    let statusT = 0
    let obstacles = buildCourse(rand)
    let hi = readHi()
    const jyHist: number[] = new Array(64).fill(0)
    let t = 0
    let last = performance.now()
    let raf = 0

    const reset = () => {
      d = 0; jy = 0; vy = 0; stageIdx = -1; status = 'running'; statusT = 0
      obstacles = buildCourse(rand)
      cbRef.current.onStatus?.('running', bake)
    }
    const jump = () => { if (jy === 0) vy = compact ? -480 : -640 }

    const text = (s: string, x: number, y: number, color: string, size = 11, align: CanvasTextAlign = 'left', weight = 700) => {
      ctx.font = `${weight} ${size}px "IBM Plex Mono", ui-monospace, monospace`
      ctx.textAlign = align; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = color; ctx.fillText(s, x, y)
    }

    const drawStation = (st: BakeStage, sx: number, i: number) => {
      const col = st.unwired ? '#9b958d' : st.kind === 'gate' ? '#ef4444' : OWNER_COLOR[st.owner]
      if (st.kind === 'hq') {
        const w = compact ? 54 : 78, h = compact ? 50 : 76
        ctx.fillStyle = '#1a1815'; ctx.fillRect(sx - w / 2, groundY - h, w, h)
        ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.strokeRect(sx - w / 2 + 0.5, groundY - h + 0.5, w - 1, h - 1)
        ctx.fillStyle = col; ctx.fillRect(sx - 1, groundY - h - 14, 2, 14)
        if (Math.floor(t * 2) % 2 === 0) { ctx.fillStyle = '#ef4444'; ctx.fillRect(sx - 2, groundY - h - 17, 4, 3) }
        for (let r = 0; r < (compact ? 3 : 5); r++) for (let c = 0; c < 4; c++) {
          ctx.fillStyle = (r * 4 + c + i) % 3 === 0 ? 'rgba(255,176,32,0.25)' : 'rgba(255,176,32,0.8)'
          ctx.fillRect(sx - w / 2 + 8 + c * (w - 16) / 4, groundY - h + 8 + r * 12, 6, 6)
        }
        text('BORING DAO', sx, groundY - h - 22, col, compact ? 9 : 10, 'center')
        return
      }
      if (st.kind === 'oven') {
        const w = compact ? 64 : 92, h = compact ? 40 : 60
        ctx.fillStyle = '#3a1f14'; ctx.beginPath(); ctx.ellipse(sx, groundY, w / 2, h, 0, Math.PI, 0); ctx.fill()
        ctx.strokeStyle = '#fb923c'; ctx.lineWidth = 1; ctx.stroke()
        ctx.fillStyle = '#5a2e1a'
        for (let k = 0; k < 5; k++) ctx.fillRect(sx - w / 2 + 8 + k * (w - 16) / 5, groundY - h * 0.55, (w - 16) / 5 - 3, 4)
        ctx.fillStyle = '#2a140c'; ctx.fillRect(sx + w / 4, groundY - h - 10, 10, 18)
        const near = Math.abs(sx - CHEF_X - 15) < 90
        const flick = 0.6 + 0.4 * Math.sin(t * 30)
        ctx.fillStyle = `rgba(255,${near ? 120 : 90},20,${near ? flick : 0.45})`
        ctx.beginPath(); ctx.ellipse(sx, groundY, w / 4, h * 0.42, 0, Math.PI, 0); ctx.fill()
        if (near) for (let k = 0; k < 6; k++) {
          ctx.fillStyle = k % 2 ? '#fb923c' : '#ff5a1f'
          const fx = sx - w / 5 + ((k * 13 + t * 90) % (w / 2.5))
          ctx.fillRect(fx, groundY - 6 - ((t * 60 + k * 7) % (h * 0.4)), 3, 3)
        }
        for (let k = 0; k < 3; k++) {
          ctx.fillStyle = `rgba(95,125,150,${0.35 - k * 0.1})`
          ctx.beginPath(); ctx.arc(sx + w / 4 + 5 + Math.sin(t * 2 + k) * 3, groundY - h - 16 - k * 10 - (t * 12 % 10), 4 + k * 2, 0, Math.PI * 2); ctx.fill()
        }
        text('OVEN', sx, groundY - h - 22, '#fb923c', compact ? 9 : 10, 'center')
        return
      }
      const poleH = compact ? 34 : 50
      ctx.fillStyle = '#3b3834'; ctx.fillRect(sx - 1, groundY - poleH, 2, poleH)
      ctx.font = `700 ${compact ? 9 : 10}px "IBM Plex Mono", monospace`
      const tw = ctx.measureText(st.label).width + 12
      const by = groundY - poleH - (compact ? 14 : 18)
      ctx.fillStyle = 'rgba(10,10,9,0.9)'; ctx.fillRect(sx - tw / 2, by, tw, compact ? 14 : 18)
      ctx.strokeStyle = col
      if (st.unwired) ctx.setLineDash([3, 3])
      ctx.strokeRect(sx - tw / 2 + 0.5, by + 0.5, tw - 1, (compact ? 14 : 18) - 1)
      ctx.setLineDash([])
      text(st.label, sx, by + (compact ? 10 : 13), col, compact ? 9 : 10, 'center')
      if (!compact) text(String(i).padStart(2, '0'), sx, by - 4, '#827c74', 9, 'center', 500)
    }

    const frame = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000)
      last = now; t += dt

      // ── simulate
      const speed = (compact ? 210 : 250) + Math.min(230, d * 0.025)
      if (status === 'running') {
        d += speed * dt
        const nextIdx = Math.min(BAKE_STAGES.length - 1, Math.floor(d / SPACING))
        if (nextIdx > stageIdx) {
          stageIdx = nextIdx
          cbRef.current.onStage?.(stageIdx, BAKE_STAGES[stageIdx], bake)
        }
        if (d >= (BAKE_STAGES.length - 1) * SPACING + 40) {
          status = 'delivered'; statusT = 0
          const score = Math.floor(d * 1.7)
          if (score > hi) { hi = score; writeHi(hi) }
          cbRef.current.onStatus?.('delivered', bake)
        }
        if (autoRef.current) {
          const ahead = obstacles.find(o => o.x - d > 0 && o.x - d < speed * (compact ? 0.17 : 0.2))
          if (ahead) jump()
        }
        if (jumpReq.current) jump()
        jumpReq.current = false
        vy += (compact ? 1500 : 2000) * dt
        jy = Math.min(0, jy + vy * dt)
        if (jy === 0) vy = 0
        // collision
        const chefL = CHEF_X + 3 * P, chefR = CHEF_X + 9 * P
        for (const o of obstacles) {
          const ox = CHEF_X + 4 * P + (o.x - d)
          if (ox + 8 * P > chefL && ox < chefR && -jy < 5 * P) {
            if (autoRef.current) continue
            status = 'burnt'; statusT = 0
            cbRef.current.onStatus?.('burnt', bake)
            break
          }
        }
      } else {
        statusT += dt
        if (status === 'delivered' && statusT > 2.6) { bake += 1; reset() }
        if (status === 'burnt' && jumpReq.current) { jumpReq.current = false; reset() }
        jumpReq.current = false
      }
      jyHist.unshift(jy); jyHist.length = 64

      // ── draw
      ctx.fillStyle = '#0a0a09'; ctx.fillRect(0, 0, W, H)
      for (const s of stars) {
        const x = ((s.x - d * 0.03) % 2000 + 2000) % 2000
        if (x > W) continue
        ctx.fillStyle = `rgba(180,200,214,${0.15 + 0.35 * s.b * (0.7 + 0.3 * Math.sin(t * 2 + s.x))})`
        ctx.fillRect(x, s.y, 1, 1)
      }
      const span = skyline.length * 46
      for (const b of skyline) {
        const x = ((b.x - d * 0.18) % span + span) % span - 40
        if (x > W) continue
        ctx.fillStyle = '#121110'; ctx.fillRect(x, groundY - b.h, b.w, b.h)
        if (b.lit > 0.55) { ctx.fillStyle = 'rgba(212, 175, 55,0.18)'; ctx.fillRect(x + 4, groundY - b.h + 4, 3, 3) }
      }
      // ground
      ctx.fillStyle = 'rgba(212, 175, 55,0.55)'; ctx.fillRect(0, groundY, W, 1)
      ctx.fillStyle = '#3b3834'
      for (let k = 0; k < W / 18 + 2; k++) {
        const x = ((k * 37 - d) % (W + 40) + W + 40) % (W + 40) - 20
        ctx.fillRect(x, groundY + 4 + (k % 3) * 4, k % 2 ? 3 : 6, 1)
      }
      // stations
      BAKE_STAGES.forEach((st, i) => {
        const sx = CHEF_X + 15 + (i * SPACING - d)
        if (sx > -120 && sx < W + 120) drawStation(st, sx, i)
      })
      // bugs
      const bugFrame = Math.floor(t * 8) % 2 ? BUG_A : BUG_B
      for (const o of obstacles) {
        const ox = CHEF_X + 4 * P + (o.x - d)
        if (ox < -30 || ox > W + 30) continue
        sprite(ctx, bugFrame, BUG_PAL, ox, groundY - 6 * P, P)
      }
      // turtles follow after spawn_devs
      const devsIdx = BAKE_STAGES.findIndex(s => s.id === 'spawn_devs')
      const deliveredIdx = BAKE_STAGES.length - 1
      if (stageIdx >= devsIdx && stageIdx < deliveredIdx) {
        for (let k = 0; k < 4; k++) {
          const tjy = jyHist[(k + 1) * 6] ?? 0
          const bob = status === 'running' && tjy === 0 ? (Math.floor(t * 12 + k) % 2) * P * 0.5 : 0
          const tx = CHEF_X - (k + 1) * (compact ? 16 : 24)
          sprite(ctx, TURTLE, { G: '#34d399', S: '#2f7d4a', K: '#0a0a09', X: TURTLE_BANDS[k] }, tx, groundY - 6 * P + tjy - bob, P)
        }
      }
      // chef
      const running = status === 'running' && jy === 0
      const chefRows = running && Math.floor(t * 10) % 2 ? CHEF_B : CHEF_A
      const cy = groundY - 14 * P + jy
      sprite(ctx, chefRows, status === 'burnt' ? { ...CHEF_PAL, C: '#ef4444' } : CHEF_PAL, CHEF_X, cy, P)
      const level = stageIdx < 0 ? 0 : BAKE_STAGES[stageIdx].pizza
      drawPizza(ctx, CHEF_X + 12 * P, cy + 7 * P, compact ? 6 : 9, level, status === 'burnt')

      // HUD
      const stage = BAKE_STAGES[Math.max(0, stageIdx)]
      const score = String(Math.floor(d * 1.7)).padStart(6, '0')
      text(`BAKE #${String(bake).padStart(3, '0')}`, 10, 16, '#9b958d', compact ? 9 : 10)
      text(`▸ ${stage.label}`, compact ? 86 : 100, 16, OWNER_COLOR[stage.owner], compact ? 9 : 10)
      text(`HI ${String(hi).padStart(6, '0')}  TOKENS ${score}`, W - 10, 16, '#b4afa8', compact ? 9 : 10, 'right')
      if (!compact) {
        text(autoRef.current ? 'AUTOPILOT' : 'MANUAL · SPACE TO JUMP', W - 10, 30, autoRef.current ? '#34d399' : '#fb923c', 9, 'right', 500)
      }
      if (status === 'burnt') {
        ctx.fillStyle = 'rgba(10,10,9,0.6)'; ctx.fillRect(0, 0, W, H)
        text('■ PIZZA BURNT ■', W / 2, H / 2 - 8, '#ef4444', compact ? 13 : 18, 'center')
        text('A BUG REACHED THE OVEN · SPACE / TAP TO REBAKE', W / 2, H / 2 + 12, '#d3d0cb', compact ? 9 : 10, 'center', 500)
      }
      if (status === 'delivered') {
        ctx.fillStyle = 'rgba(10,10,9,0.55)'; ctx.fillRect(0, 0, W, H)
        text('ORDER DELIVERED', W / 2, H / 2 - 8, '#34d399', compact ? 13 : 18, 'center')
        text('PIZZA_COMPLETED → PIZZA_VERIFIED · NEXT BAKE INBOUND', W / 2, H / 2 + 12, '#d3d0cb', compact ? 9 : 10, 'center', 500)
      }
      raf = requestAnimationFrame(frame)
    }

    cbRef.current.onStatus?.('running', bake)
    raf = requestAnimationFrame(frame)

    const onKey = (e: KeyboardEvent) => {
      if (e.code !== 'Space' && e.code !== 'ArrowUp') return
      const tag = (e.target as HTMLElement)?.tagName
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'BUTTON') return
      e.preventDefault(); jumpReq.current = true
    }
    const onTap = () => { jumpReq.current = true }
    if (keyboard) window.addEventListener('keydown', onKey)
    canvas.addEventListener('pointerdown', onTap)
    return () => {
      cancelAnimationFrame(raf); ro.disconnect()
      window.removeEventListener('keydown', onKey)
      canvas.removeEventListener('pointerdown', onTap)
    }
  }, [compact, keyboard])

  return (
    <div ref={wrapRef} className="relative w-full select-none">
      <canvas ref={canvasRef} className="block w-full cursor-pointer" aria-label="Pizza bake run animation" />
      <button
        onClick={() => setAutopilot(a => !a)}
        className={`absolute ${compact ? 'bottom-1 right-2' : 'bottom-2 right-3'} font-mono text-2xs uppercase tracking-wider px-2 py-0.5 border
          ${autopilot ? 'border-emerald-500/50 text-emerald-300 bg-emerald-500/10' : 'border-yellow-500/50 text-yellow-300 bg-yellow-500/10'}`}
      >
        {autopilot ? '◉ Autopilot' : '◎ Manual'}
      </button>
    </div>
  )
}
