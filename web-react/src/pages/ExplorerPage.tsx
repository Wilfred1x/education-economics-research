import { useEffect, useMemo, useState } from 'react'
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, Cell, Legend, ReferenceLine,
} from 'recharts'
import { CheckCircle2, Download, RotateCcw, Search, XCircle } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { TERM_GLOSSARY } from '../constants'
import { Callout, Collapsible, TermTip } from '../components/ui'
import {
  UsChoroplethMap,
  type AtlasMetric,
  formatMetricValue,
} from '../components/UsChoroplethMap'
import { downloadCsv, fmtPct, fmtUsd } from '../utils'

type ExplorerSub = 'atlas' | 'simulator' | 'lab'

const SUB_TABS: { id: ExplorerSub; label: string }[] = [
  { id: 'atlas', label: 'National Atlas' },
  { id: 'simulator', label: 'Compare Education Pathways' },
  { id: 'lab', label: 'Learning Lab' },
]

const QUIZ_STORAGE_KEY = 'eer_v5_learning_lab_progress'

interface QuizItem {
  id: string
  level: 'Beginner' | 'Intermediate' | 'Advanced'
  prompt: string
  options: string[]
  correct: number
  explanation: string
  wrongReasons: Record<number, string>
}

const fdrCounts = {
  total: v4.ma_sdr_subgroups.subgroups.length,
  significant: v4.ma_sdr_subgroups.subgroups.filter(r => r.q_bh_fdr < 0.05).length,
  nominal: v4.ma_sdr_subgroups.subgroups.filter(r => r.q_bh_fdr >= 0.05 && r.p_raw < 0.05).length,
  inconclusive: v4.ma_sdr_subgroups.subgroups.filter(r => r.p_raw >= 0.05).length,
}
const fdrBreakdown = `${fdrCounts.significant} significant, ${fdrCounts.nominal} nominally significant, and ${fdrCounts.inconclusive} inconclusive`

const QUIZ_ITEMS: QuizItem[] = [
  {
    id: 'q1',
    level: 'Beginner',
    prompt: 'What does BEA 2024 Regional Price Parity (RPP) adjustment do in the National Atlas?',
    options: [
      'Predicts future state inflation',
      'Adjusts real median household income in constant 2025 dollars, before regional price adjustment, for state cost-of-living differences',
      'Replaces the unemployment rate',
      'Measures the causal return to college',
    ],
    correct: 1,
    explanation: 'Correct. RPP (U.S. average = 100) scales real median household income in constant 2025 dollars, before regional price adjustment, to reflect local purchasing power across all 50 states and D.C.',
    wrongReasons: {
      0: 'RPP compares price levels across states in the same year; it does not forecast future inflation.',
      2: 'Unemployment is tracked separately from price levels.',
      3: 'RPP is a cost-of-living index, not a regression estimate of college returns.',
    },
  },
  {
    id: 'q2',
    level: 'Beginner',
    prompt: 'How should you interpret the outputs in the Compare Education Pathways simulator?',
    options: [
      'Guaranteed future salaries for Massachusetts students',
      'Causal earnings returns from completing a degree',
      'Hypothetical simulated scenario projections (not empirical findings)',
      'Official U.S. Bureau of Labor Statistics forecasts',
    ],
    correct: 2,
    explanation: 'Correct. The simulator illustrates user-configurable cash flows and NPV paths anchored to 2024 baseline medians.',
    wrongReasons: {
      0: 'Individual earnings vary widely by major, occupation, and local labor market.',
      1: 'Observational baselines cannot prove what an individual would have earned otherwise.',
      3: 'The projections are calculated in your browser from your selected assumptions, not BLS forecasts.',
    },
  },
  {
    id: 'q3',
    level: 'Intermediate',
    prompt: 'Why does the Massachusetts headline model report +9.94% while the harmonized New England table reports +9.52%?',
    options: [
      'Different sample sizes',
      'Including vs. omitting Massachusetts 6-region fixed effects',
      'Different inflation adjustment years',
      'Rounding differences in Excel',
    ],
    correct: 1,
    explanation: 'Correct. Both use N = 28,508, PWGTP weights, and identical controls; the 0.42 percentage point difference comes solely from 6-region fixed effects.',
    wrongReasons: {
      0: 'Both models use the exact same 28,508 Massachusetts working adults.',
      2: 'Both adjust wages to 2024 real dollars using the same ACS factor.',
      3: 'The gap is 0.42 percentage points—too large to come from rounding.',
    },
  },
  {
    id: 'q4',
    level: 'Advanced',
    prompt: `Across the ${fdrCounts.total} Massachusetts 80-replicate SDR subgroup tests, what is the Benjamini-Hochberg FDR classification breakdown?`,
    options: ['All 27', '20 significant', fdrBreakdown, '5 significant'],
    correct: 2,
    explanation: `Correct. After Benjamini-Hochberg FDR control: ${fdrBreakdown}.`,
    wrongReasons: {
      0: 'Several smaller or lower-return subgroups have confidence intervals crossing zero.',
      1: 'Controlling the false discovery rate filters out marginal unadjusted results.',
      3: 'More than five subgroups—including healthcare, trades, and both age groups—remain significant.',
    },
  },
]

