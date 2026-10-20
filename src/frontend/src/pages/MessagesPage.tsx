import { useState, useCallback, useMemo } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchMessages, fetchUtil, sendMessage } from '../api/client'
import { SectionTitle } from '../components/SectionTitle'
import { Panel } from '../components/Panel'
import { Send, CheckCircle, AlertCircle } from 'lucide-react'

const MSG_TYPE_COLORS: Record<string, string> = {
  PIZZA_COMPLETED: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
  COST_ESTIMATE_REQUEST: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
  COST_APPROVAL: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30',
  COST_DENIAL: 'bg-red-500/20 text-red-300 border-red-500/30',
  ESCALATION: 'bg-red-500/20 text-red-300 border-red-500/30',
  STATUS_UPDATE: 'bg-slate-500/20 text-slate-300 border-slate-600/30',
  BUDGET_ALERT: 'bg-red-500/20 text-red-300 border-red-500/30',
  OVERRIDE: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
}

const AGENT_TARGETS = [
  'all', 'ceo', 'cto', 'cfo', 'ciso', 'coo', 'cio', 'cro', 'legal',
  'orchestrator', 'dev', 'pm', 'marketing', 'qa',
]

export default function MessagesPage() {
  const [agentFilter, setAgentFilter] = useState<string>('all')
  const [toAgent, setToAgent] = useState<string>('ceo')
  const [msgBody, setMsgBody] = useState('')
  const [sending, setSending] = useState(false)
  const [sent, setSent] = useState<string | null>(null)
  const [sendError, setSendError] = useState<string | null>(null)

  const msgsF = useCallback(() => fetchMessages(), [])
  const utilF = useCallback(() => fetchUtil(), [])

  const { data: msgsRaw } = usePolling(msgsF, 5000, [] as any)
  const { data: utilRaw } = usePolling(utilF, 10000, {} as any)

  const messages: any[] = useMemo(() => {
    if (!msgsRaw) return []
    if (Array.isArray(msgsRaw)) return msgsRaw
    return Object.values(msgsRaw)
  }, [msgsRaw])

  // Build agent list from utilization
  const agentNames: string[] = useMemo(() => {
    if (!utilRaw || typeof utilRaw !== 'object') return []
    return Object.keys(utilRaw)
  }, [utilRaw])

  const allAgents = useMemo(() => {
    const names = new Set(['all', ...agentNames])
    messages.forEach(m => {
      if (m?.sender) names.add(m.sender)
      if (m?.receiver) names.add(m.receiver)
    })
    return Array.from(names).filter(Boolean)
  }, [agentNames, messages])

  // Filter + sort messages
  const filteredMessages = useMemo(() => {
    const sorted = [...messages].sort((a, b) => {
      const ta = new Date(a?.timestamp ?? 0).getTime()
      const tb = new Date(b?.timestamp ?? 0).getTime()
      return tb - ta
    })
    if (agentFilter === 'all') return sorted
    return sorted.filter(m =>
      m?.sender === agentFilter ||
      m?.receiver === agentFilter ||
      m?.from === agentFilter ||
      m?.to === agentFilter
    )
  }, [messages, agentFilter])

  async function handleSend() {
    if (!msgBody.trim()) return
    setSending(true)
    setSent(null)
    setSendError(null)
    try {
      await sendMessage(toAgent, msgBody.trim())
      setSent(`Message sent to ${toAgent}`)
      setMsgBody('')
    } catch (e: any) {
      setSendError(e?.message ?? 'Failed to send')
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* LEFT secondary — agent filter */}
      <aside className="w-[180px] shrink-0 flex flex-col border-r border-slate-800 bg-slate-900/50 overflow-y-auto">
        <div className="p-2">
          <p className="text-[10px] font-semibold text-slate-600 uppercase tracking-wider px-1 mb-1">
            Filter by Agent
          </p>
          <div className="space-y-0.5">
            {allAgents.map(agent => (
              <button
                key={agent}
                onClick={() => setAgentFilter(agent)}
                className={`w-full flex items-center justify-between px-2 py-1.5 rounded text-xs transition-colors ${
                  agentFilter === agent
                    ? 'bg-indigo-600/30 text-indigo-300'
                    : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-200'
                }`}
              >
                <span className="font-mono">{agent}</span>
                {agent !== 'all' && (
                  <span className="text-slate-600 text-[9px]">
                    {messages.filter(m =>
                      m?.sender === agent || m?.receiver === agent ||
                      m?.from === agent || m?.to === agent
                    ).length}
                  </span>
                )}
              </button>
            ))}
          </div>
        </div>
      </aside>

      {/* CENTER — message feed */}
      <main className="flex-1 overflow-y-auto p-4 space-y-3">
        <div className="flex items-center justify-between mb-1">
          <SectionTitle>
            Messages {agentFilter !== 'all' ? `— ${agentFilter}` : ''}
          </SectionTitle>
          <span className="text-xs text-slate-600">{filteredMessages.length} messages</span>
        </div>

        {filteredMessages.length === 0 ? (
          <div className="text-slate-600 text-sm text-center py-12">No messages</div>
        ) : (
          filteredMessages.map((m, i) => {
            const type = m?.type ?? 'MSG'
            const typeCls = MSG_TYPE_COLORS[type] ?? 'bg-slate-700/50 text-slate-300 border-slate-600/30'
            const sender = m?.sender ?? m?.from ?? '?'
            const receiver = m?.receiver ?? m?.to ?? '?'
            const ts = m?.timestamp ? new Date(m.timestamp).toLocaleString() : '—'
            const body = m?.body ?? m?.message ?? m?.content ?? ''

            return (
              <div
                key={i}
                className="bg-slate-900 border border-slate-800 rounded-lg p-3 hover:border-slate-700 transition-colors"
              >
                <div className="flex items-center gap-2 mb-2">
                  <span className={`text-[9px] font-semibold px-1.5 py-0.5 rounded border ${typeCls}`}>
                    {type}
                  </span>
                  <span className="text-xs text-slate-300 font-medium">{sender}</span>
                  <span className="text-slate-600 text-xs">→</span>
                  <span className="text-xs text-slate-400">{receiver}</span>
                  <span className="ml-auto text-[10px] text-slate-600 font-mono">{ts}</span>
                </div>
                <p className="text-xs text-slate-400 leading-relaxed break-words">{body}</p>
                {m?.status && (
                  <div className="mt-1.5 text-[9px] text-slate-600">status: {m.status}</div>
                )}
              </div>
            )
          })
        )}
      </main>

      {/* RIGHT — compose panel */}
      <aside className="w-[280px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        <Panel>
          <SectionTitle>Compose Message</SectionTitle>
          <div className="space-y-3">
            {/* To dropdown */}
            <div>
              <label className="text-xs text-slate-500 block mb-1">To Agent</label>
              <select
                value={toAgent}
                onChange={e => setToAgent(e.target.value)}
                className="w-full bg-slate-800 border border-slate-700 text-slate-200 text-xs rounded-md px-2.5 py-1.5 focus:outline-none focus:border-indigo-500 transition-colors"
              >
                {AGENT_TARGETS.map(a => (
                  <option key={a} value={a}>{a}</option>
                ))}
              </select>
            </div>

            {/* Message body */}
            <div>
              <label className="text-xs text-slate-500 block mb-1">Message</label>
              <textarea
                value={msgBody}
                onChange={e => setMsgBody(e.target.value)}
                placeholder="Enter your message..."
                rows={5}
                className="w-full bg-slate-800 border border-slate-700 text-slate-200 text-xs rounded-md px-2.5 py-1.5 resize-none focus:outline-none focus:border-indigo-500 transition-colors placeholder:text-slate-600"
              />
            </div>

            {/* Send button */}
            <button
              onClick={handleSend}
              disabled={sending || !msgBody.trim()}
              className="w-full flex items-center justify-center gap-2 bg-indigo-600 hover:bg-indigo-500 disabled:bg-indigo-600/40 disabled:cursor-not-allowed text-white text-xs font-medium py-2 rounded-md transition-colors"
            >
              <Send size={12} />
              {sending ? 'Sending...' : 'Send Message'}
            </button>

            {/* Confirmation / Error */}
            {sent && (
              <div className="flex items-center gap-2 text-xs text-emerald-400">
                <CheckCircle size={13} />
                {sent}
              </div>
            )}
            {sendError && (
              <div className="flex items-center gap-2 text-xs text-red-400">
                <AlertCircle size={13} />
                {sendError}
              </div>
            )}
          </div>
        </Panel>

        {/* Message stats */}
        <Panel>
          <SectionTitle>Stats</SectionTitle>
          <div className="space-y-1.5 text-xs">
            <div className="flex justify-between">
              <span className="text-slate-500">Total Messages</span>
              <span className="text-slate-300">{messages.length}</span>
            </div>
            {(() => {
              const typeCounts: Record<string, number> = {}
              messages.forEach(m => {
                const t = m?.type ?? 'UNKNOWN'
                typeCounts[t] = (typeCounts[t] ?? 0) + 1
              })
              return Object.entries(typeCounts)
                .sort(([, a], [, b]) => b - a)
                .slice(0, 5)
                .map(([type, count]) => (
                  <div key={type} className="flex justify-between">
                    <span className="text-slate-600 truncate">{type}</span>
                    <span className="text-slate-400">{count}</span>
                  </div>
                ))
            })()}
          </div>
        </Panel>
      </aside>
    </div>
  )
}
