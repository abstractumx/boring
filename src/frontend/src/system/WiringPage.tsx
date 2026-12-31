import { useCallback } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchPizzas } from '../api/client'
import { Card, Status } from '../ui/kit'

// DAO ⇄ Forge: the one boundary in the system, drawn as it should be (D-023: only the two
// orchestrators talk across it) and listed as it is built today, message by message.
// Sources: .claude/orchestrator/{dispatch_to_maestro.py, *_enforcement.py, scheduler.sh},
// src/backend/bridge/bridge.py, src/backend/pizzaforge/kitchen/{main.py, bake_graph.py, dao_bridge/bridge.py}.

interface Lane { msg: string; dir: 1 | -1; from: string; to: string; src: string; ok: boolean; why: string }
const LANES: Lane[] = [
  { msg: 'PIZZA_REQUEST', dir: 1, from: 'ceo or cto', to: 'maestro', src: 'dispatch_to_maestro.py', ok: false,
    why: 'Sent in a seat’s name. Only a TASK_REQUEST from the CEO or CTO is converted.' },
  { msg: 'PIZZA_STATUS', dir: -1, from: 'maestro', to: 'orchestrator', src: 'bridge/bridge.py', ok: true,
    why: 'Orchestrator Forge to Orchestrator DAO.' },
  { msg: 'PIZZA_ALERT', dir: -1, from: 'maestro', to: 'cfo', src: 'bridge/bridge.py', ok: false,
    why: 'Addressed straight to a seat.' },
  { msg: 'PIZZA_CANCELLED', dir: 1, from: 'cfo, ciso or cro', to: 'maestro', src: '*_enforcement.py · chef cancel', ok: false,
    why: 'The veto scripts address the Orchestrator Forge themselves. The chef CLI also writes one signed “founder”.' },
  { msg: 'PIZZA_COMPLETED', dir: -1, from: 'maestro · pizzaforge', to: 'qa_verifier · qa-verifier', src: 'bridge/bridge.py · kitchen/main.py', ok: false,
    why: 'Two modules send it, to an agent below the table, under two spellings of its name.' },
  { msg: 'PIZZA_VERIFIED · PIZZA_REJECTED', dir: 1, from: 'qa-verifier', to: 'orchestrator', src: 'kitchen/dao_bridge/bridge.py', ok: false,
    why: 'Addressed to the Orchestrator DAO, but the kitchen picks the file up itself by name.' },
  { msg: 'COST_ESTIMATE_REQUEST', dir: -1, from: 'pizzaforge', to: 'cfo', src: 'kitchen/dao_bridge/bridge.py', ok: false,
    why: 'Sent by the CFO gate, a step the bake graph never reaches.' },
]

const BAKE: [name: string, what: string, reached: boolean][] = [
  ['maestro_start', 'The Orchestrator Forge cuts the request into slices.', true],
  ['prep · crust · probe · clock', 'Four consultants: token plan, quality bar, blockers, schedule.', true],
  ['maestro_score', 'Iron-triangle score. The bake goes on only if the status is “baking”.', true],
  ['cfo_gate', 'Cost request above 5,000 tokens. Defined, but no edge leads into it.', false],
  ['spawn_devs · dev_loop', 'Four developers, one slice each, in the pizza’s workspace.', true],
  ['merge_work', 'The slices are merged.', true],
  ['aar', 'After-action review.', true],
  ['dao_report · finalize_bake', 'Report back to BoringDAO and close the bake.', true],
]

const C = {
  ink: 'rgb(var(--ink))', ink2: 'rgb(var(--ink-2))', ink3: 'rgb(var(--ink-3))', line: 'rgb(var(--line))', strong: 'rgb(var(--line-strong))',
  brass: 'rgb(var(--brass))', warn: 'rgb(var(--warn))', surface2: 'rgb(var(--surface-2))', canvas: 'rgb(var(--canvas))',
}
const MONO = { fontFamily: 'var(--font-mono)' }