const LAB_CONTENT = {
  beginner: {
    label: 'Beginner',
    title: 'Earnings, Percentages, and Averages',
    intuition:
      'Think of a line of 100 workers arranged from lowest to highest pay. The person in the middle earns the median wage—it stays steady even if one executive earns millions. When comparing two groups, we use percentages (%) for relative pay gaps and percentage points (pp) for employment rate gaps.',
    example:
      'In Massachusetts (2024), the median worker with some college and no degree earns $53,808, while the median associate degree holder earns $60,915—a gap of $7,107, or +13.2% before adjusting for hours worked and other factors.',
  },
  intermediate: {
    label: 'Intermediate',
    title: 'Sampling, Correlation, Regression, and Confidence Intervals',
    intuition:
      'Because the Census surveys a sample rather than every resident, every estimate carries sampling uncertainty—shown as a 95% confidence interval. Regression compares workers who look similar on measured traits (age, sex, hours worked, region), but correlation still cannot rule out unmeasured differences like prior preparation.',
    example:
      'Our adjusted Massachusetts estimate is +9.94% with a 95% confidence interval from +5.35% to +14.74%. Because the entire interval sits above zero, it is statistically distinct from no difference.',
  },
  advanced: {
    label: 'Advanced',
    title: 'SDR Weights, Fixed Effects, and Multiple-Testing Sensitivity',
    intuition:
      'Complex household surveys like ACS require replicate weights to estimate variance accurately. Official 80-replicate Successive Difference Replication (SDR) captures clustering and stratification without relying solely on homoskedastic or naive HC3 assumptions. Adding sub-state region fixed effects absorbs Boston vs. non-Boston pay levels.',
    example:
      `Running ${fdrCounts.total} subgroup tests raises the chance of false positives. Benjamini-Hochberg results: ${fdrBreakdown}.`,
  },
}

const DEFAULT_SIM = {
  tuitionAa: v4.simulator_defaults.public_aa_median_tuition,
  tuitionBa: v4.simulator_defaults.public_ba_median_tuition,
  annualGrant: 2500,
  wageGrowth: 3.5,
  inflation: 2.5,
  discountRate: 4.0,
  horizon: 35,
  volatility: 8,
}

function PairedSlider({
  label,
  value,
  min,
  max,
  step,
  onChange,
  suffix = '',
  prefix = '',
}: {
  label: string
  value: number
  min: number
  max: number
  step: number
  onChange: (n: number) => void
  suffix?: string
  prefix?: string
}) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between gap-2">
        <label className="text-[14px] font-medium text-[#E6E9EF]">{label}</label>
        <div className="inline-flex items-center rounded-md border border-[#2D3543] bg-[#14181F] overflow-hidden">
          {prefix && <span className="pl-2 text-[13px] text-[#A3B0C2]">{prefix}</span>}
          <input
            type="number"
            min={min}
            max={max}
            step={step}
            value={value}
            onChange={(e) => {
              const num = Number(e.target.value)
              if (!Number.isNaN(num)) onChange(Math.max(min, Math.min(max, num)))
            }}
            aria-label={label}
            className="w-20 px-2 py-1 text-right text-[13px] font-semibold tabular-nums bg-transparent text-[#E6E9EF] focus:outline-none"
          />
          {suffix && <span className="pr-2 text-[13px] text-[#A3B0C2]">{suffix}</span>}
        </div>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        aria-label={`${label} slider`}
        className="w-full accent-[#2DA89E]"
      />
    </div>
  )
}

