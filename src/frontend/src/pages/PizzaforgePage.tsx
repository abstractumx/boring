import { useState, useCallback, useMemo } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchPizzas } from '../api/client'
import { StatusBadge } from '../components/StatusBadge'
import { SectionTitle } from '../components/SectionTitle'
import { Panel } from '../components/Panel'
import { ChefHat } from 'lucide-react'

export default function PizzaforgePage() {
  const [selectedId, setSelectedId] = useState<string | null>(null)

  const pizzasF = useCallback(() => fetchPizzas(), [])
  const { data: pizzasRaw, loading } = usePolling(pizzasF, 5000, {} as any)

  const pizzas: any[] = useMemo(() => {
    if (!pizzasRaw) return []
    if (Array.isArray(pizzasRaw)) return pizzasRaw
    return Object.values(pizzasRaw)
  }, [pizzasRaw])

  const selected = useMemo(
    () => pizzas.find(p => (p?.name ?? p?.pizza_id) === selectedId) ?? null,
    [pizzas, selectedId]
  )

  // Auto-select first pizza if none selected
  const displayId = selectedId ?? (pizzas[0]?.name ?? pizzas[0]?.pizza_id ?? null)
  const displayPizza = pizzas.find(p => (p?.name ?? p?.pizza_id) === displayId) ?? selected

  const specialists: Array<{ key: string; label: string }> = [
    { key: 'prep', label: 'Prep Agent' },
    { key: 'crust', label: 'Crust Agent' },
    { key: 'probe', label: 'Probe Agent' },
    { key: 'clock', label: 'Clock Agent' },
  ]

  function qualityColor(score: number): string {
    if (score >= 0.8) return 'bg-emerald-500'
    if (score >= 0.5) return 'bg-yellow-400'
    return 'bg-red-500'
  }

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* LEFT secondary — pizza list */}
      <aside className="w-[200px] shrink-0 flex flex-col border-r border-slate-800 bg-slate-900/50 overflow-y-auto">
        <div className="p-2">
          <p className="text-[10px] font-semibold text-slate-600 uppercase tracking-wider px-1 mb-1">
            Pizzas
          </p>
          {loading && pizzas.length === 0 ? (
            <div className="text-slate-600 text-xs text-center py-4">Loading...</div>
          ) : pizzas.length === 0 ? (
            <div className="text-slate-600 text-xs text-center py-4">No pizzas</div>
          ) : (
            <div className="space-y-0.5">
              {pizzas.map(p => {
                const id = p?.name ?? p?.pizza_id ?? 'unknown'
                const isSelected = (selectedId ?? displayId) === id
                return (
                  <button
                    key={id}
                    onClick={() => setSelectedId(id)}
                    className={`w-full text-left px-2 py-1.5 rounded text-xs transition-colors ${
                      isSelected ? 'bg-indigo-600/30 text-indigo-300' : 'text-slate-400 hover:bg-slate-800/60'
                    }`}
                  >
                    <div className="font-medium text-slate-300 truncate">{id}</div>
                    <div className="mt-0.5">
                      <StatusBadge status={p?.status ?? 'idle'} />
                    </div>
                  </button>
                )
              })}
            </div>
          )}
        </div>
      </aside>

      {/* CENTER */}
      <main className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Active pizzas table */}
        <Panel>
          <SectionTitle>Active Pizzas</SectionTitle>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-slate-800">
                  <th className="text-left text-slate-500 pb-2 pr-4">Name</th>
                  <th className="text-left text-slate-500 pb-2 pr-4">Project</th>
                  <th className="text-left text-slate-500 pb-2 pr-4">Bakes</th>
                  <th className="text-left text-slate-500 pb-2 pr-4">Status</th>
                  <th className="text-left text-slate-500 pb-2 w-28">Quality</th>
                </tr>
              </thead>
              <tbody>
                {pizzas.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="text-slate-600 text-center py-6">
                      {loading ? 'Loading...' : 'No pizzas found'}
                    </td>
                  </tr>
                ) : (
                  pizzas.map(p => {
                    const id = p?.name ?? p?.pizza_id ?? 'unknown'
                    const quality = p?.live_state?.quality_score ?? p?.quality_score ?? 0
                    const qualityPct = Math.round(quality * 100)
                    return (
                      <tr
                        key={id}
                        onClick={() => setSelectedId(id)}
                        className={`border-b border-slate-800/50 cursor-pointer transition-colors ${
                          (selectedId ?? displayId) === id ? 'bg-indigo-600/10' : 'hover:bg-slate-800/30'
                        }`}
                      >
                        <td className="py-1.5 pr-4 font-medium text-slate-300">{id}</td>
                        <td className="py-1.5 pr-4 text-slate-500 truncate max-w-[120px]">
                          {p?.project ?? '—'}
                        </td>
                        <td className="py-1.5 pr-4 text-slate-400">
                          {p?.bake_count ?? p?.bake_history?.length ?? 0}
                        </td>
                        <td className="py-1.5 pr-4">
                          <StatusBadge status={p?.status ?? 'idle'} />
                        </td>
                        <td className="py-1.5">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                              <div
                                className={`h-full rounded-full transition-all ${qualityColor(quality)}`}
                                style={{ width: `${qualityPct}%` }}
                              />
                            </div>
                            <span className="text-slate-500 w-6 text-right">{qualityPct}%</span>
                          </div>
                        </td>
                      </tr>
                    )
                  })
                )}
              </tbody>
            </table>
          </div>
        </Panel>

        {/* Specialist reports for selected pizza */}
        {displayPizza && (
          <div>
            <SectionTitle>
              Specialist Reports — {displayPizza?.name ?? displayPizza?.pizza_id ?? 'unknown'}
            </SectionTitle>
            <div className="grid grid-cols-2 gap-3">
              {specialists.map(spec => {
                const report = displayPizza?.specialist_reports?.[spec.key]
                  ?? displayPizza?.reports?.[spec.key]
                  ?? displayPizza?.[spec.key + '_report']
                const agent = report?.agent ?? spec.label
                const confidence = report?.confidence ?? 0
                const recommendation = report?.recommendation ?? report?.message ?? '—'
                return (
                  <Panel key={spec.key}>
                    <div className="flex items-center gap-2 mb-2">
                      <ChefHat size={13} className="text-indigo-400" />
                      <span className="text-xs font-medium text-slate-300">{agent}</span>
                    </div>
                    <div className="mb-2">
                      <div className="flex items-center justify-between text-[10px] text-slate-500 mb-1">
                        <span>Confidence</span>
                        <span>{Math.round(confidence * 100)}%</span>
                      </div>
                      <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-indigo-500 rounded-full transition-all"
                          style={{ width: `${Math.round(confidence * 100)}%` }}
                        />
                      </div>
                    </div>
                    <p className="text-[10px] text-slate-400 leading-relaxed">{recommendation}</p>
                  </Panel>
                )
              })}
            </div>
          </div>
        )}
      </main>

      {/* RIGHT */}
      <aside className="w-[280px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        {displayPizza ? (
          <>
            {/* Active Bake Panel */}
            <Panel>
              <SectionTitle>Active Bake</SectionTitle>
              <div className="space-y-1.5 text-xs">
                {[
                  ['Pizza ID', displayPizza?.pizza_id ?? displayPizza?.name ?? '—'],
                  ['Status', null],
                  ['Bake #', displayPizza?.bake_count ?? displayPizza?.bake_history?.length ?? '—'],
                  ['Tokens', (displayPizza?.live_state?.tokens_used ?? displayPizza?.tokens_used ?? 0).toLocaleString()],
                  ['Elapsed (s)', displayPizza?.live_state?.elapsed_seconds ?? displayPizza?.elapsed_seconds ?? '—'],
                  ['Active Devs', displayPizza?.live_state?.active_dev_count ?? displayPizza?.active_dev_count ?? '—'],
                  ['Bottleneck', displayPizza?.live_state?.primary_bottleneck ?? displayPizza?.primary_bottleneck ?? '—'],
                ].map(([label, val], i) => (
                  <div key={i} className="flex items-center justify-between">
                    <span className="text-slate-500">{label}</span>
                    {label === 'Status' ? (
                      <StatusBadge status={displayPizza?.status ?? 'idle'} />
                    ) : (
                      <span className="text-slate-300 font-mono truncate max-w-[150px]">{String(val)}</span>
                    )}
                  </div>
                ))}
              </div>
            </Panel>

            {/* Recipe Settings */}
            <Panel>
              <SectionTitle>Recipe Settings</SectionTitle>
              {(() => {
                const recipe = displayPizza?.live_state?.recipe ?? displayPizza?.recipe ?? {}
                if (!recipe || Object.keys(recipe).length === 0) {
                  return <div className="text-slate-600 text-xs">No recipe data</div>
                }
                return (
                  <div className="space-y-1.5 text-xs">
                    {recipe.ingredient_budget != null && (
                      <div className="flex justify-between">
                        <span className="text-slate-500">Ingredient Budget</span>
                        <span className="text-slate-300">{recipe.ingredient_budget.toLocaleString()}</span>
                      </div>
                    )}
                    {recipe.max_bake_time != null && (
                      <div className="flex justify-between">
                        <span className="text-slate-500">Max Bake Time</span>
                        <span className="text-slate-300">{recipe.max_bake_time}s</span>
                      </div>
                    )}
                    {recipe.quality_target != null && (
                      <div className="flex justify-between">
                        <span className="text-slate-500">Quality Target</span>
                        <span className="text-emerald-400">{recipe.quality_target}</span>
                      </div>
                    )}
                    {Object.entries(recipe)
                      .filter(([k]) => !['ingredient_budget', 'max_bake_time', 'quality_target'].includes(k))
                      .map(([k, v]) => (
                        <div key={k} className="flex justify-between">
                          <span className="text-slate-500 truncate">{k}</span>
                          <span className="text-slate-300 truncate max-w-[120px]">{String(v)}</span>
                        </div>
                      ))}
                  </div>
                )
              })()}
            </Panel>

            {/* Bake History */}
            <Panel>
              <SectionTitle>Bake History</SectionTitle>
              {(() => {
                const history: any[] = displayPizza?.bake_history ?? []
                if (history.length === 0) {
                  return <div className="text-slate-600 text-xs">No bake history</div>
                }
                return (
                  <div className="space-y-1.5">
                    {history.slice(-5).reverse().map((b: any, i: number) => (
                      <div key={i} className="text-xs border-b border-slate-800/50 pb-1.5 last:border-0 last:pb-0">
                        <div className="flex items-center justify-between">
                          <StatusBadge status={b?.status ?? 'done'} />
                          <span className="text-[9px] text-slate-600">
                            {b?.timestamp ? new Date(b.timestamp).toLocaleString() : '—'}
                          </span>
                        </div>
                        {b?.tokens_used != null && (
                          <div className="text-slate-500 mt-0.5">{b.tokens_used.toLocaleString()} tokens</div>
                        )}
                      </div>
                    ))}
                  </div>
                )
              })()}
            </Panel>
          </>
        ) : (
          <Panel>
            <div className="text-slate-600 text-xs text-center py-6">
              Select a pizza to view details
            </div>
          </Panel>
        )}
      </aside>
    </div>
  )
}
