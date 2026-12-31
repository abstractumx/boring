import { useCallback, useMemo, useState } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchTableDecisions } from '../api/client'
import { Empty, Status, cx } from '../ui/kit'
import type { Decision } from './types'
import { nameOf } from './types'

// The decision log (.claude/memory/decisions.log), newest first.
export default function Decisions() {
  const decisionsF = useCallback(() => fetchTableDecisions(), [])
  const { data, loading } = usePolling<Decision[]>(decisionsF, 30000, [])
  const [category, setCategory] = useState<string | null>(null)
  const categories = useMemo(() => Array.from(new Set(data.map(d => d.category))).sort(), [data])
  const rows = category ? data.filter(d => d.category === category) : data
  const chip = (on: boolean) => cx('chip h-[26px] px-phi-4 transition-colors', on ? 'border-brass bg-brass/10 text-ink' : 'hover:border-ink-3 hover:text-ink')

  return (
    <div className="flex-1 min-h-0 flex flex-col p-phi-5 gap-phi-5">
      <div className="shrink-0 flex flex-wrap items-center gap-phi-3">
        <span className="eyebrow mr-phi-2">Category</span>
        <button className={chip(!category)} aria-pressed={!category} onClick={() => setCategory(null)}>All {data.length}</button>
        {categories.map(c => (
          <button key={c} className={chip(category === c)} aria-pressed={category === c} onClick={() => setCategory(c)}>
            <span className="capitalize">{c.toLowerCase().replace(/_/g, ' ')}</span>
          </button>
        ))}
      </div>
      <section className="card flex-1 min-h-0 overflow-y-auto">
        {rows.length === 0 ? <Empty title={loading ? 'Reading the log' : 'No decision recorded'} /> : (
          <table className="w-full text-sm">
            <thead className="sticky top-0 bg-surface">
              <tr className="text-left">
                {['Decision', 'Category', 'Taken by', 'Date', 'Status'].map(h => (
                  <th key={h} className="eyebrow font-semibold px-phi-5 py-phi-4 border-b border-line whitespace-nowrap">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(d => (
                <tr key={d.id} className="align-top border-b border-line last:border-0">
                  <td className="px-phi-5 py-phi-4">
                    <p className="text-ink">{d.title}</p>
                    <p className="text-xs text-ink-3 mt-phi-1 max-w-[610px]">{d.rationale}</p>
                    <p className="text-2xs text-ink-3 font-mono mt-phi-1">{d.id}</p>
                  </td>
                  <td className="px-phi-5 py-phi-4 text-xs text-ink-2 capitalize whitespace-nowrap">{d.category.toLowerCase().replace(/_/g, ' ')}</td>
                  <td className="px-phi-5 py-phi-4 text-xs text-ink-2">{d.participants.map(nameOf).join(', ')}</td>
                  <td className="px-phi-5 py-phi-4 text-xs text-ink-2 tabular-nums whitespace-nowrap">{d.date}</td>
                  <td className="px-phi-5 py-phi-4"><Status tone={d.status.toLowerCase() === 'approved' ? 'good' : 'idle'}><span className="capitalize">{d.status}</span></Status></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  )
}
