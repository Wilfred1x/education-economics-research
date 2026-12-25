import { useMemo, useState } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, ErrorBar, ReferenceLine, Cell,
} from 'recharts'
import {
  BookOpen, Calculator, CheckCircle2, Download, ExternalLink, FileText, Globe,
  GraduationCap, HelpCircle, Info, Search, ShieldCheck, Sigma, Sparkles,
  UserCheck, XCircle,
} from 'lucide-react'
import platformData from './data/platform_data.json'
import v4 from './data/platform_data_v4.json'
import { downloadCsv, fmtNum, fmtUsd } from './utils'

type Tab =
  | 'overview'
  | 'atlas'
  | 'econometrics'
  | 'subgroups'
  | 'simulator'
  | 'publications'
  | 'lab'
  | 'author'

const V4_PDF_URL = 'https://drive.google.com/file/d/1eGjchLYF5JC_AW270L4RI996EmBBjSH1/view?usp=drivesdk'
const BRIEF1_PDF_URL = 'https://drive.google.com/file/d/1_YEwv0_dkPTCvkrn8Nnvb2C3jKPF0WTm/view?usp=drivesdk'
const REPO_URL = 'https://github.com/Wilfred1x/education-economics-research'

const NAV_ITEMS: { id: Tab; label: string; icon: typeof BookOpen }[] = [
  { id: 'overview', label: 'Overview', icon: Sparkles },
  { id: 'atlas', label: 'National Atlas (51)', icon: Globe },
  { id: 'econometrics', label: 'Econometrics Lab', icon: Sigma },
  { id: 'subgroups', label: '27 SDR Subgroups & FDR', icon: ShieldCheck },
  { id: 'simulator', label: 'Education Simulator', icon: Calculator },
  { id: 'publications', label: 'Publication Center', icon: FileText },
  { id: 'lab', label: 'Learning Lab', icon: HelpCircle },
  { id: 'author', label: 'Author & Repro', icon: UserCheck },
]

const TERM_TIPS: Record<string, string> = {
  SDR: 'Successive Difference Replication (80 Census weights PWGTP1–PWGTP80): SE = sqrt((4/80) * sum((theta_r - theta_0)^2)).',
  HC3: 'MacKinnon-White heteroskedasticity-consistent SE estimator scaling squared residuals by 1/(1-h_ii)^2.',
  HP: 'Halvorsen-Palmquist exact percentage effect for a log-linear dummy: (exp(beta) - 1) * 100%.',
  FDR: 'Benjamini-Hochberg False Discovery Rate (q_BH): controls expected share of false positives across all 27 subgroup tests.',
  CH: 'Cinelli-Hazlett Robustness Value (RV_q=1): minimum partial R² an unobserved confounder needs to explain away the estimate.',
  RPP: 'BEA 2024 Regional Price Parity (U.S. = 100): adjusts nominal household income for state-level cost-of-living differences.',
}

function TermTip({ term, label }: { term: keyof typeof TERM_TIPS; label?: string }) {
  return (
    <span className="relative group inline-flex items-center gap-0.5 cursor-help underline decoration-dotted decoration-slate-400 underline-offset-2" tabIndex={0}>
      {label ?? term}
      <Info className="w-3 h-3 text-slate-400 inline shrink-0" />
      <span className="pointer-events-none opacity-0 group-hover:opacity-100 group-focus:opacity-100 transition-opacity absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 z-50 w-60 rounded-lg bg-[#0f294a] text-white text-[11px] leading-snug p-2.5 shadow-lg font-normal text-left">
        {TERM_TIPS[term]}
      </span>
    </span>
  )
}

