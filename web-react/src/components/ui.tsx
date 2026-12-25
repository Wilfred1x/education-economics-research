import { useState, type ReactNode } from 'react'
import { AlertTriangle, CheckCircle2, ChevronDown, ChevronRight, Info, MinusCircle } from 'lucide-react'
import { TERM_GLOSSARY } from '../constants'
import { fmtInt } from '../utils'

export function TermTip({ term, label }: { term: keyof typeof TERM_GLOSSARY; label?: string }) {
  const [open, setOpen] = useState(false)
  const entry = TERM_GLOSSARY[term]
  if (!entry) return <span>{label ?? term}</span>

  return (
    <span className="relative inline-flex items-center">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        onBlur={() => setOpen(false)}
        aria-expanded={open}
        aria-label={`${label ?? term}: ${entry.short}`}
        className="inline-flex items-center gap-1 underline decoration-dotted decoration-slate-400 underline-offset-4 hover:text-[#0F766E] transition-colors text-left"
      >
        <span>{label ?? term}</span>
        <Info className="w-3.5 h-3.5 text-slate-400 shrink-0" aria-hidden="true" />
      </button>
      {open && (
        <span
          role="tooltip"
          className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 z-50 w-72 max-w-[85vw] rounded-lg bg-[#0F294A] text-white text-[13px] leading-snug p-3 shadow-lg font-normal text-left"
        >
          <span className="block font-semibold text-teal-200 mb-0.5">{entry.short}</span>
          <span>{entry.detail}</span>
        </span>
      )}
    </span>
  )
}

export function Callout({
  tone = 'neutral',
  title,
  children,
}: {
  tone?: 'neutral' | 'teal' | 'amber' | 'navy'
  title?: string
  children: ReactNode
}) {
  const styles = {
    neutral: 'bg-white border-slate-200 text-slate-700',
    teal: 'bg-teal-50/70 border-teal-200 text-slate-800',
    amber: 'bg-[#FFFBEB] border-[#FCD34D] border-l-4 border-l-[#B45309] text-slate-800',
    navy: 'bg-slate-50 border-slate-300 border-l-4 border-l-[#0F294A] text-slate-800',
  }[tone]

  return (
    <div className={`rounded-xl border p-4 sm:p-5 text-[15px] leading-relaxed ${styles}`}>
      {title && (
        <p className={`font-semibold mb-1 flex items-center gap-2 ${tone === 'amber' ? 'text-[#92400E]' : 'text-[#0F294A]'}`}>
          {tone === 'amber' && <AlertTriangle className="w-4 h-4 shrink-0 text-[#B45309]" aria-hidden="true" />}
          <span>{title}</span>
        </p>
      )}
      <div>{children}</div>
    </div>
  )
}

export function Collapsible({
  title,
  subtitle,
  defaultOpen = false,
  children,
}: {
  title: string
  subtitle?: string
  defaultOpen?: boolean
  children: ReactNode
}) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="rounded-xl border border-slate-200 bg-white overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        className="w-full flex items-center justify-between gap-3 px-4 py-3 text-left hover:bg-slate-50 transition-colors"
      >
        <div>
          <span className="font-semibold text-[15px] text-[#0F294A]">{title}</span>
          {subtitle && <span className="block text-[13px] text-[#475569]">{subtitle}</span>}
        </div>
        {open ? (
          <ChevronDown className="w-4 h-4 text-slate-500 shrink-0" aria-hidden="true" />
        ) : (
          <ChevronRight className="w-4 h-4 text-slate-500 shrink-0" aria-hidden="true" />
        )}
      </button>
      {open && <div className="border-t border-slate-200 p-4 sm:p-5 bg-slate-50/40">{children}</div>}
    </div>
  )
}

export interface ForestRow {
  id: string
  label: string
  sublabel?: string
  n?: number
  estimate: number
  ciLow: number
  ciHigh: number
  significant: boolean
  badge?: string
  extra?: string
}

