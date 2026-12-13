import { useCallback, useMemo, useState } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchAgents, fetchMessages, fetchPizzas } from '../api/client'
import { Panel } from '../components/Panel'
import { SectionTitle } from '../components/SectionTitle'

// Wiring sourced from: .claude/orchestrator/{scheduler.sh, orchestrator_runner.py, dispatch_to_maestro.py,
// *_enforcement.py}, src/backend/bridge/bridge.py, src/backend/pizzaforge/kitchen/bake_graph.py.

type Team = 'founder' | 'hub' | 'council' | 'veto' | 'delivery' | 'security' | 'economy' | 'memory' | 'infra' | 'forge'

interface WebNode {
  id: string; label: string; sub?: string; team: Team
  a: number; r: number; size?: 'xl' | 'lg' | 'md' | 'sm'
  role: string; path?: string
}

const TEAM: Record<Team, { color: string; name: string }> = {
  founder: { color: '#d4af37', name: 'Founder' },
  hub: { color: '#d4af37', name: 'Orchestrator hub' },
  council: { color: '#d4af37', name: 'Executive council' },
  veto: { color: '#ef4444', name: 'Veto holders' },
  delivery: { color: '#e5c766', name: 'Delivery team' },
  security: { color: '#f87171', name: 'CISO security cell' },
  economy: { color: '#9887ef', name: 'Workflow economy cell' },
  memory: { color: '#d3d0cb', name: 'Memory & records' },
  infra: { color: '#b4afa8', name: 'Infrastructure' },
  forge: { color: '#34d399', name: 'PizzaForge' },
}

