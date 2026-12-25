import { useMemo, useState } from 'react'
import { Download } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { SPEC_META } from '../constants'
import { Callout, Collapsible, ForestPlot, type ForestRow, TermTip } from '../components/ui'
import { downloadCsv, fmtInt, fmtPercentile, fmtPp, fmtUsd } from '../utils'

type FindingsSub = 'earnings' | 'subgroups' | 'stability' | 'new-england'

const SUB_TABS: { id: FindingsSub; label: string }[] = [
  { id: 'earnings', label: 'Earnings & Employment' },
  { id: 'subgroups', label: 'Population Groups' },
  { id: 'stability', label: 'Model Stability' },
  { id: 'new-england', label: 'New England Comparison' },
]

export function FindingsPage({ initialSub }: { initialSub?: string }) {
  const validInitial: FindingsSub =
    initialSub && SUB_TABS.some((t) => t.id === initialSub) ? (initialSub as FindingsSub) : 'earnings'
  const [sub, setSub] = useState<FindingsSub>(validInitial)

  const [subDim, setSubDim] = useState('All')
  const [statusFilter, setStatusFilter] = useState<'all' | 'sig' | 'null'>('all')

  const [selectedSpecId, setSelectedSpecId] = useState('R1')
  const [compareSpecId, setCompareSpecId] = useState('R4')
  const [outcomeView, setOutcomeView] = useState<'sc' | 'hs'>('sc')

  const [neOutcome, setNeOutcome] = useState<'sc' | 'hs'>('sc')

  const subDims = useMemo(
    () => ['All', ...Array.from(new Set(v4.ma_sdr_subgroups.subgroups.map((r) => r.dimension)))],
    [],
  )

  const filteredSubgroups = useMemo(
    () =>
      v4.ma_sdr_subgroups.subgroups.filter((r) => {
        const dimOk = subDim === 'All' || r.dimension === subDim
        const sig = r.q_bh_fdr < 0.05
        const statusOk = statusFilter === 'all' || (statusFilter === 'sig' ? sig : !sig)
        return dimOk && statusOk
      }),
    [subDim, statusFilter],
  )

  const subgroupForestRows: ForestRow[] = useMemo(
    () =>
      filteredSubgroups.map((r) => ({
        id: `${r.dimension}-${r.subgroup}`,
        label: r.subgroup,
        sublabel: r.dimension,
        n: r.n_aa_sc,
        estimate: r.hp_pct,
        ciLow: r.hp_ci95_lo,
        ciHigh: r.hp_ci95_hi,
        significant: r.q_bh_fdr < 0.05,
        extra: `q_BH = ${r.q_bh_fmt}`,
      })),
    [filteredSubgroups],
  )

  const robustnessRows: ForestRow[] = useMemo(
    () =>
      v4.econometrics_lab.robustness_matrix.map((r) => {
        const meta = SPEC_META[r.spec_id]
        const est = outcomeView === 'sc' ? r.aa_vs_sc_hp : r.aa_vs_hs_hp
        const ci = outcomeView === 'sc' ? r.aa_vs_sc_ci : r.aa_vs_hs_ci
        return {
          id: r.spec_id,
          label: meta?.shortName ?? r.label,
          badge: r.spec_id,
          sublabel: r.se_type,
          n: r.n_obs,
          estimate: est,
          ciLow: ci[0],
          ciHigh: ci[1],
          significant: ci[0] > 0 || ci[1] < 0,
          extra: `R² = ${r.r2.toFixed(4)}`,
        }
      }),
    [outcomeView],
  )

  const specA =
    v4.econometrics_lab.robustness_matrix.find((r) => r.spec_id === selectedSpecId) ??
    v4.econometrics_lab.robustness_matrix[0]
  const specB =
    v4.econometrics_lab.robustness_matrix.find((r) => r.spec_id === compareSpecId) ??
    v4.econometrics_lab.robustness_matrix[3]

  const neForestRows: ForestRow[] = useMemo(
    () =>
      v4.ne_comparison.map((s) => {
        const est = neOutcome === 'sc' ? s.aa_vs_sc_cond_hp_pct : s.aa_vs_hs_cond_hp_pct
        const lo = neOutcome === 'sc' ? s.aa_vs_sc_ci95_lo : s.aa_vs_hs_ci95_lo
        const hi = neOutcome === 'sc' ? s.aa_vs_sc_ci95_hi : s.aa_vs_hs_ci95_hi
        return {
          id: s.state,
          label: s.state === 'MA' ? 'Massachusetts (MA)' : s.state,
          n: s.prime_worker_n,
          estimate: est,
          ciLow: lo,
          ciHigh: hi,
          significant: lo > 0 || hi < 0,
          sublabel: `R² = ${s.r2.toFixed(3)}`,
        }
      }),
    [neOutcome],
  )

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#0F294A] leading-tight">
          Empirical Findings
        </h1>
        <p className="text-[16px] text-[#475569] prose-measure">
          Explore Massachusetts earnings and employment gaps, subgroup comparisons across 27 groups, model stability checks, and harmonized results for all six New England states.
        </p>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3" role="tablist" aria-label="Findings sections">
        {SUB_TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            aria-selected={sub === t.id}
            onClick={() => setSub(t.id)}
            className={`px-4 py-2 rounded-lg text-[14px] font-medium transition-colors ${
              sub === t.id
                ? 'bg-[#0F294A] text-white'
                : 'bg-white border border-slate-200 text-slate-700 hover:bg-slate-50'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {sub === 'earnings' && (
        <section className="space-y-6">
          <div className="grid md:grid-cols-3 gap-4">
            <div className="rounded-xl bg-white border border-slate-200 p-5 shadow-sm">
              <p className="text-[14px] text-[#475569] font-medium">Employment gap (AA vs. high school)</p>
              <p className="text-[34px] font-bold text-[#0F766E] mt-1 tabular-nums">
                +{v4.employment_model_verified.lpm_aa_vs_hs_pp.toFixed(2)} pp
              </p>
              <p className="text-[13px] text-[#475569] mt-1 tabular-nums">
                {fmtPp(v4.employment_model_verified.lpm_aa_vs_hs_pp, 2, true)} · SDR SE: {v4.employment_model_verified.lpm_aa_vs_hs_sdr_se_pp.toFixed(2)} pp
              </p>
            </div>
            <div className="rounded-xl bg-white border border-slate-200 p-5 shadow-sm">
              <p className="text-[14px] text-[#475569] font-medium">Employment gap (some college vs. high school)</p>
              <p className="text-[34px] font-bold text-[#0F294A] mt-1 tabular-nums">
                +{v4.employment_model_verified.lpm_sc_vs_hs_pp.toFixed(2)} pp
              </p>
              <p className="text-[13px] text-[#475569] mt-1 tabular-nums">
                {fmtPp(v4.employment_model_verified.lpm_sc_vs_hs_pp, 2, true)} · SDR SE: {v4.employment_model_verified.lpm_sc_vs_hs_sdr_se_pp.toFixed(2)} pp
              </p>
            </div>
            <div className="rounded-xl bg-white border border-slate-200 p-5 shadow-sm">
              <p className="text-[14px] text-[#475569] font-medium">Logit odds ratio (AA vs. high school)</p>
              <p className="text-[34px] font-bold text-[#0F294A] mt-1 tabular-nums">
                {v4.employment_model_verified.logit_or_aa_vs_hs.toFixed(3)}×
              </p>
              <p className="text-[13px] text-[#475569] mt-1 tabular-nums">
                Adjusted adult sample: n = {fmtInt(v4.employment_model_verified.n_obs)} (ages 25–64)
              </p>
            </div>
          </div>

          <Callout tone="navy" title="Percentage vs. percentage points">
            Earnings gaps are reported as <strong>relative percentages (%)</strong>—for example, +9.94% higher pay. Employment gaps are reported in <strong>percentage points (pp)</strong>—the direct arithmetic difference in employment probability between two groups.
          </Callout>

          <div className="rounded-xl bg-white border border-slate-200 p-5 sm:p-6 shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-[22px] font-bold text-[#0F294A]">
                  Weighted Earnings Distribution (2024 Massachusetts)
                </h2>
                <p className="text-[14px] text-[#475569]">
                  Unadjusted earnings across the distribution, from lower earners (10th percentile) to higher earners (90th percentile).
                </p>
              </div>
              <button
                type="button"
                onClick={() => downloadCsv('ma_2024_weighted_percentile_gaps.csv', v4.weighted_percentile_gaps)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-[13px] font-medium text-[#0F294A]"
              >
                <Download className="w-4 h-4" aria-hidden="true" />
                Export CSV
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-[14px] tabular-nums">
                <thead className="bg-slate-50 border-y border-slate-200 text-[#475569]">
                  <tr>
                    <th className="text-left p-3 font-semibold">Earnings percentile</th>
                    <th className="text-right p-3 font-semibold">Associate degree</th>
                    <th className="text-right p-3 font-semibold">Some college, no degree</th>
                    <th className="text-right p-3 font-semibold">High school diploma / GED</th>
                    <th className="text-right p-3 font-semibold">AA vs. some college</th>
                    <th className="text-right p-3 font-semibold">AA vs. high school</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {v4.weighted_percentile_gaps.map((g) => (
                    <tr key={g.quantile} className="hover:bg-slate-50">
                      <td className="p-3 font-medium text-[#0F294A]">{fmtPercentile(g.quantile)}</td>
                      <td className="p-3 text-right font-semibold">{fmtUsd(g.aa_usd)}</td>
                      <td className="p-3 text-right">{fmtUsd(g.sc_usd)}</td>
                      <td className="p-3 text-right">{fmtUsd(g.hs_usd)}</td>
                      <td className="p-3 text-right text-[#0F766E] font-semibold">+{g.aa_vs_sc_pct.toFixed(1)}%</td>
                      <td className="p-3 text-right">+{g.aa_vs_hs_pct.toFixed(1)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-[13px] text-[#475569] leading-relaxed">
              Source: 2024 ACS 1-Year PUMS (Massachusetts workers aged 25–64, weighted by PWGTP; 80 official Census SDR replicate weights). Descriptive percentiles do not control for hours worked, age, demographics, or region.
            </p>
          </div>
        </section>
      )}

      {sub === 'subgroups' && (
        <section className="space-y-5">
          <div className="space-y-2 prose-measure">
            <h2 className="text-[24px] font-bold text-[#0F294A]">
              Earnings Differences Across Population Groups
            </h2>
            <p className="text-[16px] text-[#475569] leading-relaxed">
              Not every worker experiences the same earnings gap between an associate degree and some college without a degree. Across 27 Massachusetts subgroup tests using 80 official Census <TermTip term="SDR" label="SDR" /> replicate weights, <strong>{v4.ma_sdr_subgroups.significant_count_fdr05} groups</strong> show statistically distinct differences after accounting for multiple comparisons (<TermTip term="FDR" label="BH-FDR" />), while <strong>{v4.ma_sdr_subgroups.total_tests - v4.ma_sdr_subgroups.significant_count_fdr05} groups</strong> are statistically inconclusive.
            </p>
          </div>

          <Callout tone="teal" title="Key Age Group Takeaway">
            Younger workers aged 25–39 show an adjusted difference of <strong>+14.31%</strong> (n = 1,893), compared with <strong>+8.37%</strong> for workers aged 40–64 (n = 3,290). However, a formal difference test <strong>did not establish a statistically significant difference between the two age groups</strong> (the gap could plausibly be due to sampling variation).
          </Callout>

          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-white border border-slate-200 p-4">
            <div className="flex flex-wrap items-center gap-3">
              <label className="text-[14px] text-[#475569] flex items-center gap-2">
                <span className="font-medium text-[#0F294A]">Group category:</span>
                <select
                  value={subDim}
                  onChange={(e) => setSubDim(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-[14px] text-slate-900"
                >
                  {subDims.map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>
              </label>

              <label className="text-[14px] text-[#475569] flex items-center gap-2">
                <span className="font-medium text-[#0F294A]">Evidence status:</span>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value as typeof statusFilter)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-[14px] text-slate-900"
                >
                  <option value="all">All 27 subgroups</option>
                  <option value="sig">Statistically distinct only ({v4.ma_sdr_subgroups.significant_count_fdr05})</option>
                  <option value="null">Inconclusive / overlaps 0 ({v4.ma_sdr_subgroups.total_tests - v4.ma_sdr_subgroups.significant_count_fdr05})</option>
                </select>
              </label>
            </div>

            <button
              type="button"
              onClick={() => downloadCsv('ma_27_sdr_subgroups_fdr.csv', filteredSubgroups)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#0F294A] hover:bg-[#193b68] text-white text-[13px] font-medium"
            >
              <Download className="w-4 h-4" aria-hidden="true" />
              Export Filtered CSV
            </button>
          </div>

          <ForestPlot
            rows={subgroupForestRows}
            title={`Associate Degree vs. Some College, No Degree (${filteredSubgroups.length} shown)`}
            caption="Source: 2024 ACS 1-Year PUMS (Massachusetts workers aged 25–64, PWGTP-weighted, 80 official Census SDR replicate weights). Error bars show 95% confidence intervals around the adjusted Halvorsen-Palmquist percentage difference. Filled teal circles indicate statistical significance after Benjamini-Hochberg FDR adjustment (q_BH < 0.05); hollow diamonds indicate inconclusive estimates."
          />

          <Collapsible
            title="Advanced View: Multiple-Testing Statistics (q_BH) & Wald Difference Tests"
            subtitle="Inspect exact p-values, Benjamini-Hochberg q-values, and formal contrast tests across age and sex."
          >
            <div className="space-y-4">
              <div className="flex flex-wrap gap-2">
                {v4.ma_sdr_subgroups.wald_difference_tests.map((w) => (
                  <div key={w.contrast} className="rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-[13px] tabular-nums">
                    <strong className="text-[#0F294A]">Wald {w.contrast}:</strong>{' '}
                    Δβ = {w.delta_beta.toFixed(4)}, z = {w.z.toFixed(3)}, p = {w.p_fmt}{' '}
                    <span className="text-[#475569]">({w.significant_05 ? 'significant at 5%' : 'not significant at 5%'})</span>
                  </div>
                ))}
              </div>
              <div className="overflow-x-auto max-h-80 rounded-lg border border-slate-200 bg-white">
                <table className="w-full text-[13px] tabular-nums">
                  <thead className="bg-slate-50 border-b border-slate-200 sticky top-0 text-[#475569]">
                    <tr>
                      <th className="text-left p-2.5">Category</th>
                      <th className="text-left p-2.5">Subgroup</th>
                      <th className="text-right p-2.5">n (AA+SC)</th>
                      <th className="text-right p-2.5">Est. (%)</th>
                      <th className="text-right p-2.5">95% SDR CI</th>
                      <th className="text-right p-2.5">p (raw)</th>
                      <th className="text-right p-2.5">q<sub>BH</sub></th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {filteredSubgroups.map((r) => (
                      <tr key={`${r.dimension}-${r.subgroup}`} className="hover:bg-slate-50">
                        <td className="p-2.5 text-[#475569]">{r.dimension}</td>
                        <td className="p-2.5 font-medium text-[#0F294A]">{r.subgroup}</td>
                        <td className="p-2.5 text-right">{fmtInt(r.n_aa_sc)}</td>
                        <td className="p-2.5 text-right font-semibold">{r.hp_pct > 0 ? '+' : ''}{r.hp_pct.toFixed(2)}%</td>
                        <td className="p-2.5 text-right">[{r.hp_ci95_lo > 0 ? '+' : ''}{r.hp_ci95_lo.toFixed(2)}%, {r.hp_ci95_hi > 0 ? '+' : ''}{r.hp_ci95_hi.toFixed(2)}%]</td>
                        <td className="p-2.5 text-right font-mono">{r.p_raw_fmt}</td>
                        <td className="p-2.5 text-right font-mono">{r.q_bh_fmt}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </Collapsible>
        </section>
      )}

      {sub === 'stability' && (
        <section className="space-y-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="space-y-1.5 prose-measure">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-[24px] font-bold text-[#0F294A]">Model Stability &amp; Robustness</h2>
                <span className="text-[12px] px-2.5 py-0.5 rounded-full bg-slate-100 border border-slate-300 text-[#475569] font-medium">
                  Precomputed model explorer (not a live regression engine)
                </span>
              </div>
              <p className="text-[15px] text-[#475569] leading-relaxed">
                Test whether the main findings depend on specific modeling choices—such as survey weights, standard error methods (<TermTip term="SDR" label="SDR" /> vs. <TermTip term="HC3" label="HC3" />), full-time filters, hourly wages, or top-coded earners.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setOutcomeView('sc')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${outcomeView === 'sc' ? 'bg-[#0F766E] text-white' : 'bg-white border border-slate-300 text-slate-700'}`}
              >
                AA vs. Some College
              </button>
              <button
                type="button"
                onClick={() => setOutcomeView('hs')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${outcomeView === 'hs' ? 'bg-[#0F294A] text-white' : 'bg-white border border-slate-300 text-slate-700'}`}
              >
                AA vs. High School
              </button>
              <button
                type="button"
                onClick={() => downloadCsv('robustness_matrix_r1_r9.csv', v4.econometrics_lab.robustness_matrix)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-[13px] font-medium text-[#0F294A]"
              >
                <Download className="w-4 h-4" aria-hidden="true" />
                CSV
              </button>
            </div>
          </div>

          <ForestPlot
            rows={robustnessRows}
            selectedId={selectedSpecId}
            onSelect={(row) => setSelectedSpecId(row.id)}
            minOverride={0}
            title={
              outcomeView === 'sc'
                ? 'Associate Degree vs. Some College Across 9 Specifications'
                : 'Associate Degree vs. High School Diploma Across 9 Specifications'
            }
            caption="Source: Precomputed 2024 ACS 1-Year PUMS Massachusetts estimates. Point estimates reflect exact Halvorsen-Palmquist percentage differences with 95% confidence intervals. Specifications labeled SDR-80 use official Census 80-replicate survey weights; specifications labeled HC3 use MacKinnon-White heteroskedasticity-consistent standard errors."
          />

          <div className="rounded-xl bg-white border border-slate-200 p-5 shadow-sm space-y-4">
            <h3 className="text-[18px] font-bold text-[#0F294A]">Side-by-Side Model Comparator</h3>
            <div className="grid md:grid-cols-2 gap-4">
              {[{ spec: specA, setId: setSelectedSpecId, label: 'Model A' }, { spec: specB, setId: setCompareSpecId, label: 'Model B' }].map(({ spec, setId, label }) => {
                const meta = SPEC_META[spec.spec_id]
                return (
                  <div key={label} className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-3">
                    <label className="block space-y-1">
                      <span className="text-[13px] font-semibold text-[#475569]">{label}</span>
                      <select
                        value={spec.spec_id}
                        onChange={(e) => setId(e.target.value)}
                        className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-[14px] font-medium text-[#0F294A]"
                      >
                        {v4.econometrics_lab.robustness_matrix.map((r) => (
                          <option key={r.spec_id} value={r.spec_id}>
                            {SPEC_META[r.spec_id]?.shortName ?? r.label} ({r.spec_id})
                          </option>
                        ))}
                      </select>
                    </label>
                    <p className="text-[14px] text-[#475569] leading-relaxed">{meta?.purpose}</p>
                    <div className="grid grid-cols-2 gap-3 text-[14px] tabular-nums pt-1">
                      <div className="rounded-lg bg-white border border-slate-200 p-3">
                        <span className="block text-[12px] text-[#475569]">AA vs. Some College</span>
                        <strong className="text-[18px] text-[#0F766E]">+{spec.aa_vs_sc_hp.toFixed(2)}%</strong>
                        <span className="block text-[12px] text-[#475569]">[{spec.aa_vs_sc_ci[0].toFixed(2)}%, {spec.aa_vs_sc_ci[1].toFixed(2)}%]</span>
                      </div>
                      <div className="rounded-lg bg-white border border-slate-200 p-3">
                        <span className="block text-[12px] text-[#475569]">AA vs. High School</span>
                        <strong className="text-[18px] text-[#0F294A]">+{spec.aa_vs_hs_hp.toFixed(2)}%</strong>
                        <span className="block text-[12px] text-[#475569]">[{spec.aa_vs_hs_ci[0].toFixed(2)}%, {spec.aa_vs_hs_ci[1].toFixed(2)}%]</span>
                      </div>
                    </div>
                    <div className="text-[13px] text-[#475569] flex flex-wrap gap-x-4 gap-y-1 tabular-nums">
                      <span>Sample: <strong>n = {fmtInt(spec.n_obs)}</strong></span>
                      <span>SE: <strong>{meta?.seNote ?? spec.se_type}</strong></span>
                      <span>R²: <strong>{spec.r2.toFixed(4)}</strong></span>
                    </div>
                    <Collapsible title="Technical equation" defaultOpen={false}>
                      <code className="block text-[12px] text-slate-800 break-words leading-relaxed font-mono">
                        {meta?.equation}
                      </code>
                    </Collapsible>
                  </div>
                )
              })}
            </div>
          </div>
        </section>
      )}

      {sub === 'new-england' && (
        <section className="space-y-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="space-y-1.5 prose-measure">
              <h2 className="text-[24px] font-bold text-[#0F294A]">New England 6-State Comparison</h2>
              <p className="text-[15px] text-[#475569] leading-relaxed">
                Each state is estimated with the same harmonized formula (without Massachusetts-specific sub-state region controls) so cross-state comparisons are strictly apples-to-apples.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setNeOutcome('sc')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${neOutcome === 'sc' ? 'bg-[#0F766E] text-white' : 'bg-white border border-slate-300 text-slate-700'}`}
              >
                AA vs. Some College
              </button>
              <button
                type="button"
                onClick={() => setNeOutcome('hs')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${neOutcome === 'hs' ? 'bg-[#0F294A] text-white' : 'bg-white border border-slate-300 text-slate-700'}`}
              >
                AA vs. High School
              </button>
              <button
                type="button"
                onClick={() => downloadCsv('new_england_6state_comparison_2024.csv', v4.ne_comparison)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-[13px] font-medium text-[#0F294A]"
              >
                <Download className="w-4 h-4" aria-hidden="true" />
                CSV
              </button>
            </div>
          </div>

          <ForestPlot
            rows={neForestRows}
            title={
              neOutcome === 'sc'
                ? 'Harmonized Associate Degree vs. Some College (6 New England States)'
                : 'Harmonized Associate Degree vs. High School Diploma (6 New England States)'
            }
            caption="Source: 2024 ACS 1-Year PUMS for CT, ME, MA, NH, RI, and VT (workers aged 25–64, PWGTP-weighted, harmonized specification without MA sub-state region dummies). Note: Massachusetts shows +9.52% here rather than the +9.94% headline M3 estimate due strictly to omitting sub-state region fixed effects."
          />

          <div className="rounded-xl bg-white border border-slate-200 overflow-x-auto shadow-sm">
            <table className="w-full text-[14px] tabular-nums">
              <thead className="bg-slate-50 border-b border-slate-200 text-[#475569]">
                <tr>
                  <th className="text-left p-3 font-semibold">State</th>
                  <th className="text-right p-3 font-semibold">Sample (n)</th>
                  <th className="text-right p-3 font-semibold">Median HS (FTFY)</th>
                  <th className="text-right p-3 font-semibold">Median SC (FTFY)</th>
                  <th className="text-right p-3 font-semibold">Median AA (FTFY)</th>
                  <th className="text-right p-3 font-semibold">Adj. AA vs. SC</th>
                  <th className="text-right p-3 font-semibold">Adj. AA vs. HS</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {v4.ne_comparison.map((s) => (
                  <tr key={s.state} className={s.state === 'MA' ? 'bg-teal-50/50 font-semibold' : 'hover:bg-slate-50'}>
                    <td className="p-3 text-[#0F294A]">{s.state === 'MA' ? 'Massachusetts (MA)' : s.state}</td>
                    <td className="p-3 text-right">{fmtInt(s.prime_worker_n)}</td>
                    <td className="p-3 text-right">{fmtUsd(s.hs_ftfy_med)}</td>
                    <td className="p-3 text-right">{fmtUsd(s.sc_ftfy_med)}</td>
                    <td className="p-3 text-right">{fmtUsd(s.aa_ftfy_med)}</td>
                    <td className="p-3 text-right text-[#0F766E]">+{s.aa_vs_sc_cond_hp_pct.toFixed(2)}%</td>
                    <td className="p-3 text-right">+{s.aa_vs_hs_cond_hp_pct.toFixed(2)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}
