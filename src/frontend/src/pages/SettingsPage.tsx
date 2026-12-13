import { useCallback } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchConfig } from '../api/client'
import { SectionTitle } from '../components/SectionTitle'
import { Panel } from '../components/Panel'

function KVRow({ k, v }: { k: string; v: unknown }) {
  if (v === null || v === undefined) return null
  const display =
    typeof v === 'object'
      ? JSON.stringify(v, null, 0).slice(0, 80)
      : String(v)
  return (
    <div className="flex items-start justify-between gap-2 py-1 border-b border-slate-800/50 last:border-0">
      <span className="text-xs text-slate-500 shrink-0 min-w-[120px]">{k}</span>
      <span className="text-xs text-slate-300 font-mono text-right break-all">{display}</span>
    </div>
  )
}

function ConfigSection({ title, data }: { title: string; data: Record<string, unknown> }) {
  if (!data || Object.keys(data).length === 0) return null
  return (
    <Panel>
      <SectionTitle>{title}</SectionTitle>
      <div>
        {Object.entries(data).map(([k, v]) => (
          <KVRow key={k} k={k} v={v} />
        ))}
      </div>
    </Panel>
  )
}

export default function SettingsPage() {
  const configF = useCallback(() => fetchConfig(), [])
  const { data: config, loading } = usePolling(configF, 60000, {} as any)

  const org = config?.org ?? {}
  const costPolicy = config?.cost_policy ?? config?.budget ?? {}
  const rawModelTiers = config?.model_tiers ?? config?.models ?? {}

  const modelTiers: Array<{ tier: string; model: string; usedFor: string[] }> = Object.entries(rawModelTiers).map(
    ([tier, data]: [string, any]) => ({
      tier,
      model: data?.model ?? data?.name ?? tier,
      usedFor: Array.isArray(data?.use_for) ? data.use_for : (data?.use_for ? [data.use_for] : []),
    })
  )

  const TIER_COLORS: Record<string, string> = {
    premium: 'text-yellow-400',
    standard: 'text-indigo-400',
    economy: 'text-emerald-400',
  }

  if (loading) {
    return (
      <div className="flex flex-1 items-center justify-center text-slate-500 text-sm">
        Loading config...
      </div>
    )
  }

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* CENTER */}
      <main className="flex-1 overflow-y-auto p-4 space-y-4">
        <SectionTitle>Configuration</SectionTitle>

        {Object.keys(org).length > 0 && (
          <ConfigSection title="Organization" data={org} />
        )}

        {Object.keys(costPolicy).length > 0 && (
          <ConfigSection title="Cost Policy" data={costPolicy} />
        )}

        {/* Render remaining top-level keys not already displayed */}
        {Object.entries(config ?? {})
          .filter(([k]) => !['org', 'cost_policy', 'budget', 'model_tiers', 'models'].includes(k))
          .map(([k, v]) => {
            if (typeof v === 'object' && v !== null && !Array.isArray(v)) {
              return (
                <ConfigSection
                  key={k}
                  title={k.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                  data={v as Record<string, unknown>}
                />
              )
            }
            return (
              <Panel key={k}>
                <KVRow k={k} v={v as unknown} />
              </Panel>
            )
          })}

        {!loading && Object.keys(config ?? {}).length === 0 && (
          <Panel>
            <div className="text-slate-600 text-sm text-center py-6">
              Config not available — is the Flask backend running?
            </div>
          </Panel>
        )}
      </main>

      {/* RIGHT */}
      <aside className="w-[280px] shrink-0 overflow-y-auto p-3 space-y-3 border-l border-slate-800">
        <Panel>
          <SectionTitle>Model Tiers</SectionTitle>
          {modelTiers.length === 0 ? (
            <div className="text-slate-600 text-xs">No model tier data</div>
          ) : (
            <div className="space-y-3">
              {modelTiers.map(t => (
                <div key={t.tier} className="border-b border-slate-800/60 pb-3 last:border-0 last:pb-0">
                  <div className="flex items-baseline justify-between gap-3 mb-1.5">
                    <span className={`text-xs font-semibold capitalize ${TIER_COLORS[t.tier.toLowerCase()] ?? 'text-slate-300'}`}>
                      {t.tier}
                    </span>
                    <span className="text-2xs font-mono text-slate-300 text-right break-all">{t.model}</span>
                  </div>
                  {t.usedFor.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-1">
                      {t.usedFor.map((use, i) => (
                        <span
                          key={i}
                          className="text-2xs bg-slate-800 text-slate-500 px-1.5 py-0.5 rounded"
                        >
                          {use}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </Panel>

        <Panel>
          <SectionTitle>Quick Info</SectionTitle>
          <div className="space-y-1.5 text-xs">
            <div className="flex justify-between">
              <span className="text-slate-500">Backend</span>
              <span className="text-slate-300 font-mono">localhost:8765</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Frontend</span>
              <span className="text-slate-300 font-mono">localhost:5173</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Poll Interval</span>
              <span className="text-slate-300 font-mono">5s</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Config Poll</span>
              <span className="text-slate-300 font-mono">60s</span>
            </div>
          </div>
        </Panel>
      </aside>
    </div>
  )
}