const NODES: WebNode[] = [
  { id: 'founder', label: 'FOUNDER', sub: 'final authority', team: 'founder', a: -90, r: 372, size: 'lg', role: 'Ultimate authority. Can override any agent and any veto. Talks to the org through FOUNDER_QUERY and reads escalations.', path: '.claude/agents/founder_interface/' },
  { id: 'orchestrator', label: 'ORCHESTRATOR', sub: 'scheduler.sh · 5 min', team: 'hub', a: 0, r: 0, size: 'xl', role: 'The spider. launchd fires scheduler.sh every 5 min: refresh utilization + status, dispatch to Maestro, run CFO/CISO/CRO enforcement, then orchestrator_runner.py drains the inbox through its routing map. Ping cycle every 30 min, daily report 17:00 UTC.', path: '.claude/orchestrator/orchestrator_runner.py' },
  // council ring
  { id: 'ceo', label: 'CEO', team: 'council', a: -90, r: 165, role: 'Strategy and goals, set with CFO/CISO/CRO. Supervises PM and Marketing.', path: '.claude/agents/ceo/' },
  { id: 'cto', label: 'CTO', team: 'council', a: -38, r: 165, role: 'Architecture and tech roadmap. Supervises Lead Dev and QA.', path: '.claude/agents/cto/' },
  { id: 'cio', label: 'CIO', team: 'council', a: 12, r: 165, role: 'IT infrastructure strategy. CISO attests to the security of its implementations.', path: '.claude/agents/cio/' },
  { id: 'ciso', label: 'CISO', sub: 'security veto', team: 'veto', a: 58, r: 165, role: 'Security veto. Reads PIZZA_STATUS, can send PIZZA_ALERT or PIZZA_CANCELLED. Matrix: reports to CIO (IT) and CRO (compliance). Runs a 7-agent cell.', path: '.claude/orchestrator/ciso_security_enforcement.py' },
  { id: 'cro', label: 'CRO', sub: 'risk veto', team: 'veto', a: 122, r: 165, role: 'Risk veto. Enterprise risk + compliance; escalates legal risk straight to the Founder.', path: '.claude/orchestrator/cro_risk_enforcement.py' },
  { id: 'legal', label: 'LEGAL', sub: 'legal hold', team: 'council', a: 145, r: 165, role: 'Legal Counsel. LEGAL_REVIEW → LEGAL_CLEARANCE / LEGAL_HOLD (license, IP, sanctions, unlicensed regulated activity). Clears pizza licenses in the verification gate. Matrix: CRO.', path: '.claude/agents/legal/' },
  { id: 'cfo', label: 'CFO', sub: 'financial veto', team: 'veto', a: 168, r: 165, role: 'Financial veto over anything > 5K tokens. Answers COST_ESTIMATE_REQUEST, cancels pizzas over budget.', path: '.claude/orchestrator/cfo_budget_enforcement.py' },
  { id: 'coo', label: 'COO', team: 'council', a: -142, r: 165, role: 'Operations strategy. Supervises the Orchestrator and the Workflow Economist.', path: '.claude/agents/coo/' },
  // delivery
  { id: 'pm', label: 'PM', sub: 'default assignee', team: 'delivery', a: -104, r: 300, role: 'Writes PRDs. Default assignee for every TASK_REQUEST without an explicit assignee.', path: '.claude/agents/pm/' },
  { id: 'marketing', label: 'MARKETING', team: 'delivery', a: -76, r: 300, size: 'sm', role: 'Campaigns within CFO budget and CRO compliance.', path: '.claude/agents/marketing/' },
  { id: 'lead_dev', label: 'LEAD DEV', team: 'delivery', a: -50, r: 300, role: 'Implements features, supervises Dev 1–3.', path: '.claude/agents/developers/' },
  { id: 'dev_1', label: 'DEV 1', team: 'delivery', a: -64, r: 385, size: 'sm', role: 'Full-stack developer.', path: '.claude/agents/developers/dev_1/' },
  { id: 'dev_2', label: 'DEV 2', team: 'delivery', a: -54, r: 385, size: 'sm', role: 'Full-stack developer.', path: '.claude/agents/developers/dev_2/' },
  { id: 'dev_3', label: 'DEV 3', team: 'delivery', a: -44, r: 385, size: 'sm', role: 'Full-stack developer.', path: '.claude/agents/developers/dev_3/' },
  { id: 'qa', label: 'QA', team: 'delivery', a: -22, r: 300, role: 'Testing and reliability; reports cost to CFO and findings to CISO.', path: '.claude/agents/qa/' },
  { id: 'qa_verifier', label: 'QA VERIFIER', sub: 'delivery gate', team: 'delivery', a: -16, r: 385, size: 'sm', role: 'Validates completed pizzas → PIZZA_VERIFIED / PIZZA_REJECTED.', path: '.claude/agents/qa_verifier/' },
  // infra
  { id: 'hooks', label: 'HOOKS', sub: 'budget_guard · validators', team: 'infra', a: 12, r: 300, size: 'sm', role: 'Claude Code hooks: budget guard, cost-log, inbox and task-claim validators. CIO domain.', path: '.claude/hooks/' },
  // security cell
  { id: 'security_analyst', label: 'SEC ANALYST', team: 'security', a: 28, r: 385, size: 'sm', role: 'Vulnerability assessment, code review.', path: '.claude/agents/ciso/security_analyst/' },
  { id: 'security_architect', label: 'SEC ARCHITECT', team: 'security', a: 36, r: 300, size: 'sm', role: 'Threat modeling, secure design patterns.', path: '.claude/agents/ciso/security_architect/' },
  { id: 'incident_responder', label: 'INCIDENT RESP', team: 'security', a: 44, r: 385, size: 'sm', role: 'Detection, triage, response, recovery.', path: '.claude/agents/ciso/incident_responder/' },
  { id: 'grc_specialist', label: 'GRC', team: 'security', a: 52, r: 300, size: 'sm', role: 'Governance, compliance, audit coordination.', path: '.claude/agents/ciso/grc_specialist/' },
  { id: 'security_risk_compliance', label: 'RISK & COMPL', team: 'security', a: 60, r: 385, size: 'sm', role: 'Risk scoring, policy enforcement.', path: '.claude/agents/ciso/security_risk_compliance/' },
  { id: 'threat_intelligence_monitoring', label: 'THREAT INTEL', team: 'security', a: 68, r: 300, size: 'sm', role: 'CVE and supply-chain monitoring.', path: '.claude/agents/ciso/threat_intelligence_monitoring/' },
  { id: 'vuln_management_pentest', label: 'PENTEST', team: 'security', a: 76, r: 385, size: 'sm', role: 'Security testing, exploit verification.', path: '.claude/agents/ciso/vuln_management_pentest/' },
  // forge gateway
  { id: 'maestro', label: 'MAESTRO', sub: 'PizzaForge gateway', team: 'forge', a: 90, r: 300, size: 'lg', role: 'Head chef of PizzaForge. Receives PIZZA_REQUEST, runs the bake graph, reports PIZZA_STATUS / PIZZA_COMPLETED back through the inbox.', path: 'src/backend/pizzaforge/kitchen/agents/maestro.py' },
  // left side
  { id: 'war_room', label: 'WAR ROOM', sub: 'council responses', team: 'memory', a: 145, r: 300, size: 'sm', role: 'Where the orchestrator saves AGENT_RESPONSE files after a FOUNDER_QUERY broadcast.', path: 'war_room/' },
  { id: 'alerts', label: 'ALERTS', sub: 'escalations', team: 'memory', a: 180, r: 300, size: 'sm', role: 'ESCALATION and BUDGET_ALERT files the Founder reviews.', path: '.claude/alerts/' },
  { id: 'brainstorming', label: 'BRAINSTORM', sub: 'memory keeper', team: 'memory', a: -122, r: 300, size: 'sm', role: 'Keeps decisions.log (append-only) and org memory.', path: '.claude/memory/decisions.log' },
  // economy cell
  { id: 'workflow_economist', label: 'ECONOMIST', sub: 'iron triangle', team: 'economy', a: -152, r: 300, role: 'Autonomous Workflow Economist: optimizes cost/time/done. Supervises 4 specialists.', path: '.claude/agents/workflow_economist/' },
  { id: 'bottleneck_diagnostician', label: 'BOTTLENECK', team: 'economy', a: -174, r: 385, size: 'sm', role: 'Finds workflow bottlenecks.', path: '.claude/agents/workflow_economist/bottleneck_diagnostician/' },
  { id: 'quality_guardian', label: 'QUALITY', team: 'economy', a: -162, r: 385, size: 'sm', role: 'Monitors quality metrics.', path: '.claude/agents/workflow_economist/quality_guardian/' },
  { id: 'resource_allocator', label: 'RESOURCES', team: 'economy', a: -142, r: 385, size: 'sm', role: 'Agent and resource allocation.', path: '.claude/agents/workflow_economist/resource_allocator/' },
  { id: 'workflow_forecaster', label: 'FORECASTER', team: 'economy', a: -130, r: 385, size: 'sm', role: 'Predicts workflow outcomes.', path: '.claude/agents/workflow_economist/workflow_forecaster/' },
]

type EdgeKind = 'route' | 'broadcast' | 'report' | 'matrix' | 'veto' | 'bridge' | 'escalation'
interface Edge { from: string; to: string; kind: EdgeKind; label?: string; curve?: number }

const SEC = ['security_analyst', 'security_architect', 'incident_responder', 'grc_specialist', 'security_risk_compliance', 'threat_intelligence_monitoring', 'vuln_management_pentest']
const ECO = ['bottleneck_diagnostician', 'quality_guardian', 'resource_allocator', 'workflow_forecaster']
const COUNCIL = ['ceo', 'cto', 'cfo', 'ciso', 'cro', 'coo', 'cio', 'legal']

