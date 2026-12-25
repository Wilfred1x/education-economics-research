import { useMemo, useState } from 'react'
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend, CartesianGrid } from 'recharts'
import { BookOpen, CheckCircle2, Database, Download, ExternalLink, FileText, GraduationCap, HelpCircle, LineChart as LineChartIcon, MapPin, Search, Sigma, Sparkles, XCircle } from 'lucide-react'
import platformData from './data/platform_data.json'
import { downloadCsv, fmtNum, fmtP, fmtPct, fmtUsd } from './utils'

type Tab = 'overview' | 'earnings' | 'geography' | 'trends' | 'econometrics' | 'methodology' | 'literature' | 'paper' | 'reproducibility' | 'lab'

const NAV_ITEMS: { id: Tab; label: string; icon: typeof BookOpen }[] = [
  { id: 'overview', label: 'Overview', icon: Sparkles },
  { id: 'earnings', label: 'Education & Earnings', icon: GraduationCap },
  { id: 'geography', label: 'Geography', icon: MapPin },
  { id: 'trends', label: 'Historical Trends', icon: LineChartIcon },
  { id: 'econometrics', label: 'Econometrics', icon: Sigma },
  { id: 'methodology', label: 'Methodology', icon: Database },
  { id: 'literature', label: 'Literature', icon: BookOpen },
  { id: 'paper', label: 'Research Paper', icon: FileText },
  { id: 'reproducibility', label: 'Reproducibility', icon: CheckCircle2 },
  { id: 'lab', label: 'Learning Lab', icon: HelpCircle },
]

const QUIZ = [
  { id: 'q1', prompt: 'In M3 (WLS log-earnings), Associate Degree vs. HS is β = 0.1629. What is the exact % difference?', options: ['16.29%', '17.69%', '22.94%', '1.63%'], correct: 1, exp: 'Exact % effect = (exp(0.1629) − 1) × 100 = +17.69%. Using 100·β understates larger coefficients.' },
  { id: 'q2', prompt: 'Why pair WLS (PWGTP) with HC3 robust standard errors?', options: ['To prove education causes higher wages', 'To represent the MA population and handle heteroskedasticity (BP LM = 721.9)', 'To remove the 2020 ACS gap', 'To replace weights with unweighted averages'], correct: 1, exp: 'PWGTP aligns to 2.89M MA workers; HC3 protects SEs and p-values against strong heteroskedasticity.' },
  { id: 'q3', prompt: 'How do M2 (AIC = 76,837.1) and M3 (AIC = 65,904.7) compare on the same N = 28,508 sample?', options: ['M2 fits better (higher AIC)', 'M3 fits substantially better (ΔAIC ≈ −10,932)', 'AIC cannot compare them', 'M3 has fewer parameters'], correct: 1, exp: 'Lower AIC means better fit-vs-complexity. M3 cuts AIC by 10,932.4 and lifts R² from 0.1606 to 0.4285.' },
  { id: 'q4', prompt: 'What is the causal status of M3’s +17.69% Associate Degree premium?', options: ['Proven causal effect', 'Observational conditional association (selection/ability remain)', 'Identical for every MA graduate', 'Matches Card (1999) IV estimate'], correct: 1, exp: 'Cross-sectional ACS PUMS data are observational; OLS/WLS reflects conditional associations, not causation.' },
]

const TIER_COLORS: Record<string, string> = {
  'Less than High School': '#64748b',
  'High School / GED': '#94a3b8',
  'Some College, No Degree': '#0ea5e9',
  'Associate Degree': '#0f766e',
  "Bachelor's Degree": '#2563eb',
  'Graduate / Professional': '#0f294a',
}

