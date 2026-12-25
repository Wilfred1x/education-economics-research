import { useMemo, useState } from 'react'
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
  Legend, CartesianGrid, ErrorBar, ReferenceLine, Cell,
} from 'recharts'
import {
  BookOpen, CheckCircle2, Database, Download, ExternalLink, FileText, Globe,
  GraduationCap, HelpCircle, Info, LineChart as LineChartIcon, MapPin, Search,
  ShieldCheck, Sigma, Sparkles, UserCheck, XCircle,
} from 'lucide-react'
import platformData from './data/platform_data.json'
import v3 from './data/platform_data_v3.json'
import { downloadCsv, fmtNum, fmtPct, fmtUsd } from './utils'

type Tab =
  | 'overview'
  | 'new_england'
  | 'earnings'
  | 'geography'
  | 'trends'
  | 'econometrics'
  | 'subgroups'
  | 'methodology'
  | 'literature'
  | 'paper'
  | 'reproducibility'
  | 'lab'

const V3_PDF_URL = 'https://drive.google.com/file/d/1xQRUNZbRnVYHjl_bFmv7wQuvgezyWf0E/view?usp=drivesdk'
const REPO_URL = 'https://github.com/Wilfred1x/education-economics-research'

const NAV_ITEMS: { id: Tab; label: string; icon: typeof BookOpen }[] = [
  { id: 'overview', label: 'Overview', icon: Sparkles },
  { id: 'new_england', label: 'New England (6)', icon: Globe },
  { id: 'earnings', label: 'Education & Earnings', icon: GraduationCap },
  { id: 'geography', label: 'Geography (MA)', icon: MapPin },
  { id: 'trends', label: 'Trends', icon: LineChartIcon },
  { id: 'econometrics', label: 'Econometrics (SDR)', icon: Sigma },
  { id: 'subgroups', label: 'Subgroups & FDR', icon: ShieldCheck },
  { id: 'methodology', label: 'Methodology', icon: Database },
  { id: 'literature', label: 'Literature', icon: BookOpen },
  { id: 'paper', label: 'Manuscript', icon: FileText },
  { id: 'reproducibility', label: 'Author & Repro', icon: UserCheck },
  { id: 'lab', label: 'Learning Lab', icon: HelpCircle },
]

const TERM_TIPS: Record<string, string> = {
  SDR: 'Successive Difference Replication (80 Census weights PWGTP1–PWGTP80): SE = sqrt((4/80) * sum((theta_r - theta_0)^2)). Captures complex ACS survey design.',
  HC3: 'MacKinnon-White heteroskedasticity-consistent SE estimator that scales squared residuals by 1/(1-h_ii)^2; aligns closely with SDR in large samples.',
  HP: 'Halvorsen-Palmquist exact percentage effect for a log-linear dummy: (exp(beta) - 1) * 100%, avoiding the small-beta approximation bias.',
  FDR: 'Benjamini-Hochberg False Discovery Rate (q_BH): controls expected share of false positives across all 15 subgroup hypothesis tests.',
  CH: 'Cinelli-Hazlett Robustness Value (RV_q=1): minimum partial R² an unobserved confounder must explain in both education and earnings to reduce the point estimate to zero.',
  TC: 'Census ACS top-codes extreme nominal wages ($740,000 in 2024 MA PUMS; n = 371, 1.30%). Sensitivity checks verify stability under winsorization and exclusion.',
}

function TermTip({ term, label }: { term: keyof typeof TERM_TIPS; label?: string }) {
  return (
    <span className="relative group inline-flex items-center gap-0.5 cursor-help underline decoration-dotted decoration-slate-400 underline-offset-2" tabIndex={0}>
      {label ?? term}
      <Info className="w-3 h-3 text-slate-400 inline shrink-0" />
      <span className="pointer-events-none opacity-0 group-hover:opacity-100 group-focus:opacity-100 transition-opacity absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 z-50 w-64 rounded-lg bg-[#0f294a] text-white text-[11px] leading-snug p-2.5 shadow-lg font-normal text-left">
        {TERM_TIPS[term]}
      </span>
    </span>
  )
}

function downloadJson(data: unknown, filename: string) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

const QUIZ = [
  { id: 'q1', prompt: 'In M3 (WLS log-earnings), Associate Degree vs. HS is β = 0.16288. What is the exact Halvorsen-Palmquist % difference?', options: ['16.29%', '17.69%', '22.94%', '9.94%'], correct: 1, exp: '(exp(0.162881) − 1) × 100 = +17.69% (95% SDR CI [+12.12%, +23.53%]). Using 100·β understates larger coefficients.' },
  { id: 'q2', prompt: 'How do Naive OLS, HC3, and official 80-replicate SDR standard errors compare for M3 Associate vs. HS?', options: ['OLS is largest', 'SDR (0.02473) > HC3 (0.02276) > OLS (0.01819)', 'All three are identical', 'HC3 ignores heteroskedasticity'], correct: 1, exp: 'Naive OLS understates uncertainty (SDR/OLS = 1.36×), while HC3 sits within 9% of official Census SDR (SDR/HC3 = 1.09×).' },
  { id: 'q3', prompt: 'After Benjamini-Hochberg FDR correction across 15 MA subgroup tests, how many stay significant at q_BH < 0.05?', options: ['All 15', '12', '8 significant, 7 null/inconclusive', '3'], correct: 2, exp: '8 subgroup contrasts remain significant; 7—including Suffolk/Boston Metro, Middlesex/MetroWest, Black NH, and Hispanic/Latino (q_BH = 0.0638)—are inconclusive.' },
  { id: 'q4', prompt: 'What does this study measure with respect to economic mobility?', options: ['Intergenerational mobility from parent to child', 'Proven causal returns to college', 'Observational cross-sectional earnings & employment associations', 'Guaranteed wages for every graduate'], correct: 2, exp: 'Cross-sectional ACS PUMS data have no parent-child income linkage and no quasi-experimental instrument; estimates are conditional associations.' },
]