const EDGES: Edge[] = [
  // orchestrator routing map (orchestrator_runner.py)
  { from: 'orchestrator', to: 'pm', kind: 'route', label: 'TASK_REQUEST' },
  { from: 'orchestrator', to: 'cfo', kind: 'route', label: 'COST_ESTIMATE_REQUEST' },
  { from: 'orchestrator', to: 'ciso', kind: 'route', label: 'SECURITY_REVIEW' },
  { from: 'orchestrator', to: 'cro', kind: 'route', label: 'RISK_ASSESSMENT' },
  { from: 'orchestrator', to: 'legal', kind: 'route', label: 'LEGAL_REVIEW' },
  { from: 'orchestrator', to: 'maestro', kind: 'bridge', label: 'PIZZA_REQUEST' },
  { from: 'maestro', to: 'orchestrator', kind: 'bridge', label: 'PIZZA_STATUS / COMPLETED', curve: 40 },
  { from: 'orchestrator', to: 'war_room', kind: 'route', label: 'AGENT_RESPONSE' },
  { from: 'orchestrator', to: 'alerts', kind: 'route', label: 'ESCALATION' },
  { from: 'founder', to: 'orchestrator', kind: 'route', label: 'FOUNDER_QUERY', curve: -150 },
  { from: 'alerts', to: 'founder', kind: 'escalation', curve: -120 },
  ...COUNCIL.filter(c => !['cfo', 'ciso', 'cro', 'legal'].includes(c)).map(c => ({ from: 'orchestrator', to: c, kind: 'broadcast' as EdgeKind })),
  // chain of command
  { from: 'founder', to: 'ceo', kind: 'report' },
  { from: 'ceo', to: 'pm', kind: 'report' }, { from: 'ceo', to: 'marketing', kind: 'report' },
  { from: 'cto', to: 'lead_dev', kind: 'report' }, { from: 'cto', to: 'qa', kind: 'report' },
  { from: 'lead_dev', to: 'dev_1', kind: 'report' }, { from: 'lead_dev', to: 'dev_2', kind: 'report' }, { from: 'lead_dev', to: 'dev_3', kind: 'report' },
  { from: 'qa', to: 'qa_verifier', kind: 'report' },
  { from: 'cio', to: 'hooks', kind: 'report' },
  ...SEC.map(s => ({ from: 'ciso', to: s, kind: 'report' as EdgeKind })),
  { from: 'coo', to: 'orchestrator', kind: 'report', label: 'supervises' },
  { from: 'coo', to: 'workflow_economist', kind: 'report' },
  ...ECO.map(s => ({ from: 'workflow_economist', to: s, kind: 'report' as EdgeKind })),
  { from: 'ceo', to: 'brainstorming', kind: 'report' },
  // matrix
  { from: 'ciso', to: 'cio', kind: 'matrix', curve: 30 }, { from: 'ciso', to: 'cro', kind: 'matrix', curve: 50 },
  { from: 'legal', to: 'cro', kind: 'matrix', curve: 20 },
  // vetoes → PizzaForge (PIZZA_CANCELLED)
  { from: 'cfo', to: 'maestro', kind: 'veto', curve: 60 },
  { from: 'ciso', to: 'maestro', kind: 'veto', curve: -30 },
  { from: 'cro', to: 'maestro', kind: 'veto', curve: 30 },
  // legal hold → verification gate (LEGAL_HOLD blocks PIZZA_VERIFIED)
  { from: 'legal', to: 'qa_verifier', kind: 'veto', label: 'LEGAL_HOLD', curve: 60 },
  { from: 'qa_verifier', to: 'maestro', kind: 'bridge', label: 'PIZZA_VERIFIED', curve: -160 },
]

const EDGE_STYLE: Record<EdgeKind, { color: string; dash?: string; width: number; name: string }> = {
  route: { color: '#d4af37', width: 1.4, name: 'Orchestrator route' },
  broadcast: { color: '#d4af37', width: 0.8, dash: '2 4', name: 'Council broadcast / ping' },
  report: { color: '#827c74', width: 1, name: 'Chain of command' },
  matrix: { color: '#f87171', width: 1, dash: '1 3', name: 'Matrix reporting' },
  veto: { color: '#ef4444', width: 1.3, dash: '6 4', name: 'Veto → PIZZA_CANCELLED' },
  bridge: { color: '#9fb86a', width: 1.6, name: 'Inbox bridge' },
  escalation: { color: '#fb923c', width: 1, dash: '4 3', name: 'Escalation' },
}

const CX = 500, CY = 400
const pos = (n: WebNode) => ({ x: CX + n.r * Math.cos((n.a * Math.PI) / 180), y: CY + n.r * Math.sin((n.a * Math.PI) / 180) })
const SIZE = { xl: [0, 0], lg: [128, 40], md: [96, 34], sm: [100, 26] } as const

function edgePath(a: { x: number; y: number }, b: { x: number; y: number }, curve = 0) {
  if (!curve) return `M${a.x},${a.y} L${b.x},${b.y}`
  const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2
  const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1
  return `M${a.x},${a.y} Q${mx - (dy / len) * curve},${my + (dx / len) * curve} ${b.x},${b.y}`
}

const ALIAS: Record<string, string> = { dev: 'lead_dev', developers: 'lead_dev', developer: 'lead_dev', council: 'orchestrator', brainstorming_agent: 'brainstorming', economist: 'workflow_economist' }
const norm = (s: string) => { const k = (s ?? '').toLowerCase().replace(/[-\s]/g, '_'); return ALIAS[k] ?? k }

function statusColor(s?: string) {
  const v = (s ?? '').toLowerCase()
  if (!v) return null
  if (v.includes('work') || v.includes('active') || v.includes('busy')) return '#d4af37'
  if (v.includes('err') || v.includes('fail') || v.includes('down')) return '#ef4444'
  if (v.includes('idle')) return '#9b958d'
  return '#fb923c'
}

/* ─────────────────────────────── Spider web ─────────────────────────────── */