export default function App() {
  const [tab, setTab] = useState<Tab>('overview')
  const [pumaSearch, setPumaSearch] = useState('')
  const [pumaRegion, setPumaRegion] = useState('All')
  const [pumaSort, setPumaSort] = useState<'median_earnings' | 'ba_plus_share_pct' | 'aa_share_pct' | 'puma_name'>('median_earnings')
  const [pumaAsc, setPumaAsc] = useState(false)
  const [modelId, setModelId] = useState('M3')
  const [dictSearch, setDictSearch] = useState('')
  const [openSec, setOpenSec] = useState(0)
  const [answers, setAnswers] = useState<Record<string, number>>({})

  const regionsList = useMemo(() => ['All', ...Array.from(new Set(platformData.pumas.map((p) => p.ma_region))).sort()], [])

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

  const trendsByYear = useMemo(() => {
    const m = new Map<number, Record<string, number | string | null>>()
    for (const r of platformData.trends) {
      if (!m.has(r.year)) m.set(r.year, { year: String(r.year) })
      m.get(r.year)![r.edu_tier] = r.ftfy_median_real2024
    }
    return Array.from(m.entries()).sort((a, b) => a[0] - b[0]).map(([, v]) => v)
  }, [])

  const fredRecent = useMemo(() => platformData.fred_annual.filter((r) => r.year >= 2018 && r.year <= 2025), [])
  const selectedModel = platformData.model_details[modelId as keyof typeof platformData.model_details]
  const maxVif = useMemo(() => {
    const f = platformData.diagnostics.vif_table.filter((v) => !v.term.includes('pot_exp'))
    return f.reduce((mx, v) => (v.vif > mx.vif ? v : mx), f[0] ?? { term: '—', vif: 0 })
  }, [])
  const filteredDict = useMemo(() => {
    const q = dictSearch.trim().toLowerCase()
    return !q ? platformData.data_dictionary : platformData.data_dictionary.filter((r) => r.variable.toLowerCase().includes(q) || r.source.toLowerCase().includes(q) || r.description.toLowerCase().includes(q))
  }, [dictSearch])
  const score = useMemo(() => QUIZ.reduce((acc, q) => ({ answered: acc.answered + (answers[q.id] !== undefined ? 1 : 0), correct: acc.correct + (answers[q.id] === q.correct ? 1 : 0) }), { answered: 0, correct: 0 }), [answers])

  const toggleSort = (col: typeof pumaSort) => {
    if (pumaSort === col) setPumaAsc(!pumaAsc)
    else { setPumaSort(col); setPumaAsc(col === 'puma_name') }
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="bg-[#0f294a] text-white border-b-4 border-[#0f766e]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-5 flex flex-col md:flex-row md:items-end md:justify-between gap-3">
          <div>
            <p className="text-xs uppercase tracking-widest text-teal-300 font-semibold">Applied Economics Research Platform · $0 Static Build · v2.1</p>
            <h1 className="text-2xl md:text-3xl font-bold mt-1">Educational Attainment, Earnings, and Economic Mobility in Massachusetts</h1>
            <p className="text-sm text-slate-300 mt-1">ACS 1-Year PUMS (2019, 2021–2024; N = 364,507) · BLS CPS · College Scorecard · MA EOLWD QCEW · FRED</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <a href={platformData.links.drive_pdf} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-teal-600 hover:bg-teal-500 text-white text-xs font-medium"><FileText className="w-3.5 h-3.5" /> Read Paper (PDF)</a>
            <a href={platformData.links.repo} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-white/10 hover:bg-white/20 text-white text-xs font-medium"><ExternalLink className="w-3.5 h-3.5" /> GitHub Repo</a>
          </div>
        </div>
      </header>

      <nav className="bg-white border-b border-slate-200 sticky top-0 z-20 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex gap-1 overflow-x-auto py-2">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
            <button key={id} onClick={() => setTab(id)} className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-md text-xs sm:text-sm font-medium whitespace-nowrap ${tab === id ? 'bg-[#0f294a] text-white' : 'text-slate-600 hover:bg-slate-100'}`}>
              <Icon className="w-3.5 h-3.5 shrink-0" />{label}
            </button>
          ))}
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[['48.3%', 'MA Adults 25+ with BA+', '5.08M adults weighted'], [fmtUsd(69037), 'AA FTFY Median (2024)', '+19.3% vs. HS / GED'], ['+17.69%', 'M3 Conditional AA vs. HS', 'WLS · HC3 SE · p < 0.0001'], ['2.9×', 'Top vs. Bottom PUMA Gap', 'Needham ($139.8k) vs. Mattapan ($48.2k)']].map(([v, l, s]) => (
            <div key={l} className="bg-white rounded-lg border border-slate-200 p-4 shadow-sm">
              <div className="text-2xl font-bold text-[#0f294a]">{v}</div>
              <div className="text-xs font-semibold text-slate-700 uppercase tracking-wide mt-1">{l}</div>
              <div className="text-xs text-slate-500 mt-0.5">{s}</div>
            </div>
          ))}
        </div>

        {tab === 'overview' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <h2 className="text-xl font-bold text-[#0f294a]">Research Objectives & Verified Scope</h2>
              <p className="text-sm text-slate-700 leading-relaxed mt-2">Observational empirical study of educational attainment, labor-market earnings, and economic mobility in Massachusetts. All numbers come directly from SHA-256 verified public federal and state microdata — zero fabricated stats, zero causal overclaims.</p>
              <div className="grid md:grid-cols-3 gap-4 mt-4">
                {[['Degree Premiums', 'Unconditional and conditional gaps across six attainment tiers, highlighting Associate Degree vs. HS and Some College.'], ['Geographic Stratification', 'All 54 MA PUMAs, 6 regions, and 14 QCEW counties separating resident income from workplace wages.'], ['Reproducibility', 'SHA-256 manifests, 12/12 automated pipeline checks, strict CI (ruff + pytest), and an interactive Learning Lab.']].map(([t, b]) => (
                  <div key={t} className="rounded bg-slate-50 border border-slate-200 p-4"><h3 className="text-sm font-bold text-[#0f294a]">{t}</h3><p className="text-xs text-slate-600 mt-1">{b}</p></div>
                ))}
              </div>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <h2 className="text-lg font-bold text-[#0f294a] mb-3">Massachusetts Postsecondary Sectors (College Scorecard)</h2>
              <table className="w-full text-sm text-left">
                <thead className="bg-[#0f294a] text-white text-xs"><tr><th className="p-2">Sector</th><th className="p-2 text-right">n</th><th className="p-2 text-right">10-Yr Median Earnings</th><th className="p-2 text-right">150% Completion</th><th className="p-2 text-right">Pell Share</th></tr></thead>
                <tbody>{platformData.scorecard_sectors.map((s) => (
                  <tr key={s.sector_group} className="border-b border-slate-200"><td className="p-2 font-medium">{s.sector_group}</td><td className="p-2 text-right">{s.n_institutions}</td><td className="p-2 text-right">{fmtUsd(s.median_of_10yr_earnings)}</td><td className="p-2 text-right">{s.median_completion_pct !== null ? `${s.median_completion_pct}%` : '—'}</td><td className="p-2 text-right">{s.median_pell_pct !== null ? `${s.median_pell_pct}%` : '—'}</td></tr>
                ))}</tbody>
              </table>
            </section>
          </div>
        )}

        {tab === 'earnings' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                <div><h2 className="text-lg font-bold text-[#0f294a]">2024 FTFY Median Annual Earnings: MA vs. U.S. BLS</h2><p className="text-xs text-slate-500">Full-time, full-year workers (35+ hrs/wk, 50–52 wks/yr), 2024 USD. Unweighted FTFY N = 22,821.</p></div>
                <button onClick={() => downloadCsv('education_earnings_2024_ma_vs_us.csv', platformData.ma_vs_us)} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#0f766e] hover:bg-teal-800 text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> Download CSV</button>
              </div>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={platformData.ma_vs_us}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="edu_tier" tick={{ fontSize: 11 }} />
                    <YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} />
                    <Tooltip formatter={(v: number) => fmtUsd(v)} />
                    <Legend />
                    <Bar dataKey="ftfy_median" name="MA FTFY Median (ACS 2024)" fill="#0f294a" />
                    <Bar dataKey="us_bls_annualized_2024" name="U.S. Annualized (BLS 2024)" fill="#0f766e" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
            <section className="bg-teal-50 border border-teal-200 rounded-lg p-5">
              <h3 className="text-sm font-bold text-[#0f294a]">U.S. BLS Advanced Degree Benchmark Breakdown (2024)</h3>
              <p className="text-xs text-slate-700 mt-1">Combined CPS Table 37b benchmark: <strong>$1,901/wk ($98,852/yr)</strong>. Sub-tiers in BLS <em>Education Pays</em> (2024):</p>
              <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-3">
                {platformData.bls_advanced_subtiers.map((i) => (
                  <div key={i.tier} className="bg-white rounded border border-teal-200 p-3"><div className="text-xs text-slate-500">{i.tier}</div><div className="text-lg font-bold text-[#0f294a] mt-1">${i.weekly.toLocaleString()}/wk</div><div className="text-xs text-teal-800">{fmtUsd(i.annualized)}/yr · {i.note}</div></div>
                ))}
              </div>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <h3 className="text-base font-bold text-[#0f294a] mb-3">Earnings Distribution & Hypothesis Tests</h3>
              <table className="w-full text-xs sm:text-sm text-left mb-6">
                <thead className="bg-[#0f294a] text-white text-xs"><tr><th className="p-2">Education Tier</th><th className="p-2 text-right">Prime Median</th><th className="p-2 text-right">FTFY Median</th><th className="p-2 text-right">vs. HS</th><th className="p-2 text-right">U.S. BLS</th><th className="p-2 text-right">MA vs. U.S.</th></tr></thead>
                <tbody>{platformData.ma_vs_us.map((r) => (
                  <tr key={r.edu_tier} className="border-b border-slate-200"><td className="p-2 font-medium">{r.edu_tier}</td><td className="p-2 text-right">{fmtUsd(r.prime_median)}</td><td className="p-2 text-right font-semibold text-[#0f294a]">{fmtUsd(r.ftfy_median)}</td><td className="p-2 text-right">{fmtPct(r.premium_vs_hs_ftfy_pct, 1, true)}</td><td className="p-2 text-right">{fmtUsd(r.us_bls_annualized_2024)}</td><td className="p-2 text-right text-[#0f766e] font-medium">{fmtPct(r.ma_vs_us_ftfy_pct_diff, 1, true)}</td></tr>
                ))}</tbody>
              </table>
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-100 text-slate-700"><tr><th className="p-2">Welch Comparison</th><th className="p-2 text-right">Mean Diff</th><th className="p-2 text-right">Log Diff (≈%)</th><th className="p-2 text-right">t (log)</th><th className="p-2 text-right">p-value</th></tr></thead>
                <tbody>{platformData.hypothesis_tests.map((t) => (
                  <tr key={t.comparison} className="border-b border-slate-200"><td className="p-2 font-medium">{t.comparison}</td><td className="p-2 text-right">{fmtUsd(t.mean_diff_usd)}</td><td className="p-2 text-right">{fmtPct(t.approx_pct_diff, 2, true)}</td><td className="p-2 text-right">{fmtNum(t.welch_t_log, 2)}</td><td className="p-2 text-right font-mono">{fmtP(t.p_value_log)}</td></tr>
                ))}</tbody>
              </table>
            </section>
          </div>
        )}

        {tab === 'geography' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <h2 className="text-lg font-bold text-[#0f294a] mb-2">Massachusetts Regions — Median Prime-Age Earnings (2024)</h2>
              <p className="text-xs text-slate-600 mb-3"><strong>Suffolk Commuter Inflow Note:</strong> ACS PUMS measures resident income (Suffolk/Boston Metro median: $71,068), while QCEW measures employer workplace pay (Suffolk County average: $131,280 across 713,809 jobs) — the gap reflects daily inflows of high-wage commuters.</p>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={platformData.regions} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" tickFormatter={(v) => `$${Math.round(v / 1000)}k`} />
                    <YAxis type="category" dataKey="ma_region" width={200} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v: number) => fmtUsd(v)} />
                    <Bar dataKey="median_earnings" name="Median Earnings (2024 USD)" fill="#0f766e" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                <div><h3 className="text-lg font-bold text-[#0f294a]">All 54 Massachusetts PUMAs (2024 ACS)</h3><p className="text-xs text-slate-500">Showing {filteredPumas.length} of {platformData.pumas.length}. Click headers to sort.</p></div>
                <button onClick={() => downloadCsv('ma_puma_analysis_2024.csv', filteredPumas)} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#0f766e] hover:bg-teal-800 text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> Download CSV</button>
              </div>
              <div className="flex flex-col sm:flex-row gap-3 mb-3">
                <div className="relative flex-1"><Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" /><input value={pumaSearch} onChange={(e) => setPumaSearch(e.target.value)} placeholder="Search PUMA name, code, or region…" className="w-full pl-9 pr-3 py-1.5 border border-slate-300 rounded text-sm" /></div>
                <select value={pumaRegion} onChange={(e) => setPumaRegion(e.target.value)} className="border border-slate-300 rounded px-3 py-1.5 text-sm bg-white">{regionsList.map((r) => <option key={r} value={r}>{r}</option>)}</select>
              </div>
              <div className="overflow-x-auto max-h-96 overflow-y-auto border border-slate-200 rounded">
                <table className="w-full text-xs sm:text-sm text-left">
                  <thead className="bg-[#0f294a] text-white text-xs sticky top-0"><tr><th className="p-2 cursor-pointer" onClick={() => toggleSort('puma_name')}>PUMA</th><th className="p-2">Region</th><th className="p-2 text-right cursor-pointer" onClick={() => toggleSort('ba_plus_share_pct')}>BA+ %</th><th className="p-2 text-right cursor-pointer" onClick={() => toggleSort('aa_share_pct')}>AA %</th><th className="p-2 text-right cursor-pointer" onClick={() => toggleSort('median_earnings')}>Median</th></tr></thead>
                  <tbody>{filteredPumas.map((p) => (
                    <tr key={p.puma_code} className="border-b border-slate-200 hover:bg-slate-50"><td className="p-2 font-medium">{p.puma_name}</td><td className="p-2 text-slate-600">{p.ma_region}</td><td className="p-2 text-right">{fmtPct(p.ba_plus_share_pct, 1)}</td><td className="p-2 text-right">{fmtPct(p.aa_share_pct, 1)}</td><td className="p-2 text-right font-semibold text-[#0f294a]">{fmtUsd(p.median_earnings)}</td></tr>
                  ))}</tbody>
                </table>
              </div>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                <h3 className="text-lg font-bold text-[#0f294a]">All 14 MA QCEW Counties (2024 Workplace Basis)</h3>
                <button onClick={() => downloadCsv('ma_qcew_counties_2024.csv', platformData.qcew_counties)} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#0f766e] hover:bg-teal-800 text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> Download CSV</button>
              </div>
              <table className="w-full text-xs sm:text-sm text-left">
                <thead className="bg-[#0f294a] text-white text-xs"><tr><th className="p-2">County</th><th className="p-2 text-right">Estabs</th><th className="p-2 text-right">Employment</th><th className="p-2 text-right">Avg Weekly</th><th className="p-2 text-right">Avg Annual</th><th className="p-2 text-right">YoY %</th></tr></thead>
                <tbody>{platformData.qcew_counties.map((c) => (
                  <tr key={c.area_fips} className="border-b border-slate-200"><td className="p-2 font-medium">{c.county}</td><td className="p-2 text-right">{c.estabs.toLocaleString()}</td><td className="p-2 text-right">{c.employment.toLocaleString()}</td><td className="p-2 text-right">{fmtUsd(c.avg_weekly_wage)}</td><td className="p-2 text-right font-semibold text-[#0f294a]">{fmtUsd(c.avg_annual_pay)}</td><td className="p-2 text-right text-[#0f766e]">{fmtPct(c.oty_pay_pct, 1, true)}</td></tr>
                ))}</tbody>
              </table>
            </section>
          </div>
        )}

        {tab === 'trends' && (
          <div className="space-y-6">
            <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 text-xs text-amber-900"><strong>2020 ACS Omitted:</strong> No standard 2020 ACS 1-Year PUMS file was released due to COVID-19 disruptions. Trends cover <strong>2019, 2021, 2022, 2023, and 2024</strong> in constant 2024 USD.</div>
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                <h2 className="text-lg font-bold text-[#0f294a]">Real FTFY Median Earnings by Tier (2019, 2021–2024)</h2>
                <button onClick={() => downloadCsv('education_trends_2019_2024.csv', platformData.trends)} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#0f766e] hover:bg-teal-800 text-white text-xs font-medium"><Download className="w-3.5 h-3.5" /> Download CSV</button>
              </div>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={trendsByYear}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="year" /><YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} /><Tooltip formatter={(v: number) => fmtUsd(v)} /><Legend />
                    {Object.entries(TIER_COLORS).map(([t, c]) => <Line key={t} type="monotone" dataKey={t} stroke={c} strokeWidth={2} dot={{ r: 3 }} />)}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <h3 className="text-lg font-bold text-[#0f294a] mb-3">FRED Unemployment Rate: MA (MAUR) vs. U.S. (UNRATE), 2018–2025</h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={fredRecent}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="year" /><YAxis tickFormatter={(v) => `${v}%`} /><Tooltip formatter={(v: number) => `${v.toFixed(2)}%`} /><Legend />
                    <Line type="monotone" dataKey="MAUR" name="Massachusetts" stroke="#0f294a" strokeWidth={2.5} dot={{ r: 3 }} />
                    <Line type="monotone" dataKey="UNRATE" name="United States" stroke="#0f766e" strokeWidth={2.5} dot={{ r: 3 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </section>
          </div>
        )}

        {tab === 'econometrics' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <h2 className="text-lg font-bold text-[#0f294a] mb-2">Model Comparison M1–M6 (WLS + HC3 SEs)</h2>
              <table className="w-full text-xs sm:text-sm text-left">
                <thead className="bg-[#0f294a] text-white text-xs"><tr><th className="p-2">ID</th><th className="p-2">Specification</th><th className="p-2 text-right">N</th><th className="p-2 text-right">R²</th><th className="p-2 text-right">AIC</th><th className="p-2 text-right">RMSE</th></tr></thead>
                <tbody>{platformData.models.map((m) => (
                  <tr key={m.id} onClick={() => setModelId(m.id)} className={`border-b border-slate-200 cursor-pointer ${modelId === m.id ? 'bg-teal-50' : 'hover:bg-slate-50'}`}><td className="p-2 font-bold text-[#0f294a]">{m.id}</td><td className="p-2 font-medium">{m.label}</td><td className="p-2 text-right">{m.n_obs.toLocaleString()}</td><td className="p-2 text-right">{m.r2.toFixed(4)}</td><td className="p-2 text-right">{m.aic.toLocaleString()}</td><td className="p-2 text-right">{m.rmse.toFixed(4)}</td></tr>
                ))}</tbody>
              </table>
            </section>
            <section className="grid md:grid-cols-4 gap-4">
              {[['Breusch–Pagan LM', String(platformData.diagnostics.breusch_pagan_lm), `p = ${platformData.diagnostics.breusch_pagan_p.toExponential(2)}`], ['Jarque–Bera', platformData.diagnostics.jarque_bera_stat.toLocaleString(), `p = ${platformData.diagnostics.jarque_bera_p}`], ['Residual SD (M3)', String(platformData.diagnostics.resid_sd), `N = ${platformData.diagnostics.n_obs.toLocaleString()}`], ['Max Non-Poly VIF', String(maxVif.vif), maxVif.term]].map(([l, v, s]) => (
                <div key={l} className="bg-white rounded-lg border border-slate-200 p-4"><div className="text-xs text-slate-500 uppercase">{l}</div><div className="text-xl font-bold text-[#0f294a] mt-1">{v}</div><div className="text-xs text-slate-500 truncate">{s}</div></div>
              ))}
            </section>
            {selectedModel && (
              <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <div><h3 className="text-base font-bold text-[#0f294a]">{selectedModel.id}: {selectedModel.label}</h3><p className="text-xs font-mono text-slate-500 break-all">{selectedModel.formula}</p></div>
                  <select value={modelId} onChange={(e) => setModelId(e.target.value)} className="border border-slate-300 rounded px-2 py-1 text-sm bg-white">{platformData.models.map((m) => <option key={m.id} value={m.id}>{m.id}</option>)}</select>
                </div>
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-100 text-slate-700"><tr><th className="p-2">Term</th><th className="p-2 text-right">β</th><th className="p-2 text-right">HC3 SE</th><th className="p-2 text-right">t</th><th className="p-2 text-right">p</th><th className="p-2 text-right">Exact %</th></tr></thead>
                  <tbody>{selectedModel.coefficients.map((c) => (
                    <tr key={c.term} className="border-b border-slate-100"><td className="p-2 font-mono">{c.term}</td><td className="p-2 text-right">{fmtNum(c.coef, 4)}</td><td className="p-2 text-right">{fmtNum(c.se, 4)}</td><td className="p-2 text-right">{fmtNum(c.t, 2)}</td><td className="p-2 text-right font-mono">{fmtP(c.p)}</td><td className="p-2 text-right font-semibold text-[#0f766e]">{c.pct_effect_exact !== null ? fmtPct(c.pct_effect_exact, 2, true) : '—'}</td></tr>
                  ))}</tbody>
                </table>
              </section>
            )}
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <h3 className="text-base font-bold text-[#0f294a] mb-3">Robustness Checks (vs. High School / GED)</h3>
              <table className="w-full text-xs sm:text-sm text-left">
                <thead className="bg-[#0f294a] text-white text-xs"><tr><th className="p-2">Specification</th><th className="p-2 text-right">N</th><th className="p-2 text-right">R²</th><th className="p-2 text-right">AA %</th><th className="p-2 text-right">BA %</th><th className="p-2 text-right">Grad %</th></tr></thead>
                <tbody>{platformData.robustness.map((r) => (
                  <tr key={r.specification} className="border-b border-slate-200"><td className="p-2 font-medium">{r.specification}</td><td className="p-2 text-right">{r.n_obs.toLocaleString()}</td><td className="p-2 text-right">{r.r2.toFixed(4)}</td><td className="p-2 text-right text-[#0f766e] font-semibold">{fmtPct(r.associate_pct, 2, true)}</td><td className="p-2 text-right">{fmtPct(r.bachelor_pct, 2, true)}</td><td className="p-2 text-right">{fmtPct(r.grad_pct, 2, true)}</td></tr>
                ))}</tbody>
              </table>
            </section>
          </div>
        )}

        {tab === 'methodology' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6 space-y-3">
              <h2 className="text-xl font-bold text-[#0f294a]">Methodology, Formulas & Limitations</h2>
              <p className="font-mono text-xs bg-slate-50 border border-slate-200 rounded p-3">ln(WAGP_real2024)ᵢ = α + Σ βₖ·Eduₖᵢ + γ₁·Expᵢ + γ₂·Expᵢ² + δ·ln(WKHPᵢ) + Xᵢ′θ + μᵣ(ᵢ) + εᵢ</p>
              <ul className="text-xs text-slate-700 list-disc pl-5 space-y-1">
                <li><strong>Sample:</strong> Ages 25–64, positive wages (<code>WAGP &gt; 0</code>). FTFY: <code>WKHP ≥ 35</code>, <code>WKWN ≥ 50</code>.</li>
                <li><strong>Weights & SEs:</strong> WLS using <code>PWGTP</code>; HC3 heteroskedasticity-consistent SEs. Exact % = <code>(exp(β) − 1) × 100</code>.</li>
                <li><strong>Limits:</strong> Observational associations only — unobserved ability, major, and selection remain. 2020 ACS 1-Year omitted.</li>
              </ul>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                <h3 className="text-lg font-bold text-[#0f294a]">Searchable Variable Dictionary</h3>
                <input value={dictSearch} onChange={(e) => setDictSearch(e.target.value)} placeholder="Filter variables…" className="border border-slate-300 rounded px-3 py-1.5 text-sm w-64" />
              </div>
              <table className="w-full text-xs sm:text-sm text-left">
                <thead className="bg-[#0f294a] text-white text-xs"><tr><th className="p-2">Variable</th><th className="p-2">Source</th><th className="p-2">Type</th><th className="p-2">Description</th></tr></thead>
                <tbody>{filteredDict.map((r) => (
                  <tr key={r.variable} className="border-b border-slate-200"><td className="p-2 font-mono font-semibold text-[#0f294a]">{r.variable}</td><td className="p-2 text-slate-600">{r.source}</td><td className="p-2 text-slate-600">{r.type}</td><td className="p-2">{r.description}</td></tr>
                ))}</tbody>
              </table>
            </section>
          </div>
        )}

        {tab === 'literature' && (
          <section className="bg-white rounded-lg border border-slate-200 p-6">
            <h2 className="text-xl font-bold text-[#0f294a] mb-3">Literature & Bibliography ({platformData.references.length} Verified Citations)</h2>
            <div className="divide-y divide-slate-200">
              {platformData.references.map((ref) => (
                <div key={ref.id} className="py-3 flex flex-col sm:flex-row sm:justify-between gap-2">
                  <div>
                    <div className="text-sm font-semibold text-[#0f294a]">{ref.title}</div>
                    <div className="text-xs text-slate-700">{ref.author} ({ref.year}). <em>{ref.venue}</em>{ref.volume ? `, ${ref.volume}` : ''}{ref.pages ? `, pp. ${ref.pages}` : ''}.</div>
                    {ref.doi && <div className="text-xs text-slate-500 font-mono">DOI: {ref.doi}</div>}
                  </div>
                  {ref.url && <a href={ref.url} target="_blank" rel="noreferrer" className="text-xs text-[#0f766e] hover:underline shrink-0">Source ↗</a>}
                </div>
              ))}
            </div>
          </section>
        )}

        {tab === 'paper' && (
          <div className="space-y-4">
            <section className="bg-white rounded-lg border border-slate-200 p-6 flex flex-wrap items-center justify-between gap-3">
              <div><h2 className="text-xl font-bold text-[#0f294a]">Full Research Manuscript (v2.1)</h2><p className="text-xs text-slate-600">Loaded from <code>paper/manuscript.md</code>.</p></div>
              <div className="flex flex-wrap gap-2">
                <a href={platformData.links.drive_pdf} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded bg-[#0f294a] text-white text-xs font-medium">PDF (Drive v2.1)</a>
                <a href={platformData.links.manuscript_md} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded border border-slate-300 text-xs">manuscript.md</a>
                <a href={platformData.links.references_bib} target="_blank" rel="noreferrer" className="px-3 py-1.5 rounded border border-slate-300 text-xs">references.bib</a>
              </div>
            </section>
            {platformData.manuscript_sections.map((sec, idx) => (
              <div key={sec.title} className="bg-white rounded-lg border border-slate-200">
                <button onClick={() => setOpenSec(openSec === idx ? -1 : idx)} className="w-full px-5 py-3 text-left flex justify-between hover:bg-slate-50"><span className="text-sm font-bold text-[#0f294a]">{sec.title}</span><span className="text-xs text-slate-500">{openSec === idx ? 'Hide' : 'Read'}</span></button>
                {openSec === idx && <pre className="px-5 pb-4 pt-2 border-t border-slate-100 whitespace-pre-wrap font-sans text-sm text-slate-700 leading-relaxed">{sec.body}</pre>}
              </div>
            ))}
          </div>
        )}

        {tab === 'reproducibility' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <h2 className="text-xl font-bold text-[#0f294a]">Lean $0 Reproducibility Stack</h2>
              <pre className="bg-slate-900 text-slate-100 rounded p-4 text-xs overflow-x-auto mt-3">{`git clone ${platformData.links.repo}.git\ncd education-economics-research\nuv sync --dev && uv run ruff check scripts tests && uv run pytest\ncd web-react && npm install && npm run build`}</pre>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
              <h3 className="text-base font-bold text-[#0f294a] mb-3">Validation Checks ({platformData.validation.passed}/{platformData.validation.total_checks} PASS)</h3>
              <table className="w-full text-xs text-left">
                <thead className="bg-[#0f294a] text-white"><tr><th className="p-2">ID</th><th className="p-2">Check</th><th className="p-2">Status</th><th className="p-2">Detail</th></tr></thead>
                <tbody>{platformData.validation.results.map((r) => (
                  <tr key={r.test_id} className="border-b border-slate-200"><td className="p-2 font-mono">{r.test_id}</td><td className="p-2 font-medium">{r.check}</td><td className="p-2"><span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold">{r.status}</span></td><td className="p-2 font-mono text-slate-600">{r.detail}</td></tr>
                ))}</tbody>
              </table>
            </section>
          </div>
        )}

        {tab === 'lab' && (
          <div className="space-y-6">
            <section className="bg-white rounded-lg border border-slate-200 p-6">
              <h2 className="text-xl font-bold text-[#0f294a]">Econometrics Learning Lab</h2>
              <div className="grid md:grid-cols-2 gap-4 mt-4">
                {[['Exact Log-Linear %', '(exp(0.1629) − 1) × 100 = +17.69%', 'Naive 100·β gives 16.29% (understates by 1.4 pp).'], ['WLS vs. OLS', 'Unweighted +21.23% vs. WLS +17.69%', 'PWGTP weighting represents the 2.89M MA prime-age workforce.'], ['HC3 Robust SEs', 'Breusch–Pagan LM = 721.9 (p < 0.0001)', 'Protects inference against strong heteroskedasticity.'], ['AIC Comparison', 'ΔAIC(M3 − M2) = −10,932.4', 'Demographics, hours & region sharply improve fit balance.']].map(([t, f, b]) => (
                  <div key={t} className="bg-slate-50 border border-slate-200 rounded p-4"><h3 className="text-sm font-bold text-[#0f294a]">{t}</h3><div className="font-mono text-xs text-[#0f766e] mt-1">{f}</div><p className="text-xs text-slate-700 mt-1">{b}</p></div>
                ))}
              </div>
            </section>
            <section className="bg-white rounded-lg border border-slate-200 p-6 space-y-4">
              <div className="flex justify-between items-center"><h3 className="text-lg font-bold text-[#0f294a]">Interactive Self-Check Quiz</h3><span className="text-xs font-semibold px-3 py-1 rounded-full bg-slate-100">Score: {score.correct}/{QUIZ.length}</span></div>
              {QUIZ.map((q, qi) => {
                const picked = answers[q.id]
                const done = picked !== undefined
                const ok = picked === q.correct
                return (
                  <div key={q.id} className="border border-slate-200 rounded p-4 space-y-2">
                    <div className="text-sm font-semibold text-[#0f294a]">{qi + 1}. {q.prompt}</div>
                    <div className="grid sm:grid-cols-2 gap-2">
                      {q.options.map((opt, oi) => (
                        <button key={opt} onClick={() => setAnswers((p) => ({ ...p, [q.id]: oi }))} className={`text-left text-xs p-2.5 rounded border ${done ? (oi === q.correct ? 'border-emerald-500 bg-emerald-50 font-semibold' : oi === picked ? 'border-rose-400 bg-rose-50' : 'border-slate-200 text-slate-400') : 'border-slate-200 hover:bg-slate-50'}`}>{opt}</button>
                      ))}
                    </div>
                    {done && <div className={`flex items-start gap-2 text-xs p-2.5 rounded ${ok ? 'bg-emerald-50 text-emerald-900' : 'bg-amber-50 text-amber-900'}`}>{ok ? <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-600" /> : <XCircle className="w-4 h-4 shrink-0 text-rose-600" />}<span><strong>{ok ? 'Correct.' : 'Not quite.'}</strong> {q.exp}</span></div>}
                  </div>
                )
              })}
            </section>
          </div>
        )}

        <footer className="text-xs text-slate-500 border-t border-slate-200 pt-4 flex flex-col sm:flex-row sm:justify-between gap-2">
          <span>Observational associations only — not causal estimates. SHA-256 verified public U.S. Census, BLS, College Scorecard, FRED, and MA EOLWD QCEW data.</span>
          <a href={platformData.links.repo} target="_blank" rel="noreferrer" className="text-[#0f766e] hover:underline">Wilfred1x/education-economics-research</a>
        </footer>
      </main>
    </div>
  )
}
