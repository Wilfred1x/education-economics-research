import { useMemo, useState } from 'react'
import { geoAlbersUsa, geoPath } from 'd3-geo'
import { feature } from 'topojson-client'
import type { Topology, GeometryCollection } from 'topojson-specification'
import type { FeatureCollection, Geometry } from 'geojson'
import usAtlas from 'us-atlas/states-10m.json'
import { STATE_ABBR_BY_FIPS } from '../constants'
import { fmtPct, fmtUsd } from '../utils'

export type AtlasMetric = 'rpp_income' | 'nom_income' | 'unemp' | 'ba_plus'

export interface AtlasStateRow {
  fips: string
  abbr: string
  name: string
  rpp_2024: number
  rpp_2025: number
  median_hh_income_nom_2024: number
  median_hh_income_rpp_2024: number
  unemp_rate_2024: number
  lfp_rate_2024: number
  ba_plus_share_25p_pct: number
  hh_rank_nom: number
  hh_rank_rpp: number
  source_years: string
}

const COLOR_RAMP_HIGH_GOOD = ['#E2F1EF', '#A7DBD6', '#5FB3AC', '#1E8279', '#0F294A']
const COLOR_RAMP_LOW_GOOD = ['#0F294A', '#1E8279', '#5FB3AC', '#A7DBD6', '#E2F1EF']

function getMetricValue(row: AtlasStateRow, metric: AtlasMetric): number {
  switch (metric) {
    case 'rpp_income':
      return row.median_hh_income_rpp_2024
    case 'nom_income':
      return row.median_hh_income_nom_2024
    case 'unemp':
      return row.unemp_rate_2024
    case 'ba_plus':
      return row.ba_plus_share_25p_pct
  }
}

export function formatMetricValue(val: number, metric: AtlasMetric): string {
  if (metric === 'rpp_income' || metric === 'nom_income') return fmtUsd(val)
  return fmtPct(val, 1)
}