function SpiderWeb({ focus, setFocus, agents, messages }: {
  focus: string | null; setFocus: (id: string | null) => void
  agents: Record<string, any>; messages: any[]
}) {
  const byId = useMemo(() => Object.fromEntries(NODES.map(n => [n.id, n])), [])
  const linked = useMemo(() => {
    if (!focus) return null
    const s = new Set([focus])
    EDGES.forEach(e => { if (e.from === focus) s.add(e.to); if (e.to === focus) s.add(e.from) })
    return s
  }, [focus])
  const live = useMemo(() => messages
    .map(m => ({ from: norm(m.sender), to: norm(m.receiver), type: m.type as string }))
    .filter(m => byId[m.from] && byId[m.to] && m.from !== m.to)
    .slice(0, 14), [messages, byId])

  return (
    <svg viewBox="0 0 1000 800" className="w-full h-auto max-h-[calc(100vh-190px)]" role="img" aria-label="Agent organization web around the orchestrator">
      <defs>
        <radialGradient id="hubGlow"><stop offset="0%" stopColor="#d4af37" stopOpacity="0.35" /><stop offset="100%" stopColor="#d4af37" stopOpacity="0" /></radialGradient>
        <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stopColor="#d4af37" stopOpacity="0" /><stop offset="100%" stopColor="#d4af37" stopOpacity="0.22" /></linearGradient>
      </defs>
      {/* web rings + spokes */}
      {[80, 165, 232, 300, 385].map((r, i) => (
        <polygon key={r} fill="none" stroke="#262421" strokeWidth={i === 1 ? 1.2 : 0.8}
          points={Array.from({ length: 24 }, (_, k) => { const a = (k * 15 * Math.PI) / 180; return `${CX + r * Math.cos(a)},${CY + r * Math.sin(a)}` }).join(' ')} />
      ))}
      {Array.from({ length: 24 }, (_, k) => {
        const a = (k * 15 * Math.PI) / 180
        return <line key={k} x1={CX} y1={CY} x2={CX + 395 * Math.cos(a)} y2={CY + 395 * Math.sin(a)} stroke="#0f1a26" strokeWidth={0.8} />
      })}

      {/* edges */}
      {EDGES.map((e, i) => {
        const a = byId[e.from], b = byId[e.to]
        if (!a || !b) return null
        const st = EDGE_STYLE[e.kind]
        const pa = pos(a), pb = pos(b)
        const d = edgePath(pa, pb, e.curve)
        // labels follow a left→right copy of the path so they never render mirrored
        const labelD = pb.x < pa.x ? edgePath(pb, pa, -(e.curve ?? 0)) : d
        const on = !linked || (linked.has(e.from) && linked.has(e.to) && (e.from === focus || e.to === focus))
        const id = `edge-${i}`
        const animated = e.kind === 'route' || e.kind === 'bridge' || e.kind === 'veto'
        return (
          <g key={id} opacity={on ? 1 : 0.08}>
            {e.label && <path id={`${id}-l`} d={labelD} fill="none" stroke="none" />}
            <path id={id} d={d} fill="none" stroke={st.color} strokeWidth={st.width} strokeDasharray={st.dash} strokeOpacity={e.kind === 'report' ? 0.9 : 0.75} />
            {animated && on && (
              <circle r={e.kind === 'bridge' ? 3 : 2.4} fill={st.color}>
                <animateMotion dur={`${2.6 + (i % 5) * 0.5}s`} repeatCount="indefinite" begin={`${(i % 7) * 0.4}s`}><mpath href={`#${id}`} /></animateMotion>
              </circle>
            )}
            {e.label && on && (focus || e.kind === 'route' || e.kind === 'bridge') && (
              <text fontSize="11" fontFamily="IBM Plex Sans Condensed" fill={st.color} opacity={0.95} dy={-3}>
                <textPath href={`#${id}-l`} startOffset="50%" textAnchor="middle">{e.label}</textPath>
              </text>
            )}
          </g>
        )
      })}

      {/* live inbox traffic */}
      {live.map((m, i) => {
        const id = `live-${i}`
        return (
          <g key={id} opacity={linked && !(linked.has(m.from) && linked.has(m.to)) ? 0.1 : 1}>
            <path id={id} d={edgePath(pos(byId[m.from]), pos(byId[m.to]), 70)} fill="none" stroke="#fb923c" strokeWidth={1} strokeOpacity={0.45} />
            <circle r={3.2} fill="#fb923c"><animateMotion dur="2.2s" repeatCount="indefinite" begin={`${i * 0.3}s`}><mpath href={`#${id}`} /></animateMotion></circle>
            <title>{`${m.type}: ${m.from} → ${m.to}`}</title>
          </g>
        )
      })}

      {/* hub */}
      <g onClick={() => setFocus(focus === 'orchestrator' ? null : 'orchestrator')} className="cursor-pointer">
        <circle cx={CX} cy={CY} r={78} fill="url(#hubGlow)" />
        {[0, 1].map(k => (
          <circle key={k} cx={CX} cy={CY} r={48} fill="none" stroke="#d4af37" strokeOpacity={0.5}>
            <animate attributeName="r" from="48" to="86" dur="3s" begin={`${k * 1.5}s`} repeatCount="indefinite" />
            <animate attributeName="stroke-opacity" from="0.5" to="0" dur="3s" begin={`${k * 1.5}s`} repeatCount="indefinite" />
          </circle>
        ))}
        <polygon fill="#14110a" stroke="#d4af37" strokeWidth={1.6}
          points={Array.from({ length: 6 }, (_, k) => { const a = ((k * 60 - 90) * Math.PI) / 180; return `${CX + 50 * Math.cos(a)},${CY + 50 * Math.sin(a)}` }).join(' ')} />
        <polygon fill="none" stroke="#d4af37" strokeOpacity={0.35}
          points={Array.from({ length: 6 }, (_, k) => { const a = ((k * 60 - 90) * Math.PI) / 180; return `${CX + 40 * Math.cos(a)},${CY + 40 * Math.sin(a)}` }).join(' ')} />
        <text x={CX} y={CY - 4} textAnchor="middle" fill="#f4f3f1" fontSize="12" fontWeight="600" fontFamily="IBM Plex Sans Condensed">ORCHESTRATOR</text>
        <text x={CX} y={CY + 9} textAnchor="middle" fill="#d4af37" fontSize="10.5" fontFamily="IBM Plex Sans Condensed">.claude/inbox/</text>
        <text x={CX} y={CY + 20} textAnchor="middle" fill="#9b958d" fontSize="10" fontFamily="IBM Plex Sans Condensed">5-MIN CYCLE</text>
      </g>

      {/* nodes */}
      {NODES.filter(n => n.size !== 'xl').map(n => {
        const { x, y } = pos(n)
        const [w, h] = SIZE[n.size ?? 'md']
        const col = TEAM[n.team].color
        const dim = linked && !linked.has(n.id)
        const sc = statusColor(agents[n.id]?.status)
        const sel = focus === n.id
        return (
          <g key={n.id} transform={`translate(${x - w / 2},${y - h / 2})`} opacity={dim ? 0.2 : 1}
            onClick={() => setFocus(sel ? null : n.id)} className="cursor-pointer">
            <rect width={w} height={h} fill={sel ? '#2a2410' : '#0f0e0d'} stroke={col} strokeWidth={sel ? 1.8 : 1} strokeOpacity={0.9} />
            <path d={`M0,6 L0,0 L6,0 M${w - 6},${h} L${w},${h} L${w},${h - 6}`} stroke={col} strokeWidth={2} fill="none" />
            {n.team === 'veto' && <rect x={w - 14} y={3} width={11} height={7} fill="#ef4444" opacity={0.85} />}
            {n.team === 'veto' && <text x={w - 8.5} y={9} textAnchor="middle" fontSize="7" fill="#0a0a09" fontWeight="600" fontFamily="IBM Plex Sans Condensed">V</text>}
            <text x={w / 2} y={n.sub ? h / 2 - 2 : h / 2 + 4.5} textAnchor="middle" fill="#f4f3f1" fontSize={n.size === 'sm' ? 11 : 12.5} fontWeight="600" fontFamily="IBM Plex Sans Condensed">{n.label}</text>
            {n.sub && <text x={w / 2} y={h / 2 + 10.5} textAnchor="middle" fill={col} fontSize="9.5" fontFamily="IBM Plex Sans Condensed">{n.sub}</text>}
            {sc && <circle cx={6} cy={h - 6} r={2.6} fill={sc} />}
          </g>
        )
      })}
    </svg>
  )
}