function Box({ x, y, w, h = 42, label, sub, tone = 'plain' }: { x: number; y: number; w: number; h?: number; label: string; sub?: string; tone?: 'plain' | 'core' | 'off' }) {
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx={5} fill={tone === 'off' ? 'none' : C.surface2}
        stroke={tone === 'core' ? C.brass : C.strong} strokeWidth={tone === 'core' ? 1.5 : 1} strokeDasharray={tone === 'off' ? '4 4' : undefined} />
      <text x={x + w / 2} y={sub ? y + h / 2 - 3 : y + h / 2 + 4.5} textAnchor="middle" fontSize="13" fontWeight="600" fill={tone === 'off' ? C.ink2 : C.ink}>{label}</text>
      {sub && <text x={x + w / 2} y={y + h / 2 + 13} textAnchor="middle" fontSize="11.5" fill={C.ink3}>{sub}</text>}
    </g>
  )
}
const Zone = ({ x, w, name, sub }: { x: number; w: number; name: string; sub: string }) => (
  <g>
    <rect x={x + 0.5} y={0.5} width={w - 1} height={519} rx={8} fill="none" stroke={C.line} />
    <text x={x + 21} y={30} fontSize="12" fontWeight="600" letterSpacing="1.6" fill={C.ink2} style={{ fontStretch: '87%' }}>{name.toUpperCase()}</text>
    <text x={x + w - 21} y={30} textAnchor="end" fontSize="11.5" fill={C.ink3}>{sub}</text>
  </g>
)
const Wire = ({ d, brass, dashed }: { d: string; brass?: boolean; dashed?: boolean }) => (
  <path d={d} fill="none" stroke={brass ? C.brass : C.ink3} strokeWidth={brass ? 1.5 : 1} strokeDasharray={dashed ? '4 4' : undefined}
    markerEnd={`url(#${brass ? 'head-brass' : 'head'})`} />
)