export function ForestPlot({
  rows,
  title,
  caption,
  unit = '%',
  onSelect,
  selectedId,
  minOverride,
  maxOverride,
}: {
  rows: ForestRow[]
  title: string
  caption: string
  unit?: string
  onSelect?: (row: ForestRow) => void
  selectedId?: string
  minOverride?: number
  maxOverride?: number
}) {
  const [activeId, setActiveId] = useState<string | null>(null)

  const allVals = rows.flatMap((r) => [r.ciLow, r.ciHigh, 0])
  const rawMin = minOverride ?? Math.min(...allVals)
  const rawMax = maxOverride ?? Math.max(...allVals)
  const pad = Math.max(2, (rawMax - rawMin) * 0.08)
  const domainMin = Math.floor((rawMin - pad) / 5) * 5
  const domainMax = Math.ceil((rawMax + pad) / 5) * 5
  const span = Math.max(1, domainMax - domainMin)

  const pctPos = (v: number) => ((v - domainMin) / span) * 100

  const step = span <= 25 ? 5 : span <= 60 ? 10 : 15
  const ticks: number[] = []
  for (let t = Math.ceil(domainMin / step) * step; t <= domainMax; t += step) {
    ticks.push(t)
  }
  if (!ticks.includes(0) && domainMin <= 0 && domainMax >= 0) ticks.push(0)
  ticks.sort((a, b) => a - b)

  const activeRow = rows.find((r) => r.id === (activeId ?? selectedId))

  return (
    <figure className="rounded-xl border border-slate-200 bg-white p-4 sm:p-5 space-y-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="text-[17px] font-semibold text-[#0F294A]">{title}</h3>
        <div className="flex flex-wrap items-center gap-4 text-[13px] text-[#475569]">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-[#0F766E] inline-block" aria-hidden="true" />
            <span>Statistically distinct from 0</span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rotate-45 border-2 border-slate-500 bg-white inline-block" aria-hidden="true" />
            <span>Inconclusive (CI overlaps 0)</span>
          </span>
        </div>
      </div>

      {activeRow && (
        <div
          role="status"
          aria-live="polite"
          className="rounded-lg bg-slate-50 border border-slate-200 px-3.5 py-2.5 text-[14px] flex flex-wrap items-center justify-between gap-2"
        >
          <div>
            <strong className="text-[#0F294A]">{activeRow.label}</strong>
            {activeRow.sublabel && <span className="text-[#475569]"> · {activeRow.sublabel}</span>}
            {activeRow.n !== undefined && <span className="text-[#475569] tabular-nums"> · n = {fmtInt(activeRow.n)}</span>}
          </div>
          <div className="tabular-nums text-[14px]">
            <strong className={activeRow.significant ? 'text-[#0F766E]' : 'text-slate-700'}>
              {activeRow.estimate > 0 ? '+' : ''}
              {activeRow.estimate.toFixed(2)}
              {unit}
            </strong>{' '}
            <span className="text-[#475569]">
              (95% CI: {activeRow.ciLow > 0 ? '+' : ''}
              {activeRow.ciLow.toFixed(2)}
              {unit} to {activeRow.ciHigh > 0 ? '+' : ''}
              {activeRow.ciHigh.toFixed(2)}
              {unit})
            </span>
            {activeRow.extra && <span className="text-[#475569]"> · {activeRow.extra}</span>}
          </div>
        </div>
      )}

      <div className="overflow-x-auto">
        <div className="min-w-[600px]">
          <div className="grid grid-cols-[minmax(190px,260px)_1fr_135px] gap-3 pb-2 border-b border-slate-200 text-[13px] font-semibold text-[#475569]">
            <div>Group / Specification</div>
            <div className="relative h-5">
              {ticks.map((t) => (
                <span
                  key={t}
                  style={{ left: `${pctPos(t)}%` }}
                  className={`absolute -translate-x-1/2 tabular-nums ${t === 0 ? 'text-[#0F294A] font-bold' : ''}`}
                >
                  {t > 0 ? `+${t}` : t}
                  {unit}
                </span>
              ))}
            </div>
            <div className="text-right">Estimate (95% CI)</div>
          </div>

          <div className="divide-y divide-slate-100">
            {rows.map((r) => {
              const isSelected = selectedId === r.id
              const lowPct = Math.max(0, Math.min(100, pctPos(r.ciLow)))
              const highPct = Math.max(0, Math.min(100, pctPos(r.ciHigh)))
              const estPct = Math.max(0, Math.min(100, pctPos(r.estimate)))
              const zeroPct = pctPos(0)
              const ariaLabel = `${r.label}${r.n !== undefined ? `, sample size ${fmtInt(r.n)}` : ''}: estimate ${r.estimate > 0 ? '+' : ''}${r.estimate.toFixed(2)}${unit}, 95% confidence interval ${r.ciLow > 0 ? '+' : ''}${r.ciLow.toFixed(2)}${unit} to ${r.ciHigh > 0 ? '+' : ''}${r.ciHigh.toFixed(2)}${unit}. ${r.significant ? 'Statistically significant.' : 'Statistically inconclusive.'}`

              return (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => {
                    setActiveId(r.id)
                    onSelect?.(r)
                  }}
                  onMouseEnter={() => setActiveId(r.id)}
                  onFocus={() => setActiveId(r.id)}
                  aria-label={ariaLabel}
                  className={`w-full text-left grid grid-cols-[minmax(190px,260px)_1fr_135px] gap-3 items-center py-2.5 px-1 rounded transition-colors ${
                    isSelected ? 'bg-teal-50/80' : 'hover:bg-slate-50'
                  }`}
                >
                  <div className="pr-2 min-w-0">
                    <div className="flex items-center gap-1.5 flex-wrap">
                      <span className={`text-[14px] truncate ${isSelected ? 'font-bold text-[#0F294A]' : 'font-medium text-slate-900'}`}>
                        {r.label}
                      </span>
                      {r.badge && (
                        <span className="text-[11px] font-mono px-1.5 py-0.5 rounded bg-slate-100 text-[#475569] border border-slate-200">
                          {r.badge}
                        </span>
                      )}
                    </div>
                    <div className="text-[12px] text-[#475569] flex items-center gap-1.5 tabular-nums">
                      {r.n !== undefined && <span>n = {fmtInt(r.n)}</span>}
                      {r.sublabel && <span className="truncate">{r.n !== undefined ? `· ${r.sublabel}` : r.sublabel}</span>}
                    </div>
                  </div>

                  <div className="relative h-7 flex items-center" aria-hidden="true">
                    {ticks.map((t) => (
                      <span
                        key={t}
                        style={{ left: `${pctPos(t)}%` }}
                        className={`absolute top-0 bottom-0 ${
                          t === 0 ? 'w-[1.5px] bg-[#0F294A]/70' : 'w-px bg-slate-200'
                        }`}
                      />
                    ))}
                    <span
                      style={{ left: `${lowPct}%`, width: `${Math.max(0.5, highPct - lowPct)}%` }}
                      className={`absolute h-[2.5px] rounded-full ${r.significant ? 'bg-[#0F766E]' : 'bg-slate-400'}`}
                    />
                    <span
                      style={{ left: `${lowPct}%` }}
                      className={`absolute w-[1.5px] h-2.5 -translate-x-1/2 ${r.significant ? 'bg-[#0F766E]' : 'bg-slate-400'}`}
                    />
                    <span
                      style={{ left: `${highPct}%` }}
                      className={`absolute w-[1.5px] h-2.5 -translate-x-1/2 ${r.significant ? 'bg-[#0F766E]' : 'bg-slate-400'}`}
                    />
                    {r.significant ? (
                      <span
                        style={{ left: `${estPct}%` }}
                        className="absolute w-3 h-3 rounded-full bg-[#0F766E] border-2 border-white shadow-sm -translate-x-1/2"
                      />
                    ) : (
                      <span
                        style={{ left: `${estPct}%` }}
                        className="absolute w-2.5 h-2.5 rotate-45 bg-white border-2 border-slate-500 -translate-x-1/2"
                      />
                    )}
                    <span className="sr-only" style={{ left: `${zeroPct}%` }} />
                  </div>

                  <div className="text-right tabular-nums">
                    <div className={`text-[14px] font-semibold inline-flex items-center justify-end gap-1 ${r.significant ? 'text-[#0F766E]' : 'text-slate-600'}`}>
                      {r.significant ? (
                        <CheckCircle2 className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                      ) : (
                        <MinusCircle className="w-3.5 h-3.5 shrink-0 text-slate-400" aria-hidden="true" />
                      )}
                      <span>
                        {r.estimate > 0 ? '+' : ''}
                        {r.estimate.toFixed(1)}
                        {unit}
                      </span>
                    </div>
                    <div className="text-[12px] text-[#475569]">
                      [{r.ciLow > 0 ? '+' : ''}
                      {r.ciLow.toFixed(1)}, {r.ciHigh > 0 ? '+' : ''}
                      {r.ciHigh.toFixed(1)}]
                    </div>
                  </div>
                </button>
              )
            })}
          </div>
        </div>
      </div>

      <figcaption className="text-[13px] text-[#475569] leading-relaxed border-t border-slate-100 pt-3">
        {caption}
      </figcaption>
    </figure>
  )
}