export function ExplorerPage({ initialSub }: { initialSub?: string }) {
  const validInitial: ExplorerSub =
    initialSub && SUB_TABS.some((t) => t.id === initialSub) ? (initialSub as ExplorerSub) : 'atlas'
  const [sub, setSub] = useState<ExplorerSub>(validInitial)

  const [atlasMetric, setAtlasMetric] = useState<AtlasMetric>('rpp_income')
  const [atlasSearch, setAtlasSearch] = useState('')
  const [atlasSort, setAtlasSort] = useState<'metric' | 'name' | 'rpp'>('metric')
  const [atlasAsc, setAtlasAsc] = useState(false)
  const [compareA, setCompareA] = useState('MA')
  const [compareB, setCompareB] = useState('TX')
  const [nextSlot, setNextSlot] = useState<'A' | 'B'>('B')

  const [sim, setSim] = useState(DEFAULT_SIM)

  const [labLevel, setLabLevel] = useState<'beginner' | 'intermediate' | 'advanced'>('beginner')
  const [glossarySearch, setGlossarySearch] = useState('')
  const [answers, setAnswers] = useState<Record<string, number>>(() => {
    try {
      const saved = localStorage.getItem(QUIZ_STORAGE_KEY)
      return saved ? JSON.parse(saved) : {}
    } catch {
      return {}
    }
  })

  useEffect(() => {
    try {
      localStorage.setItem(QUIZ_STORAGE_KEY, JSON.stringify(answers))
    } catch {
      // ignore storage quota errors
    }
  }, [answers])

  const getVal = (s: typeof v4.national_atlas[number], m: AtlasMetric) => {
    if (m === 'rpp_income') return s.median_hh_income_rpp_2024
    if (m === 'nom_income') return s.median_hh_income_nom_2024
    if (m === 'unemp') return s.unemp_rate_2024
    return s.ba_plus_share_25p_pct
  }

  const nationalAvg = useMemo(() => {
    const vals = v4.national_atlas.map((s) => getVal(s, atlasMetric))
    return vals.reduce((a, b) => a + b, 0) / vals.length
  }, [atlasMetric])

  const atlasSorted = useMemo(() => {
    const q = atlasSearch.trim().toLowerCase()
    const rows = v4.national_atlas.filter(
      (s) => !q || s.name.toLowerCase().includes(q) || s.abbr.toLowerCase().includes(q),
    )
    return rows.sort((a, b) => {
      if (atlasSort === 'name') return atlasAsc ? a.name.localeCompare(b.name) : b.name.localeCompare(a.name)
      const av = atlasSort === 'rpp' ? a.rpp_2024 : getVal(a, atlasMetric)
      const bv = atlasSort === 'rpp' ? b.rpp_2024 : getVal(b, atlasMetric)
      return atlasAsc ? av - bv : bv - av
    })
  }, [atlasMetric, atlasSearch, atlasSort, atlasAsc])

  const top12Data = useMemo(() => {
    const sorted = [...v4.national_atlas].sort((a, b) =>
      atlasMetric === 'unemp'
        ? getVal(a, atlasMetric) - getVal(b, atlasMetric)
        : getVal(b, atlasMetric) - getVal(a, atlasMetric),
    )
    return sorted.slice(0, 12).map((s) => ({
      abbr: s.abbr,
      name: s.name,
      value: getVal(s, atlasMetric),
    }))
  }, [atlasMetric])

  const stateA = v4.national_atlas.find((s) => s.abbr === compareA) ?? v4.national_atlas[0]
  const stateB = v4.national_atlas.find((s) => s.abbr === compareB) ?? v4.national_atlas[1]

  const handleMapSelect = (abbr: string) => {
    if (nextSlot === 'A') {
      setCompareA(abbr)
      setNextSlot('B')
    } else {
      setCompareB(abbr)
      setNextSlot('A')
    }
  }

  const { simScenarios, cumulativeSeries, realDiscountPct, realWageGrowthPct } = useMemo(() => {
    const bw = v4.simulator_defaults.baseline_wages_ftfy_2024
    const infl = sim.inflation / 100
    const realG = (1 + sim.wageGrowth / 100) / (1 + infl) - 1
    const realR = (1 + sim.discountRate / 100) / (1 + infl) - 1
    const sigma = sim.volatility / 100
    const aaNet = Math.max(0, sim.tuitionAa - sim.annualGrant)
    const baNet = Math.max(0, sim.tuitionBa - sim.annualGrant)

    const specs = [
      { id: 'HS', label: 'High school diploma', short: 'HS', yrsSchool: 0, costAt: () => 0, baseWage: bw['High School / GED'], color: '#8B98AB' },
      { id: 'AA', label: 'Associate degree', short: 'AA', yrsSchool: 2, costAt: () => aaNet, baseWage: bw['Associate Degree'], color: '#2DA89E' },
      { id: 'CC_BA', label: 'Community college → BA', short: 'CC→BA', yrsSchool: 4, costAt: (t: number) => (t < 2 ? aaNet : baNet), baseWage: bw["Bachelor's Degree"], color: '#7AA2D4' },
      { id: 'BA', label: "Bachelor's degree (4-yr)", short: 'BA', yrsSchool: 4, costAt: () => baNet, baseWage: bw["Bachelor's Degree"], color: '#D99B26' },
    ]

    const calcNpv = (sp: typeof specs[number], shock = 0) => {
      let npv = 0
      for (let t = 0; t < sim.horizon; t++) {
        const cf = t < sp.yrsSchool ? -sp.costAt(t) : sp.baseWage * Math.pow(1 + realG + shock, t - sp.yrsSchool)
        npv += cf / Math.pow(1 + realR, t + 1)
      }
      return npv
    }

    const hsNpv = calcNpv(specs[0])
    let seed = 4219
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646 }
    const norm = () => Math.sqrt(-2 * Math.log(Math.max(1e-9, rand()))) * Math.cos(2 * Math.PI * rand())

    const scenarioRows = specs.map((sp) => {
      const npv = calcNpv(sp)
      const draws: number[] = []
      for (let i = 0; i < 200; i++) draws.push(calcNpv(sp, norm() * sigma * 0.25))
      draws.sort((a, b) => a - b)
      let breakEven: number | null = null
      let cumSelf = 0
      let cumHs = 0
      for (let t = 0; t < sim.horizon; t++) {
        cumSelf += (t < sp.yrsSchool ? -sp.costAt(t) : sp.baseWage * Math.pow(1 + realG, t - sp.yrsSchool)) / Math.pow(1 + realR, t + 1)
        cumHs += (specs[0].baseWage * Math.pow(1 + realG, t)) / Math.pow(1 + realR, t + 1)
        if (sp.id !== 'HS' && breakEven === null && cumSelf > cumHs) breakEven = t + 1
      }
      return {
        ...sp,
        npv,
        netVsHs: npv - hsNpv,
        mcP10: draws[20],
        mcP90: draws[180],
        breakEven,
      }
    })

    const series: Record<string, number>[] = []
    const cum: Record<string, number> = { HS: 0, AA: 0, CC_BA: 0, BA: 0 }
    for (let t = 0; t < sim.horizon; t++) {
      for (const sp of specs) {
        const cf = t < sp.yrsSchool ? -sp.costAt(t) : sp.baseWage * Math.pow(1 + realG, t - sp.yrsSchool)
        cum[sp.id] += cf / Math.pow(1 + realR, t + 1)
      }
      series.push({
        year: t + 1,
        HS: Math.round(cum.HS),
        AA: Math.round(cum.AA),
        CC_BA: Math.round(cum.CC_BA),
        BA: Math.round(cum.BA),
      })
    }

    return { simScenarios: scenarioRows, cumulativeSeries: series, realDiscountPct: realR * 100, realWageGrowthPct: realG * 100 }
  }, [sim])

  const filteredGlossary = useMemo(() => {
    const q = glossarySearch.trim().toLowerCase()
    return Object.entries(TERM_GLOSSARY).filter(
      ([k, v]) => !q || k.toLowerCase().includes(q) || v.short.toLowerCase().includes(q) || v.detail.toLowerCase().includes(q),
    )
  }, [glossarySearch])

  const correctCount = QUIZ_ITEMS.filter((q) => answers[q.id] === q.correct).length

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          Data Explorer
        </h1>
        <p className="text-[16px] text-[#A3B0C2] prose-measure">
          The National Atlas compares household income across states. The primary Massachusetts research measures individual earnings. The pathway simulator reports hypothetical scenarios, and the Learning Lab builds statistical intuition.
        </p>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-[#2D3543] pb-3" role="tablist" aria-label="Explorer sections">
        {SUB_TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            aria-selected={sub === t.id}
            onClick={() => setSub(t.id)}
            className={`px-4 py-2 rounded-lg text-[14px] font-medium transition-colors ${
              sub === t.id
                ? 'bg-[#243B55] text-[#E6E9EF]'
                : 'bg-[#1C222B] border border-[#2D3543] text-[#C0CAD8] hover:bg-[#252C38]'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {sub === 'atlas' && (
        <section className="space-y-6">
          <Callout tone="navy" title="Household income, not individual earnings">
            The National Atlas measures median household income, unemployment, bachelor’s-degree attainment, and regional prices. The primary Massachusetts research measures individual worker earnings. Atlas rankings are not estimates of the associate-degree earnings association.
          </Callout>
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-[#1C222B] border border-[#2D3543] p-4">
            <label className="text-[14px] flex flex-wrap items-center gap-2 min-w-0 max-w-full">
              <span className="font-semibold text-[#E6E9EF]">Map metric:</span>
              <select
                value={atlasMetric}
                onChange={(e) => setAtlasMetric(e.target.value as AtlasMetric)}
                className="max-w-full min-w-0 rounded-lg border border-[#2D3543] bg-[#14181F] px-3 py-1.5 text-[14px] text-[#E6E9EF]"
              >
                <option value="rpp_income">RPP-adjusted household income</option>
                <option value="nom_income">Real median household income (2025 $)</option>
                <option value="unemp">Unemployment rate (2024)</option>
                <option value="ba_plus">Bachelor’s degree or higher, ages 25+ (2024)</option>
              </select>
            </label>
            <div className="flex flex-wrap items-center gap-3 text-[14px]">
              <span className="text-[#A3B0C2] tabular-nums">
                51-jurisdiction mean: <strong className="text-[#E6E9EF]">{formatMetricValue(nationalAvg, atlasMetric)}</strong>
              </span>
              <button
                type="button"
                onClick={() => downloadCsv('national_atlas_51_jurisdictions_2024.csv', v4.national_atlas.map(({ median_hh_income_nom_2024, median_hh_income_rpp_2024, hh_rank_nom, ...rest }) => ({
                  ...rest,
                  median_hh_income_constant_2025_usd_before_rpp: median_hh_income_nom_2024,
                  median_hh_income_constant_2025_usd_rpp_adjusted: median_hh_income_rpp_2024,
                  hh_rank_before_rpp: hh_rank_nom,
                })))}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] text-[13px] font-medium"
              >
                <Download className="w-4 h-4" aria-hidden="true" />
                Export CSV
              </button>
            </div>
          </div>

          <UsChoroplethMap
            states={v4.national_atlas}
            metric={atlasMetric}
            selectedA={compareA}
            selectedB={compareB}
            onSelectState={handleMapSelect}
          />

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-[20px] font-bold text-[#E6E9EF]">Side-by-Side State Comparison</h2>
              <div className="flex flex-wrap items-center gap-2 text-[14px]">
                <select
                  value={compareA}
                  onChange={(e) => setCompareA(e.target.value)}
                  aria-label="Select first state"
                  className="rounded-lg border border-[#D99B26] bg-[#14181F] px-2.5 py-1.5 font-medium text-[#E6E9EF]"
                >
                  {v4.national_atlas.map((s) => (
                    <option key={s.abbr} value={s.abbr}>{s.name} ({s.abbr})</option>
                  ))}
                </select>
                <span className="text-[#A3B0C2]">vs.</span>
                <select
                  value={compareB}
                  onChange={(e) => setCompareB(e.target.value)}
                  aria-label="Select second state"
                  className="rounded-lg border border-[#7AA2D4] bg-[#14181F] px-2.5 py-1.5 font-medium text-[#E6E9EF]"
                >
                  {v4.national_atlas.map((s) => (
                    <option key={s.abbr} value={s.abbr}>{s.name} ({s.abbr})</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-[14px] tabular-nums">
                <thead className="bg-[#252C38] border-y border-[#2D3543] text-[#A3B0C2]">
                  <tr>
                    <th className="text-left p-2.5 font-semibold">Indicator (2024)</th>
                    <th className="text-right p-2.5 font-semibold text-[#E8B856]">{stateA.name}</th>
                    <th className="text-right p-2.5 font-semibold text-[#E6E9EF]">{stateB.name}</th>
                    <th className="text-right p-2.5 font-semibold">Difference ({stateA.abbr} − {stateB.abbr})</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#2D3543] text-[#C0CAD8]">
                  <tr>
                    <td className="p-2.5 font-medium">Adjusted median household income (<TermTip term="RPP" label="RPP" />)</td>
                    <td className="p-2.5 text-right font-semibold">{fmtUsd(stateA.median_hh_income_rpp_2024)}</td>
                    <td className="p-2.5 text-right font-semibold">{fmtUsd(stateB.median_hh_income_rpp_2024)}</td>
                    <td className="p-2.5 text-right text-[#4FC3B9] font-semibold">
                      {stateA.median_hh_income_rpp_2024 - stateB.median_hh_income_rpp_2024 >= 0 ? '+' : ''}
                      {fmtUsd(stateA.median_hh_income_rpp_2024 - stateB.median_hh_income_rpp_2024)}
                    </td>
                  </tr>
                  <tr>
                    <td className="p-2.5 font-medium">Cost-of-living index (U.S. = 100)</td>
                    <td className="p-2.5 text-right">{stateA.rpp_2024.toFixed(1)}</td>
                    <td className="p-2.5 text-right">{stateB.rpp_2024.toFixed(1)}</td>
                    <td className="p-2.5 text-right">
                      {stateA.rpp_2024 - stateB.rpp_2024 >= 0 ? '+' : ''}
                      {(stateA.rpp_2024 - stateB.rpp_2024).toFixed(1)} pts
                    </td>
                  </tr>
                  <tr>
                    <td className="p-2.5 font-medium">Unemployment rate</td>
                    <td className="p-2.5 text-right">{fmtPct(stateA.unemp_rate_2024, 1)}</td>
                    <td className="p-2.5 text-right">{fmtPct(stateB.unemp_rate_2024, 1)}</td>
                    <td className="p-2.5 text-right">
                      {stateA.unemp_rate_2024 - stateB.unemp_rate_2024 >= 0 ? '+' : ''}
                      {(stateA.unemp_rate_2024 - stateB.unemp_rate_2024).toFixed(1)} pp
                    </td>
                  </tr>
                  <tr>
                    <td className="p-2.5 font-medium">Bachelor’s degree or higher (ages 25+)</td>
                    <td className="p-2.5 text-right">{fmtPct(stateA.ba_plus_share_25p_pct, 1)}</td>
                    <td className="p-2.5 text-right">{fmtPct(stateB.ba_plus_share_25p_pct, 1)}</td>
                    <td className="p-2.5 text-right">
                      {stateA.ba_plus_share_25p_pct - stateB.ba_plus_share_25p_pct >= 0 ? '+' : ''}
                      {(stateA.ba_plus_share_25p_pct - stateB.ba_plus_share_25p_pct).toFixed(1)} pp
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-3">
            <h2 className="text-[20px] font-bold text-[#E6E9EF]">
              Top 12 States{atlasMetric === 'unemp' ? ' (Lowest Unemployment Rate)' : ''}
            </h2>
            <div className="h-64 w-full min-w-0 max-w-full" role="img" aria-label="Bar chart showing top 12 jurisdictions for selected metric.">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={top12Data} margin={{ top: 10, right: 16, left: 8, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2D3543" vertical={false} />
                  <XAxis dataKey="abbr" tick={{ fontSize: 13, fill: '#C0CAD8' }} />
                  <YAxis
                    tickFormatter={(v) => (atlasMetric === 'rpp_income' || atlasMetric === 'nom_income' ? `$${Math.round(v / 1000)}k` : `${v}%`)}
                    tick={{ fontSize: 12, fill: '#A3B0C2' }}
                  />
                  <Tooltip formatter={(v: number) => formatMetricValue(v, atlasMetric)} allowEscapeViewBox={{ x: false, y: true }} wrapperStyle={{ maxWidth: '100%', outline: 'none' }} contentStyle={{ backgroundColor: '#1C222B', borderColor: '#2D3543', color: '#E6E9EF', borderRadius: 8, fontSize: 14, whiteSpace: 'normal' }} itemStyle={{ color: '#E6E9EF' }} labelStyle={{ color: '#A3B0C2' }} />
                  <Bar dataKey="value" isAnimationActive={false} radius={[4, 4, 0, 0]}>
                    {top12Data.map((r) => (
                      <Cell key={r.abbr} fill={r.abbr === 'MA' ? '#7AA2D4' : '#2DA89E'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-[13px] text-[#A3B0C2]">
              Sources (all via FRED, 50 states + D.C.): Median household income from U.S. Census CPS ASEC (MEHOINUS{'{ST}'}A672N, constant 2025 C-CPI-U dollars—distinct from individual wages in the MA regression models and from ACS 1-Year income); unemployment rate from BLS LAUS ({'{ST}'}UR, 2024 annual average); BA+ attainment (25+) from Census ACS 1-Year (GCT1502{'{ST}'}); Regional Price Parities from BEA ({'{ST}'}RPPALL, 2024, U.S. = 100).
            </p>
          </div>

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-[20px] font-bold text-[#E6E9EF]">All 51 Jurisdictions</h2>
              <div className="relative">
                <Search className="w-4 h-4 text-[#8B98AB] absolute left-3 top-2.5" aria-hidden="true" />
                <input
                  value={atlasSearch}
                  onChange={(e) => setAtlasSearch(e.target.value)}
                  placeholder="Search state..."
                  aria-label="Search states in table"
                  className="pl-9 pr-3 py-1.5 rounded-lg border border-[#2D3543] bg-[#14181F] text-[#E6E9EF] placeholder:text-[#8B98AB] text-[14px] w-48"
                />
              </div>
            </div>
            <div className="overflow-x-auto max-h-96 max-w-full rounded-lg border border-[#2D3543]">
              <table className="w-full text-[14px] tabular-nums">
                <thead className="bg-[#252C38] border-b border-[#2D3543] sticky top-0 text-[#A3B0C2]">
                  <tr>
                    <th className="text-left p-2.5 cursor-pointer" onClick={() => { setAtlasSort('name'); setAtlasAsc(!atlasAsc) }}>Jurisdiction</th>
                    <th className="text-right p-2.5 cursor-pointer" onClick={() => { setAtlasSort('rpp'); setAtlasAsc(!atlasAsc) }}>RPP 2024</th>
                    <th className="text-right p-2.5 cursor-pointer" onClick={() => { setAtlasSort('metric'); setAtlasAsc(!atlasAsc) }}>RPP Income (2025$)</th>
                    <th className="text-right p-2.5">Household income (2025 $)</th>
                    <th className="text-right p-2.5">Unemp.</th>
                    <th className="text-right p-2.5">BA+ (25+)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#2D3543] text-[#C0CAD8]">
                  {atlasSorted.map((s) => (
                    <tr
                      key={s.abbr}
                      onClick={() => handleMapSelect(s.abbr)}
                      className={`cursor-pointer ${s.abbr === 'MA' ? 'bg-[#1D2D31] font-semibold' : 'hover:bg-[#252C38]'}`}
                    >
                      <td className="p-2.5 text-[#E6E9EF]">{s.name} ({s.abbr})</td>
                      <td className="p-2.5 text-right">{s.rpp_2024.toFixed(1)}</td>
                      <td className="p-2.5 text-right">{fmtUsd(s.median_hh_income_rpp_2024)}</td>
                      <td className="p-2.5 text-right">{fmtUsd(s.median_hh_income_nom_2024)}</td>
                      <td className="p-2.5 text-right">{fmtPct(s.unemp_rate_2024, 1)}</td>
                      <td className="p-2.5 text-right">{fmtPct(s.ba_plus_share_25p_pct, 1)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}

      {sub === 'simulator' && (
        <section className="space-y-6">
          <Callout tone="amber" title="Hypothetical simulated projections">
            Every figure in this simulator is hypothetical. These scenario illustrations are separate from the empirical regression findings and are not statistical confidence intervals.
          </Callout>

          <div className="rounded-xl bg-[#262116] border border-[#5E471A] p-5 sm:p-6">
            <p className="text-[12px] font-semibold uppercase tracking-wide text-[#E8B856] mb-1">
              Hypothetical · Simulated economic value
            </p>
            <p className="text-[14px] font-medium text-[#A3B0C2]">
              Baseline associate-degree pathway vs. high school or GED, 35-year horizon
            </p>
            <p className="mt-2 text-[36px] sm:text-[42px] font-bold text-[#E8B856] leading-none tabular-nums">
              +$172,916
            </p>
            <p className="mt-2 text-[13px] text-[#A3B0C2] leading-relaxed">
              Published baseline hypothetical NPV under the default simulator assumptions. Conservative (+$89,521, 30-year horizon) and optimistic (+$245,741, 40-year horizon) figures use different assumptions and are scenario illustrations, not confidence intervals. Changing the controls below updates the live hypothetical table; it does not change the published baseline figure.
            </p>
          </div>

          <div className="grid lg:grid-cols-12 gap-5 min-w-0">
            <div className="lg:col-span-5 min-w-0 rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-5">
              <div className="flex items-center justify-between gap-2">
                <h2 className="text-[20px] font-bold text-[#E6E9EF]">Scenario Assumptions</h2>
                <button
                  type="button"
                  onClick={() => setSim(DEFAULT_SIM)}
                  className="inline-flex items-center gap-1.5 text-[13px] font-medium text-[#4FC3B9] hover:underline"
                >
                  <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
                  Reset to Defaults
                </button>
              </div>

              <div className="space-y-4">
                <div className="flex flex-wrap gap-2 pb-1"><button type="button" onClick={() => setSim({ tuitionAa: v4.simulator_defaults.public_aa_median_tuition, tuitionBa: v4.simulator_defaults.public_ba_median_tuition, annualGrant: 0, wageGrowth: 2.5, inflation: 3.0, discountRate: 5.5, horizon: 30, volatility: sim.volatility })} className="px-2.5 py-1 rounded-md text-[12px] font-medium bg-[#14181F] hover:bg-[#252C38] border border-[#2D3543] text-[#E6E9EF] transition-colors">Conservative</button><button type="button" onClick={() => setSim({ tuitionAa: v4.simulator_defaults.public_aa_median_tuition, tuitionBa: v4.simulator_defaults.public_ba_median_tuition, annualGrant: 2500, wageGrowth: 3.5, inflation: 2.5, discountRate: 4.0, horizon: 35, volatility: sim.volatility })} className="px-2.5 py-1 rounded-md text-[12px] font-medium bg-[#14181F] hover:bg-[#252C38] border border-[#2DA89E] text-[#4FC3B9] transition-colors">Baseline</button><button type="button" onClick={() => setSim({ tuitionAa: v4.simulator_defaults.public_aa_median_tuition, tuitionBa: v4.simulator_defaults.public_ba_median_tuition, annualGrant: 5000, wageGrowth: 4.5, inflation: 2.0, discountRate: 3.5, horizon: 40, volatility: sim.volatility })} className="px-2.5 py-1 rounded-md text-[12px] font-medium bg-[#14181F] hover:bg-[#252C38] border border-[#D99B26] text-[#E8B856] transition-colors">Optimistic</button></div><h3 className="text-[14px] font-semibold text-[#A3B0C2] border-b border-[#2D3543] pb-1">Tuition &amp; Aid</h3>
                <PairedSlider label="AA annual tuition" value={sim.tuitionAa} min={0} max={20000} step={250} prefix="$" onChange={(v) => setSim({ ...sim, tuitionAa: v })} />
                <PairedSlider label="BA annual tuition" value={sim.tuitionBa} min={2000} max={50000} step={500} prefix="$" onChange={(v) => setSim({ ...sim, tuitionBa: v })} />
                <PairedSlider label="Annual grants / aid" value={sim.annualGrant} min={0} max={15000} step={250} prefix="$" onChange={(v) => setSim({ ...sim, annualGrant: v })} />
              </div>

              <div className="space-y-4">
                <h3 className="text-[14px] font-semibold text-[#A3B0C2] border-b border-[#2D3543] pb-1">Career Assumptions</h3>
                <PairedSlider label="Nominal annual wage growth" value={sim.wageGrowth} min={0} max={6} step={0.1} suffix="%" onChange={(v) => setSim({ ...sim, wageGrowth: v })} />
                <p className="text-[12px] text-[#A3B0C2] tabular-nums">
                  Fisher real rates: wage growth <strong className="text-[#E6E9EF]">{realWageGrowthPct >= 0 ? '+' : ''}{realWageGrowthPct.toFixed(2)}%/yr</strong> · discount rate <strong className={realDiscountPct <= 0 ? 'text-[#E8B855]' : 'text-[#E6E9EF]'}>{realDiscountPct >= 0 ? '+' : ''}{realDiscountPct.toFixed(2)}%/yr</strong>
                  {realDiscountPct <= 0 ? ' (non-positive real discount rate: future cash flows are not penalized relative to present)' : ''}
                </p>
                <PairedSlider label="Career horizon" value={sim.horizon} min={15} max={42} step={1} suffix=" yrs" onChange={(v) => setSim({ ...sim, horizon: v })} />
              </div>

              <Collapsible title="Advanced settings" defaultOpen={false}>
                <div className="space-y-4">
                  <PairedSlider label="Inflation assumption" value={sim.inflation} min={1} max={5} step={0.1} suffix="%" onChange={(v) => setSim({ ...sim, inflation: v })} />
                  <PairedSlider label="Discount rate" value={sim.discountRate} min={1} max={8} step={0.1} suffix="%" onChange={(v) => setSim({ ...sim, discountRate: v })} />
                  <PairedSlider label="Monte Carlo volatility" value={sim.volatility} min={2} max={18} step={1} suffix="%" onChange={(v) => setSim({ ...sim, volatility: v })} />
                </div>
              </Collapsible>

              <p className="text-[13px] text-[#A3B0C2] leading-relaxed">
                <strong><TermTip term="Opportunity cost" label="Opportunity cost" /></strong> counts years spent in school instead of earning wages. <strong><TermTip term="NPV" label="Net Present Value (NPV)" /></strong> discounts future dollars back to today.
              </p>
            </div>

            <div className="lg:col-span-7 min-w-0 space-y-5">
              <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-[20px] font-bold text-[#E6E9EF]">Hypothetical cumulative discounted earnings</h2>
                  <button
                    type="button"
                    onClick={() => downloadCsv('education_simulator_scenarios.csv', simScenarios.map(({ id, label, yrsSchool, baseWage, npv, netVsHs, mcP10, mcP90, breakEven }) => ({
                      id, label, yrsSchool, baseWage, npv, netVsHs, mcP10, mcP90, breakEven,
                    })))}
                    className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg border border-[#2D3543] bg-[#252C38] text-[13px] font-medium text-[#E6E9EF] hover:bg-[#2F3847] transition-colors"
                  >
                    <Download className="w-3.5 h-3.5" aria-hidden="true" />
                    CSV
                  </button>
                </div>
                <div className="h-72 w-full min-w-0 max-w-full" role="img" aria-label="Line chart of cumulative discounted earnings across four education pathways over the chosen career horizon.">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={cumulativeSeries} margin={{ top: 10, right: 16, left: 8, bottom: 8 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#2D3543" />
                      <XAxis dataKey="year" tickFormatter={(v) => `Yr ${v}`} tick={{ fontSize: 12, fill: '#A3B0C2' }} />
                      <YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} tick={{ fontSize: 12, fill: '#A3B0C2' }} />
                      <ReferenceLine y={0} stroke="#7AA2D4" strokeDasharray="3 3" />
                      <Tooltip formatter={(v: number) => fmtUsd(v)} labelFormatter={(l) => `Year ${l}`} allowEscapeViewBox={{ x: false, y: true }} wrapperStyle={{ maxWidth: '100%', outline: 'none' }} contentStyle={{ backgroundColor: '#1C222B', borderColor: '#2D3543', color: '#E6E9EF', borderRadius: 8, fontSize: 14, whiteSpace: 'normal' }} itemStyle={{ color: '#E6E9EF' }} labelStyle={{ color: '#A3B0C2' }} />
                      <Legend wrapperStyle={{ fontSize: 13, color: '#C0CAD8' }} />
                      <Line type="monotone" dataKey="HS" name="High school" stroke="#8B98AB" strokeWidth={2} dot={false} isAnimationActive={false} />
                      <Line type="monotone" dataKey="AA" name="Associate degree" stroke="#2DA89E" strokeWidth={2.5} dot={false} isAnimationActive={false} />
                      <Line type="monotone" dataKey="CC_BA" name="CC → Transfer BA" stroke="#7AA2D4" strokeWidth={2.5} dot={false} isAnimationActive={false} />
                      <Line type="monotone" dataKey="BA" name="Bachelor’s (4-yr)" stroke="#D99B26" strokeWidth={2} dot={false} isAnimationActive={false} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-[13px] text-[#A3B0C2]">
                  Hypothetical break-even marks the first year cumulative discounted earnings (minus net tuition) surpass the high school diploma pathway. Wage baselines use 2024 Massachusetts full-time, full-year weighted median earnings.
                </p>
              </div>

              <Collapsible title="Simulator assumptions and Monte Carlo details">
                <p className="text-[14px] text-[#C0CAD8] leading-relaxed">
                  Illustrative browser-side cash flows are anchored to 2024 Massachusetts full-time, full-year median wages. Conservative, Baseline, and Optimistic presets use different time horizons and assumptions (30, 35, and 40 years, with different grant, growth, inflation, and discount settings). The transfer pathway (CC→BA) applies community college net tuition in Years 1–2 and 4-year net tuition in Years 3–4 using exact Fisher real discounting. Monte Carlo bands use 200 seeded deterministic draws (seed = 4219) with a single permanent growth-rate shock (N(0, σ × 0.25)) per draw, omitting annual wage shocks, unemployment spells, debt-interest amortization, and taxes/transfers. Net tuition (tuition minus grants) is charged upfront during school years without also deducting loan principal or interest repayments, avoiding double-counting of education costs.
                </p>
              </Collapsible>

              <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] overflow-x-auto max-w-full">
                <table className="w-full text-[14px] tabular-nums min-w-[640px]">
                  <thead className="bg-[#252C38] border-b border-[#2D3543] text-[#A3B0C2]">
                    <tr>
                      <th className="text-left p-3 font-semibold">Pathway</th>
                      <th className="text-right p-3 font-semibold">Hypothetical NPV</th>
                      <th className="text-right p-3 font-semibold">Hypothetical net vs. HS</th>
                      <th className="text-right p-3 font-semibold">Hypothetical P10–P90</th>
                      <th className="text-right p-3 font-semibold">Hypothetical break-even</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#2D3543] text-[#C0CAD8]">
                    {simScenarios.map((s) => (
                      <tr key={s.id} className="hover:bg-[#252C38] transition-colors">
                        <td className="p-3 font-medium text-[#E6E9EF]">{s.label}</td>
                        <td className="p-3 text-right">{fmtUsd(s.npv)}</td>
                        <td className={`p-3 text-right font-semibold ${s.netVsHs >= 0 ? 'text-[#4FC3B9]' : 'text-[#E8B856]'}`}>
                          {s.netVsHs >= 0 ? '+' : ''}{fmtUsd(s.netVsHs)}
                        </td>
                        <td className="p-3 text-right text-[13px] text-[#A3B0C2]">{fmtUsd(s.mcP10)} – {fmtUsd(s.mcP90)}</td>
                        <td className="p-3 text-right">{s.breakEven ? `Year ${s.breakEven}` : '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </section>
      )}

      {sub === 'lab' && (
        <section className="space-y-6">
          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 shadow-none space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-[24px] font-bold text-[#E6E9EF]">Guided Learning Lab</h2>
                <p className="text-[14px] text-[#A3B0C2]">
                  Quiz progress saved locally: <strong className="text-[#4FC3B9] tabular-nums">{correctCount} of {QUIZ_ITEMS.length}</strong> answered correctly.
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                {(['beginner', 'intermediate', 'advanced'] as const).map((lvl) => (
                  <button
                    key={lvl}
                    type="button"
                    onClick={() => setLabLevel(lvl)}
                    className={`px-3.5 py-1.5 rounded-lg text-[14px] font-medium ${
                      labLevel === lvl
                        ? 'bg-[#243B55] text-[#E6E9EF]'
                        : 'bg-[#252C38] text-[#C0CAD8] hover:bg-[#2F3847]'
                    }`}
                  >
                    {LAB_CONTENT[lvl].label}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-3 prose-measure pt-2">
              <h3 className="text-[20px] font-semibold text-[#4FC3B9]">{LAB_CONTENT[labLevel].title}</h3>
              <p className="text-[16px] text-[#C0CAD8] leading-relaxed">{LAB_CONTENT[labLevel].intuition}</p>
              <div className="rounded-lg bg-[#252C38] border border-[#2D3543] p-4 text-[15px] text-[#E6E9EF]">
                <strong className="text-[#E6E9EF]">Worked Example from This Study: </strong>
                {LAB_CONTENT[labLevel].example}
              </div>
            </div>

            {labLevel === 'advanced' && (
              <Collapsible title="Python Walkthrough: Official Census SDR & BH-FDR" subtitle="Reference formulas used in the reproducibility pipeline">
                <pre className="bg-[#14181F] border border-[#2D3543] text-[#D6DDE8] rounded-lg p-4 text-[13px] overflow-x-auto leading-relaxed">
{`import numpy as np

# 1. Halvorsen-Palmquist exact percentage effect
beta_aa = 0.162881
hp_pct = (np.exp(beta_aa) - 1) * 100  # +17.69%

# 2. Official Census 80-replicate SDR standard error
se_sdr = np.sqrt((4.0 / 80.0) * np.sum((theta_rep - theta_full) ** 2))

# 3. Benjamini-Hochberg FDR adjustment across m tests
order = np.argsort(p_vals)
m = len(p_vals)
q_bh = np.minimum.accumulate((p_vals[order][::-1] * m / np.arange(m, 0, -1)))[::-1]`}
                </pre>
              </Collapsible>
            )}
          </div>

          <div className="space-y-4">
            <h3 className="text-[20px] font-bold text-[#E6E9EF]">Check Your Understanding</h3>
            {QUIZ_ITEMS.map((q, idx) => {
              const chosen = answers[q.id]
              const isCorrect = chosen === q.correct
              return (
                <div key={q.id} className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="text-[16px] font-semibold text-[#E6E9EF]">
                      {idx + 1}. {q.prompt}
                    </p>
                    <span className="text-[12px] px-2 py-0.5 rounded bg-[#252C38] text-[#A3B0C2] font-medium">
                      {q.level}
                    </span>
                  </div>
                  <div className="grid sm:grid-cols-2 gap-2.5">
                    {q.options.map((opt, oi) => (
                      <button
                        key={opt}
                        type="button"
                        onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: oi }))}
                        className={`text-left text-[14px] px-3.5 py-2.5 rounded-lg border transition-colors ${
                          chosen === oi
                            ? oi === q.correct
                              ? 'border-[#2DA89E] bg-[#142624] font-semibold text-[#E6E9EF]'
                              : 'border-[#D99B26] bg-[#262116] font-medium text-[#E8B856]'
                            : 'border-[#2D3543] bg-[#14181F] hover:bg-[#252C38] text-[#C0CAD8]'
                        }`}
                      >
                        {opt}
                      </button>
                    ))}
                  </div>
                  {chosen !== undefined && (
                    <div className={`text-[14px] p-3 rounded-lg flex items-start gap-2 ${isCorrect ? 'bg-[#142624] border border-[#1D4441] text-[#D8EDE9]' : 'bg-[#262116] border border-[#5E471A] text-[#F1D89F]'}`}>
                      {isCorrect ? (
                        <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5 text-[#4FC3B9]" aria-hidden="true" />
                      ) : (
                        <XCircle className="w-4 h-4 shrink-0 mt-0.5 text-[#E8B856]" aria-hidden="true" />
                      )}
                      <span>
                        {isCorrect ? q.explanation : q.wrongReasons[chosen]}
                      </span>
                    </div>
                  )}
                </div>
              )
            })}
          </div>

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-[20px] font-bold text-[#E6E9EF]">Searchable Glossary</h3>
              <input
                value={glossarySearch}
                onChange={(e) => setGlossarySearch(e.target.value)}
                placeholder="Search terms..."
                aria-label="Search glossary terms"
                className="rounded-lg border border-[#2D3543] bg-[#14181F] text-[#E6E9EF] placeholder:text-[#8B98AB] px-3 py-1.5 text-[14px] w-52"
              />
            </div>
            <div className="grid md:grid-cols-2 gap-3">
              {filteredGlossary.map(([term, info]) => (
                <div key={term} className="rounded-lg border border-[#2D3543] bg-[#252C38] p-3.5 space-y-1">
                  <div className="flex items-center justify-between gap-2">
                    <strong className="text-[15px] text-[#E6E9EF]">{term}</strong>
                    <span className="text-[12px] text-[#A3B0C2]">{info.category}</span>
                  </div>
                  <p className="text-[14px] text-[#C0CAD8] leading-relaxed">{info.detail}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}
    </div>
  )
}
