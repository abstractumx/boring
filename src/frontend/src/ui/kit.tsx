// Aurea kit: the few pieces every page is built from. Tokens and proportions: tailwind.config.ts, index.css.
import type { ReactNode } from 'react'

export const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ')

export type Tone = 'good' | 'warn' | 'bad' | 'idle' | 'brass'
const TONE_BG: Record<Tone, string> = { good: 'bg-good', warn: 'bg-warn', bad: 'bg-bad', idle: 'bg-ink-3', brass: 'bg-brass' }

/* ── Brand ─────────────────────────────────────────────────────────────────── */

// A 34×21 golden rectangle cut into Fibonacci squares (21, 13, 8, 5), with the spiral through them.
export function Mark({ height = 21 }: { height?: number }) {
  return (
    <svg viewBox="-1 -1 36 23" height={height} width={(height * 36) / 23} aria-hidden>
      <g fill="none" stroke="rgb(var(--brass))" strokeOpacity="0.38" strokeWidth="0.8">
        <rect x="0" y="0" width="34" height="21" rx="1.5" />
        <path d="M21 0V21M21 13H34M26 13V21M21 16H26" />
      </g>
      <path d="M0 21A21 21 0 0 1 21 0A13 13 0 0 1 34 13A8 8 0 0 1 26 21A5 5 0 0 1 21 16"
        fill="none" stroke="rgb(var(--brass))" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  )
}

export function Brand() {
  return (
    <div className="flex items-center gap-phi-4">
      <Mark />
      <div className="leading-none">
        <div className="display text-lg leading-none text-ink" style={{ fontWeight: 700, letterSpacing: '0.16em' }}>Boring</div>
        <div className="eyebrow mt-phi-2" style={{ fontSize: 10, lineHeight: '10px', letterSpacing: '0.2em' }}>Founder console</div>
      </div>
    </div>
  )
}

/* ── Boxes ─────────────────────────────────────────────────────────────────── */

export function Card({ title, hint, action, children, className = '', flush = false }: {
  title?: ReactNode; hint?: ReactNode; action?: ReactNode; children: ReactNode; className?: string; flush?: boolean
}) {
  const headed = title != null || action != null
  return (
    <section className={cx('card flex flex-col min-h-0', className)}>
      {headed && (
        <header className="shrink-0 flex items-start justify-between gap-phi-4 px-phi-5 pt-phi-4 pb-phi-3">
          <div className="min-w-0">
            {title != null && <h3 className="eyebrow">{title}</h3>}
            {hint != null && <p className="text-xs text-ink-3 mt-phi-1">{hint}</p>}
          </div>
          {action}
        </header>
      )}
      <div className={cx('min-h-0 flex-1', !flush && 'px-phi-5 pb-phi-5', !flush && !headed && 'pt-phi-5')}>{children}</div>
    </section>
  )
}

// A golden rectangle holding one figure.
export function Stat({ label, value, unit, sub }: { label: string; value: ReactNode; unit?: string; sub?: ReactNode }) {
  return (
    <div className="card aspect-golden min-w-0 flex flex-col justify-between p-phi-5">
      <span className="eyebrow">{label}</span>
      <div className="min-w-0">
        <div className="flex items-baseline gap-phi-2">
          <span className="text-2xl font-semibold tracking-tight text-ink">{value}</span>
          {unit && <span className="text-sm text-ink-3">{unit}</span>}
        </div>
        {sub != null && <p className="text-xs text-ink-3 truncate">{sub}</p>}
      </div>
    </div>
  )
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="h-full min-h-[89px] flex flex-col items-center justify-center text-center px-phi-5 py-phi-6">
      <p className="display text-base text-ink-2">{title}</p>
      {children && <p className="text-xs text-ink-3 mt-phi-2 max-w-[377px]">{children}</p>}
    </div>
  )
}

export function KeyVal({ k, children }: { k: string; children: ReactNode }) {
  return (
    <div className="flex items-baseline justify-between gap-phi-5 py-phi-3 border-b border-line last:border-0">
      <span className="text-xs text-ink-3 shrink-0">{k}</span>
      <span className="text-xs text-ink text-right min-w-0">{children}</span>
    </div>
  )
}

/* ── Status ────────────────────────────────────────────────────────────────── */

// A colored dot beside text in ink: status is never carried by color alone.
export function Status({ tone, children, pulse }: { tone: Tone; children: ReactNode; pulse?: boolean }) {
  return (
    <span className="inline-flex items-center gap-phi-3 text-xs text-ink-2 whitespace-nowrap">
      <span className={cx('w-2 h-2 rounded-full shrink-0', TONE_BG[tone], pulse && 'animate-pulse')} />
      {children}
    </span>
  )
}

export function Meter({ value, max = 100, tone = 'brass', label }: { value: number; max?: number; tone?: Tone; label: string }) {
  const pct = max > 0 ? Math.max(0, Math.min(100, (value / max) * 100)) : 0
  return (
    <div className="h-phi-2 rounded-full bg-line overflow-hidden" role="meter" aria-label={label}
      aria-valuenow={Math.round(pct)} aria-valuemin={0} aria-valuemax={100}>
      <div className={cx('h-full rounded-full transition-[width] duration-500', TONE_BG[tone])} style={{ width: `${pct}%` }} />
    </div>
  )
}