/* ─────────────────────────────── DAO ⇄ Forge ─────────────────────────────── */

interface Lane { y: number; label: string; dir: 1 | -1; color: string; daoEnd: string; forgeEnd: string }
const LANES: Lane[] = [
  { y: 186, label: 'PIZZA_ALERT', dir: -1, color: '#fb923c', daoEnd: 'veto cell', forgeEnd: 'bridge.send_pizza_alert' },
  { y: 216, label: 'PIZZA_CANCELLED', dir: 1, color: '#ef4444', daoEnd: '*_enforcement.py', forgeEnd: 'get_pizza_cancellation' },
  { y: 246, label: 'PIZZA_STATUS', dir: -1, color: '#9fb86a', daoEnd: 'enforcement reads', forgeEnd: 'decomposed · baking' },
  { y: 300, label: 'PIZZA_REQUEST', dir: 1, color: '#d4af37', daoEnd: 'dispatch_to_maestro.py', forgeEnd: 'bridge.get_pizza_requests' },
  { y: 330, label: 'PIZZA_COMPLETED', dir: -1, color: '#34d399', daoEnd: 'orchestrator', forgeEnd: 'dao_report' },
  { y: 432, label: 'PIZZA_VERIFIED / REJECTED', dir: 1, color: '#9887ef', daoEnd: 'qa_verifier', forgeEnd: 'archive' },
]

function Box({ x, y, w, h, label, sub, color, dashed, small }: { x: number; y: number; w: number; h: number; label: string; sub?: string; color: string; dashed?: boolean; small?: boolean }) {
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} fill="#0f0e0d" stroke={color} strokeDasharray={dashed ? '4 3' : undefined} />
      <path d={`M${x},${y + 5} L${x},${y} L${x + 5},${y} M${x + w - 5},${y + h} L${x + w},${y + h} L${x + w},${y + h - 5}`} stroke={color} strokeWidth={2} fill="none" />
      <text x={x + w / 2} y={sub ? y + h / 2 - 2 : y + h / 2 + 4.5} textAnchor="middle" fill={dashed ? '#b4afa8' : '#f4f3f1'} fontSize={small ? 11 : 12.5} fontWeight="600" fontFamily="IBM Plex Sans Condensed">{label}</text>
      {sub && <text x={x + w / 2} y={y + h / 2 + 10.5} textAnchor="middle" fill={color} fontSize="9.5" fontFamily="IBM Plex Sans Condensed">{sub}</text>}
    </g>
  )
}

function Arrow({ d, color = '#827c74', dashed }: { d: string; color?: string; dashed?: boolean }) {
  return <path d={d} fill="none" stroke={color} strokeWidth={1.1} strokeDasharray={dashed ? '4 3' : undefined} markerEnd="url(#arrow)" />
}