function Diagram({ slices }: { slices: number | null }) {
  const seats = ['CEO', 'COO', 'CTO', 'CIO', 'CISO', 'CRO', 'CFO', 'Legal']
  const steps = [['Consultants', 'Prep · Crust · Probe · Clock'], ['Score', 'iron triangle'], ['Developers', 'four, one slice each'], ['Merge', 'merge_work'], ['Review', 'after-action review'], ['Report', 'dao_report']]
  return (
    <svg viewBox="0 0 987 520" className="w-full h-auto" style={{ fontFamily: 'var(--font-sans)' }} role="img"
      aria-label="BoringDAO on the left, PizzaForge on the right. The Founder speaks to the Orchestrator DAO; the Orchestrator DAO and the Orchestrator Forge are the only link between the two sides. The table below lists every message that crosses today.">
      <defs>
        {[['head', C.ink3], ['head-brass', C.brass], ['head-warn', C.warn]].map(([id, fill]) => (
          <marker key={id} id={id} viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill={fill} /></marker>
        ))}
      </defs>
      <Zone x={0} w={377} name="BoringDAO" sub="governance" />
      <Zone x={610} w={377} name="PizzaForge" sub="coding factory" />

      {/* BoringDAO */}
      <Box x={21} y={55} w={144} label="Founder" sub="final authority" />
      <Wire d="M93,97 V171 H197" brass />
      <text x={101} y={160} fontSize="11.5" fill={C.ink3}>the only line</text>
      <Box x={199} y={144} w={157} h={55} label="Orchestrator DAO" sub="orchestrator_runner.py" tone="core" />
      <text x={21} y={240} fontSize="12" fontWeight="600" letterSpacing="1.4" fill={C.ink3} style={{ fontStretch: '87%' }}>C-LEVEL TABLE</text>
      <Wire d="M277,199 V226 H185 V246" />
      {seats.map((s, i) => {
        const x = 21 + (i % 4) * 84, y = 250 + Math.floor(i / 4) * 38, veto = i >= 4
        return (
          <g key={s}>
            <rect x={x} y={y} width={76} height={30} rx={5} fill={C.surface2} stroke={C.strong} />
            <text x={x + 38} y={y + 19.5} textAnchor="middle" fontSize="13" fontWeight="600" fill={C.ink}>{s}</text>
            {veto && <path d={`M${x + 67},${y + 3} l4,4 l-4,4 l-4,-4 z`} fill={C.brass} />}
          </g>
        )
      })}
      <text x={21} y={356} fontSize="12" fontWeight="600" letterSpacing="1.4" fill={C.ink3} style={{ fontStretch: '87%' }}>BELOW THE TABLE · NOT SHOWN TO THE FOUNDER</text>
      {[['Delivery', '8 agents'], ['Security cell', '7 agents'], ['Economy', '5 agents']].map(([l, s], i) => <Box key={l} x={21 + i * 112} y={366} w={104} label={l} sub={s} tone="off" />)}
      <text x={21} y={440} fontSize="12" fontWeight="600" letterSpacing="1.4" fill={C.ink3} style={{ fontStretch: '87%' }}>RECORDS</text>
      <text x={21} y={462} fontSize="11.5" fill={C.ink2} style={MONO}>war_room/ · alerts/ · cost_logs/</text>
      <text x={21} y={481} fontSize="11.5" fill={C.ink2} style={MONO}>memory/decisions.log · outputs/</text>

      {/* the rule: one link, orchestrator to orchestrator */}
      <text x={493.5} y={30} textAnchor="middle" fontSize="12" fontWeight="600" letterSpacing="1.6" fill={C.ink2} style={{ fontStretch: '87%' }}>THE CHANNEL</text>
      <text x={493.5} y={50} textAnchor="middle" fontSize="11.5" fill={C.ink3} style={MONO}>.claude/inbox/*.json</text>
      <path d="M358,171 H629" stroke={C.brass} strokeWidth={2.4} markerEnd="url(#head-brass)" markerStart="url(#head-brass)" />
      <text x={493.5} y={160} textAnchor="middle" fontSize="12" fontWeight="600" fill={C.ink}>Orchestrator to orchestrator</text>
      <text x={493.5} y={190} textAnchor="middle" fontSize="11.5" fill={C.ink3}>the rule · D-023</text>

      {/* as built: every message that crosses today */}
      <text x={493.5} y={232} textAnchor="middle" fontSize="12" fontWeight="600" letterSpacing="1.4" fill={C.ink3} style={{ fontStretch: '87%' }}>AS BUILT</text>
      {LANES.map((l, i) => {
        const y = 264 + i * 36, a = l.dir === 1 ? 381 : 606, b = l.dir === 1 ? 606 : 381
        return (
          <g key={l.msg}>
            <text x={493.5} y={y - 7} textAnchor="middle" fontSize="11.5" fill={C.ink} style={MONO}>{l.msg}</text>
            <path d={`M${a},${y} H${b}`} stroke={l.ok ? C.brass : C.warn} strokeWidth={l.ok ? 2 : 1.3} strokeDasharray={l.ok ? undefined : '5 4'}
              markerEnd={`url(#${l.ok ? 'head-brass' : 'head-warn'})`} />
          </g>
        )
      })}

      {/* PizzaForge */}
      <Box x={631} y={144} w={157} h={55} label="Orchestrator Forge" sub="Maestro · bake_graph.py" tone="core" />
      <Box x={631} y={55} w={157} label="CFO gate" sub="defined, never reached" tone="off" />
      {steps.map(([l, s], i) => <Box key={l} x={820} y={55 + i * 58} w={146} label={l} sub={s} />)}
      {steps.slice(1).map((_, i) => <Wire key={i} d={`M893,${97 + i * 58} V${111 + i * 58}`} />)}
      <Wire d="M788,160 H804 V76 H818" />
      <Wire d="M820,366 H709 V201" />
      <text x={717} y={360} fontSize="11.5" fill={C.ink3}>reports back</text>
      <text x={631} y={440} fontSize="12" fontWeight="600" letterSpacing="1.4" fill={C.ink3} style={{ fontStretch: '87%' }}>WORKSPACES</text>
      <text x={631} y={462} fontSize="11.5" fill={C.ink2} style={MONO}>pizzaslice/ · pizza-archive/ · checkpoints/</text>
      <text x={631} y={481} fontSize="11.5" fill={C.ink3}>{slices == null ? 'Reading the pizza board.' : `${slices} ${slices === 1 ? 'pizza' : 'pizzas'} on the board`}</text>
    </svg>
  )
}

