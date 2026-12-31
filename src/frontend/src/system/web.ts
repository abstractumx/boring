// Command Web model: every agent and store, how they are wired, and the flows that run across them.
//
// Two orchestrators, one channel (D-023):
//   Orchestrator DAO    the Founder's only point of contact; the C-level sit around it.
//   Orchestrator Forge  Maestro in the code; the kitchen works around it.
// The Founder never addresses PizzaForge. Only Orchestrator DAO ⇄ Orchestrator Forge crosses the boundary.
//
// Wiring sourced from .claude/orchestrator/{orchestrator_runner.py, dispatch_to_maestro.py, *_enforcement.py},
// src/backend/bridge/bridge.py and src/backend/pizzaforge/kitchen/bake_graph.py.

export type V3 = [number, number, number]
export type TeamId = 'founder' | 'core' | 'table' | 'delivery' | 'security' | 'economy' | 'records' | 'kitchen' | 'forgeStore'
export type EdgeKind = 'contact' | 'table' | 'bridge' | 'command' | 'matrix' | 'record' | 'escalation'

export interface WebNode { id: string; label: string; team: TeamId; role: string; path?: string; veto?: string; lead?: boolean; p: V3 }
export interface WebEdge { from: string; to: string; kind: EdgeKind }
export interface FlowStep { from: string[]; to: string[]; msg: string; note: string }
export interface Flow { id: string; name: string; state: 'Built' | 'Partly built' | 'Target'; summary: string; steps: FlowStep[] }

// The sphere is cut at x = DIVIDE: BoringDAO takes 61.8% of the diameter, PizzaForge 38.2%.
export const DIVIDE = 0.236
const DAO_CORE: V3 = [-0.38, 0, 0]
const FORGE_CORE: V3 = [0.62, 0, 0]
export const TABLE_RING = { c: DAO_CORE, r: 0.36 }
export const KITCHEN_RING = { c: FORGE_CORE, r: 0.25 }

// Team colours: brass for the people the Founder deals with, four validated categorical hues for the
// teams below them (blue, orange, aqua, violet on the dark surface), neutral for stores.
export const TEAMS: Record<TeamId, { name: string; color: string }> = {
  founder: { name: 'Founder', color: 'brass' },
  core: { name: 'Orchestrators', color: 'brass' },
  table: { name: 'C-level table', color: 'brass' },
  delivery: { name: 'Delivery', color: '#338ced' },
  security: { name: 'Security cell', color: '#e76624' },
  economy: { name: 'Workflow economy', color: '#00a888' },
  kitchen: { name: 'Forge kitchen', color: '#9887ef' },
  records: { name: 'DAO records', color: 'ink-3' },
  forgeStore: { name: 'Forge workspaces', color: 'ink-3' },
}

export const EDGE_KINDS: Record<EdgeKind, { name: string; color: string; dash?: number[]; width: number }> = {
  contact: { name: 'Founder’s line', color: 'brass', width: 2 },
  table: { name: 'Orchestrator DAO to the table', color: 'brass', width: 1.2 },
  bridge: { name: 'The one channel to PizzaForge', color: 'brass-hi', width: 2.4 },
  command: { name: 'Chain of command', color: 'ink-3', width: 1 },
  matrix: { name: 'Matrix reporting', color: 'ink-3', dash: [2, 4], width: 1 },
  record: { name: 'Writes to a store', color: 'ink-3', dash: [1, 4], width: 1 },
  escalation: { name: 'Escalation', color: 'warn', dash: [5, 4], width: 1.2 },
}

/* ── Placement ─────────────────────────────────────────────────────────────── */

const norm = (v: V3): V3 => { const l = Math.hypot(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l] }
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

// A ring around a core, in the plane that faces the other side (perpendicular to the x axis).
const ring = (ringDef: { c: V3; r: number }, n: number, i: number, phase = 0): V3 => {
  const t = phase + (i / n) * Math.PI * 2
  return [ringDef.c[0], ringDef.c[1] + ringDef.r * Math.cos(t), ringDef.c[2] + ringDef.r * Math.sin(t)]
}