function ForgeWiring({ slices }: { slices: string[] }) {
  const forge = '#d4af37', dao = '#fb923c', bridge = '#9fb86a'
  return (
    <svg viewBox="0 0 1200 700" className="w-full h-auto max-h-[calc(100vh-190px)]" role="img" aria-label="BoringDAO and PizzaForge wiring">
      <defs>
        <marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M0,0 L8,4 L0,8 z" fill="#9b958d" />
        </marker>
      </defs>
      {/* zone frames */}
      {[
        { x: 16, w: 370, label: 'BORING DAO', sub: 'GOVERNANCE · BUSINESS LOGIC', c: dao },
        { x: 400, w: 400, label: 'COMMS BRIDGE', sub: 'JSON MESSAGE BUS', c: bridge },
        { x: 814, w: 370, label: 'PIZZAFORGE', sub: 'CODING FACTORY · KITCHEN', c: forge },
      ].map(z => (
        <g key={z.label}>
          <rect x={z.x} y={16} width={z.w} height={588} fill={z.c} fillOpacity={0.025} stroke={z.c} strokeOpacity={0.35} />
          <rect x={z.x} y={16} width={z.w} height={26} fill={z.c} fillOpacity={0.1} />
          <text x={z.x + 10} y={34} fill={z.c} fontSize="14" fontWeight="600" fontFamily="IBM Plex Sans Condensed" letterSpacing="1">{z.label}</text>
          <text x={z.x + z.w - 10} y={34} textAnchor="end" fill={z.c} fillOpacity={0.6} fontSize="10.5" fontFamily="IBM Plex Sans Condensed">{z.sub}</text>
        </g>
      ))}

      {/* DAO internals */}
      <Box x={140} y={56} w={120} h={32} label="FOUNDER" sub="override any veto" color={dao} />
      {['CEO', 'CTO', 'COO', 'CIO'].map((l, i) => <Box key={l} x={34 + i * 86} y={110} w={76} h={26} label={l} color="#d4af37" small />)}
      <rect x={30} y={172} width={322} height={86} fill="#ef4444" fillOpacity={0.05} stroke="#ef4444" strokeOpacity={0.5} strokeDasharray="4 3" />
      <text x={38} y={184} fill="#ef4444" fontSize="10" fontFamily="IBM Plex Sans Condensed">VETO CELL · *_enforcement.py every cycle</text>
      {['CFO', 'CISO', 'CRO'].map((l, i) => <Box key={l} x={44 + i * 102} y={196} w={88} h={30} label={l} sub={['budget', 'security', 'risk'][i]} color="#ef4444" small />)}
      <Arrow d="M200,88 L200,108" />
      <Box x={110} y={282} w={180} h={60} label="ORCHESTRATOR" sub="scheduler.sh → runner · 5 min" color="#d4af37" />
      <Arrow d="M200,136 L200,280" color="#d4af37" dashed />
      <text x={206} y={272} fill="#9b958d" fontSize="10" fontFamily="IBM Plex Sans Condensed">COO supervises</text>
      {['PM', 'DEVS', 'QA VERIFIER'].map((l, i) => <Box key={l} x={36 + i * 112} y={416} w={100} h={30} label={l} sub={['TASK_REQUEST', 'lead + 3', 'delivery gate'][i]} color="#e5c766" small />)}
      <Arrow d="M150,342 L86,414" /><Arrow d="M200,342 L198,414" /><Arrow d="M250,342 L308,414" />
      <Box x={36} y={480} w={150} h={28} label="ECONOMIST CELL" sub="iron triangle · 4 agents" color="#9887ef" small />
      <Box x={198} y={480} w={150} h={28} label="CISO CELL" sub="7 security agents" color="#f87171" small />

      {/* Bridge: inbox cylinder + lanes */}
      <g opacity={0.9}>
        <rect x={548} y={160} width={104} height={300} fill="#9fb86a" fillOpacity={0.06} stroke="none" />
        <ellipse cx={600} cy={160} rx={52} ry={12} fill="#121110" stroke={bridge} strokeOpacity={0.7} />
        <path d="M548,160 L548,460 A52,12 0 0,0 652,460 L652,160" fill="none" stroke={bridge} strokeOpacity={0.7} />
        <text x={600} y={142} textAnchor="middle" fill={bridge} fontSize="11.5" fontWeight="600" fontFamily="IBM Plex Sans Condensed">.claude/inbox/*.json</text>
        <text x={600} y={490} textAnchor="middle" fill="#9b958d" fontSize="10" fontFamily="IBM Plex Sans Condensed">M1: new/ → processing/ → done/</text>
        <text x={600} y={502} textAnchor="middle" fill="#9b958d" fontSize="10" fontFamily="IBM Plex Sans Condensed">2 bridge modules → merge into 1</text>
      </g>
      {LANES.map((l, i) => {
        const id = `lane-${i}`
        const d = l.dir === 1 ? `M352,${l.y} L836,${l.y}` : `M836,${l.y} L352,${l.y}`
        return (
          <g key={id}>
            <path id={id} d={d} stroke={l.color} strokeOpacity={0.55} strokeWidth={1.3} fill="none" markerEnd="url(#arrow)" />
            <text x={470} y={l.y - 4} textAnchor="middle" fill={l.color} fontSize="11" fontWeight="600" fontFamily="IBM Plex Sans Condensed">{l.dir === 1 ? '▶' : '◀'} {l.label}</text>
            <text x={730} y={l.y - 4} textAnchor="middle" fill="#9b958d" fontSize="9.5" fontFamily="IBM Plex Sans Condensed">{l.dir === 1 ? l.forgeEnd : l.daoEnd}</text>
            {[0, 1].map(k => (
              <rect key={k} width={7} height={5} y={-2.5} x={-3.5} fill={l.color}>
                <animateMotion dur={`${3 + (i % 3) * 0.6}s`} begin={`${k * 1.6 + i * 0.3}s`} repeatCount="indefinite" rotate="auto"><mpath href={`#${id}`} /></animateMotion>
              </rect>
            ))}
          </g>
        )
      })}
      {/* short connectors from lanes into DAO nodes */}
      <path d="M352,186 L352,246" stroke="#ef4444" strokeOpacity={0.5} />
      <path d="M290,300 L352,300 M290,330 L352,330" stroke="#d4af37" strokeOpacity={0.5} />
      <path d="M336,416 L336,432 L352,432" stroke="#9887ef" strokeOpacity={0.6} fill="none" />

      {/* Forge internals: bus + bake graph */}
      <path d="M836,74 L836,530" stroke={forge} strokeOpacity={0.6} strokeWidth={2} />
      <text x={842} y={540} fill="#9b958d" fontSize="10" fontFamily="IBM Plex Sans Condensed">kitchen/dao_bridge</text>
      <Box x={930} y={56} w={140} h={34} label="MAESTRO" sub="maestro_start · decompose" color={forge} />
      <path d="M836,73 L928,73" stroke={forge} strokeOpacity={0.6} />
      {['PREP', 'CRUST', 'PROBE', 'CLOCK'].map((l, i) => <Box key={l} x={852 + i * 82} y={118} w={74} h={30} label={l} sub={['cost', 'quality', 'blockers', 'forecast'][i]} color={forge} small />)}
      <Arrow d="M1000,90 L1000,116" />
      <Box x={930} y={176} w={140} h={32} label="IRON △ SCORE" sub="maestro_score ≥ 60 ?" color="#ef4444" />
      <Arrow d="M1000,148 L1000,174" />
      <Box x={1086} y={176} w={86} h={32} label="CFO GATE" sub="not wired" color="#fb923c" dashed small />
      <Arrow d="M1070,192 L1084,192" dashed color="#fb923c" />
      <text x={1176} y={232} textAnchor="end" fill="#ef4444" fontSize="10" fontFamily="IBM Plex Sans Condensed">score &lt; 60 → burnt → AAR</text>
      <path d="M1070,200 C1180,240 1180,380 1070,388" fill="none" stroke="#ef4444" strokeOpacity={0.5} strokeDasharray="4 3" markerEnd="url(#arrow)" />
      <Arrow d="M1000,208 L1000,236" />
      <Box x={930} y={238} w={140} h={28} label="SPAWN DEVS" sub="PIZZA_STATUS · baking" color={forge} small />
      {['LEO', 'DON', 'RAPH', 'MIKEY'].map((l, i) => <Box key={l} x={862 + i * 70} y={290} w={62} h={28} label={l} sub={['arch', 'backend', 'QA', 'frontend'][i]} color="#34d399" small />)}
      <Arrow d="M1000,266 L1000,288" />
      <text x={1000} y={334} textAnchor="middle" fill="#9b958d" fontSize="10" fontFamily="IBM Plex Sans Condensed">dev_loop · parallel in pizzaslice/</text>
      <Box x={930} y={342} w={140} h={26} label="MERGE WORK" color={forge} small />
      <Arrow d="M1000,318 L1000,340" />
      <Box x={930} y={378} w={140} h={26} label="AAR" sub="after-action review" color={forge} small />
      <Arrow d="M1000,368 L1000,376" />
      <Box x={930} y={414} w={140} h={28} label="DAO REPORT" sub="→ finalize_bake" color="#34d399" small />
      <Arrow d="M1000,404 L1000,412" />
      <path d="M930,428 L860,428 L860,330 L838,330" fill="none" stroke="#34d399" strokeOpacity={0.6} />
      <path d="M836,300 L928,300" stroke={forge} strokeOpacity={0.35} strokeDasharray="2 3" />
      {/* workspaces */}
      <rect x={852} y={462} width={318} height={126} fill="#0f0e0d" stroke="#3b3834" />
      <text x={862} y={478} fill={forge} fontSize="11" fontWeight="600" fontFamily="IBM Plex Sans Condensed">PIZZASLICES · one workspace per pizza</text>
      {slices.slice(0, 8).map((s, i) => (
        <g key={s} transform={`translate(${862 + (i % 2) * 154},${488 + Math.floor(i / 2) * 22})`}>
          <rect width={146} height={17} fill="#121110" stroke="#262421" />
          <text x={6} y={12} fill="#d3d0cb" fontSize="10.5" fontFamily="IBM Plex Sans Condensed">▣ {s.length > 20 ? s.slice(0, 19) + '…' : s}</text>
        </g>
      ))}

      {/* shared substrate */}
      <rect x={16} y={620} width={1168} height={64} fill="#161513" stroke="#3b3834" />
      <text x={26} y={636} fill="#9b958d" fontSize="11" fontWeight="600" fontFamily="IBM Plex Sans Condensed" letterSpacing="1">SHARED SUBSTRATE</text>
      {['cost_logs/', 'alerts/', 'status/', 'memory/decisions.log', 'boringdao.db', 'pizza-archive/', 'checkpoints/', 'Flask :8765 → THIS CONSOLE'].map((s, i) => (
        <g key={s} transform={`translate(${26 + i * 144},${646})`}>
          <rect width={136} height={26} fill="#0f0e0d" stroke={i === 7 ? '#d4af37' : '#3b3834'} />
          <text x={68} y={17} textAnchor="middle" fill={i === 7 ? '#d4af37' : '#b4afa8'} fontSize="11" fontFamily="IBM Plex Sans Condensed">{s}</text>
        </g>
      ))}
    </svg>
  )
}