export function UsChoroplethMap({
  states,
  metric,
  selectedA,
  selectedB,
  onSelectState,
}: {
  states: AtlasStateRow[]
  metric: AtlasMetric
  selectedA: string
  selectedB: string
  onSelectState: (abbr: string) => void
}) {
  const [hoveredAbbr, setHoveredAbbr] = useState<string | null>(null)

  const byAbbr = useMemo(() => {
    const map: Record<string, AtlasStateRow> = {}
    for (const s of states) map[s.abbr] = s
    return map
  }, [states])

  const { features, pathGen } = useMemo(() => {
    const topo = usAtlas as unknown as Topology<{ states: GeometryCollection }>
    const fc = feature(topo, topo.objects.states) as unknown as FeatureCollection<Geometry>
    const filtered = fc.features.filter((f) => {
      const fips = String(f.id ?? '').padStart(2, '0')
      return Boolean(STATE_ABBR_BY_FIPS[fips])
    })
    const projection = geoAlbersUsa().fitSize([960, 560], {
      type: 'FeatureCollection',
      features: filtered,
    })
    return {
      features: filtered,
      pathGen: geoPath(projection),
    }
  }, [])

  const { minVal, maxVal, ramp } = useMemo(() => {
    const vals = states.map((s) => getMetricValue(s, metric))
    return {
      minVal: Math.min(...vals),
      maxVal: Math.max(...vals),
      ramp: metric === 'unemp' ? COLOR_RAMP_LOW_GOOD : COLOR_RAMP_HIGH_GOOD,
    }
  }, [states, metric])

  const getColor = (val: number) => {
    const span = Math.max(1e-9, maxVal - minVal)
    const t = Math.max(0, Math.min(0.9999, (val - minVal) / span))
    const idx = Math.floor(t * ramp.length)
    return ramp[idx]
  }

  const activeRow = byAbbr[hoveredAbbr ?? selectedA] ?? states[0]
  const dcRow = byAbbr['DC']

  const metricLabel = {
    rpp_income: 'Cost-of-living-adjusted median household income (BEA 2024 RPP)',
    nom_income: 'Nominal median household income (2024)',
    unemp: 'Unemployment rate (2024)',
    ba_plus: 'Adults 25+ with bachelor’s degree or higher (2024)',
  }[metric]

  return (
    <div className="space-y-3">
      <div
        role="status"
        aria-live="polite"
        className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-50 border border-slate-200 px-3.5 py-2 text-[14px]"
      >
        <div>
          <span className="font-semibold text-[#0F294A]">{activeRow.name} ({activeRow.abbr})</span>
          <span className="text-[#475569]"> · {metricLabel}: </span>
          <strong className="text-[#0F766E] tabular-nums">
            {formatMetricValue(getMetricValue(activeRow, metric), metric)}
          </strong>
        </div>
        <span className="text-[13px] text-[#475569]">Click any state (or D.C. button) to compare</span>
      </div>

      <div className="relative rounded-xl border border-slate-200 bg-white p-2 sm:p-4">
        <svg
          viewBox="0 0 960 560"
          className="w-full h-auto max-h-[460px] select-none"
          role="img"
          aria-label={`Interactive United States choropleth map showing ${metricLabel} for all 50 states and the District of Columbia.`}
        >
          <g>
            {features.map((feat) => {
              const fips = String(feat.id ?? '').padStart(2, '0')
              const abbr = STATE_ABBR_BY_FIPS[fips]
              const row = byAbbr[abbr]
              if (!row) return null
              const d = pathGen(feat)
              if (!d) return null
              const val = getMetricValue(row, metric)
              const isA = abbr === selectedA
              const isB = abbr === selectedB
              const isHover = abbr === hoveredAbbr

              return (
                <path
                  key={abbr}
                  d={d}
                  fill={getColor(val)}
                  stroke={isA ? '#B45309' : isB ? '#0F294A' : isHover ? '#0F294A' : '#FFFFFF'}
                  strokeWidth={isA || isB ? 2.6 : isHover ? 1.8 : 0.9}
                  className="cursor-pointer transition-opacity focus:outline-none"
                  tabIndex={0}
                  role="button"
                  aria-label={`${row.name}: ${formatMetricValue(val, metric)}`}
                  onClick={() => onSelectState(abbr)}
                  onMouseEnter={() => setHoveredAbbr(abbr)}
                  onMouseLeave={() => setHoveredAbbr(null)}
                  onFocus={() => setHoveredAbbr(abbr)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault()
                      onSelectState(abbr)
                    }
                  }}
                >
                  <title>{`${row.name}: ${formatMetricValue(val, metric)}`}</title>
                </path>
              )
            })}
          </g>
        </svg>

        <div className="mt-3 pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3 text-[13px]">
          <div className="flex items-center gap-2">
            <span className="text-[#475569] tabular-nums">{formatMetricValue(minVal, metric)}</span>
            <div className="flex h-3 w-36 sm:w-48 rounded overflow-hidden border border-slate-300" aria-hidden="true">
              {ramp.map((c) => (
                <span key={c} className="flex-1" style={{ backgroundColor: c }} />
              ))}
            </div>
            <span className="text-[#475569] tabular-nums">{formatMetricValue(maxVal, metric)}</span>
            {metric === 'unemp' && (
              <span className="text-[12px] text-[#475569] ml-1">(darker = lower unemployment)</span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {dcRow && (
              <button
                type="button"
                onClick={() => onSelectState('DC')}
                onMouseEnter={() => setHoveredAbbr('DC')}
                onMouseLeave={() => setHoveredAbbr(null)}
                className={`px-2.5 py-1 rounded-md border text-[13px] font-medium tabular-nums transition-colors ${
                  selectedA === 'DC' || selectedB === 'DC'
                    ? 'border-[#B45309] bg-amber-50 text-[#0F294A]'
                    : 'border-slate-300 bg-white hover:bg-slate-50 text-slate-800'
                }`}
              >
                D.C.: {formatMetricValue(getMetricValue(dcRow, metric), metric)}
              </button>
            )}
            <span className="text-[12px] text-[#475569] inline-flex items-center gap-1.5">
              <span className="w-3 h-0.5 bg-[#B45309] inline-block" aria-hidden="true" /> State A
              <span className="w-3 h-0.5 bg-[#0F294A] inline-block ml-2" aria-hidden="true" /> State B
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}