// A cluster on the sphere surface: golden-angle spiral inside a cap around `centre`, the lead first.
const cap = (centre: V3, spreadDeg: number, n: number, i: number): V3 => {
  const c = norm(centre)
  const u = norm(cross(c, Math.abs(c[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]))
  const v = cross(c, u)
  const r = (spreadDeg * Math.PI / 180) * Math.sqrt((i + 0.35) / n)
  const th = i * 2.39996
  const s = Math.sin(r), k = Math.cos(r)
  return norm([c[0] * k + (u[0] * Math.cos(th) + v[0] * Math.sin(th)) * s,
    c[1] * k + (u[1] * Math.cos(th) + v[1] * Math.sin(th)) * s,
    c[2] * k + (u[2] * Math.cos(th) + v[2] * Math.sin(th)) * s])
}

type Row = [id: string, label: string, role: string, path?: string, veto?: string]
const A = '.claude/agents/'

const TABLE: Row[] = [
  ['ceo', 'CEO', 'Strategy and goals, set with CFO, CISO and CRO. Supervises PM and Marketing.', `${A}ceo/`],
  ['coo', 'COO', 'Operations strategy. Supervises the Orchestrator DAO and the Workflow Economist.', `${A}coo/`],
  ['cto', 'CTO', 'Architecture and tech roadmap. Supervises the Lead Developer and QA.', `${A}cto/`],
  ['cio', 'CIO', 'IT infrastructure strategy. The CISO attests to the security of what it builds.', `${A}cio/`],
  ['ciso', 'CISO', 'Security veto over technical decisions. Matrix: CIO for IT security, CRO for compliance. Runs a seven-agent cell.', `${A}ciso/`, 'security'],
  ['cro', 'CRO', 'Risk veto. Enterprise risk and compliance; takes legal and regulatory risk straight to the Founder.', `${A}cro/`, 'risk'],
  ['cfo', 'CFO', 'Financial veto over anything above the cost threshold. Answers cost requests; can stop a pizza that is over budget.', `${A}cfo/`, 'financial'],
  ['legal', 'Legal', 'Legal Counsel. Reviews licences, IP and regulation; can place a narrow legal hold. Matrix: CRO.', `${A}legal/`, 'legal hold'],
]
const DELIVERY: Row[] = [
  ['pm', 'PM', 'Writes PRDs. Default assignee of a TASK_REQUEST with no assignee.', `${A}pm/`],
  ['lead_dev', 'Lead Dev', 'Implements features and supervises Dev 1 to 3.', `${A}developers/`],
  ['qa', 'QA', 'Testing and reliability; reports cost to the CFO and findings to the CISO.', `${A}qa/`],
  ['marketing', 'Marketing', 'Campaigns, inside the CFO budget and CRO compliance.', `${A}marketing/`],
  ['dev_1', 'Dev 1', 'Full-stack developer.', `${A}developers/dev_1/`],
  ['dev_2', 'Dev 2', 'Full-stack developer.', `${A}developers/dev_2/`],
  ['dev_3', 'Dev 3', 'Full-stack developer.', `${A}developers/dev_3/`],
  ['qa_verifier', 'QA Verifier', 'Delivery gate: validates a completed pizza before it is accepted.', `${A}qa_verifier/`],
]
const SECURITY: Row[] = [
  ['security_architect', 'Sec Architect', 'Threat modelling and secure design patterns.', `${A}ciso/security_architect/`],
  ['security_analyst', 'Sec Analyst', 'Vulnerability assessment and code review.', `${A}ciso/security_analyst/`],
  ['incident_responder', 'Incident Resp', 'Detection, triage, response and recovery.', `${A}ciso/incident_responder/`],
  ['grc_specialist', 'GRC', 'Governance, compliance and audit coordination.', `${A}ciso/grc_specialist/`],
  ['security_risk_compliance', 'Risk & Compl', 'Risk scoring and policy enforcement.', `${A}ciso/security_risk_compliance/`],
  ['threat_intelligence_monitoring', 'Threat Intel', 'CVE and supply-chain monitoring.', `${A}ciso/threat_intelligence_monitoring/`],
  ['vuln_management_pentest', 'Pentest', 'Security testing and exploit verification.', `${A}ciso/vuln_management_pentest/`],
]
const ECONOMY: Row[] = [
  ['workflow_economist', 'Economist', 'Optimises the iron triangle: cost, time, done. Supervises four specialists.', `${A}workflow_economist/`],
  ['bottleneck_diagnostician', 'Bottleneck', 'Finds workflow bottlenecks and delays.', `${A}workflow_economist/bottleneck_diagnostician/`],
  ['quality_guardian', 'Quality', 'Monitors quality metrics.', `${A}workflow_economist/quality_guardian/`],
  ['resource_allocator', 'Allocator', 'Distributes agents and capacity.', `${A}workflow_economist/resource_allocator/`],
  ['workflow_forecaster', 'Forecaster', 'Predicts workflow outcomes.', `${A}workflow_economist/workflow_forecaster/`],
]
const RECORDS: Row[] = [
  ['war_room', 'War Room', 'Where the Orchestrator DAO files each seat’s reply. The Round Table reads from here.', '.claude/war_room/'],
  ['alerts', 'Alerts', 'Escalations, budget alerts and governance decisions waiting for the Founder.', '.claude/alerts/'],
  ['decisions', 'Decision Log', 'Append-only record of every decision.', '.claude/memory/decisions.log'],
  ['cost_logs', 'Cost Logs', 'Token and cost ledger, owned by the CFO.', '.claude/cost_logs/'],
  ['hooks', 'Hooks', 'Claude Code hooks: budget guard, cost log, inbox validators. CIO domain.', '.claude/hooks/'],
]
const CONSULTANTS: Row[] = [
  ['prep', 'Prep', 'Token budget for the bake.', 'kitchen/agents/'],
  ['crust', 'Crust', 'Quality bar for the bake.', 'kitchen/agents/'],
  ['probe', 'Probe', 'Scouts blockers before work starts.', 'kitchen/agents/'],
  ['clock', 'Clock', 'Schedule forecast.', 'kitchen/agents/'],
]
const TURTLES: Row[] = [
  ['leonardo', 'Leonardo', 'Developer: architecture slices.', 'kitchen/bake_graph.py'],
  ['donatello', 'Donatello', 'Developer: backend slices.', 'kitchen/bake_graph.py'],
  ['raphael', 'Raphael', 'Developer: test and QA slices.', 'kitchen/bake_graph.py'],
  ['michelangelo', 'Michelangelo', 'Developer: frontend slices.', 'kitchen/bake_graph.py'],
]
const FORGE_STORE: Row[] = [
  ['pizzaslices', 'Pizzaslices', 'One isolated workspace per pizza, where code and tests are written.', 'src/backend/pizzaforge/pizzaslice/'],
  ['archive', 'Pizza Archive', 'Delivered, recycled and trashed pizzas.', 'src/backend/pizzaforge/pizza-archive/'],
  ['checkpoints', 'Checkpoints', 'Bake graph state between steps.', 'src/backend/pizzaforge/checkpoints/'],
]

const rows = (list: Row[], team: TeamId, place: (i: number) => V3): WebNode[] =>
  list.map(([id, label, role, path, veto], i) => ({ id, label, team, role, path, veto, lead: i === 0, p: place(i) }))

export const NODES: WebNode[] = [
  { id: 'founder', label: 'Founder', team: 'founder', p: norm([-0.5, 0.86, 0.1]),
    role: 'Final authority. Speaks to the Orchestrator DAO only, reads the C-level table, and can override any veto.' },
  { id: 'orchestrator', label: 'Orchestrator DAO', team: 'core', p: DAO_CORE, path: '.claude/orchestrator/orchestrator_runner.py',
    role: 'BoringDAO’s orchestrator and the Founder’s single point of contact. Drains the inbox, routes each message, enforces CFO, CISO, CRO and Legal directives, and hands approved work to the Orchestrator Forge.' },
  { id: 'maestro', label: 'Orchestrator Forge', team: 'core', p: FORGE_CORE, path: 'src/backend/pizzaforge/kitchen/agents/maestro.py',
    role: 'PizzaForge’s orchestrator (Maestro in the code). Receives PIZZA_REQUEST from the Orchestrator DAO, runs the bake graph, and reports back. Nothing else in PizzaForge talks to BoringDAO.' },
  ...rows(TABLE, 'table', i => ring(TABLE_RING, TABLE.length, i, Math.PI / 8)).map(n => ({ ...n, lead: false })),
  ...rows(DELIVERY, 'delivery', i => cap([-0.42, 0.42, 0.8], 34, DELIVERY.length, i)),
  ...rows(SECURITY, 'security', i => cap([-0.5, -0.52, 0.69], 31, SECURITY.length, i)),
  ...rows(ECONOMY, 'economy', i => cap([-0.55, 0.4, -0.73], 26, ECONOMY.length, i)),
  ...rows(RECORDS, 'records', i => cap([-0.6, -0.5, -0.62], 27, RECORDS.length, i)).map(n => ({ ...n, lead: false })),
  ...rows(CONSULTANTS, 'kitchen', i => ring(KITCHEN_RING, CONSULTANTS.length, i, Math.PI / 4)).map(n => ({ ...n, lead: false })),
  ...rows(TURTLES, 'kitchen', i => cap([0.9, 0.05, 0.42], 21, TURTLES.length, i)).map(n => ({ ...n, lead: false })),
  ...rows(FORGE_STORE, 'forgeStore', i => cap([0.82, -0.1, -0.56], 19, FORGE_STORE.length, i)).map(n => ({ ...n, lead: false })),
]

const each = (from: string, tos: string[], kind: EdgeKind): WebEdge[] => tos.map(to => ({ from, to, kind }))
const ids = (list: Row[]) => list.map(r => r[0])

export const SEATS = ids(TABLE)
const VETOERS = ['cfo', 'ciso', 'cro', 'legal']

export const EDGES: WebEdge[] = [
  { from: 'founder', to: 'orchestrator', kind: 'contact' },
  { from: 'orchestrator', to: 'maestro', kind: 'bridge' },
  ...each('orchestrator', SEATS, 'table'),
  // chain of command
  ...each('ceo', ['pm', 'marketing'], 'command'),
  ...each('cto', ['lead_dev', 'qa'], 'command'),
  ...each('lead_dev', ['dev_1', 'dev_2', 'dev_3'], 'command'),
  { from: 'qa', to: 'qa_verifier', kind: 'command' },
  ...each('ciso', ids(SECURITY), 'command'),
  { from: 'coo', to: 'workflow_economist', kind: 'command' },
  ...each('workflow_economist', ids(ECONOMY).slice(1), 'command'),
  { from: 'cio', to: 'hooks', kind: 'command' },
  ...each('maestro', [...ids(CONSULTANTS), ...ids(TURTLES)], 'command'),
  // matrix
  { from: 'ciso', to: 'cio', kind: 'matrix' }, { from: 'ciso', to: 'cro', kind: 'matrix' }, { from: 'legal', to: 'cro', kind: 'matrix' },
  // stores
  ...each('orchestrator', ['war_room', 'alerts', 'decisions'], 'record'),
  { from: 'cfo', to: 'cost_logs', kind: 'record' },
  ...each('maestro', ids(FORGE_STORE), 'record'),
  { from: 'alerts', to: 'founder', kind: 'escalation' },
]

/* ── Flows ─────────────────────────────────────────────────────────────────── */

const TURTLE_IDS = ids(TURTLES)

export const FLOWS: Flow[] = [
  {
    id: 'query', name: 'The Founder asks the table', state: 'Built',
    summary: 'A question goes to the Orchestrator DAO, which carries it to the seats and files what they answer.',
    steps: [
      { from: ['founder'], to: ['orchestrator'], msg: 'FOUNDER_QUERY', note: 'The console writes one envelope to the inbox, addressed to the table.' },
      { from: ['orchestrator'], to: SEATS, msg: 'routed in parallel', note: 'Each chosen seat answers once, with the whole thread as context. Parallel calls are capped by this machine.' },
      { from: SEATS, to: ['war_room'], msg: 'AGENT_RESPONSE', note: 'The Orchestrator DAO files each reply in the war room.' },
      { from: ['war_room'], to: ['founder'], msg: 'read back', note: 'The Round Table shows the replies. Nothing below the C-level is shown.' },
    ],
  },
  {
    id: 'direct', name: 'The Founder speaks to the Orchestrator DAO', state: 'Built',
    summary: 'The direct line: one question, one answer, nobody else copied.',
    steps: [
      { from: ['founder'], to: ['orchestrator'], msg: 'FOUNDER_QUERY', note: 'Addressed to the Orchestrator DAO alone.' },
      { from: ['orchestrator'], to: ['war_room'], msg: 'AGENT_RESPONSE', note: 'It answers from its own role and files the reply.' },
      { from: ['war_room'], to: ['founder'], msg: 'read back', note: 'Shown on the Orchestrator DAO tab.' },
    ],
  },
  {
    id: 'task', name: 'A task is assigned', state: 'Built',
    summary: 'The Orchestrator DAO gives a task to its assignee and, if approval is required, asks three veto holders.',
    steps: [
      { from: ['orchestrator'], to: ['pm'], msg: 'TASK_REQUEST', note: 'Goes to the named assignee; the PM when none is named. The result is saved under outputs/.' },
      { from: ['orchestrator'], to: ['cfo', 'ciso', 'cro'], msg: 'APPROVAL_REQUEST', note: 'Only when the task requires approval: three reviews in parallel.' },
      { from: ['cfo', 'ciso', 'cro'], to: ['orchestrator'], msg: 'APPROVAL_DECISION', note: 'Approved only if all three agree. Known defect G-60: tasks have no processed state and are re-run every cycle.' },
    ],
  },
  {
    id: 'review', name: 'A request is reviewed', state: 'Built',
    summary: 'Cost, security, risk and legal questions each go to the seat that owns them.',
    steps: [
      { from: ['lead_dev'], to: ['orchestrator'], msg: 'COST_ESTIMATE_REQUEST · SECURITY_REVIEW · RISK_ASSESSMENT · LEGAL_REVIEW', note: 'Any agent files the request in the inbox; a developer is shown here.' },
      { from: ['orchestrator'], to: VETOERS, msg: 'routed by type', note: 'Cost to the CFO, security to the CISO, risk to the CRO, legal to Legal.' },
      { from: VETOERS, to: ['alerts'], msg: 'decision', note: 'The decision is saved under alerts/ for the Founder and the requester.' },
    ],
  },
  {
    id: 'bake', name: 'A feature becomes a pizza', state: 'Target',
    summary: 'The Beta 1 path: the table decides, the Orchestrator DAO hands over to the Orchestrator Forge, the kitchen bakes, and the result comes back the same way.',
    steps: [
      { from: ['founder'], to: ['orchestrator'], msg: 'FEATURE_REQUEST', note: 'Repo, goal, budget and priority.' },
      { from: ['orchestrator'], to: VETOERS, msg: 'governance gate', note: 'Budget cap, repo allow-list, risk tier, licence rules.' },
      { from: VETOERS, to: ['orchestrator'], msg: 'GOVERNANCE_DECISION', note: 'All clear, or a veto with its reason.' },
      { from: ['orchestrator'], to: ['maestro'], msg: 'PIZZA_REQUEST', note: 'The only message that crosses to PizzaForge. The approved budget travels with it.' },
      { from: ['maestro'], to: ids(CONSULTANTS), msg: 'consult', note: 'Token plan, quality bar, blockers and schedule, then an iron-triangle score.' },
      { from: ['maestro'], to: TURTLE_IDS, msg: 'slices', note: 'The work is cut into slices, one developer each.' },
      { from: TURTLE_IDS, to: ['pizzaslices'], msg: 'code and tests', note: 'Written in the pizza’s own workspace. Today the loops run one after another (G-62).' },
      { from: ['maestro'], to: ['orchestrator'], msg: 'PIZZA_STATUS · PIZZA_COMPLETED', note: 'Branch, cost, quality and after-action review come back across the channel.' },
      { from: ['orchestrator'], to: ['qa_verifier', 'legal'], msg: 'delivery gate', note: 'Verification and licence check on what was built.' },
      { from: ['orchestrator'], to: ['founder'], msg: 'PIZZA_VERIFIED', note: 'The Founder accepts or rejects. That screen does not exist yet (G-41).' },
    ],
  },
  {
    id: 'veto', name: 'A veto stops a bake', state: 'Partly built',
    summary: 'A veto holder stops work in PizzaForge through the Orchestrator DAO.',
    steps: [
      { from: VETOERS, to: ['orchestrator'], msg: 'BUDGET_ALERT · RISK_ALERT · LEGAL_HOLD', note: 'Raised when a bake breaks a budget, security, risk or legal rule.' },
      { from: ['orchestrator'], to: ['maestro'], msg: 'PIZZA_CANCELLED', note: 'As built, the enforcement scripts address the Orchestrator Forge themselves. Routing it through the Orchestrator DAO is the rule to enforce (D-023).' },
      { from: ['maestro'], to: TURTLE_IDS, msg: 'stop', note: 'The bake ends and an after-action review is written.' },
    ],
  },
  {
    id: 'escalation', name: 'An escalation reaches the Founder', state: 'Partly built',
    summary: 'What the organization cannot settle is put in front of the Founder.',
    steps: [
      { from: ['cro', 'ciso', 'cfo'], to: ['alerts'], msg: 'ESCALATION', note: 'Written to alerts/. The CRO may escalate legal and regulatory risk directly.' },
      { from: ['alerts'], to: ['founder'], msg: 'read', note: 'There is no dedicated view yet; the status bar shows only the count.' },
      { from: ['founder'], to: ['orchestrator'], msg: 'override or decision', note: 'Only the Founder can override a veto or a legal hold.' },
    ],
  },
]

export const nodeById: Record<string, WebNode> = Object.fromEntries(NODES.map(n => [n.id, n]))