/* ─────────────────────────────── page ─────────────────────────────── */

const FALLBACK_SLICES = ['api-endpoints', 'auth-module', 'auth-system-34', 'e2e-test-auth', 'e2e-test-db-pool', 'test-project-1']

export default function ArchitecturePage() {
  const [view, setView] = useState<'web' | 'wiring'>('web')
  const [focus, setFocus] = useState<string | null>(null)
  const agentsF = useCallback(() => fetchAgents(), [])
  const msgsF = useCallback(() => fetchMessages(), [])
  const pizzasF = useCallback(() => fetchPizzas(), [])
  const { data: agentsRaw, error: agentsErr } = usePolling(agentsF, 8000, {} as any)
  const { data: msgsRaw } = usePolling(msgsF, 8000, [] as any)
  const { data: pizzasRaw } = usePolling(pizzasF, 15000, {} as any)

  const agents: Record<string, any> = useMemo(() => {
    const src = agentsRaw?.agents ?? {}
    return Object.fromEntries(Object.entries(src).map(([k, v]) => [norm(k), v]))
  }, [agentsRaw])
  const messages: any[] = Array.isArray(msgsRaw) ? msgsRaw : []
  const slices: string[] = useMemo(() => {
    const list = Array.isArray(pizzasRaw) ? pizzasRaw : Object.values(pizzasRaw ?? {})
    const names = list.map((p: any) => p?.name ?? p?.pizza_id).filter(Boolean)
    return names.length ? names : FALLBACK_SLICES
  }, [pizzasRaw])

  const node = focus ? NODES.find(n => n.id === focus) : null
  const ins = focus ? EDGES.filter(e => e.to === focus) : []
  const outs = focus ? EDGES.filter(e => e.from === focus) : []
  const name = (id: string) => NODES.find(n => n.id === id)?.label ?? id
  const teamCounts = useMemo(() => {
    const c: Partial<Record<Team, number>> = {}
    NODES.forEach(n => { c[n.team] = (c[n.team] ?? 0) + 1 })
    return c
  }, [])

  return (
    <div className="flex flex-1 overflow-hidden">
      <main className="flex-1 overflow-y-auto p-4 space-y-3">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
                        <h1 className="hud-title text-xl text-slate-50">{view === 'web' ? 'Command Web' : 'DAO ⇄ Forge Wiring'}</h1>
            <p className="text-sm text-slate-400 max-w-2xl">
              {view === 'web'
                ? 'The Orchestrator sits in the middle of the web: every 5 minutes it sweeps the inbox and routes each message along a thread. Click any node to trace its wiring.'
                : 'BoringDAO decides, the inbox carries, PizzaForge bakes. The two sides share nothing except JSON messages and the shared substrate.'}
            </p>
          </div>
          <div className="flex border border-slate-700">
            {([['web', 'Spider web · org'], ['wiring', 'DAO ⇄ Forge']] as const).map(([id, label]) => (
              <button key={id} onClick={() => setView(id)}
                className={`px-3 py-1.5 font-mono text-xs uppercase tracking-wider ${view === id ? 'bg-indigo-400/15 text-indigo-300' : 'text-slate-500 hover:text-slate-300'}`}>
                {label}
              </button>
            ))}
          </div>
        </div>
        <Panel className="p-2">
          {view === 'web'
            ? <SpiderWeb focus={focus} setFocus={setFocus} agents={agents} messages={messages} />
            : <ForgeWiring slices={slices} />}
        </Panel>
      </main>

      <aside className="w-[330px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        <Panel>
          <SectionTitle>Uplink</SectionTitle>
          <div className="font-mono text-xs space-y-1">
            <div className="flex justify-between"><span className="text-slate-500">AGENT STATUS</span><span className={agentsErr ? 'text-red-400' : 'text-emerald-400'}>{agentsErr ? 'OFFLINE · modeled' : `${Object.keys(agents).length} reporting`}</span></div>
            <div className="flex justify-between"><span className="text-slate-500">INBOX TRAFFIC</span><span className="text-hazard">{messages.length} msgs</span></div>
          </div>
        </Panel>

        {view === 'web' && (
          <Panel>
            <SectionTitle>{node ? 'Target Intel' : 'Select a node'}</SectionTitle>
            {node ? (
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2" style={{ background: TEAM[node.team].color }} />
                  <span className="hud-title text-lg text-slate-100">{node.label}</span>
                </div>
                <p className="font-mono text-2xs uppercase" style={{ color: TEAM[node.team].color }}>{TEAM[node.team].name}</p>
                <p className="text-sm text-slate-300">{node.role}</p>
                {node.path && <p className="font-mono text-2xs text-indigo-300 break-all">{node.path}</p>}
                {agents[node.id] && (
                  <p className="font-mono text-2xs text-slate-400">LIVE: {agents[node.id].status} {agents[node.id].activity && `· ${agents[node.id].activity}`}</p>
                )}
                {[['INBOUND', ins, 'from'], ['OUTBOUND', outs, 'to']].map(([title, list, key]) => (list as Edge[]).length > 0 && (
                  <div key={title as string}>
                    <p className="font-mono text-2xs text-slate-500 mt-2 mb-1">{title as string}</p>
                    <ul className="space-y-0.5 font-mono text-2xs">
                      {(list as Edge[]).map((e, i) => (
                        <li key={i} className="flex justify-between gap-2">
                          <button className="text-slate-300 hover:text-indigo-300" onClick={() => setFocus(e[key as 'from' | 'to'])}>{name(e[key as 'from' | 'to'])}</button>
                          <span style={{ color: EDGE_STYLE[e.kind].color }}>{e.label ?? EDGE_STYLE[e.kind].name.toLowerCase()}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
                <button onClick={() => setFocus(null)} className="mt-2 font-mono text-2xs text-slate-500 hover:text-slate-300">✕ CLEAR TRACE</button>
              </div>
            ) : (
              <p className="text-sm text-slate-400">Click the hub or any agent to light up only its threads. Orange packets are live messages read from the inbox.</p>
            )}
          </Panel>
        )}

        <Panel>
          <SectionTitle>Orchestrator Routing Map</SectionTitle>
          <table className="w-full text-2xs">
            <tbody>
              {[
                ['TASK_REQUEST', 'assignee · default PM'],
                ['FOUNDER_QUERY', 'target or council ×8 parallel'],
                ['COST_ESTIMATE_REQUEST', 'CFO'],
                ['SECURITY_REVIEW', 'CISO'],
                ['RISK_ASSESSMENT', 'CRO'],
                ['LEGAL_REVIEW', 'Legal'],
                ['→ PizzaForge', 'dispatch_to_maestro.py'],
                ['PIZZA_STATUS', 'CFO/CISO/CRO enforcement'],
              ].map(([k, v]) => (
                <tr key={k} className="border-b border-slate-800/60">
                  <td className="py-1 pr-2 text-indigo-300">{k}</td><td className="py-1 text-slate-400">{v}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="font-mono text-2xs text-slate-500 mt-2">CYCLE: inbox 5 min · ping 30 min · daily report 17:00 UTC</p>
        </Panel>

        <Panel>
          <SectionTitle>Legend</SectionTitle>
          <div className="space-y-1 font-mono text-2xs">
            {view === 'web' && (Object.keys(TEAM) as Team[]).filter(t => t !== 'hub').map(t => (
              <div key={t} className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 border" style={{ borderColor: TEAM[t].color }} />
                <span className="text-slate-300 flex-1">{TEAM[t].name}</span>
                <span className="text-slate-600">{teamCounts[t] ?? 0}</span>
              </div>
            ))}
            <div className="pt-1 mt-1 border-t border-slate-800 space-y-1">
              {(Object.keys(EDGE_STYLE) as EdgeKind[]).map(k => (
                <div key={k} className="flex items-center gap-2">
                  <svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke={EDGE_STYLE[k].color} strokeWidth={1.5} strokeDasharray={EDGE_STYLE[k].dash} /></svg>
                  <span className="text-slate-400">{EDGE_STYLE[k].name}</span>
                </div>
              ))}
              <div className="flex items-center gap-2"><span className="w-[22px] text-center text-hazard">●</span><span className="text-slate-400">Live inbox message</span></div>
            </div>
          </div>
        </Panel>
      </aside>
    </div>
  )
}