const TIER_COLORS: Record<string, string> = {
  'Less than High School': '#64748b',
  'High School / GED': '#94a3b8',
  'Some College, No Degree': '#0ea5e9',
  'Associate Degree': '#0f766e',
  "Bachelor's Degree": '#2563eb',
  'Graduate / Professional': '#0f294a',
}

function cleanLabel(s: string) {
  return s.replace(/Pooled 2019[–-]2024 Panel/gi, 'Pooled 2019–2024 Repeated Cross-Section')
}

export default function App() {
  const [tab, setTab] = useState<Tab>('overview')
  const [pumaSearch, setPumaSearch] = useState('')
  const [pumaRegion, setPumaRegion] = useState('All')
  const [pumaSort, setPumaSort] = useState<'median_earnings' | 'ba_plus_share_pct' | 'aa_share_pct' | 'puma_name'>('median_earnings')
  const [pumaAsc, setPumaAsc] = useState(false)
  const [modelId, setModelId] = useState('M3')
  const [neMetric, setNeMetric] = useState<'aa_vs_sc' | 'aa_vs_hs' | 'ba_vs_hs'>('aa_vs_sc')
  const [subDim, setSubDim] = useState('All')
  const [dictSearch, setDictSearch] = useState('')
  const [openSec, setOpenSec] = useState(0)
  const [answers, setAnswers] = useState<Record<string, number>>({})

  const regionsList = useMemo(() => ['All', ...Array.from(new Set(platformData.pumas.map((p) => p.ma_region))).sort()], [])
  const trendsPivoted = useMemo(() => {
    const byYear: Record<number, Record<string, number>> = {}
    for (const r of platformData.trends) {
      if (!byYear[r.year]) byYear[r.year] = { year: r.year }
      byYear[r.year][r.edu_tier] = r.prime_median_real2024
    }
    return Object.values(byYear).sort((a, b) => a.year - b.year)
  }, [])
  const subDims = useMemo(() => ['All', ...Array.from(new Set(v3.heterogeneity_fdr.map((r) => r.dimension)))], [])

  const filteredPumas = useMemo(() => {
    const q = pumaSearch.trim().toLowerCase()
    const rows = platformData.pumas.filter((p) => (pumaRegion === 'All' || p.ma_region === pumaRegion) && (!q || p.puma_name.toLowerCase().includes(q) || p.ma_region.toLowerCase().includes(q) || String(p.puma_code).includes(q)))
    return [...rows].sort((a, b) => {
      const av = a[pumaSort] ?? 0
      const bv = b[pumaSort] ?? 0
      if (typeof av === 'string' && typeof bv === 'string') return pumaAsc ? av.localeCompare(bv) : bv.localeCompare(av)
      return pumaAsc ? Number(av) - Number(bv) : Number(bv) - Number(av)
    })
  }, [pumaSearch, pumaRegion, pumaSort, pumaAsc])

  const filteredSubgroups = useMemo(() => {
    return v3.heterogeneity_fdr.filter((r) => subDim === 'All' || r.dimension === subDim)
  }, [subDim])

  const m3Aa = v3.models_sdr_comparison.M3.coefficients.find((c) => c.term.includes('Associate'))!
  const m3Ba = v3.models_sdr_comparison.M3.coefficients.find((c) => c.term.includes('Bachelor'))!
  const m3Grad = v3.models_sdr_comparison.M3.coefficients.find((c) => c.term.includes('Graduate'))!
  const m3Sc = v3.models_sdr_comparison.M3.coefficients.find((c) => c.term.includes('Some College'))!
  const m3Tp = v3.models_sdr_comparison.M3.turning_point
  const aaVsSc = v3.m3_associate_vs_some_college

  const seChartData = useMemo(() => [
    { tier: 'Some College', hp: m3Sc.hp_pct ?? 0, sdr: m3Sc.sdr_se, hc3: m3Sc.hc3_se, ols: m3Sc.ols_se, errLo: (m3Sc.hp_pct ?? 0) - (m3Sc.hp_ci95_lo ?? 0), errHi: (m3Sc.hp_ci95_hi ?? 0) - (m3Sc.hp_pct ?? 0) },
    { tier: 'Associate', hp: m3Aa.hp_pct ?? 0, sdr: m3Aa.sdr_se, hc3: m3Aa.hc3_se, ols: m3Aa.ols_se, errLo: (m3Aa.hp_pct ?? 0) - (m3Aa.hp_ci95_lo ?? 0), errHi: (m3Aa.hp_ci95_hi ?? 0) - (m3Aa.hp_pct ?? 0) },
    { tier: "Bachelor's", hp: m3Ba.hp_pct ?? 0, sdr: m3Ba.sdr_se, hc3: m3Ba.hc3_se, ols: m3Ba.ols_se, errLo: (m3Ba.hp_pct ?? 0) - (m3Ba.hp_ci95_lo ?? 0), errHi: (m3Ba.hp_ci95_hi ?? 0) - (m3Ba.hp_pct ?? 0) },
    { tier: 'Grad / Prof.', hp: m3Grad.hp_pct ?? 0, sdr: m3Grad.sdr_se, hc3: m3Grad.hc3_se, ols: m3Grad.ols_se, errLo: (m3Grad.hp_pct ?? 0) - (m3Grad.hp_ci95_lo ?? 0), errHi: (m3Grad.hp_ci95_hi ?? 0) - (m3Grad.hp_pct ?? 0) },
  ], [m3Aa, m3Ba, m3Grad, m3Sc])

  const neChartData = useMemo(() => v3.new_england_2024.map((s) => {
    const val = neMetric === 'aa_vs_sc' ? s.aa_vs_sc_cond_hp_pct : neMetric === 'aa_vs_hs' ? s.aa_vs_hs_cond_hp_pct : s.ba_vs_hs_cond_hp_pct
    const lo = neMetric === 'aa_vs_sc' ? s.aa_vs_sc_ci95_lo : neMetric === 'aa_vs_hs' ? s.aa_vs_hs_ci95_lo : s.ba_vs_hs_ci95_lo
    const hi = neMetric === 'aa_vs_sc' ? s.aa_vs_sc_ci95_hi : neMetric === 'aa_vs_hs' ? s.aa_vs_hs_ci95_hi : s.ba_vs_hs_ci95_hi
    return { state: s.state, val, lo, hi, err: [val - lo, hi - val], n: s.prime_worker_n }
  }), [neMetric])

  const selectedModel = platformData.models.find((m) => m.id === modelId) ?? platformData.models[2]
  const filteredDict = useMemo(() => {
    const q = dictSearch.trim().toLowerCase()
    return platformData.data_dictionary.filter((r) => !q || r.variable.toLowerCase().includes(q) || r.description.toLowerCase().includes(q))
  }, [dictSearch])

  const toggleSort = (col: typeof pumaSort) => {
    if (pumaSort === col) setPumaAsc(!pumaAsc)
    else { setPumaSort(col); setPumaAsc(col === 'puma_name') }
  }

  return (
    <div className="min-h-screen bg-[#f8fafc] text-slate-900 font-sans">
      <header className="bg-[#0f294a] text-white border-b border-slate-700 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-col gap-2.5">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="px-2 py-0.5 rounded bg-teal-600 text-[10px] uppercase tracking-wider font-bold text-white">v3.0 Release</span>
                <span className="px-2 py-0.5 rounded bg-white/10 border border-white/20 text-[10px] font-medium text-teal-200 inline-flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" /> Pure-NumPy QR Verified (|diff| = 3.74e-7)
                </span>
                <span className="text-[11px] text-slate-300">Author: <strong className="text-white">Wilfred</strong></span>
              </div>
              <h1 className="text-lg sm:text-xl font-bold tracking-tight mt-1">Completing the Associate Degree: Earnings, Employment &amp; Regional Mobility</h1>
              <p className="text-xs text-slate-300">Massachusetts &amp; New England (6 States) · 2024 ACS 1-Year PUMS (80 SDR Replicate Weights) · Observational Cross-Sectional Study</p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <a href={V3_PDF_URL} target="_blank" rel="noreferrer" className="text-xs bg-teal-600 hover:bg-teal-500 px-3 py-1.5 rounded-md font-medium inline-flex items-center gap-1">
                <FileText className="w-3.5 h-3.5" /> PDF v3.0
              </a>
              <button onClick={() => downloadJson(v3, 'platform_data_v3.json')} className="text-xs bg-white/10 hover:bg-white/20 border border-white/20 px-2.5 py-1.5 rounded-md inline-flex items-center gap-1">
                <Download className="w-3.5 h-3.5" /> JSON v3.0
              </button>
              <a href={REPO_URL} target="_blank" rel="noreferrer" className="text-xs bg-white/10 hover:bg-white/20 border border-white/20 px-2.5 py-1.5 rounded-md inline-flex items-center gap-1">
                GitHub <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>
          <nav className="flex gap-1 overflow-x-auto pb-1 -mx-1 px-1" aria-label="Research sections">
            {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
              <button key={id} onClick={() => setTab(id)} className={`shrink-0 inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium transition ${tab === id ? 'bg-teal-600 text-white shadow-sm' : 'text-slate-200 hover:bg-white/10'}`}>
                <Icon className="w-3.5 h-3.5" /> {label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        {tab === 'overview' && (
          <>
            <section className="bg-gradient-to-r from-[#0f294a] to-[#134e4a] text-white rounded-xl p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                <span className="text-[11px] uppercase tracking-widest text-teal-200 font-semibold">Primary Research Question &amp; Original Contribution (v3.0)</span>
                <span className="text-[11px] bg-white/10 px-2.5 py-0.5 rounded-full">Massachusetts + 5 Neighboring New England States</span>
              </div>
              <p className="text-sm sm:text-base font-medium leading-relaxed">{v3.primary_research_question}</p>
              <p className="text-xs text-slate-200 mt-2 leading-relaxed">
                <strong>Contribution:</strong> Harmonizes official 2024 Census 80-replicate <TermTip term="SDR" label="SDR" /> inference across Massachusetts, compares conditional Associate-vs.-Some-College premiums across all 6 New England states, separates significant from inconclusive subgroup tests under <TermTip term="FDR" label="BH-FDR" />, audits <TermTip term="TC" label="top-coding" /> and employment-margin selection, and reproduces every headline coefficient with a zero-dependency pure-NumPy QR check. <strong>Scope note:</strong> Measures cross-sectional earnings and employment associations—not causal treatment effects or intergenerational economic mobility.
              </p>
            </section>

            <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">M3 AA vs. HS/GED (<TermTip term="SDR" label="SDR CI" />)</p>
                <p className="text-2xl font-bold text-[#0f766e] mt-1">+{m3Aa.hp_pct?.toFixed(2)}%</p>
                <p className="text-[11px] text-slate-500 mt-1">95% CI [{m3Aa.hp_ci95_lo}%, {m3Aa.hp_ci95_hi}%] · p = {m3Aa.p_sdr_fmt}</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">M3 AA vs. Some College</p>
                <p className="text-2xl font-bold text-[#0f294a] mt-1">+{aaVsSc.hp_pct.toFixed(2)}%</p>
                <p className="text-[11px] text-slate-500 mt-1">95% SDR CI [+{aaVsSc.hp_ci95_lo}%, +{aaVsSc.hp_ci95_hi}%] · p = {aaVsSc.p_sdr_fmt}</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">Employment Margin (n = 37,349)</p>
                <p className="text-2xl font-bold text-[#0f294a] mt-1">+{v3.employment_selection_2024.lpm_aa_vs_hs_pp} pp</p>
                <p className="text-[11px] text-slate-500 mt-1">AA vs. HS/GED (Logit OR = {v3.employment_selection_2024.logit_or_aa_vs_hs})</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                <p className="text-xs text-slate-500 font-medium">Exp. Turning Point &amp; BH-FDR</p>
                <p className="text-2xl font-bold text-[#0f294a] mt-1">{m3Tp.years} yrs</p>
                <p className="text-[11px] text-slate-500 mt-1">CI [{m3Tp.ci95_lo}, {m3Tp.ci95_hi}] · 8/15 subgroups sig.</p>
              </div>
            </section>

            <section className="grid lg:grid-cols-2 gap-5">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h2 className="font-semibold text-[#0f294a] mb-1">M3 Conditional Premiums vs. HS/GED (95% SDR CI)</h2>
                <p className="text-xs text-slate-500 mb-3">MA 2024 prime-age workers (N = {fmtNum(v3.sample_metadata.ma_2024_prime_workers_n)}) · Exact <TermTip term="HP" label="Halvorsen-Palmquist" /> % effects with 80-replicate SDR error bars</p>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={seChartData} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="tier" tick={{ fontSize: 11 }} />
                      <YAxis tickFormatter={(v) => `+${v}%`} tick={{ fontSize: 11 }} />
                      <Tooltip formatter={(v: number) => `+${v.toFixed(2)}%`} />
                      <Bar dataKey="hp" name="Conditional Premium (%)" fill="#0f766e" radius={[4, 4, 0, 0]}>
                        <ErrorBar dataKey="errHi" width={5} strokeWidth={1.5} stroke="#0f294a" direction="y" />
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
                <h2 className="font-semibold text-[#0f294a]">Verified v3.0 Headline Findings</h2>
                <ul className="text-sm text-slate-700 space-y-2 list-disc pl-5">
                  <li><strong>Sample hygiene:</strong> {fmtNum(v3.sample_metadata.pooled_all_rows_2019_2024)} pooled repeated cross-sectional model rows (K = 5 waves: 2019, 2021–2024; 2020 omitted due to COVID-19 non-release); annual average population PWGTP/K = {fmtNum(v3.multiyear_audit.pwgtp_div_k_annual_avg_pop)}.</li>
                  <li><strong>SE comparison (M3 AA vs. HS):</strong> Naive OLS SE = <code>{m3Aa.ols_se.toFixed(5)}</code>, <TermTip term="HC3" /> SE = <code>{m3Aa.hc3_se.toFixed(5)}</code>, official 80-replicate <TermTip term="SDR" /> SE = <code>{m3Aa.sdr_se.toFixed(5)}</code> (SDR/HC3 = <strong>1.09×</strong>, SDR/OLS = <strong>1.36×</strong>).</li>
                  <li><strong><TermTip term="TC" label="Top-coding" /> audit:</strong> 2024 MA nominal max = {fmtUsd(v3.topcoding_audit.max_nominal_wagp_2024)} (n = {v3.topcoding_audit.n_at_max}, {v3.topcoding_audit.pct_at_max}%). AA premium stays stable: +{v3.topcoding_audit.m3_aa_full_hp}% full, +{v3.topcoding_audit.m3_aa_winsor99_hp}% winsorized, +{v3.topcoding_audit.m3_aa_excl_top_hp}% excluded.</li>
                  <li><strong><TermTip term="CH" label="Cinelli-Hazlett" /> sensitivity:</strong> RV<sub>q=1</sub> = <strong>{aaVsSc.sensitivity_aa_vs_hs.rv_pct}%</strong> (AA vs. HS) and <strong>{aaVsSc.sensitivity_aa_vs_sc.rv_pct}%</strong> (AA vs. Some College)—modest unobserved confounders could attenuate the gap.</li>
                  <li><strong>6-state New England pattern:</strong> All 6 point estimates for conditional AA vs. Some College are positive (+9.52% MA to +23.90% VT); RI’s 95% CI crosses zero ([−0.89%, +23.96%]).</li>
                </ul>
              </div>
            </section>
          </>
        )}

        {tab === 'new_england' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">New England 6-State Comparison (2024 ACS 1-Year PUMS)</h2>
                  <p className="text-xs text-slate-600">Conditional <TermTip term="HP" label="Halvorsen-Palmquist" /> % premiums with 95% <TermTip term="HC3" /> confidence intervals across CT, ME, MA, NH, RI, and VT.</p>
                </div>
                <div className="flex flex-wrap gap-2 items-center">
                  <select value={neMetric} onChange={(e) => setNeMetric(e.target.value as typeof neMetric)} className="border border-slate-300 rounded-md px-2.5 py-1.5 text-xs bg-white">
                    <option value="aa_vs_sc">AA vs. Some College (Primary)</option>
                    <option value="aa_vs_hs">AA vs. High School / GED</option>
                    <option value="ba_vs_hs">Bachelor’s vs. High School / GED</option>
                  </select>
                  <button onClick={() => downloadCsv('new_england_comparison_2024.csv', v3.new_england_2024)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
                </div>
              </div>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={neChartData} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="state" />
                    <YAxis tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} />
                    <ReferenceLine y={0} stroke="#0f294a" strokeWidth={1.2} />
                    <Tooltip formatter={(_v: number, _n: string, item: { payload?: { val: number; lo: number; hi: number; n: number } }) => {
                      const p = item.payload
                      return p ? [`${p.val >= 0 ? '+' : ''}${p.val.toFixed(2)}% (95% CI [${p.lo.toFixed(2)}%, ${p.hi.toFixed(2)}%], n=${fmtNum(p.n)})`, 'Estimate'] : ''
                    }} />
                    <Bar dataKey="val" radius={[4, 4, 0, 0]}>
                      {neChartData.map((row) => <Cell key={row.state} fill={row.state === 'MA' ? '#0f294a' : row.lo <= 0 ? '#94a3b8' : '#0f766e'} />)}
                      <ErrorBar dataKey="err" width={5} strokeWidth={1.5} stroke="#1e294a" direction="y" />
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <p className="text-[11px] text-slate-500 mt-2">Navy = Massachusetts benchmark; teal = 95% HC3 CI excludes zero; gray = 95% HC3 CI crosses zero (RI on AA vs. Some College).</p>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm overflow-x-auto">
              <table className="w-full text-xs">
                <thead className="bg-slate-50 text-slate-700 border-b">
                  <tr>
                    <th className="text-left p-2">State</th>
                    <th className="text-right p-2">Prime-Age n</th>
                    <th className="text-right p-2">FTFY n</th>
                    <th className="text-right p-2">HS Median</th>
                    <th className="text-right p-2">AA Median</th>
                    <th className="text-right p-2">AA vs. SC (Cond. %)</th>
                    <th className="text-right p-2">95% HC3 CI</th>
                    <th className="text-right p-2">R²</th>
                  </tr>
                </thead>
                <tbody>
                  {v3.new_england_2024.map((s) => (
                    <tr key={s.state} className={`border-b hover:bg-slate-50 ${s.state === 'MA' ? 'bg-teal-50/40 font-semibold' : ''}`}>
                      <td className="p-2">{s.state}</td>
                      <td className="p-2 text-right">{fmtNum(s.prime_worker_n)}</td>
                      <td className="p-2 text-right">{fmtNum(s.ftfy_n)}</td>
                      <td className="p-2 text-right">{fmtUsd(s.hs_ftfy_med)}</td>
                      <td className="p-2 text-right">{fmtUsd(s.aa_ftfy_med)}</td>
                      <td className="p-2 text-right text-[#0f766e]">+{s.aa_vs_sc_cond_hp_pct.toFixed(2)}%</td>
                      <td className="p-2 text-right font-mono text-[11px]">[{s.aa_vs_sc_ci95_lo > 0 ? '+' : ''}{s.aa_vs_sc_ci95_lo.toFixed(2)}%, +{s.aa_vs_sc_ci95_hi.toFixed(2)}%]</td>
                      <td className="p-2 text-right">{s.r2.toFixed(4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'earnings' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">Massachusetts FTFY vs. U.S. BLS 2024 Benchmarks</h2>
                  <p className="text-xs text-slate-600">Combined BLS Advanced median ($1,901/wk = $98,852/yr) reflects Master’s ($1,840/wk), Professional ($2,363/wk), and Doctoral ($2,278/wk).</p>
                </div>
                <button onClick={() => downloadCsv('ma_vs_us_education_earnings_2024.csv', platformData.ma_vs_us)} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 text-slate-700 border-b">
                    <tr>
                      <th className="text-left p-2">Education Tier</th>
                      <th className="text-right p-2">FTFY n</th>
                      <th className="text-right p-2">MA FTFY Median</th>
                      <th className="text-right p-2">vs. HS (%)</th>
                      <th className="text-right p-2">U.S. BLS Ann.</th>
                      <th className="text-right p-2">MA vs. U.S.</th>
                    </tr>
                  </thead>
                  <tbody>
                    {platformData.ma_vs_us.map((r) => (
                      <tr key={r.edu_tier} className="border-b hover:bg-slate-50">
                        <td className="p-2 font-medium">{r.edu_tier}</td>
                        <td className="p-2 text-right">{fmtNum(r.ftfy_n)}</td>
                        <td className="p-2 text-right font-semibold">{fmtUsd(r.ftfy_median)}</td>
                        <td className="p-2 text-right">{fmtPct(r.premium_vs_hs_ftfy_pct)}</td>
                        <td className="p-2 text-right">{fmtUsd(r.us_bls_annualized_2024)}</td>
                        <td className="p-2 text-right text-[#0f766e] font-medium">{fmtPct(r.ma_vs_us_ftfy_pct_diff)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-semibold text-[#0f294a] mb-1">2024 Employment &amp; Labor-Force Selection (All Adults 25–64, n = {fmtNum(v3.sample_metadata.ma_2024_age_25_64_all)})</h3>
              <p className="text-xs text-slate-600 mb-3">Linear probability model AA vs. HS/GED: <strong>+{v3.employment_selection_2024.lpm_aa_vs_hs_pp} pp</strong>; Some College vs. HS/GED: <strong>+{v3.employment_selection_2024.lpm_sc_vs_hs_pp} pp</strong>; Logit OR (AA vs. HS): <strong>{v3.employment_selection_2024.logit_or_aa_vs_hs}</strong>.</p>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 text-slate-700 border-b">
                    <tr><th className="text-left p-2">Education Tier</th><th className="text-right p-2">Adults 25–64 (n)</th><th className="text-right p-2">Labor Force Rate</th><th className="text-right p-2">Employment Rate</th></tr>
                  </thead>
                  <tbody>
                    {v3.employment_selection_2024.by_edu.map((r) => (
                      <tr key={r.edu_tier} className="border-b hover:bg-slate-50">
                        <td className="p-2 font-medium">{r.edu_tier}</td>
                        <td className="p-2 text-right">{fmtNum(r.n_2564)}</td>
                        <td className="p-2 text-right">{r.lf_rate_pct.toFixed(2)}%</td>
                        <td className="p-2 text-right font-semibold">{r.emp_rate_pct.toFixed(2)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}

        {tab === 'geography' && (
          <section className="space-y-5">
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-xs text-amber-900">
              <strong>Suffolk / Boston commuter-inflow note:</strong> Workplace QCEW (ES-202) tracks UI-covered jobs located in Suffolk County, including high-wage commuters from outside the county; ACS tracks resident wages by home PUMA.
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">All 54 Massachusetts 2020-Vintage PUMAs</h2>
                  <p className="text-xs text-slate-600">Showing <strong className="text-[#0f294a]">{filteredPumas.length}</strong> of 54 PUMAs (sample-size indicator updates with filters).</p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <div className="relative">
                    <Search className="w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-400" />
                    <input value={pumaSearch} onChange={(e) => setPumaSearch(e.target.value)} placeholder="Search PUMA..." className="pl-8 pr-2.5 py-1.5 border border-slate-300 rounded-md text-xs w-44" />
                  </div>
                  <select value={pumaRegion} onChange={(e) => setPumaRegion(e.target.value)} className="border border-slate-300 rounded-md px-2 py-1.5 text-xs bg-white">
                    {regionsList.map((r) => <option key={r} value={r}>{r}</option>)}
                  </select>
                  <button onClick={() => downloadCsv('ma_pumas_2024_filtered.csv', filteredPumas)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
                </div>
              </div>
              <div className="overflow-x-auto max-h-96">
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 text-slate-700 border-b sticky top-0">
                    <tr>
                      <th className="text-left p-2 cursor-pointer" onClick={() => toggleSort('puma_name')}>PUMA Name</th>
                      <th className="text-left p-2">Region</th>
                      <th className="text-right p-2">n (Workers)</th>
                      <th className="text-right p-2 cursor-pointer" onClick={() => toggleSort('median_earnings')}>Median</th>
                      <th className="text-right p-2 cursor-pointer" onClick={() => toggleSort('ba_plus_share_pct')}>BA+ %</th>
                      <th className="text-right p-2 cursor-pointer" onClick={() => toggleSort('aa_share_pct')}>AA %</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredPumas.map((p) => (
                      <tr key={p.puma_code} className="border-b hover:bg-slate-50">
                        <td className="p-2 font-medium">{p.puma_name}</td>
                        <td className="p-2 text-slate-600">{p.ma_region}</td>
                        <td className="p-2 text-right">{fmtNum(p.worker_n)}</td>
                        <td className="p-2 text-right font-semibold">{fmtUsd(p.median_earnings)}</td>
                        <td className="p-2 text-right">{p.ba_plus_share_pct.toFixed(1)}%</td>
                        <td className="p-2 text-right">{p.aa_share_pct.toFixed(1)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}

        {tab === 'trends' && (
          <section className="space-y-5">
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-xs text-amber-900">
              <strong>2020 ACS omission:</strong> Standard 2020 1-Year ACS PUMS was not released by the U.S. Census Bureau due to COVID-19 disruptions. Trends span 2019 and 2021–2024 (K = 5 waves, pooled repeated cross-sectional model).
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h2 className="text-lg font-bold text-[#0f294a] mb-3">Real Median Prime-Age Earnings (Constant 2024 USD)</h2>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={trendsPivoted}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="year" />
                    <YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v: number) => fmtUsd(v)} />
                    <Legend wrapperStyle={{ fontSize: 11 }} />
                    {Object.keys(TIER_COLORS).map((tier) => (
                      <Line key={tier} type="monotone" dataKey={tier} stroke={TIER_COLORS[tier]} strokeWidth={2} dot={{ r: 3 }} />
                    ))}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </section>
        )}

        {tab === 'econometrics' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                  <h2 className="text-lg font-bold text-[#0f294a]">M3 Official 80-Replicate SDR vs. HC3 vs. Naive OLS</h2>
                  <p className="text-xs text-slate-600">N = 28,508 · R² = 0.4285 · Experience turning point = <strong>{m3Tp.years} yrs</strong> (95% SDR CI [{m3Tp.ci95_lo}, {m3Tp.ci95_hi}]).</p>
                </div>
                <button onClick={() => downloadCsv('m3_sdr_coefficients.csv', v3.models_sdr_comparison.M3.coefficients)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> SDR CSV</button>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 text-slate-700 border-b">
                    <tr>
                      <th className="text-left p-2">Education Term (ref: HS/GED)</th>
                      <th className="text-right p-2">β</th>
                      <th className="text-right p-2">Naive OLS SE</th>
                      <th className="text-right p-2"><TermTip term="HC3" /> SE</th>
                      <th className="text-right p-2"><TermTip term="SDR" /> SE</th>
                      <th className="text-right p-2">SDR/HC3</th>
                      <th className="text-right p-2">HP % [95% SDR CI]</th>
                      <th className="text-right p-2">p (SDR)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {v3.models_sdr_comparison.M3.coefficients.filter((c) => c.term.includes('edu_cat')).map((c) => (
                      <tr key={c.term} className={`border-b hover:bg-slate-50 ${c.term.includes('Associate') ? 'bg-teal-50/50 font-semibold' : ''}`}>
                        <td className="p-2">{c.term.replace('C(edu_cat)[T.', '').replace(']', '')}</td>
                        <td className="p-2 text-right font-mono">{c.beta.toFixed(5)}</td>
                        <td className="p-2 text-right font-mono">{c.ols_se.toFixed(5)}</td>
                        <td className="p-2 text-right font-mono">{c.hc3_se.toFixed(5)}</td>
                        <td className="p-2 text-right font-mono text-[#0f766e]">{c.sdr_se.toFixed(5)}</td>
                        <td className="p-2 text-right">{c.sdr_to_hc3_ratio.toFixed(2)}×</td>
                        <td className="p-2 text-right font-mono text-[11px]">{c.hp_pct !== null ? `${c.hp_pct > 0 ? '+' : ''}${c.hp_pct.toFixed(2)}% [${c.hp_ci95_lo}%, ${c.hp_ci95_hi}%]` : '—'}</td>
                        <td className="p-2 text-right font-mono">{c.p_sdr_fmt}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="grid md:grid-cols-2 gap-5">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h3 className="font-semibold text-[#0f294a] mb-2">5-Fold Cross-Validation (M1–M3, MA 2024)</h3>
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 text-slate-700 border-b">
                    <tr><th className="text-left p-2">Model</th><th className="text-right p-2">CV RMSE (SD)</th><th className="text-right p-2">CV MAE</th><th className="text-right p-2">CV R²</th></tr>
                  </thead>
                  <tbody>
                    {v3.cv5_results.map((r) => (
                      <tr key={r.model} className="border-b hover:bg-slate-50">
                        <td className="p-2 font-semibold">{r.model}</td>
                        <td className="p-2 text-right font-mono">{r.cv_rmse_mean.toFixed(4)} ({r.cv_rmse_sd.toFixed(4)})</td>
                        <td className="p-2 text-right font-mono">{r.cv_mae_mean.toFixed(4)}</td>
                        <td className="p-2 text-right font-mono">{r.cv_r2_mean.toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-2 text-xs">
                <h3 className="font-semibold text-[#0f294a] text-sm">Top-Coding &amp; Cinelli-Hazlett Sensitivity</h3>
                <p><strong><TermTip term="TC" label="Top-coding" /> (2024 MA WAGP):</strong> max = <strong>{fmtUsd(v3.topcoding_audit.max_nominal_wagp_2024)}</strong> (n = {v3.topcoding_audit.n_at_max}, {v3.topcoding_audit.pct_at_max}%).</p>
                <div className="grid grid-cols-3 gap-2 pt-1">
                  <div className="p-2 bg-slate-50 rounded text-center"><div className="text-slate-500">Full Sample</div><div className="font-bold text-[#0f766e]">+{v3.topcoding_audit.m3_aa_full_hp}%</div></div>
                  <div className="p-2 bg-slate-50 rounded text-center"><div className="text-slate-500">Winsor 99%</div><div className="font-bold text-[#0f766e]">+{v3.topcoding_audit.m3_aa_winsor99_hp}%</div></div>
                  <div className="p-2 bg-slate-50 rounded text-center"><div className="text-slate-500">Excl. Top</div><div className="font-bold text-[#0f766e]">+{v3.topcoding_audit.m3_aa_excl_top_hp}%</div></div>
                </div>
                <p className="pt-2"><strong><TermTip term="CH" label="Cinelli-Hazlett" /> RV<sub>q=1</sub>:</strong> AA vs. HS = <strong>{aaVsSc.sensitivity_aa_vs_hs.rv_pct}%</strong> (partial R² = {aaVsSc.sensitivity_aa_vs_hs.partial_r2}); AA vs. Some College = <strong>{aaVsSc.sensitivity_aa_vs_sc.rv_pct}%</strong> (partial R² = {aaVsSc.sensitivity_aa_vs_sc.partial_r2}).</p>
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <h3 className="font-semibold text-[#0f294a]">Model Comparison (M1–M6) — Explorer</h3>
                <div className="flex gap-1.5 flex-wrap">
                  {platformData.models.map((m) => (
                    <button key={m.id} onClick={() => setModelId(m.id)} className={`px-2.5 py-1 rounded text-xs font-medium ${modelId === m.id ? 'bg-[#0f294a] text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}>{m.id}</button>
                  ))}
                </div>
              </div>
              <p className="text-xs text-slate-700"><strong>{selectedModel.id}:</strong> {cleanLabel(selectedModel.label)} · N = {fmtNum(selectedModel.n_obs)} · R² = {selectedModel.r2.toFixed(4)} · AIC = {selectedModel.aic.toFixed(1)} · RMSE = {selectedModel.rmse.toFixed(4)}</p>
            </div>
          </section>
        )}

        {tab === 'subgroups' && (
          <section className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
              <div>
                <h2 className="text-lg font-bold text-[#0f294a]">15 Subgroup Tests: AA vs. Some College (<TermTip term="FDR" label="BH-FDR" />)</h2>
                <p className="text-xs text-slate-600">8 statistically significant (q<sub>BH</sub> &lt; 0.05) · 7 null / inconclusive clearly highlighted · Showing <strong>{filteredSubgroups.length}</strong> of 15 tests.</p>
              </div>
              <div className="flex gap-2">
                <select value={subDim} onChange={(e) => setSubDim(e.target.value)} className="border border-slate-300 rounded-md px-2.5 py-1.5 text-xs bg-white">
                  {subDims.map((d) => <option key={d} value={d}>{d}</option>)}
                </select>
                <button onClick={() => downloadCsv('ma_2024_aa_vs_sc_heterogeneity_fdr.csv', filteredSubgroups)} className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> CSV</button>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead className="bg-slate-50 text-slate-700 border-b">
                  <tr>
                    <th className="text-left p-2">Dimension</th>
                    <th className="text-left p-2">Subgroup</th>
                    <th className="text-right p-2">n (AA+SC)</th>
                    <th className="text-right p-2">HP %</th>
                    <th className="text-right p-2">95% HC3 CI</th>
                    <th className="text-right p-2">q<sub>BH</sub></th>
                    <th className="text-center p-2">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredSubgroups.map((r) => (
                    <tr key={`${r.dimension}-${r.subgroup}`} className={`border-b ${r.sig_fdr_05 ? 'hover:bg-slate-50' : 'bg-slate-50/80 text-slate-600'}`}>
                      <td className="p-2">{r.dimension}</td>
                      <td className="p-2 font-medium">{r.subgroup}</td>
                      <td className="p-2 text-right">{fmtNum(r.n_aa_sc)}</td>
                      <td className={`p-2 text-right font-semibold ${r.sig_fdr_05 ? 'text-[#0f766e]' : 'text-slate-600'}`}>{r.hp_pct > 0 ? '+' : ''}{r.hp_pct.toFixed(2)}%</td>
                      <td className="p-2 text-right font-mono text-[11px]">[{r.hp_ci95_lo > 0 ? '+' : ''}{r.hp_ci95_lo.toFixed(2)}%, +{r.hp_ci95_hi.toFixed(2)}%]</td>
                      <td className="p-2 text-right font-mono">{r.p_bh_fmt}</td>
                      <td className="p-2 text-center">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${r.sig_fdr_05 ? 'bg-teal-100 text-teal-800' : 'bg-slate-200 text-slate-700'}`}>
                          {r.sig_fdr_05 ? 'Significant' : 'Null / Inconclusive'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'methodology' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm text-sm text-slate-700 space-y-2">
              <h2 className="text-lg font-bold text-[#0f294a]">Methodology, Formulas &amp; Honest Limits</h2>
              <p><strong>Real Wage Deflation:</strong> <code>W_real2024 = WAGP × (ADJINC / 1,000,000) × (CPI_2024 / CPI_year)</code>.</p>
              <p><strong>SDR Variance (80 Replicates):</strong> <code>SE_SDR = sqrt((4 / 80) × Σ(θ_r − θ_0)²)</code>.</p>
              <p><strong>Halvorsen-Palmquist Exact % Effect:</strong> <code>%Δ = (exp(β) − 1) × 100%</code>.</p>
              <p><strong>Limits:</strong> Observational repeated cross-sections (no quasi-experimental instrument, no parent-child income linkage, no sub-baccalaureate CIP/field-of-study codes in ACS PUMS, 2020 omitted).</p>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <div className="flex items-center justify-between mb-3 gap-2">
                <h3 className="font-semibold text-[#0f294a]">Searchable Variable Dictionary</h3>
                <input value={dictSearch} onChange={(e) => setDictSearch(e.target.value)} placeholder="Filter variables..." className="border border-slate-300 rounded-md px-2.5 py-1 text-xs w-48" />
              </div>
              <div className="overflow-x-auto max-h-80">
                <table className="w-full text-xs">
                  <thead className="bg-slate-50 border-b sticky top-0"><tr><th className="text-left p-2">Variable</th><th className="text-left p-2">Description</th></tr></thead>
                  <tbody>
                    {filteredDict.map((r) => (
                      <tr key={r.variable} className="border-b"><td className="p-2 font-mono font-semibold text-[#0f294a]">{r.variable}</td><td className="p-2 text-slate-700">{r.description}</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}

        {tab === 'literature' && (
          <section className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h2 className="text-lg font-bold text-[#0f294a] mb-3">Verified References ({platformData.references.length} citations from <code>paper/references.bib</code>)</h2>
            <div className="space-y-2.5">
              {platformData.references.map((ref) => (
                <div key={ref.id} className="p-3 rounded-lg border border-slate-200 text-xs flex flex-wrap justify-between gap-2">
                  <div><p className="font-semibold text-[#0f294a]">{ref.title}</p><p className="text-slate-600">{ref.author} ({ref.year})</p></div>
                  {ref.url && <a href={ref.url} target="_blank" rel="noreferrer" className="text-[#0f766e] hover:underline inline-flex items-center gap-1">Source <ExternalLink className="w-3 h-3" /></a>}
                </div>
              ))}
            </div>
          </section>
        )}

        {tab === 'paper' && (
          <section className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-lg font-bold text-[#0f294a]">Research Manuscript (v3.0)</h2>
                <p className="text-xs text-slate-600">Author: <strong>Wilfred</strong> · December 25, 2026 · MIT License</p>
              </div>
              <div className="flex gap-2">
                <a href={V3_PDF_URL} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium">Final PDF v3.0 (Drive)</a>
                <a href={`${REPO_URL}/tree/main/paper`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded border border-slate-300 text-xs font-medium">GitHub paper/</a>
              </div>
            </div>
            <div className="space-y-2">
              {platformData.manuscript_sections.map((sec, idx) => (
                <div key={sec.title} className="border border-slate-200 rounded-lg overflow-hidden">
                  <button onClick={() => setOpenSec(openSec === idx ? -1 : idx)} className="w-full text-left px-4 py-2.5 bg-slate-50 hover:bg-slate-100 flex justify-between items-center text-sm font-semibold text-[#0f294a]">
                    <span>{cleanLabel(sec.title)}</span><span className="text-xs text-slate-500">{openSec === idx ? 'Hide' : 'Read'}</span>
                  </button>
                  {openSec === idx && <div className="p-4 text-xs text-slate-700 whitespace-pre-wrap leading-relaxed">{cleanLabel(sec.body)}</div>}
                </div>
              ))}
            </div>
          </section>
        )}

        {tab === 'reproducibility' && (
          <section className="space-y-5">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-2 text-sm text-slate-700">
              <h2 className="text-lg font-bold text-[#0f294a]">Author Contributions</h2>
              <p><strong>Author: Wilfred</strong> — Sole author responsible for research design, primary research question formulation, econometric specification, microdata verification, manuscript preparation, and interactive platform publication.</p>
              <p className="text-xs text-slate-500">License: MIT (<code>Copyright (c) 2026 Wilfred</code>) · Citation metadata available in <code>CITATION.cff</code> (Zenodo-ready).</p>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3 text-sm text-slate-700">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-semibold text-[#0f294a]">Independent Verification &amp; Lean $0 Stack</h3>
                <span className="px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-xs font-semibold">scripts/verify_independent.py · |diff| = 3.74e-7</span>
              </div>
              <pre className="bg-slate-900 text-slate-100 rounded-lg p-3 text-xs overflow-x-auto">{`git clone ${REPO_URL}.git
cd education-economics-research
make all          # v3 SDR + verify + figures + test + manuscript
cd web-react && npm install && npm run build`}</pre>
              <div className="flex flex-wrap gap-2 text-xs">
                <a href={`${REPO_URL}/actions`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">CI Actions</a>
                <a href={`${REPO_URL}/blob/main/CITATION.cff`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">CITATION.cff</a>
                <a href={`${REPO_URL}/blob/main/CHANGELOG.md`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">CHANGELOG.md</a>
                <a href={`${REPO_URL}/blob/main/docs/pre_analysis_plan.md`} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-slate-100 hover:bg-slate-200 font-medium">Pre-Analysis Plan</a>
              </div>
            </div>
          </section>
        )}

        {tab === 'lab' && (
          <section className="space-y-4">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h2 className="text-lg font-bold text-[#0f294a] mb-1">Econometrics Learning Lab (v3.0)</h2>
              <p className="text-xs text-slate-600">Test your understanding of SDR replicate weights, Halvorsen-Palmquist transforms, BH-FDR multiplicity control, and observational vs. causal limits.</p>
            </div>
            {QUIZ.map((q, idx) => {
              const chosen = answers[q.id]
              return (
                <div key={q.id} className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm space-y-2">
                  <p className="text-sm font-semibold text-[#0f294a]">{idx + 1}. {q.prompt}</p>
                  <div className="grid sm:grid-cols-2 gap-2">
                    {q.options.map((opt, oi) => (
                      <button key={opt} onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: oi }))} className={`text-left text-xs px-3 py-2 rounded-md border transition ${chosen === oi ? (oi === q.correct ? 'border-teal-600 bg-teal-50 font-semibold' : 'border-rose-500 bg-rose-50') : 'border-slate-200 hover:bg-slate-50'}`}>
                        {opt}
                      </button>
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
      </main>

      <footer className="border-t border-slate-200 bg-white mt-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 text-xs text-slate-500 flex flex-wrap justify-between gap-2">
          <span>© 2026 Wilfred · v3.0.0 · 2024 ACS 1-Year PUMS (80 SDR Replicates) &amp; 6 New England States · Observational Research</span>
          <a href={REPO_URL} target="_blank" rel="noreferrer" className="text-[#0f766e] hover:underline">Wilfred1x/education-economics-research</a>
        </div>
      </footer>
    </div>
  )
}