/* ── Navigation ────────────────────────────────────────────────────────────── */

export interface TabDef<T extends string = string> { id: T; label: string; badge?: ReactNode }

export function Tabs<T extends string>({ tabs, value, onChange, label }: {
  tabs: TabDef<T>[]; value: T; onChange: (id: T) => void; label: string
}) {
  return (
    <div role="tablist" aria-label={label} className="flex items-stretch gap-phi-5">
      {tabs.map(t => {
        const on = t.id === value
        return (
          <button key={t.id} role="tab" aria-selected={on} onClick={() => onChange(t.id)}
            className={cx('relative flex items-center gap-phi-3 h-[34px] text-sm transition-colors',
              on ? 'text-ink font-medium' : 'text-ink-3 hover:text-ink-2')}>
            {t.label}
            {t.badge != null && <span className="chip h-[18px] px-phi-2 text-2xs">{t.badge}</span>}
            <span className={cx('absolute left-0 right-0 -bottom-px h-[2px] rounded-full', on ? 'bg-brass' : 'bg-transparent')} />
          </button>
        )
      })}
    </div>
  )
}

export function Segmented<T extends string>({ options, value, onChange, label }: {
  options: { id: T; label: ReactNode }[]; value: T; onChange: (id: T) => void; label: string
}) {
  return (
    <div role="radiogroup" aria-label={label} className="inline-flex p-[2px] rounded-md border border-line bg-canvas">
      {options.map(o => (
        <button key={o.id} role="radio" aria-checked={o.id === value} onClick={() => onChange(o.id)}
          className={cx('h-[26px] px-phi-4 rounded-sm text-xs transition-colors',
            o.id === value ? 'bg-surface-3 text-ink font-medium' : 'text-ink-3 hover:text-ink-2')}>
          {o.label}
        </button>
      ))}
    </div>
  )
}

/* ── People ────────────────────────────────────────────────────────────────── */

// One letter per seat (E O T I S R F L); the Founder signs with φ; the Orchestrator is the hub glyph.
const LETTER: Record<string, string> = { ceo: 'E', coo: 'O', cto: 'T', cio: 'I', ciso: 'S', cro: 'R', cfo: 'F', legal: 'L', founder: 'φ' }

export function Medallion({ id, size = 34, active }: { id: string; size?: number; active?: boolean }) {
  const founder = id === 'founder'
  const hub = id === 'orchestrator'
  return (
    <span aria-hidden
      className={cx('inline-flex items-center justify-center rounded-full shrink-0 border',
        founder ? 'bg-brass border-brass text-canvas' : 'bg-surface-2 text-ink',
        !founder && (active || hub ? 'border-brass' : 'border-line-strong'))}
      style={{ width: size, height: size }}>
      {hub
        ? <svg viewBox="0 0 21 21" width={size * 0.55} height={size * 0.55}>
            <circle cx="10.5" cy="10.5" r="8" fill="none" stroke="rgb(var(--brass))" strokeWidth="1.3" />
            <circle cx="10.5" cy="10.5" r="2.6" fill="rgb(var(--brass))" />
          </svg>
        : <span className="font-semibold" style={{ fontSize: size * 0.47, lineHeight: 1 }}>{LETTER[id] ?? id.slice(0, 1).toUpperCase()}</span>}
    </span>
  )
}

/* ── Text ──────────────────────────────────────────────────────────────────── */

// Minimal, safe markdown: headings, bold, inline code, bullets, rules. No HTML injection.
export function RichText({ text }: { text: string }) {
  return (
    <div className="space-y-phi-2 text-sm text-ink-2">
      {text.split('\n').map((line, i) => {
        if (/^\s*---+\s*$/.test(line)) return <hr key={i} className="border-line my-phi-3" />
        const h = /^(#{1,4})\s+(.*)$/.exec(line)
        if (h) return <div key={i} className={cx('font-semibold text-ink pt-phi-2', h[1].length <= 2 ? 'text-base' : 'text-sm')}>{inline(h[2])}</div>
        const li = /^(\s*)[-*]\s+(.*)$/.exec(line) || /^(\s*)\d+\.\s+(.*)$/.exec(line)
        if (li) return <div key={i} className="flex gap-phi-3" style={{ paddingLeft: li[1].length * 6 }}><span className="text-ink-3">•</span><span>{inline(li[2])}</span></div>
        if (!line.trim()) return <div key={i} className="h-phi-2" />
        return <div key={i} className="whitespace-pre-wrap break-words">{inline(line)}</div>
      })}
    </div>
  )
}

function inline(s: string) {
  return s.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((p, i) =>
    p.startsWith('**') && p.endsWith('**') ? <b key={i} className="font-semibold text-ink">{p.slice(2, -2)}</b>
      : p.startsWith('`') && p.endsWith('`') ? <code key={i} className="font-mono text-xs text-brass-hi bg-canvas px-phi-2 py-px rounded-sm">{p.slice(1, -1)}</code>
        : <span key={i}>{p}</span>)
}
