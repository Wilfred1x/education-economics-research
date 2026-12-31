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
        className="inline-flex items-center gap-1 underline decoration-dotted decoration-[#566378] underline-offset-4 hover:text-[#4FC3B9] transition-colors text-left"
      >
        <span>{label ?? term}</span>
        <Info className="w-3.5 h-3.5 text-[#8B98AB] shrink-0" aria-hidden="true" />
      </button>
      {open && (
        <span
          role="tooltip"
          className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 z-50 w-72 max-w-[85vw] rounded-lg bg-[#243B55] text-[#E6E9EF] text-[13px] leading-snug p-3 shadow-md font-normal text-left"
        >
          <span className="block font-semibold text-[#6ED4CB] mb-0.5">{entry.short}</span>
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
    neutral: 'bg-[#1C222B] border-[#2D3543] text-[#C0CAD8]',
    teal: 'bg-[#193033] border-[#255754] text-[#D4DBE6]',
    amber: 'bg-[#262116] border-[#5E471A] border-l-4 border-l-[#D99B26] text-[#D4DBE6]',
    navy: 'bg-[#252C38] border-[#3A4454] border-l-4 border-l-[#7AA2D4] text-[#D4DBE6]',
  }[tone]

  return (
    <div className={`rounded-xl border p-4 sm:p-5 text-[15px] leading-relaxed ${styles}`}>
      {title && (
        <p className={`font-semibold mb-1 flex items-center gap-2 ${tone === 'amber' ? 'text-[#E8B855]' : 'text-[#E6E9EF]'}`}>
          {tone === 'amber' && <AlertTriangle className="w-4 h-4 shrink-0 text-[#E0A63B]" aria-hidden="true" />}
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
    <div className="rounded-xl border border-[#2D3543] bg-[#1C222B] overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        className="w-full flex items-center justify-between gap-3 px-4 py-3 text-left hover:bg-[#252C38] transition-colors"
      >
        <div>
          <span className="font-semibold text-[15px] text-[#E6E9EF]">{title}</span>
          {subtitle && <span className="block text-[13px] text-[#A3B0C2]">{subtitle}</span>}
        </div>
        {open ? (
          <ChevronDown className="w-4 h-4 text-[#8B98AB] shrink-0" aria-hidden="true" />
        ) : (
          <ChevronRight className="w-4 h-4 text-[#8B98AB] shrink-0" aria-hidden="true" />
        )}
      </button>
      {open && <div className="border-t border-[#2D3543] p-4 sm:p-5 bg-[#171C24]">{children}</div>}
    </div>
  )
}

export type ForestStatus = 'fdr_sig' | 'nominal_only' | 'inconclusive'
  export interface ForestRow {
  id: string
  label: string
  sublabel?: string
  n?: number
  estimate: number
  ciLow: number
  ciHigh: number
  significant: boolean
  status?: ForestStatus
    badge?: string
  extra?: string
}

export function ForestPlot({
  rows,
  title,
  caption,
  unit = '%',
  onSelect,
  showThreeStateLegend = false,
  selectedId,
  minOverride,
  maxOverride,
}: {
  rows: ForestRow[]
  title: string
  caption: string
  unit?: string
  onSelect?: (row: ForestRow) => void
  showThreeStateLegend?: boolean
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
    <figure className="rounded-xl border border-[#2D3543] bg-[#1C222B] p-4 sm:p-5 space-y-4 max-w-full min-w-0">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="text-[17px] font-semibold text-[#E6E9EF]">{title}</h3>
        <div className="flex flex-wrap items-center gap-4 text-[13px] text-[#A3B0C2]">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-[#2DA89E] inline-block" aria-hidden="true" />
            <span>{showThreeStateLegend ? 'Significant (BH-FDR q < 0.05)' : 'Statistically distinct from 0'}</span>
          </span>
          {showThreeStateLegend && (<span className="inline-flex items-center gap-1.5"><span className="w-2.5 h-2.5 bg-[#D99B26] border border-[#1C222B] inline-block" aria-hidden="true" /><span>Nominal only (p &lt; 0.05; fails BH-FDR)</span></span>)}
            <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rotate-45 border-2 border-[#8B98AB] bg-[#1C222B] inline-block" aria-hidden="true" />
            <span>Inconclusive (95% CI crosses 0{showThreeStateLegend ? ', p ≥ 0.05' : ''})</span>
          </span>
        </div>
      </div>

      {activeRow && (
        <div
          role="status"
          aria-live="polite"
          className="rounded-lg bg-[#252C38] border border-[#2D3543] px-3.5 py-2.5 text-[14px] flex flex-wrap items-center justify-between gap-2"
        >
          <div>
            <strong className="text-[#E6E9EF]">{activeRow.label}</strong>
            {activeRow.sublabel && <span className="text-[#A3B0C2]"> · {activeRow.sublabel}</span>}
            {activeRow.n !== undefined && <span className="text-[#A3B0C2] tabular-nums"> · n = {fmtInt(activeRow.n)}</span>}
          </div>
          <div className="tabular-nums text-[14px]">
            <strong className={activeRow.significant ? 'text-[#4FC3B9]' : 'text-[#C0CAD8]'}>
              {activeRow.estimate > 0 ? '+' : ''}
              {activeRow.estimate.toFixed(2)}
              {unit}
            </strong>{' '}
            <span className="text-[#A3B0C2]">
              (95% CI: {activeRow.ciLow > 0 ? '+' : ''}
              {activeRow.ciLow.toFixed(2)}
              {unit} to {activeRow.ciHigh > 0 ? '+' : ''}
              {activeRow.ciHigh.toFixed(2)}
              {unit})
            </span>
            {activeRow.extra && <span className="text-[#A3B0C2]"> · {activeRow.extra}</span>}
          </div>
        </div>
      )}

      <div className="overflow-x-auto max-w-full min-w-0">
        <div className="min-w-[600px]">
          <div className="grid grid-cols-[minmax(190px,260px)_1fr_135px] gap-3 pb-2 border-b border-[#2D3543] text-[13px] font-semibold text-[#A3B0C2]">
            <div>Group / Specification</div>
            <div className="relative h-5">
              {ticks.map((t) => (
                <span
                  key={t}
                  style={{ left: `${pctPos(t)}%` }}
                  className={`absolute -translate-x-1/2 tabular-nums ${t === 0 ? 'text-[#E6E9EF] font-bold' : ''}`}
                >
                  {t > 0 ? `+${t}` : t}
                  {unit}
                </span>
              ))}
            </div>
            <div className="text-right">Estimate (95% CI)</div>
          </div>

          <div className="divide-y divide-[#252C38]">
            {rows.map((r) => {
              const isSelected = selectedId === r.id
              const lowPct = Math.max(0, Math.min(100, pctPos(r.ciLow)))
              const highPct = Math.max(0, Math.min(100, pctPos(r.ciHigh)))
              const estPct = Math.max(0, Math.min(100, pctPos(r.estimate)))
              const zeroPct = pctPos(0); const status: ForestStatus = r.status ?? (r.significant ? 'fdr_sig' : 'inconclusive'); const statusText = !showThreeStateLegend
                ? (r.ciLow > 0 || r.ciHigh < 0 ? 'Unadjusted 95% CI excludes zero.' : 'Unadjusted 95% CI includes zero.')
                : status === 'fdr_sig' ? 'Significant after BH-FDR correction (q < 0.05).'
                : status === 'nominal_only' ? 'Nominal only (p < 0.05; 95% CI excludes zero, fails BH-FDR).'
                : 'Inconclusive (95% CI crosses zero, p >= 0.05).'; const barColor = status === 'fdr_sig' ? 'bg-[#2DA89E]' : status === 'nominal_only' ? 'bg-[#D99B26]' : 'bg-[#8B98AB]'; const textColor = status === 'fdr_sig' ? 'text-[#4FC3B9]' : status === 'nominal_only' ? 'text-[#E8B855]' : 'text-[#A3B0C2]'
              const ariaLabel = `${r.label}${r.n !== undefined ? `, sample size ${fmtInt(r.n)}` : ''}: estimate ${r.estimate > 0 ? '+' : ''}${r.estimate.toFixed(2)}${unit}, 95% confidence interval ${r.ciLow > 0 ? '+' : ''}${r.ciLow.toFixed(2)}${unit} to ${r.ciHigh > 0 ? '+' : ''}${r.ciHigh.toFixed(2)}${unit}. ${statusText}`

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
                    isSelected ? 'bg-[#193033]' : 'hover:bg-[#252C38]'
                  }`}
                >
                  <div className="pr-2 min-w-0">
                    <div className="flex items-center gap-1.5 flex-wrap">
                      <span className={`text-[14px] truncate ${isSelected ? 'font-bold text-[#E6E9EF]' : 'font-medium text-[#E6E9EF]'}`}>
                        {r.label}
                      </span>
                      {r.badge && (
                        <span className="text-[11px] font-mono px-1.5 py-0.5 rounded bg-[#252C38] text-[#A3B0C2] border border-[#2D3543]">
                          {r.badge}
                        </span>
                      )}
                    </div>
                    <div className="text-[12px] text-[#A3B0C2] flex items-center gap-1.5 tabular-nums">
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
                          t === 0 ? 'w-[1.5px] bg-[#7AA2D4]/80' : 'w-px bg-[#2D3543]'
                        }`}
                      />
                    ))}
                    <span
                      style={{ left: `${lowPct}%`, width: `${Math.max(0.5, highPct - lowPct)}%` }}
                      className={`absolute h-[2.5px] rounded-full ${barColor}`}
                    />
                    <span
                      style={{ left: `${lowPct}%` }}
                      className={`absolute w-[1.5px] h-2.5 -translate-x-1/2 ${barColor}`}
                    />
                    <span
                      style={{ left: `${highPct}%` }}
                      className={`absolute w-[1.5px] h-2.5 -translate-x-1/2 ${barColor}`}
                    />
                    {status === 'fdr_sig' ? (
                      <span
                        style={{ left: `${estPct}%` }}
                        className="absolute w-3 h-3 rounded-full bg-[#2DA89E] border-2 border-[#1C222B] shadow-none -translate-x-1/2"
                      />
                    ) : status === 'nominal_only' ? (<span style={{ left: `${estPct}%` }} className="absolute w-3 h-3 bg-[#D99B26] border-2 border-[#1C222B] shadow-none -translate-x-1/2" />) : (
                      <span
                        style={{ left: `${estPct}%` }}
                        className="absolute w-2.5 h-2.5 rotate-45 bg-[#1C222B] border-2 border-[#8B98AB] -translate-x-1/2"
                      />
                    )}
                    <span className="sr-only" style={{ left: `${zeroPct}%` }} />
                  </div>

                  <div className="text-right tabular-nums">
                    <div className={`text-[14px] font-semibold inline-flex items-center justify-end gap-1 ${textColor}`}>
                      {status === 'fdr_sig' ? (
                        <CheckCircle2 className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                      ) : status === 'nominal_only' ? (<AlertTriangle className="w-3.5 h-3.5 shrink-0 text-[#E0A63B]" aria-hidden="true" />) : (
                        <MinusCircle className="w-3.5 h-3.5 shrink-0 text-[#8B98AB]" aria-hidden="true" />
                      )}
                      <span>
                        {r.estimate > 0 ? '+' : ''}
                        {r.estimate.toFixed(1)}
                        {unit}
                      </span>
                    </div>
                    <div className="text-[12px] text-[#A3B0C2]">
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

      <figcaption className="text-[13px] text-[#A3B0C2] leading-relaxed border-t border-[#252C38] pt-3">
        {caption}
      </figcaption>
    </figure>
  )
}