export default function WiringPage() {
  const pizzasF = useCallback(() => fetchPizzas(), [])
  const { data } = usePolling<any>(pizzasF, 15000, null)
  const slices = data == null ? null : (Array.isArray(data) ? data : Object.values(data)).length
  const through = LANES.filter(l => l.ok).length

  return (
    <div className="flex-1 min-h-0 overflow-y-auto p-phi-5 flex flex-col gap-phi-5">
      <Card className="shrink-0" title="DAO ⇄ Forge" hint="BoringDAO decides, PizzaForge builds. The Founder speaks to the Orchestrator DAO; only the two orchestrators speak across the boundary."
        action={<Status tone={through === LANES.length ? 'good' : 'warn'}>{through} of {LANES.length} messages follow the rule</Status>}>
        <Diagram slices={slices} />
        <div className="mt-phi-4 pt-phi-4 border-t border-line flex flex-wrap gap-x-phi-6 gap-y-phi-2 text-xs text-ink-2">
          <span className="flex items-center gap-phi-3">
            <svg width="34" height="8" aria-hidden><line x1="1" y1="4" x2="33" y2="4" stroke={C.brass} strokeWidth="2" /></svg>Orchestrator to orchestrator
          </span>
          <span className="flex items-center gap-phi-3">
            <svg width="34" height="8" aria-hidden><line x1="1" y1="4" x2="33" y2="4" stroke={C.warn} strokeWidth="1.3" strokeDasharray="5 4" /></svg>Crosses another way today
          </span>
          <span className="flex items-center gap-phi-3">
            <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden><path d="M6 1 L11 6 L6 11 L1 6 Z" fill={C.brass} /></svg>Holds a veto
          </span>
        </div>
      </Card>

      <div className="shrink-0 grid grid-cols-golden gap-phi-5 items-start">
        <Card title="The channel, message by message" hint="Sender and receiver as written in the code today." flush>
          <table className="w-full table-fixed text-left text-xs">
            <colgroup><col className="w-[30%]" /><col className="w-[15%]" /><col className="w-[23%]" /><col className="w-[32%]" /></colgroup>
            <thead>
              <tr className="border-y border-line text-ink-3">
                {['Message', 'Direction', 'Sent by → received by', 'Follows the rule'].map(h => <th key={h} className="px-phi-5 py-phi-3 font-medium">{h}</th>)}
              </tr>
            </thead>
            <tbody>
              {LANES.map(l => (
                <tr key={l.msg} className="border-b border-line last:border-b-0 align-top">
                  <td className="px-phi-5 py-phi-3">
                    <p className="font-mono text-ink break-words">{l.msg}</p>
                    <p className="font-mono text-2xs text-ink-3 mt-phi-1 break-words">{l.src}</p>
                  </td>
                  <td className="px-phi-5 py-phi-3 text-ink-2 whitespace-nowrap">{l.dir === 1 ? 'DAO → Forge' : 'Forge → DAO'}</td>
                  <td className="px-phi-5 py-phi-3 font-mono text-ink-2">{l.from} → {l.to}</td>
                  <td className="px-phi-5 py-phi-3">
                    <Status tone={l.ok ? 'good' : 'warn'}>{l.ok ? 'Yes' : 'No'}</Status>
                    <p className="text-2xs text-ink-3 mt-phi-1">{l.why}</p>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>

        <Card title="Bake graph" hint="The steps the Orchestrator Forge runs for one pizza, in order.">
          <ol className="flex flex-col gap-phi-3">
            {BAKE.map(([name, what, reached], i) => (
              <li key={name} className="flex gap-phi-4">
                <span className="shrink-0 w-[21px] h-[21px] rounded-full grid place-items-center text-2xs font-semibold border border-line-strong text-ink-2">{i + 1}</span>
                <div className="min-w-0">
                  <p className="font-mono text-xs text-ink break-words">{name}</p>
                  <p className="text-xs text-ink-3">{what}</p>
                  {!reached && <div className="mt-phi-1"><Status tone="warn">Not reachable</Status></div>}
                </div>
              </li>
            ))}
          </ol>
        </Card>
      </div>
    </div>
  )
}