function downloadBlob(content: string, filename: string, mime: string) {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

const LAB_LEVELS = {
  beginner: {
    title: 'Beginner: Log-Linear Wages & Why Associate Degrees Matter',
    body: 'In a log-earnings regression (ln wage = ... + beta * D), a binary degree coefficient beta is converted to an exact percentage effect using Halvorsen-Palmquist: (exp(beta) - 1) * 100%. For Massachusetts M3, beta = 0.16288 becomes +17.69% vs. HS/GED.',
    code: `import numpy as np\nbeta_aa = 0.162881\nhp_pct = (np.exp(beta_aa) - 1) * 100\nprint(f"Exact HP effect: +{hp_pct:.2f}%")  # +17.69%`,
  },
  intermediate: {
    title: 'Intermediate: WLS Survey Weights, HC3 vs. 80-Replicate SDR',
    body: 'ACS PUMS uses complex sampling. Weighting by PWGTP aligns point estimates to the state population. HC3 fixes heteroskedasticity, while official 80-replicate Census SDR weights (PWGTP1-PWGTP80) capture full survey-design variance.',
    code: `# Official Census SDR variance formula\nse_sdr = np.sqrt((4.0 / 80.0) * np.sum((theta_rep - theta_full) ** 2))\nci95 = (theta_full - 1.96 * se_sdr, theta_full + 1.96 * se_sdr)`,
  },
  advanced: {
    title: 'Advanced: Omitted Variable Bias, Selection & Multiple Testing',
    body: 'Cross-sectional estimates suffer from omitted ability/wealth bias (OVB) and labor-force selection. Checking employment-margin LPMs, Cinelli-Hazlett RV bounds, and BH-FDR q-values across 27 subgroup tests separates robust associations from noise.',
    code: `# Benjamini-Hochberg FDR q-values\norder = np.argsort(p_vals)\nm = len(p_vals)\nq_vals = np.minimum.accumulate((p_vals[order][::-1] * m / np.arange(m, 0, -1)))[::-1]`,
  },
}

const QUIZ = [
  { id: 'q1', prompt: 'Why does M3 report +9.94% for MA AA vs. Some College while the harmonized New England table reports +9.52%?', options: ['Different sample sizes', 'Inclusion vs. omission of MA 6-region fixed effects C(reg_cat)', 'Different wage deflation years', 'Random rounding error'], correct: 1, exp: 'Both use N = 28,508, PWGTP, and identical controls; the 0.42 pp difference comes solely from 6-region fixed effects in M3.' },
  { id: 'q2', prompt: 'Across the 27 MA 80-replicate SDR subgroup tests, how many stay significant at BH-FDR q < 0.05?', options: ['All 27', '20', '12 significant, 15 null/inconclusive', '5'], correct: 2, exp: '12 subgroup tests remain significant after BH-FDR multiplicity control; 15 are statistically inconclusive.' },
  { id: 'q3', prompt: 'What does BEA 2024 Regional Price Parity (RPP) adjustment do in the National Atlas?', options: ['Predicts future inflation', 'Adjusts nominal household income for state cost-of-living differences', 'Replaces unemployment rates', 'Measures causal college returns'], correct: 1, exp: 'RPP (U.S. = 100) scales nominal income to reflect local purchasing power across all 50 states + D.C.' },
  { id: 'q4', prompt: 'What is the proper interpretation of the Education Simulator outputs?', options: ['Guaranteed future salaries', 'Causal returns to college', 'Simulated scenario projections (not empirical findings)', 'Official BLS forecasts'], correct: 2, exp: 'The simulator illustrates user-configurable NPV and Monte Carlo paths anchored to 2024 baseline wages.' },
]

export default function App() {
  const [tab, setTab] = useState<Tab>('overview')
  const [globalQuery, setGlobalQuery] = useState('')

  // National Atlas state
  const [atlasMode, setAtlasMode] = useState<'nom' | 'rpp'>('rpp')
  const [atlasSort, setAtlasSort] = useState<'income' | 'unemp' | 'ba' | 'name'>('income')
  const [atlasAsc, setAtlasAsc] = useState(false)
  const [compareA, setCompareA] = useState('MA')
  const [compareB, setCompareB] = useState('TX')

  // Econometrics Lab state
  const [selectedSpec, setSelectedSpec] = useState('R1')

  // Subgroups state
  const [subDim, setSubDim] = useState('All')
  const [fdrFilter, setFdrFilter] = useState<'all' | 'sig' | 'null'>('all')

  // Simulator state
  const [tuitionAa, setTuitionAa] = useState(v4.simulator_defaults.public_aa_median_tuition)
  const [tuitionBa, setTuitionBa] = useState(v4.simulator_defaults.public_ba_median_tuition)
  const [annualGrant, setAnnualGrant] = useState(2500)
  const [wageGrowth, setWageGrowth] = useState(1.5)
  const [inflation, setInflation] = useState(2.5)
  const [discountRate, setDiscountRate] = useState(4.0)
  const [horizon, setHorizon] = useState(35)
  const [volatility, setVolatility] = useState(8.0)

  // Publications & Lab state
  const [litSearch, setLitSearch] = useState('')
  const [labLevel, setLabLevel] = useState<keyof typeof LAB_LEVELS>('beginner')
  const [answers, setAnswers] = useState<Record<string, number>>({})

  const handleGlobalJump = (q: string) => {
    setGlobalQuery(q)
    const low = q.trim().toLowerCase()
    if (!low) return
    if (low.includes('atlas') || low.includes('rpp') || low.includes('state')) setTab('atlas')
    else if (low.includes('sdr') || low.includes('fdr') || low.includes('wald') || low.includes('subgroup')) setTab('subgroups')
    else if (low.includes('sim') || low.includes('npv') || low.includes('monte')) setTab('simulator')
    else if (low.includes('pub') || low.includes('bib') || low.includes('brief')) setTab('publications')
    else if (low.includes('econ') || low.includes('r1') || low.includes('m3') || low.includes('9.94')) setTab('econometrics')
    else if (low.includes('lab') || low.includes('quiz')) setTab('lab')
    else if (low.includes('author') || low.includes('wilfred') || low.includes('repro')) setTab('author')
  }

  // Atlas derived
  const atlasRows = useMemo(() => {
    const rows = [...v4.national_atlas].sort((a, b) => {
      if (atlasSort === 'name') return atlasAsc ? a.name.localeCompare(b.name) : b.name.localeCompare(a.name)
      const av = atlasSort === 'income' ? (atlasMode === 'rpp' ? a.median_hh_income_rpp_2024 : a.median_hh_income_nom_2024) : atlasSort === 'unemp' ? a.unemp_rate_2024 : a.ba_plus_share_25p_pct
      const bv = atlasSort === 'income' ? (atlasMode === 'rpp' ? b.median_hh_income_rpp_2024 : b.median_hh_income_nom_2024) : atlasSort === 'unemp' ? b.unemp_rate_2024 : b.ba_plus_share_25p_pct
      return atlasAsc ? av - bv : bv - av
    })
    return rows
  }, [atlasMode, atlasSort, atlasAsc])

  const atlasTop12 = useMemo(() => atlasRows.slice(0, 12).map((s) => ({
    abbr: s.abbr,
    income: atlasMode === 'rpp' ? s.median_hh_income_rpp_2024 : s.median_hh_income_nom_2024,
  })), [atlasRows, atlasMode])

  const stateA = v4.national_atlas.find((s) => s.abbr === compareA) ?? v4.national_atlas[0]
  const stateB = v4.national_atlas.find((s) => s.abbr === compareB) ?? v4.national_atlas[1]

  // Econometrics derived
  const specObj = v4.econometrics_lab.robustness_matrix.find((r) => r.spec_id === selectedSpec) ?? v4.econometrics_lab.robustness_matrix[0]
  const robChartData = useMemo(() => v4.econometrics_lab.robustness_matrix.map((r) => ({
    id: r.spec_id,
    label: r.label,
    aa_vs_hs: r.aa_vs_hs_hp,
    err_hs: [r.aa_vs_hs_hp - r.aa_vs_hs_ci[0], r.aa_vs_hs_ci[1] - r.aa_vs_hs_hp],
    aa_vs_sc: r.aa_vs_sc_hp,
    err_sc: [r.aa_vs_sc_hp - r.aa_vs_sc_ci[0], r.aa_vs_sc_ci[1] - r.aa_vs_sc_hp],
  })), [])

  // Subgroups derived
  const subDims = useMemo(() => ['All', ...Array.from(new Set(v4.ma_sdr_subgroups.subgroups.map((r) => r.dimension)))], [])
  const filteredSubgroups = useMemo(() => v4.ma_sdr_subgroups.subgroups.filter((r) => {
    const dimOk = subDim === 'All' || r.dimension === subDim
    const isSig = r.q_bh_fdr < 0.05
    const fdrOk = fdrFilter === 'all' || (fdrFilter === 'sig' ? isSig : !isSig)
    return dimOk && fdrOk
  }), [subDim, fdrFilter])

  // Simulator (deterministic NPV + seeded Box-Muller Monte Carlo)
  const simScenarios = useMemo(() => {
    const bw = v4.simulator_defaults.baseline_wages_ftfy_2024
    const realG = (wageGrowth - inflation) / 100
    const realR = Math.max(0.001, (discountRate - inflation) / 100)
    const sigma = volatility / 100

    const specs = [
      { id: 'HS', label: 'High School / GED', yrsSchool: 0, annualCost: 0, baseWage: bw['High School / GED'] },
      { id: 'AA', label: 'Associate Degree', yrsSchool: 2, annualCost: Math.max(0, tuitionAa - annualGrant), baseWage: bw['Associate Degree'] },
      { id: 'CC_BA', label: 'CC → Transfer BA', yrsSchool: 4, annualCost: Math.max(0, (tuitionAa + tuitionBa) / 2 - annualGrant), baseWage: bw["Bachelor's Degree"] },
      { id: 'BA', label: "Bachelor's (4-yr)", yrsSchool: 4, annualCost: Math.max(0, tuitionBa - annualGrant), baseWage: bw["Bachelor's Degree"] },
      { id: 'GRAD', label: 'Graduate / Prof.', yrsSchool: 6, annualCost: Math.max(0, tuitionBa * 1.4 - annualGrant), baseWage: bw['Graduate / Professional'] },
    ]

    const calcNpv = (sp: typeof specs[number], shock = 0) => {
      let npv = 0
      for (let t = 0; t < horizon; t++) {
        const cf = t < sp.yrsSchool ? -sp.annualCost : sp.baseWage * Math.pow(1 + realG + shock, t - sp.yrsSchool)
        npv += cf / Math.pow(1 + realR, t + 1)
      }
      return npv
    }

    const hsNpv = calcNpv(specs[0])
    // Seeded pseudo-random generator for reproducible Monte Carlo draws
    let seed = 4219
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646 }
    const norm = () => Math.sqrt(-2 * Math.log(Math.max(1e-9, rand()))) * Math.cos(2 * Math.PI * rand())

    return specs.map((sp) => {
      const npv = calcNpv(sp)
      const draws: number[] = []
      for (let i = 0; i < 200; i++) draws.push(calcNpv(sp, norm() * sigma * 0.25))
      draws.sort((a, b) => a - b)
      let breakEven: number | null = null
      let cumSelf = 0; let cumHs = 0
      for (let t = 0; t < horizon; t++) {
        cumSelf += (t < sp.yrsSchool ? -sp.annualCost : sp.baseWage * Math.pow(1 + realG, t - sp.yrsSchool)) / Math.pow(1 + realR, t + 1)
        cumHs += (specs[0].baseWage * Math.pow(1 + realG, t)) / Math.pow(1 + realR, t + 1)
        if (sp.id !== 'HS' && breakEven === null && cumSelf > cumHs) breakEven = t + 1
      }
      return {
        ...sp,
        npv,
        netVsHs: npv - hsNpv,
        mcP10: draws[20],
        mcP50: draws[100],
        mcP90: draws[180],
        breakEven,
      }
    })
  }, [tuitionAa, tuitionBa, annualGrant, wageGrowth, inflation, discountRate, horizon, volatility])

  // Literature filter & BibTeX
  const filteredRefs = useMemo(() => {
    const q = litSearch.trim().toLowerCase()
    return platformData.references.filter((r) => !q || r.title.toLowerCase().includes(q) || r.author.toLowerCase().includes(q) || r.year.includes(q))
  }, [litSearch])

  const exportBibtex = () => {
    const bib = filteredRefs.map((r) => `@${r.type || 'article'}{${r.id},\n  author = {${r.author}},\n  title = {${r.title}},\n  year = {${r.year}},\n  url = {${r.url || ''}}\n}`).join('\n\n')
    downloadBlob(bib, 'ma_education_references_v4.bib', 'text/plain')
  }

  return (
    <div className="min-h-screen bg-[#f8fafc] text-slate-900 font-sans">
      <header className="bg-[#0f294a] text-white border-b border-slate-700 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-col gap-2.5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="px-2 py-0.5 rounded bg-teal-600 text-[10px] uppercase tracking-wider font-bold">v4.0.0 Release</span>
                <span className="px-2 py-0.5 rounded bg-white/10 border border-white/20 text-[10px] font-medium text-teal-200 inline-flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" /> Pure-NumPy QR Verified
                </span>
                <span className="text-[11px] text-slate-200">Author: <strong className="text-white">Wilfred</strong></span>
                <span className="text-[10px] px-2 py-0.5 rounded bg-amber-500/20 text-amber-200 border border-amber-400/30">Unpublished Working Paper</span>
              </div>
              <h1 className="text-lg sm:text-xl font-bold tracking-tight mt-1">Completing the Associate Degree: Earnings, Employment &amp; Regional Purchasing Power</h1>
              <p className="text-xs text-slate-300">Massachusetts (80-Replicate SDR) · New England (6 States) · National Atlas (50 States + D.C., BEA 2024 RPP)</p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <div className="relative">
                <Search className="w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-400" />
                <input value={globalQuery} onChange={(e) => handleGlobalJump(e.target.value)} placeholder="Jump (atlas, sdr, sim...)" className="pl-8 pr-2.5 py-1.5 rounded-md bg-white/10 border border-white/20 text-xs text-white placeholder-slate-300 w-44 focus:outline-none focus:ring-1 focus:ring-teal-400" />
              </div>
              <a href={V4_PDF_URL} target="_blank" rel="noreferrer" className="text-xs bg-teal-600 hover:bg-teal-500 px-3 py-1.5 rounded-md font-medium inline-flex items-center gap-1"><FileText className="w-3.5 h-3.5" /> PDF v4.0</a>
              <a href={BRIEF1_PDF_URL} target="_blank" rel="noreferrer" className="text-xs bg-white/10 hover:bg-white/20 border border-white/20 px-2.5 py-1.5 rounded-md inline-flex items-center gap-1">Brief 1 PDF</a>
            </div>
          </div>
          {/* Clean wrapped, no-scroll institutional navigation bar */}
          <nav className="flex flex-wrap gap-1.5" aria-label="Research platform sections">
            {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
              <button key={id} onClick={() => setTab(id)} className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium transition ${tab === id ? 'bg-teal-600 text-white shadow-sm' : 'text-slate-200 hover:bg-white/10'}`}>
                <Icon className="w-3.5 h-3.5" /> {label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        {tab === 'overview' && (
          <>
            <section className="bg-gradient-to-r from-[#0f294a] to-[#134e4a] text-white rounded-xl p-5 shadow-sm space-y-2">
              <div className="text-[11px] uppercase tracking-widest text-teal-200 font-semibold">Headline Reconciliation: +9.94% vs. +9.52% (MA Associate vs. Some College)</div>
              <p className="text-sm leading-relaxed">{v4.reconciliation_994_vs_952.explanation}</p>
              <div className="flex flex-wrap gap-4 pt-1 text-xs">
                <span className="bg-white/10 px-3 py-1 rounded"><strong>M3 (With 6-Region FE):</strong> +9.94% [+{v4.reconciliation_994_vs_952.m3_with_region_fe.aa_vs_sc_ci95_lo}%, +{v4.reconciliation_994_vs_952.m3_with_region_fe.aa_vs_sc_ci95_hi}%] · R² = {v4.reconciliation_994_vs_952.m3_with_region_fe.r2}</span>
                <span className="bg-white/10 px-3 py-1 rounded"><strong>NE Harmonized (No Region FE):</strong> +9.52% [+{v4.reconciliation_994_vs_952.ne_harmonized_no_region_fe.aa_vs_sc_ci95_lo}%, +{v4.reconciliation_994_vs_952.ne_harmonized_no_region_fe.aa_vs_sc_ci95_hi}%] · R² = {v4.reconciliation_994_vs_952.ne_harmonized_no_region_fe.r2}</span>
                <span className="bg-teal-500/30 px-3 py-1 rounded"><strong>Δ = {v4.reconciliation_994_vs_952.delta_pp} pp</strong></span>
              </div>
            </section>

            <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">M3 AA vs. HS/GED (<TermTip term="SDR" label="SDR" />)</p>
                <p className="text-2xl font-bold text-[#0f766e] mt-1">+{v4.meta.reconciled_headline.ma_m3_aa_vs_hs_hp_pct}%</p>
                <p className="text-[11px] text-slate-500 mt-1">95% SDR CI [12.12%, 23.53%] · N = {fmtNum(v4.meta.sample_sizes.ma_2024_prime_workers_n)}</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">M3 AA vs. Some College</p>
                <p className="text-2xl font-bold text-[#0f294a] mt-1">+{v4.meta.reconciled_headline.ma_m3_aa_vs_sc_hp_pct}%</p>
                <p className="text-[11px] text-slate-500 mt-1">95% SDR CI [+5.35%, +14.74%]</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">Employment LPM (n = {fmtNum(v4.employment_model_verified.n_obs)})</p>
                <p className="text-2xl font-bold text-[#0f294a] mt-1">+{v4.employment_model_verified.lpm_aa_vs_hs_pp} pp</p>
                <p className="text-[11px] text-slate-500 mt-1">SDR SE {v4.employment_model_verified.lpm_aa_vs_hs_sdr_se_pp} pp · OR = {v4.employment_model_verified.logit_or_aa_vs_hs}</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">27 SDR Subgroups (<TermTip term="FDR" label="BH-FDR" />)</p>
                <p className="text-2xl font-bold text-[#0f294a] mt-1">{v4.ma_sdr_subgroups.significant_count_fdr05} / {v4.ma_sdr_subgroups.total_tests}</p>
                <p className="text-[11px] text-slate-500 mt-1">Significant · 15 null/inconclusive</p>
              </div>
            </section>

            <section className="grid lg:grid-cols-2 gap-5">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-2 text-sm text-slate-700">
                <h2 className="font-semibold text-[#0f294a]">Scope, Non-Causality &amp; Economic Mobility Distinction</h2>
                <p>{v4.meta.disclaimers.causal}</p>
                <p>{v4.meta.disclaimers.mobility}</p>
                <p className="text-xs text-slate-500 pt-1">Pooled repeated cross-sectional rows (2019, 2021–2024; 2020 omitted): {fmtNum(v4.meta.sample_sizes.pooled_all_rows_2019_2024)} · 2024 raw MA rows: {fmtNum(v4.meta.sample_sizes.ma_2024_raw_rows)} · FTFY: {fmtNum(v4.meta.sample_sizes.ma_2024_ftfy_n)}.</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="font-semibold text-[#0f294a] mb-2">Weighted Percentile Earnings Gaps (2024 SDR)</h2>
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 border-b"><tr><th className="text-left p-2">Quantile</th><th className="text-right p-2">AA ($)</th><th className="text-right p-2">SC ($)</th><th className="text-right p-2">AA vs. SC</th><th className="text-right p-2">AA vs. HS</th></tr></thead>
                  <tbody>
                    {v4.weighted_percentile_gaps.map((g) => (
                      <tr key={g.quantile} className="border-b"><td className="p-2 font-medium">{g.quantile}</td><td className="p-2 text-right">{fmtUsd(g.aa_usd)}</td><td className="p-2 text-right">{fmtUsd(g.sc_usd)}</td><td className="p-2 text-right text-[#0f766e]">+{g.aa_vs_sc_pct.toFixed(1)}%</td><td className="p-2 text-right">+{g.aa_vs_hs_pct.toFixed(1)}%</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

        {tab === 'atlas' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">National Atlas: 50 States + D.C. (51 Jurisdictions)</h2>
                  <p className="text-xs text-slate-600">Toggle Nominal vs. <TermTip term="RPP" label="BEA 2024 RPP-Adjusted" /> median household income, unemployment, and BA+ attainment.</p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button onClick={() => setAtlasMode('rpp')} className={`px-3 py-1.5 rounded text-xs font-medium ${atlasMode === 'rpp' ? 'bg-[#0f766e] text-white' : 'bg-slate-100'}`}>RPP-Adjusted</button>
                  <button onClick={() => setAtlasMode('nom')} className={`px-3 py-1.5 rounded text-xs font-medium ${atlasMode === 'nom' ? 'bg-[#0f294a] text-white' : 'bg-slate-100'}`}>Nominal</button>
                  <button onClick={() => downloadCsv('national_atlas_51_jurisdictions_2024.csv', atlasRows)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
                </div>
              </div>
              <div className="h-64 mb-4">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={atlasTop12}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="abbr" />
                    <YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v: number) => fmtUsd(v)} />
                    <Bar dataKey="income" name={atlasMode === 'rpp' ? 'RPP-Adjusted Income' : 'Nominal Income'} isAnimationActive={false} radius={[4, 4, 0, 0]}>
                      {atlasTop12.map((r) => <Cell key={r.abbr} fill={r.abbr === 'MA' ? '#0f294a' : '#0f766e'} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="grid md:grid-cols-2 gap-3 p-3 bg-slate-50 rounded-lg border text-xs">
                <div className="flex items-center gap-2">
                  <span className="font-semibold">Compare:</span>
                  <select value={compareA} onChange={(e) => setCompareA(e.target.value)} className="border rounded px-2 py-1 bg-white">{v4.national_atlas.map((s) => <option key={s.abbr} value={s.abbr}>{s.name}</option>)}</select>
                  <span>vs.</span>
                  <select value={compareB} onChange={(e) => setCompareB(e.target.value)} className="border rounded px-2 py-1 bg-white">{v4.national_atlas.map((s) => <option key={s.abbr} value={s.abbr}>{s.name}</option>)}</select>
                </div>
                <div className="flex flex-wrap gap-3 items-center justify-end">
                  <span><strong>{stateA.abbr}:</strong> {fmtUsd(atlasMode === 'rpp' ? stateA.median_hh_income_rpp_2024 : stateA.median_hh_income_nom_2024)} (RPP {stateA.rpp_2024})</span>
                  <span><strong>{stateB.abbr}:</strong> {fmtUsd(atlasMode === 'rpp' ? stateB.median_hh_income_rpp_2024 : stateB.median_hh_income_nom_2024)} (RPP {stateB.rpp_2024})</span>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm overflow-x-auto max-h-96">
              <table className="w-full text-xs">
                <thead className="bg-slate-50 border-b sticky top-0">
                  <tr>
                    <th className="text-left p-2 cursor-pointer" onClick={() => { setAtlasSort('name'); setAtlasAsc(!atlasAsc) }}>Jurisdiction</th>
                    <th className="text-right p-2">RPP 2024</th>
                    <th className="text-right p-2 cursor-pointer" onClick={() => { setAtlasSort('income'); setAtlasAsc(!atlasAsc) }}>{atlasMode === 'rpp' ? 'RPP Income' : 'Nominal Income'}</th>
                    <th className="text-right p-2">Rank ({atlasMode.toUpperCase()})</th>
                    <th className="text-right p-2 cursor-pointer" onClick={() => { setAtlasSort('unemp'); setAtlasAsc(!atlasAsc) }}>Unemp %</th>
                    <th className="text-right p-2 cursor-pointer" onClick={() => { setAtlasSort('ba'); setAtlasAsc(!atlasAsc) }}>BA+ %</th>
                  </tr>
                </thead>
                <tbody>
                  {atlasRows.map((s) => (
                    <tr key={s.abbr} className={`border-b hover:bg-slate-50 ${s.abbr === 'MA' ? 'bg-teal-50/50 font-semibold' : ''}`}>
                      <td className="p-2">{s.name} ({s.abbr})</td>
                      <td className="p-2 text-right">{s.rpp_2024.toFixed(1)}</td>
                      <td className="p-2 text-right font-mono">{fmtUsd(atlasMode === 'rpp' ? s.median_hh_income_rpp_2024 : s.median_hh_income_nom_2024)}</td>
                      <td className="p-2 text-right">#{atlasMode === 'rpp' ? s.hh_rank_rpp : s.hh_rank_nom}</td>
                      <td className="p-2 text-right">{s.unemp_rate_2024.toFixed(1)}%</td>
                      <td className="p-2 text-right">{s.ba_plus_share_25p_pct.toFixed(1)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'econometrics' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">Econometrics Lab: Robustness Matrix (R1–R9)</h2>
                  <p className="text-xs text-slate-600">Select any precomputed specification to inspect sample size, SE type, equation, and exact <TermTip term="HP" label="Halvorsen-Palmquist" /> % effects.</p>
                </div>
                <button onClick={() => downloadCsv('robustness_matrix_r1_r9.csv', v4.econometrics_lab.robustness_matrix)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
              </div>
              <div className="flex flex-wrap gap-1.5 mb-3">
                {v4.econometrics_lab.robustness_matrix.map((r) => (
                  <button key={r.spec_id} onClick={() => setSelectedSpec(r.spec_id)} className={`px-2.5 py-1 rounded text-xs font-medium ${selectedSpec === r.spec_id ? 'bg-[#0f766e] text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}>{r.spec_id}</button>
                ))}
              </div>
              <div className="p-3 bg-slate-50 rounded-lg border text-xs mb-4 space-y-1">
                <p><strong>{specObj.spec_id}: {specObj.label}</strong> · N = {fmtNum(specObj.n_obs)} · SE = <code>{specObj.se_type}</code> · R² = {specObj.r2.toFixed(4)}</p>
                <p>AA vs. HS/GED: <strong className="text-[#0f766e]">+{specObj.aa_vs_hs_hp}%</strong> [{specObj.aa_vs_hs_ci[0]}%, {specObj.aa_vs_hs_ci[1]}%] · AA vs. Some College: <strong className="text-[#0f294a]">+{specObj.aa_vs_sc_hp}%</strong> [{specObj.aa_vs_sc_ci[0]}%, {specObj.aa_vs_sc_ci[1]}%]</p>
                <p className="font-mono text-[11px] text-slate-600">{specObj.spec_id === 'R4' ? v4.reconciliation_994_vs_952.ne_harmonized_no_region_fe.formula : v4.reconciliation_994_vs_952.m3_with_region_fe.formula}</p>
              </div>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={robChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="id" />
                    <YAxis tickFormatter={(v) => `+${v}%`} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v: number) => `+${v.toFixed(2)}%`} />
                    <Bar dataKey="aa_vs_hs" name="AA vs. HS (%)" fill="#0f294a" isAnimationActive={false} radius={[3, 3, 0, 0]}>
                      <ErrorBar dataKey="err_hs" width={4} stroke="#0f294a" direction="y" />
                    </Bar>
                    <Bar dataKey="aa_vs_sc" name="AA vs. SC (%)" fill="#0f766e" isAnimationActive={false} radius={[3, 3, 0, 0]}>
                      <ErrorBar dataKey="err_sc" width={4} stroke="#0f766e" direction="y" />
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </section>
        )}

        {tab === 'subgroups' && (
          <section className="space-y-4">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">27 MA 80-Replicate <TermTip term="SDR" label="SDR" /> Subgroups &amp; <TermTip term="FDR" label="BH-FDR" /></h2>
                  <p className="text-xs text-slate-600"><strong>{v4.ma_sdr_subgroups.significant_count_fdr05}</strong> significant (q<sub>BH</sub> &lt; 0.05) · <strong>{v4.ma_sdr_subgroups.total_tests - v4.ma_sdr_subgroups.significant_count_fdr05}</strong> null/inconclusive · Showing {filteredSubgroups.length} of {v4.ma_sdr_subgroups.total_tests}.</p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <select value={subDim} onChange={(e) => setSubDim(e.target.value)} className="border rounded px-2 py-1 text-xs bg-white">{subDims.map((d) => <option key={d} value={d}>{d}</option>)}</select>
                  <select value={fdrFilter} onChange={(e) => setFdrFilter(e.target.value as typeof fdrFilter)} className="border rounded px-2 py-1 text-xs bg-white">
                    <option value="all">All Statuses</option>
                    <option value="sig">Significant Only</option>
                    <option value="null">Null / Inconclusive</option>
                  </select>
                  <button onClick={() => downloadCsv('ma_27_sdr_subgroups_fdr.csv', filteredSubgroups)} className="inline-flex items-center gap-1 px-3 py-1 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
                </div>
              </div>
              <div className="flex flex-wrap gap-2 mb-3 text-xs">
                {v4.ma_sdr_subgroups.wald_difference_tests.map((w) => (
                  <span key={w.contrast} className="px-2.5 py-1 rounded bg-slate-100 border">Wald <strong>{w.contrast}</strong>: Δβ = {w.delta_beta.toFixed(4)}, z = {w.z}, p = {w.p_fmt} ({w.significant_05 ? 'sig.' : 'n.s.'})</span>
                ))}
              </div>
              <div className="overflow-x-auto max-h-96">
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 border-b sticky top-0">
                    <tr><th className="text-left p-2">Dimension</th><th className="text-left p-2">Subgroup</th><th className="text-right p-2">n (AA+SC)</th><th className="text-right p-2">HP %</th><th className="text-right p-2">95% SDR CI</th><th className="text-right p-2">q<sub>BH</sub></th><th className="text-center p-2">Status</th></tr>
                  </thead>
                  <tbody>
                    {filteredSubgroups.map((r) => {
                      const sig = r.q_bh_fdr < 0.05
                      return (
                        <tr key={`${r.dimension}-${r.subgroup}`} className={`border-b ${sig ? 'hover:bg-slate-50' : 'bg-slate-50/70 text-slate-600'}`}>
                          <td className="p-2">{r.dimension}</td>
                          <td className="p-2 font-medium">{r.subgroup}</td>
                          <td className="p-2 text-right">{fmtNum(r.n_aa_sc)}</td>
                          <td className={`p-2 text-right font-semibold ${sig ? 'text-[#0f766e]' : ''}`}>{r.hp_pct > 0 ? '+' : ''}{r.hp_pct.toFixed(2)}%</td>
                          <td className="p-2 text-right font-mono text-[11px]">[{r.hp_ci95_lo > 0 ? '+' : ''}{r.hp_ci95_lo.toFixed(2)}%, {r.hp_ci95_hi > 0 ? '+' : ''}{r.hp_ci95_hi.toFixed(2)}%]</td>
                          <td className="p-2 text-right font-mono">{r.q_bh_fmt}</td>
                          <td className="p-2 text-center"><span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${sig ? 'bg-teal-100 text-teal-800' : 'bg-slate-200 text-slate-700'}`}>{sig ? 'Significant' : 'Null / Inconclusive'}</span></td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}

        {tab === 'simulator' && (
          <section className="space-y-5">
            <div className="bg-amber-50 border border-amber-300 rounded-xl p-4 text-xs text-amber-950 flex flex-wrap items-center justify-between gap-2">
              <span><strong>Simulated Projections (Not Empirical Findings):</strong> {v4.meta.disclaimers.simulator}</span>
              <button onClick={() => downloadCsv('education_simulator_scenarios.csv', simScenarios)} className="inline-flex items-center gap-1 px-3 py-1 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> Scenario CSV</button>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
              <label className="space-y-1"><span>AA Tuition ($/yr): <strong>{fmtUsd(tuitionAa)}</strong></span><input type="range" min={0} max={20000} step={250} value={tuitionAa} onChange={(e) => setTuitionAa(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>BA Tuition ($/yr): <strong>{fmtUsd(tuitionBa)}</strong></span><input type="range" min={2000} max={50000} step={500} value={tuitionBa} onChange={(e) => setTuitionBa(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>Annual Grant ($/yr): <strong>{fmtUsd(annualGrant)}</strong></span><input type="range" min={0} max={15000} step={250} value={annualGrant} onChange={(e) => setAnnualGrant(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>Wage Growth (%): <strong>{wageGrowth.toFixed(1)}%</strong></span><input type="range" min={0} max={4} step={0.1} value={wageGrowth} onChange={(e) => setWageGrowth(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>Inflation (%): <strong>{inflation.toFixed(1)}%</strong></span><input type="range" min={1} max={5} step={0.1} value={inflation} onChange={(e) => setInflation(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>Discount Rate (%): <strong>{discountRate.toFixed(1)}%</strong></span><input type="range" min={1} max={8} step={0.1} value={discountRate} onChange={(e) => setDiscountRate(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>Horizon (yrs): <strong>{horizon}</strong></span><input type="range" min={15} max={42} step={1} value={horizon} onChange={(e) => setHorizon(Number(e.target.value))} className="w-full" /></label>
              <label className="space-y-1"><span>Monte Carlo Vol (%): <strong>{volatility.toFixed(0)}%</strong></span><input type="range" min={2} max={18} step={1} value={volatility} onChange={(e) => setVolatility(Number(e.target.value))} className="w-full" /></label>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="h-60 mb-4">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={simScenarios}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                    <YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} tick={{ fontSize: 11 }} />
                    <ReferenceLine y={0} stroke="#0f294a" />
                    <Tooltip formatter={(v: number) => fmtUsd(v)} />
                    <Bar dataKey="npv" name="Lifetime NPV ($)" fill="#0f766e" isAnimationActive={false} radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <table className="w-full text-xs">
                <thead className="bg-slate-50 border-b"><tr><th className="text-left p-2">Scenario</th><th className="text-right p-2">NPV</th><th className="text-right p-2">Net vs. HS</th><th className="text-right p-2">MC P10–P90</th><th className="text-right p-2">Break-Even</th></tr></thead>
                <tbody>
                  {simScenarios.map((s) => (
                    <tr key={s.id} className="border-b"><td className="p-2 font-medium">{s.label}</td><td className="p-2 text-right font-mono">{fmtUsd(s.npv)}</td><td className={`p-2 text-right font-mono ${s.netVsHs >= 0 ? 'text-[#0f766e]' : 'text-rose-600'}`}>{fmtUsd(s.netVsHs)}</td><td className="p-2 text-right font-mono text-[11px]">{fmtUsd(s.mcP10)} – {fmtUsd(s.mcP90)}</td><td className="p-2 text-right">{s.breakEven ? `Yr ${s.breakEven}` : '—'}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'publications' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">Working Papers &amp; Research Briefs</h2>
                  <p className="text-xs text-slate-600">All releases are clearly labeled <strong>Unpublished Working Papers</strong>.</p>
                </div>
                <div className="flex gap-2">
                  <a href={V4_PDF_URL} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium">Manuscript v4.0 PDF</a>
                  <a href={BRIEF1_PDF_URL} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded border border-slate-300 text-xs font-medium">Research Brief 1 PDF</a>
                </div>
              </div>
              <div className="grid md:grid-cols-2 gap-3 text-xs">
                {v4.publications.briefs.map((b) => (
                  <div key={b.id} className="p-3 rounded-lg border bg-slate-50"><p className="font-semibold text-[#0f294a]">{b.title}</p><p className="text-slate-500 mt-0.5">{b.status}</p></div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-semibold text-[#0f294a]">Searchable Literature DB ({filteredRefs.length} citations)</h3>
                <div className="flex gap-2">
                  <input value={litSearch} onChange={(e) => setLitSearch(e.target.value)} placeholder="Search author/title..." className="border rounded px-2.5 py-1 text-xs w-44" />
                  <button onClick={exportBibtex} className="inline-flex items-center gap-1 px-3 py-1 rounded bg-[#0f766e] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> .bib</button>
                </div>
              </div>
              <div className="space-y-2 max-h-72 overflow-y-auto">
                {filteredRefs.map((r) => (
                  <div key={r.id} className="p-2.5 rounded border text-xs flex justify-between gap-2">
                    <div><p className="font-semibold text-[#0f294a]">{r.title}</p><p className="text-slate-600">{r.author} ({r.year})</p></div>
                    {r.url && <a href={r.url} target="_blank" rel="noreferrer" className="text-[#0f766e] hover:underline inline-flex items-center gap-1 shrink-0">Link <ExternalLink className="w-3 h-3" /></a>}
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-semibold text-[#0f294a] mb-2">Public Revision History (v1.0.0 → v4.0.0)</h3>
              <ul className="space-y-2 text-xs">
                {v4.publications.changelog.map((c) => (
                  <li key={c.version} className="border-b pb-2"><strong>v{c.version}</strong> ({c.date}) — {c.notes}</li>
                ))}
              </ul>
            </div>
          </section>
        )}

        {tab === 'lab' && (
          <section className="space-y-4">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-lg font-bold text-[#0f294a] flex items-center gap-2"><GraduationCap className="w-5 h-5" /> Advanced Learning Lab</h2>
                <div className="flex gap-1.5">
                  {(['beginner', 'intermediate', 'advanced'] as const).map((lvl) => (
                    <button key={lvl} onClick={() => setLabLevel(lvl)} className={`px-3 py-1 rounded text-xs font-medium capitalize ${labLevel === lvl ? 'bg-[#0f294a] text-white' : 'bg-slate-100'}`}>{lvl}</button>
                  ))}
                </div>
              </div>
              <p className="text-sm font-semibold text-[#0f766e]">{LAB_LEVELS[labLevel].title}</p>
              <p className="text-xs text-slate-700 leading-relaxed">{LAB_LEVELS[labLevel].body}</p>
              <pre className="bg-slate-900 text-slate-100 rounded-lg p-3 text-xs overflow-x-auto">{LAB_LEVELS[labLevel].code}</pre>
            </div>
            {QUIZ.map((q, idx) => {
              const chosen = answers[q.id]
              return (
                <div key={q.id} className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm space-y-2">
                  <p className="text-sm font-semibold text-[#0f294a]">{idx + 1}. {q.prompt}</p>
                  <div className="grid sm:grid-cols-2 gap-2">
                    {q.options.map((opt, oi) => (
                      <button key={opt} onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: oi }))} className={`text-left text-xs px-3 py-2 rounded-md border ${chosen === oi ? (oi === q.correct ? 'border-teal-600 bg-teal-50 font-semibold' : 'border-rose-500 bg-rose-50') : 'border-slate-200 hover:bg-slate-50'}`}>{opt}</button>
                    ))}
                  </div>
                  {chosen !== undefined && (
                    <div className={`text-xs p-2.5 rounded-md flex items-start gap-2 ${chosen === q.correct ? 'bg-teal-50 text-teal-900' : 'bg-rose-50 text-rose-900'}`}>
                      {chosen === q.correct ? <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" /> : <XCircle className="w-4 h-4 shrink-0 mt-0.5" />}
                      <span>{q.exp}</span>
                    </div>
                  )}
                </div>
              )
            })}
          </section>
        )}

        {tab === 'author' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-2 text-sm text-slate-700">
              <h2 className="text-lg font-bold text-[#0f294a]">Author &amp; Reproducibility</h2>
              <p><strong>Sole Author: Wilfred</strong> — Responsible for research design, primary research question formulation, econometric specification, microdata verification, manuscript preparation, and interactive platform publication.</p>
              <p className="text-xs text-slate-500">License: MIT (<code>Copyright (c) 2026 Wilfred</code>) · Version: <code>4.0.0</code> · Status: Unpublished Working Paper.</p>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3 text-sm text-slate-700">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-semibold text-[#0f294a]">Reproduce Locally ($0 Stack)</h3>
                <button onClick={() => downloadBlob(JSON.stringify(v4, null, 2), 'platform_data_v4.json', 'application/json')} className="inline-flex items-center gap-1 px-3 py-1 rounded bg-[#0f766e] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> platform_data_v4.json</button>
              </div>
              <pre className="bg-slate-900 text-slate-100 rounded-lg p-3 text-xs overflow-x-auto">{`git clone ${REPO_URL}.git
cd education-economics-research
make all
cd web-react && npm install && npm run build`}</pre>
              <div className="flex flex-wrap gap-2 text-xs">
                <a href={`${REPO_URL}/actions`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">CI Actions</a>
                <a href={`${REPO_URL}/blob/main/CITATION.cff`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">CITATION.cff</a>
                <a href={`${REPO_URL}/blob/main/CHANGELOG.md`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">CHANGELOG.md</a>
                <a href={`${REPO_URL}/blob/main/LICENSE`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">MIT License</a>
              </div>
            </div>
          </section>
        )}
      </main>

      <footer className="border-t border-slate-200 bg-white mt-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 text-xs text-slate-500 flex flex-wrap justify-between gap-2">
          <span>© 2026 Wilfred · v4.0.0 · Unpublished Working Paper · 2024 ACS 1-Year PUMS (80 SDR Replicates) &amp; BEA 2024 RPP</span>
          <a href={REPO_URL} target="_blank" rel="noreferrer" className="text-[#0f766e] hover:underline">Wilfred1x/education-economics-research</a>
        </div>
      </footer>
    </div>
  )
}
