import { useState } from 'react'
import { ShieldAlert, AlertTriangle, Info, Check, X, ChevronDown, Wrench } from 'lucide-react'
import type { Audit } from './types'
import { FAMILY_COLOR, fmtTime } from './types'

const SEV = {
  high: { color: '#ff3b3b', Icon: ShieldAlert },
  medium: { color: '#ffb020', Icon: AlertTriangle },
  low: { color: '#7feaff', Icon: Info },
}

export default function AuditView({ audit }: { audit: Audit | null }) {
  const [open, setOpen] = useState<number | null>(0)
  const [regFilter, setRegFilter] = useState<'all' | 'gaps' | 'seen'>('gaps')
  if (!audit) return <div className="flex-1 flex items-center justify-center text-xs text-slate-600">Running protocol audit…</div>

  const reg = audit.registry.filter(r =>
    regFilter === 'all' ? true : regFilter === 'seen' ? r.seen > 0 : (!r.documented || !r.validated || r.retired || (!r.senders.length !== !r.receivers.length)))

  return (
    <div className="flex-1 overflow-y-auto p-5 space-y-5">
      <div className="flex items-end gap-6 flex-wrap">
        <div>
          <div className="hud-title text-sm text-slate-100">Protocol audit</div>
          <div className="text-[11px] text-slate-500">Live check of the bus, the inbox schema, the validator hook and every agent's COMMUNICATION.md · {fmtTime(audit.generated)}</div>
        </div>
        <div className="flex gap-2 ml-auto">
          {(['high', 'medium', 'low'] as const).map(s => (
            <div key={s} className="hud-panel px-3 py-1.5 text-center min-w-[70px]">
              <div className="font-mono text-lg" style={{ color: SEV[s].color }}>{audit.summary[s]}</div>
              <div className="text-[9px] uppercase tracking-wider text-slate-500">{s}</div>
            </div>
          ))}
          <div className="hud-panel px-3 py-1.5 text-center min-w-[70px]">
            <div className="font-mono text-lg text-slate-200">{audit.message_count}</div>
            <div className="text-[9px] uppercase tracking-wider text-slate-500">messages</div>
          </div>
        </div>
      </div>

      <div className="space-y-2">
        {audit.findings.length === 0 && <div className="hud-panel p-4 text-xs text-emerald-400 flex items-center gap-2"><Check size={14} />No protocol gaps found.</div>}
        {audit.findings.map((f, i) => {
          const s = SEV[f.severity]
          const isOpen = open === i
          return (
            <div key={i} className="hud-panel" style={{ borderLeft: `2px solid ${s.color}` }}>
              <button onClick={() => setOpen(isOpen ? null : i)} className="w-full flex items-center gap-2.5 px-3 py-2.5 text-left">
                <s.Icon size={14} style={{ color: s.color }} className="shrink-0" />
                <span className="text-[10px] font-mono uppercase w-[70px] shrink-0 text-slate-500">{f.area}</span>
                <span className="text-xs text-slate-200 flex-1">{f.title}</span>
                {f.items.length > 0 && <span className="text-[10px] font-mono text-slate-500">{f.items.length}</span>}
                <ChevronDown size={13} className={`text-slate-500 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
              </button>
              {isOpen && (
                <div className="px-3 pb-3 pl-[34px] space-y-2">
                  <p className="text-[11px] text-slate-400">{f.detail}</p>
                  <p className="text-[11px] text-emerald-300/90 flex gap-1.5"><Wrench size={12} className="shrink-0 mt-0.5" />{f.fix}</p>
                  {f.items.length > 0 && (
                    <div className="flex flex-wrap gap-1 pt-1">
                      {f.items.map(it => <span key={it} className="text-[10px] font-mono text-slate-300 bg-slate-900 border border-slate-800 px-1.5 py-0.5">{it}</span>)}
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>

      <div className="hud-panel p-3">
        <div className="flex items-center gap-2 mb-2">
          <span className="hud-title text-[11px] text-indigo-400">Message type registry</span>
          <span className="flex-1" />
          {(['gaps', 'seen', 'all'] as const).map(k => (
            <button key={k} onClick={() => setRegFilter(k)} className={`text-[10px] font-mono px-1.5 ${regFilter === k ? 'text-indigo-300' : 'text-slate-500 hover:text-slate-200'}`}>{k}</button>
          ))}
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-[11px]">
            <thead>
              <tr className="text-[9px] uppercase tracking-wider text-slate-500 text-left">
                <th className="py-1 pr-3 font-normal">Type</th><th className="pr-3 font-normal">Family</th>
                <th className="pr-3 font-normal text-right">Seen</th><th className="pr-3 font-normal text-center">Schema</th>
                <th className="pr-3 font-normal text-center">Validator</th><th className="pr-3 font-normal">Declared senders</th><th className="font-normal">Declared receivers</th>
              </tr>
            </thead>
            <tbody>
              {reg.map(r => (
                <tr key={r.type} className="border-t border-slate-800/70">
                  <td className="py-1 pr-3 font-mono text-slate-200">{r.type}{r.retired && <span className="ml-1 text-[9px] text-hazard">retired</span>}</td>
                  <td className="pr-3"><span className="inline-flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full" style={{ background: FAMILY_COLOR[r.family] }} />{r.family}</span></td>
                  <td className="pr-3 text-right font-mono text-slate-400">{r.seen || '·'}</td>
                  <td className="pr-3 text-center">{r.documented ? <Check size={12} className="inline text-emerald-400" /> : <X size={12} className="inline text-red-400" />}</td>
                  <td className="pr-3 text-center">{r.validated ? <Check size={12} className="inline text-emerald-400" /> : <X size={12} className="inline text-red-400" />}</td>
                  <td className="pr-3 text-slate-400 font-mono text-[10px]">{r.senders.join(', ') || <span className="text-slate-700">—</span>}</td>
                  <td className="text-slate-400 font-mono text-[10px]">{r.receivers.join(', ') || <span className="text-slate-700">—</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
