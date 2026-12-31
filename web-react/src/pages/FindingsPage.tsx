import { useMemo, useState } from 'react'
import { Download } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { SPEC_META } from '../constants'
import { Callout, Collapsible, ForestPlot, type ForestRow, TermTip } from '../components/ui'
import { downloadCsv, fmtInt, fmtPercentile, fmtUsd } from '../utils'

type FindingsSub = 'earnings' | 'subgroups' | 'stability' | 'new-england'

const SUB_TABS: { id: FindingsSub; label: string }[] = [
  { id: 'earnings', label: 'Earnings & Employment' },
  { id: 'subgroups', label: 'Appendix: 27 Subgroups' },
  { id: 'stability', label: 'Supplementary: Model Stability' },
  { id: 'new-england', label: 'Supplementary: New England' },
]

export function FindingsPage({ initialSub }: { initialSub?: string }) {
  const validInitial: FindingsSub =
    initialSub && SUB_TABS.some((t) => t.id === initialSub) ? (initialSub as FindingsSub) : 'earnings'
  const [sub, setSub] = useState<FindingsSub>(validInitial)

  const [subDim, setSubDim] = useState('All')
  const [statusFilter, setStatusFilter] = useState<'all' | 'fdr_sig' | 'nominal_only' | 'inconclusive'>('all')

  const [selectedSpecId, setSelectedSpecId] = useState('R1')
  const [compareSpecId, setCompareSpecId] = useState('R4')
  const [outcomeView, setOutcomeView] = useState<'sc' | 'hs'>('sc')

  const [neOutcome, setNeOutcome] = useState<'sc' | 'hs'>('sc')

  const subDims = useMemo(
    () => ['All', ...Array.from(new Set(v4.ma_sdr_subgroups.subgroups.map((r) => r.dimension)))],
    [],
  )

  const classifySubgroup = (r: { q_bh_fdr: number; p_raw: number; hp_ci95_lo: number; hp_ci95_hi: number }) =>
    r.q_bh_fdr < 0.05 ? 'fdr_sig' : r.p_raw < 0.05 ? 'nominal_only' : 'inconclusive'

  const subgroupCounts = useMemo(() => {
    const all = v4.ma_sdr_subgroups.subgroups
    return {
      total: all.length,
      fdr_sig: all.filter((r) => classifySubgroup(r) === 'fdr_sig').length,
      nominal_only: all.filter((r) => classifySubgroup(r) === 'nominal_only').length,
      inconclusive: all.filter((r) => classifySubgroup(r) === 'inconclusive').length,
    }
  }, [])

  const filteredSubgroups = useMemo(
    () =>
      v4.ma_sdr_subgroups.subgroups.filter((r) => {
        const dimOk = subDim === 'All' || r.dimension === subDim
        const st = classifySubgroup(r)
        const statusOk = statusFilter === 'all' || st === statusFilter
        return dimOk && statusOk
      }),
    [subDim, statusFilter],
  )

  const subgroupForestRows: ForestRow[] = useMemo(
    () =>
      filteredSubgroups.map((r) => {
        const st = classifySubgroup(r)
        return {
          id: `${r.dimension}-${r.subgroup}`,
          label: r.subgroup,
          sublabel: r.dimension,
          n: r.n_aa_sc,
          estimate: r.hp_pct,
          ciLow: r.hp_ci95_lo,
          ciHigh: r.hp_ci95_hi,
          significant: st === 'fdr_sig',
          status: st,
          badge: st === 'nominal_only' ? 'Nominal only' : undefined,
          extra: `p = ${r.p_raw_fmt} · q_BH = ${r.q_bh_fmt}`,
        }
      }),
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
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          Empirical Findings
        </h1>
        <p className="text-[16px] text-[#A3B0C2] prose-measure">
          Primary 2024 Massachusetts adjusted earnings results appear first, followed by employment associations. Subgroup analysis, robustness testing, and New England comparisons remain in the supplementary tabs.
        </p>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-[#2D3543] pb-3" role="tablist" aria-label="Findings sections">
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

      {sub === 'earnings' && (
        <section className="space-y-6">
          {(() => {
            const r1 = v4.econometrics_lab.robustness_matrix.find((r) => r.spec_id === 'R1') ?? v4.econometrics_lab.robustness_matrix[0]
            const r5 = v4.econometrics_lab.robustness_matrix.find((r) => r.spec_id === 'R5')
            const r6 = v4.econometrics_lab.robustness_matrix.find((r) => r.spec_id === 'R6')
            const fmtCi = (lo: number, hi: number) => `[${lo >= 0 ? '+' : ''}${lo.toFixed(2)}%, ${hi >= 0 ? '+' : ''}${hi.toFixed(2)}%]`
            return (
              <>
                <div className="rounded-2xl bg-[#193033] border border-[#255754] p-6 sm:p-8">
                  <p className="text-[12px] font-semibold uppercase tracking-wide text-[#4FC3B9] mb-2">
                    Primary estimate · Adjusted earnings
                  </p>
                  <h2 className="text-[22px] sm:text-[24px] font-bold text-[#E6E9EF]">
                    Associate degree vs. some college, no degree
                  </h2>
                  <p className="mt-3 text-[42px] sm:text-[52px] font-bold text-[#4FC3B9] leading-none tabular-nums">
                    +{r1.aa_vs_sc_hp.toFixed(2)}%
                  </p>
                  <p className="mt-3 text-[16px] text-[#D4DBE6] tabular-nums">
                    95% confidence interval {fmtCi(r1.aa_vs_sc_ci[0], r1.aa_vs_sc_ci[1])} · N = {fmtInt(r1.n_obs)} · SDR-80
                  </p>
                  <p className="mt-2 text-[14px] text-[#A3B0C2] leading-relaxed prose-measure">
                    This is the primary regression-adjusted earnings association. It is distinct from the descriptive median earnings differences reported below, and it is not a causal return.
                  </p>
                </div>

                <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 space-y-4">
                  <h2 className="text-[22px] font-bold text-[#E6E9EF]">Supporting adjusted earnings specifications</h2>
                  <p className="text-[14px] text-[#A3B0C2] leading-relaxed prose-measure">
                    These companion estimates draw from the same 2024 Massachusetts ACS PUMS analytic sample (N = {fmtInt(r1.n_obs)}). The hourly and weeks-worked specifications use that full sample. The full-time, full-year specification restricts the sample from {fmtInt(r1.n_obs)} to {r5 ? fmtInt(r5.n_obs) : '22,821'}. They support the primary estimate and are not interchangeable with it.
                  </p>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse text-[14px] min-w-[640px]">
                      <thead>
                        <tr className="border-b border-[#2D3543] text-[#A3B0C2]">
                          <th className="py-2.5 pr-4 font-semibold">Specification</th>
                          <th className="py-2.5 px-4 font-semibold">Adjusted earnings, AA vs. high school / GED</th>
                          <th className="py-2.5 px-4 font-semibold">Adjusted earnings, AA vs. some college</th>
                          <th className="py-2.5 pl-4 font-semibold">Sample &amp; R²</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#252C38] tabular-nums text-[#E6E9EF]">
                        <tr>
                          <td className="py-2.5 pr-4 font-medium">Primary annual earnings (M3 / R1)</td>
                          <td className="py-2.5 px-4">+{r1.aa_vs_hs_hp.toFixed(2)}% {fmtCi(r1.aa_vs_hs_ci[0], r1.aa_vs_hs_ci[1])}</td>
                          <td className="py-2.5 px-4 text-[#4FC3B9] font-semibold">+{r1.aa_vs_sc_hp.toFixed(2)}% {fmtCi(r1.aa_vs_sc_ci[0], r1.aa_vs_sc_ci[1])}</td>
                          <td className="py-2.5 pl-4 text-[#A3B0C2]">N = {fmtInt(r1.n_obs)} · R² = {r1.r2.toFixed(4)}</td>
                        </tr>
                        {r6 && (
                          <tr>
                            <td className="py-2.5 pr-4 font-medium">Hourly earnings (R6)</td>
                            <td className="py-2.5 px-4">+{r6.aa_vs_hs_hp.toFixed(2)}% {fmtCi(r6.aa_vs_hs_ci[0], r6.aa_vs_hs_ci[1])}</td>
                            <td className="py-2.5 px-4">+{r6.aa_vs_sc_hp.toFixed(2)}% {fmtCi(r6.aa_vs_sc_ci[0], r6.aa_vs_sc_ci[1])}</td>
                            <td className="py-2.5 pl-4 text-[#A3B0C2]">N = {fmtInt(r6.n_obs)} · R² = {r6.r2.toFixed(4)}</td>
                          </tr>
                        )}
                        {r5 && (
                          <tr>
                            <td className="py-2.5 pr-4 font-medium">Full-time, full-year (R5)</td>
                            <td className="py-2.5 px-4">+{r5.aa_vs_hs_hp.toFixed(2)}% {fmtCi(r5.aa_vs_hs_ci[0], r5.aa_vs_hs_ci[1])}</td>
                            <td className="py-2.5 px-4">+{r5.aa_vs_sc_hp.toFixed(2)}% {fmtCi(r5.aa_vs_sc_ci[0], r5.aa_vs_sc_ci[1])}</td>
                            <td className="py-2.5 pl-4 text-[#A3B0C2]">N = {fmtInt(r5.n_obs)} · R² = {r5.r2.toFixed(4)}</td>
                          </tr>
                        )}
                        <tr>
                          <td className="py-2.5 pr-4 font-medium">Annual earnings + ln(WKWN)</td>
                          <td className="py-2.5 px-4">+{v4.weeks_worked_model.aa_vs_hs_hp_pct.toFixed(2)}% {fmtCi(v4.weeks_worked_model.aa_vs_hs_ci95_lo, v4.weeks_worked_model.aa_vs_hs_ci95_hi)}</td>
                          <td className="py-2.5 px-4">+{v4.weeks_worked_model.aa_vs_sc_hp_pct.toFixed(2)}% {fmtCi(v4.weeks_worked_model.aa_vs_sc_ci95_lo, v4.weeks_worked_model.aa_vs_sc_ci95_hi)}</td>
                          <td className="py-2.5 pl-4 text-[#A3B0C2]">N = {fmtInt(v4.weeks_worked_model.n_obs)} · R² = {v4.weeks_worked_model.r2.toFixed(4)}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                  <Collapsible title="How to read these supporting specifications">
                    <p className="text-[14px] text-[#C0CAD8] leading-relaxed">
                      These rows report conditional adjusted earnings associations under alternative sample restrictions and controls. The annual, hourly, full-time/full-year, and weeks-worked specifications answer different questions and should not be subtracted from one another to assign a share of the earnings gap to work intensity. After adding ln(WKWN) to the existing M3 regression, the associate-degree association remains positive and similar: +{v4.weeks_worked_model.aa_vs_sc_hp_pct.toFixed(2)}% versus some college (95% SDR CI +{v4.weeks_worked_model.aa_vs_sc_ci95_lo.toFixed(2)}% to +{v4.weeks_worked_model.aa_vs_sc_ci95_hi.toFixed(2)}%) and +{v4.weeks_worked_model.aa_vs_hs_hp_pct.toFixed(2)}% versus high school / GED (95% SDR CI +{v4.weeks_worked_model.aa_vs_hs_ci95_lo.toFixed(2)}% to +{v4.weeks_worked_model.aa_vs_hs_ci95_hi.toFixed(2)}%), with N = {fmtInt(v4.weeks_worked_model.n_obs)} and R² = {v4.weeks_worked_model.r2.toFixed(4)}. Standard errors use all 80 Census replicate weights. Any BLS weekly-earnings comparison shown in this project is contextual only, not a harmonized ACS PUMS estimate.
                    </p>
                  </Collapsible>
                </div>

                <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h2 className="text-[22px] font-bold text-[#E6E9EF]">
                        Descriptive earnings distribution (2024 Massachusetts)
                      </h2>
                      <p className="text-[14px] text-[#A3B0C2]">
                        Unadjusted earnings across the distribution, from lower earners (10th percentile) to higher earners (90th percentile). These descriptive percentages are not the adjusted earnings estimates above.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => downloadCsv('ma_2024_weighted_percentile_gaps.csv', v4.weighted_percentile_gaps)}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] text-[13px] font-medium text-[#E6E9EF]"
                    >
                      <Download className="w-4 h-4" aria-hidden="true" />
                      Export CSV
                    </button>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full text-[14px] tabular-nums min-w-[720px]">
                      <thead className="bg-[#252C38] border-y border-[#2D3543] text-[#A3B0C2]">
                        <tr>
                          <th className="text-left p-3 font-semibold">Earnings percentile</th>
                          <th className="text-right p-3 font-semibold">Associate degree</th>
                          <th className="text-right p-3 font-semibold">Some college, no degree</th>
                          <th className="text-right p-3 font-semibold">High school diploma / GED</th>
                          <th className="text-right p-3 font-semibold">Descriptive AA vs. some college</th>
                          <th className="text-right p-3 font-semibold">Descriptive AA vs. high school</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#252C38]">
                        {v4.weighted_percentile_gaps.map((g) => (
                          <tr key={g.quantile} className="hover:bg-[#252C38]">
                            <td className="p-3 font-medium text-[#E6E9EF]">{fmtPercentile(g.quantile)}</td>
                            <td className="p-3 text-right font-semibold">{fmtUsd(g.aa_usd)}</td>
                            <td className="p-3 text-right">{fmtUsd(g.sc_usd)}</td>
                            <td className="p-3 text-right">{fmtUsd(g.hs_usd)}</td>
                            <td className="p-3 text-right text-[#4FC3B9] font-semibold">+{g.aa_vs_sc_pct.toFixed(1)}%</td>
                            <td className="p-3 text-right">+{g.aa_vs_hs_pct.toFixed(1)}%</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <p className="text-[13px] text-[#A3B0C2] leading-relaxed">
                    Source: 2024 ACS 1-Year PUMS (Massachusetts workers aged 25–64, weighted by PWGTP). Descriptive percentiles do not control for hours worked, age, demographics, or region.
                  </p>
                </div>
              </>
            )
          })()}

          <div className="space-y-4">
            <h2 className="text-[22px] font-bold text-[#E6E9EF]">Employment associations</h2>
            <p className="text-[14px] text-[#A3B0C2] prose-measure">
              Employment results use the broader 2024 Massachusetts sample of adults aged 25–64 and are reported in percentage points, not percentages. The +11.11 percentage-point employment association compares associate-degree holders with high school or GED; it is distinct from the primary earnings headline, which compares associate degrees with some college.
            </p>
            <div className="grid md:grid-cols-3 gap-4">
              <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5">
                <p className="text-[14px] text-[#A3B0C2] font-medium">Employment, associate degree vs. high school</p>
                <p className="text-[32px] font-bold text-[#4FC3B9] mt-1 tabular-nums">
                  +{v4.employment_model_verified.lpm_aa_vs_hs_pp.toFixed(2)} percentage points
                </p>
                <p className="text-[13px] text-[#A3B0C2] mt-1 tabular-nums">
                  SDR SE: {v4.employment_model_verified.lpm_aa_vs_hs_sdr_se_pp.toFixed(2)} percentage points · N = {fmtInt(v4.employment_model_verified.n_obs)}
                </p>
              </div>
              <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5">
                <p className="text-[14px] text-[#A3B0C2] font-medium">Employment, some college vs. high school</p>
                <p className="text-[32px] font-bold text-[#E6E9EF] mt-1 tabular-nums">
                  +{v4.employment_model_verified.lpm_sc_vs_hs_pp.toFixed(2)} percentage points
                </p>
                <p className="text-[13px] text-[#A3B0C2] mt-1 tabular-nums">
                  SDR SE: {v4.employment_model_verified.lpm_sc_vs_hs_sdr_se_pp.toFixed(2)} percentage points
                </p>
              </div>
              <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5">
                <p className="text-[14px] text-[#A3B0C2] font-medium">Logit odds ratio, associate degree vs. high school</p>
                <p className="text-[32px] font-bold text-[#E6E9EF] mt-1 tabular-nums">
                  {v4.employment_model_verified.logit_or_aa_vs_hs.toFixed(3)}×
                </p>
                <p className="text-[13px] text-[#A3B0C2] mt-1 tabular-nums">
                  Unweighted MLE · N = {fmtInt(v4.employment_model_verified.n_obs)}
                </p>
              </div>
            </div>
          </div>

          <Callout tone="navy" title="Percentages and percentage points">
            Adjusted and descriptive earnings differences are reported as <strong>relative percentages (%)</strong>, such as +9.94% higher pay. Employment differences are reported in <strong>percentage points</strong>, the arithmetic difference in employment probability between two groups.
          </Callout>
        </section>
      )}

      {sub === 'subgroups' && (
        <section className="space-y-5">
          <div className="space-y-2 prose-measure">
            <h2 className="text-[24px] font-bold text-[#E6E9EF]">
              Earnings Differences Across Population Groups
            </h2>
            <p className="text-[16px] text-[#A3B0C2] leading-relaxed">
              Across {subgroupCounts.total} Massachusetts subgroup tests using 80 official Census <TermTip term="SDR" label="SDR" /> replicate weights, <strong>{subgroupCounts.fdr_sig + subgroupCounts.nominal_only} groups</strong> reach unadjusted significance, and <strong>{subgroupCounts.fdr_sig} groups</strong> remain significant after Benjamini-Hochberg adjustment. {subgroupCounts.nominal_only} are nominal only and {subgroupCounts.inconclusive} are not significant. Intervals are unadjusted. A significant estimate within a subgroup does not imply that it differs significantly from another subgroup.
            </p>
          </div>

          <Callout tone="teal" title="Key Age Group Takeaway">
            Younger workers aged 25–39 show an adjusted difference of <strong>+14.31%</strong> (n = 1,893), compared with <strong>+8.37%</strong> for workers aged 40–64 (n = 3,290). However, a formal difference test <strong>did not establish a statistically significant difference between the two age groups</strong> (the gap could plausibly be due to sampling variation).
          </Callout>

          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-[#1C222B] border border-[#2D3543] p-4">
            <div className="flex flex-wrap items-center gap-3">
              <label className="text-[14px] text-[#A3B0C2] flex flex-wrap items-center gap-2 min-w-0 max-w-full">
                <span className="font-medium text-[#E6E9EF]">Group category:</span>
                <select
                  value={subDim}
                  onChange={(e) => setSubDim(e.target.value)}
                  className="max-w-full min-w-0 rounded-lg border border-[#3A4454] bg-[#1C222B] px-3 py-1.5 text-[14px] text-[#E6E9EF]"
                >
                  {subDims.map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>
              </label>

              <label className="text-[14px] text-[#A3B0C2] flex flex-wrap items-center gap-2 min-w-0 max-w-full">
                <span className="font-medium text-[#E6E9EF]">Evidence status:</span>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value as typeof statusFilter)}
                  className="max-w-full min-w-0 rounded-lg border border-[#3A4454] bg-[#1C222B] px-3 py-1.5 text-[14px] text-[#E6E9EF]"
                >
                  <option value="all">All {subgroupCounts.total} subgroups</option>
                  <option value="fdr_sig">Significant, BH-FDR ({subgroupCounts.fdr_sig})</option>
                  <option value="nominal_only">Nominal only ({subgroupCounts.nominal_only})</option>
                  <option value="inconclusive">Inconclusive ({subgroupCounts.inconclusive})</option>
                </select>
              </label>
            </div>

            <button
              type="button"
              onClick={() => downloadCsv('ma_27_sdr_subgroups_fdr.csv', filteredSubgroups)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] text-[13px] font-medium"
            >
              <Download className="w-4 h-4" aria-hidden="true" />
              Export Filtered CSV
            </button>
          </div>

          <ForestPlot
            rows={subgroupForestRows}
            title={`Associate Degree vs. Some College, No Degree (${filteredSubgroups.length} shown)`}
            showThreeStateLegend
            caption={`Source: 2024 ACS PUMS (PWGTP, SDR-80). Unadjusted 95% intervals. FDR significant: ${subgroupCounts.fdr_sig}; nominal only: ${subgroupCounts.nominal_only}; inconclusive: ${subgroupCounts.inconclusive}.`}
          />

          <Collapsible
            title="Advanced View: Multiple-Testing Statistics (q_BH) & Wald Difference Tests"
            subtitle="Inspect exact p-values, Benjamini-Hochberg q-values, and formal contrast tests across age and sex."
          >
            <div className="space-y-4">
              <p className="text-[13px] text-[#A3B0C2]">Subgroup models use associate and some-college workers only and adjust for potential experience, experience squared, usual weekly hours, and sex (except in sex-specific models). They do not use the full M3 controls. The ACS does not record graduation dates, so age differences do not identify changes over time since graduation.</p>
              <div className="flex flex-wrap gap-2">
                {v4.ma_sdr_subgroups.wald_difference_tests.map((w) => (
                  <div key={w.contrast} className="rounded-lg border border-[#2D3543] bg-[#1C222B] px-3.5 py-2 text-[13px] tabular-nums">
                    <strong className="text-[#E6E9EF]">Wald {w.contrast}:</strong>{' '}
                    Δβ = {w.delta_beta.toFixed(4)}{' '}
                    {'method' in w && w.method === 'paired_sdr_80' ? (
                      <>z = {w.z.toFixed(3)}, p = {w.p_fmt} <span className="text-[#A3B0C2]">({w.significant_05 ? 'significant at 5%' : 'not significant at 5%'})</span></>
                    ) : (
                      <span className="text-[#A3B0C2]">Paired-replicate inference pending; previous p-value assumed zero covariance.</span>
                    )}
                  </div>
                ))}
              </div>
              <div className="overflow-x-auto max-h-80 rounded-lg border border-[#2D3543] bg-[#1C222B]">
                <table className="w-full text-[13px] tabular-nums">
                  <thead className="bg-[#252C38] border-b border-[#2D3543] sticky top-0 text-[#A3B0C2]">
                    <tr>
                      <th className="text-left p-2.5">Category</th>
                      <th className="text-left p-2.5">Subgroup</th>
                      <th className="text-right p-2.5">n (AA+SC)</th>
                      <th className="text-right p-2.5">Est. (%)</th>
                      <th className="text-right p-2.5">95% SDR CI</th>
                      <th className="text-right p-2.5">p (raw)</th>
                      <th className="text-right p-2.5">q<sub>BH</sub></th>
                      <th className="text-left p-2.5">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#252C38]">
                    {filteredSubgroups.map((r) => {
                      const st = classifySubgroup(r)
                      return (
                      <tr key={`${r.dimension}-${r.subgroup}`} className="hover:bg-[#252C38]">
                        <td className="p-2.5 text-[#A3B0C2]">{r.dimension}</td>
                        <td className="p-2.5 font-medium text-[#E6E9EF]">{r.subgroup}</td>
                        <td className="p-2.5 text-right">{fmtInt(r.n_aa_sc)}</td>
                        <td className="p-2.5 text-right font-semibold">{r.hp_pct > 0 ? '+' : ''}{r.hp_pct.toFixed(2)}%</td>
                        <td className="p-2.5 text-right">[{r.hp_ci95_lo > 0 ? '+' : ''}{r.hp_ci95_lo.toFixed(2)}%, {r.hp_ci95_hi > 0 ? '+' : ''}{r.hp_ci95_hi.toFixed(2)}%]</td>
                        <td className="p-2.5 text-right font-mono">{r.p_raw_fmt}</td>
                        <td className="p-2.5 text-right font-mono">{r.q_bh_fmt}</td>
                        <td className="p-2.5 text-left whitespace-nowrap">
                          {st === 'fdr_sig' ? (
                            <span className="inline-flex items-center rounded-full bg-teal-500/15 px-2 py-0.5 text-[11px] font-medium text-teal-300 border border-teal-500/30">Significant (FDR)</span>
                          ) : st === 'nominal_only' ? (
                            <span className="inline-flex items-center rounded-full bg-amber-500/15 px-2 py-0.5 text-[11px] font-medium text-amber-300 border border-amber-500/30">Nominal only</span>
                          ) : (
                            <span className="inline-flex items-center rounded-full bg-slate-500/15 px-2 py-0.5 text-[11px] font-medium text-slate-300 border border-slate-500/30">Inconclusive</span>
                          )}
                        </td>
                      </tr>
                      )
                    })}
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
                <h2 className="text-[24px] font-bold text-[#E6E9EF]">Model Stability &amp; Robustness</h2>
                <span className="text-[12px] px-2.5 py-0.5 rounded-full bg-[#252C38] border border-[#3A4454] text-[#A3B0C2] font-medium">
                  Precomputed model explorer (not a live regression engine)
                </span>
              </div>
              <p className="text-[15px] text-[#A3B0C2] leading-relaxed">
                Test whether the main findings depend on specific modeling choices—such as survey weights, standard error methods (<TermTip term="SDR" label="SDR" /> vs. <TermTip term="HC3" label="HC3" />), full-time filters, hourly wages, or top-coded earners.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setOutcomeView('sc')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${outcomeView === 'sc' ? 'bg-[#2DA89E] text-[#0E141B] font-semibold' : 'bg-[#1C222B] border border-[#3A4454] text-[#C0CAD8]'}`}
              >
                AA vs. Some College
              </button>
              <button
                type="button"
                onClick={() => setOutcomeView('hs')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${outcomeView === 'hs' ? 'bg-[#243B55] text-[#E6E9EF]' : 'bg-[#1C222B] border border-[#3A4454] text-[#C0CAD8]'}`}
              >
                AA vs. High School
              </button>
              <button
                type="button"
                onClick={() => downloadCsv('robustness_matrix_r1_r9.csv', v4.econometrics_lab.robustness_matrix)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] text-[13px] font-medium text-[#E6E9EF]"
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

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 shadow-none space-y-4">
            <h3 className="text-[18px] font-bold text-[#E6E9EF]">Side-by-Side Model Comparator</h3>
            <div className="grid md:grid-cols-2 gap-4">
              {[{ spec: specA, setId: setSelectedSpecId, label: 'Model A' }, { spec: specB, setId: setCompareSpecId, label: 'Model B' }].map(({ spec, setId, label }) => {
                const meta = SPEC_META[spec.spec_id]
                return (
                  <div key={label} className="rounded-xl border border-[#2D3543] bg-[#252C38]/70 p-4 space-y-3">
                    <label className="block space-y-1">
                      <span className="text-[13px] font-semibold text-[#A3B0C2]">{label}</span>
                      <select
                        value={spec.spec_id}
                        onChange={(e) => setId(e.target.value)}
                        className="w-full rounded-lg border border-[#3A4454] bg-[#1C222B] px-3 py-2 text-[14px] font-medium text-[#E6E9EF]"
                      >
                        {v4.econometrics_lab.robustness_matrix.map((r) => (
                          <option key={r.spec_id} value={r.spec_id}>
                            {SPEC_META[r.spec_id]?.shortName ?? r.label} ({r.spec_id})
                          </option>
                        ))}
                      </select>
                    </label>
                    <p className="text-[14px] text-[#A3B0C2] leading-relaxed">{meta?.purpose}</p>
                    <div className="grid grid-cols-2 gap-3 text-[14px] tabular-nums pt-1">
                      <div className="rounded-lg bg-[#1C222B] border border-[#2D3543] p-3">
                        <span className="block text-[12px] text-[#A3B0C2]">AA vs. Some College</span>
                        <strong className="text-[18px] text-[#4FC3B9]">+{spec.aa_vs_sc_hp.toFixed(2)}%</strong>
                        <span className="block text-[12px] text-[#A3B0C2]">[{spec.aa_vs_sc_ci[0].toFixed(2)}%, {spec.aa_vs_sc_ci[1].toFixed(2)}%]</span>
                      </div>
                      <div className="rounded-lg bg-[#1C222B] border border-[#2D3543] p-3">
                        <span className="block text-[12px] text-[#A3B0C2]">AA vs. High School</span>
                        <strong className="text-[18px] text-[#E6E9EF]">+{spec.aa_vs_hs_hp.toFixed(2)}%</strong>
                        <span className="block text-[12px] text-[#A3B0C2]">[{spec.aa_vs_hs_ci[0].toFixed(2)}%, {spec.aa_vs_hs_ci[1].toFixed(2)}%]</span>
                      </div>
                    </div>
                    <div className="text-[13px] text-[#A3B0C2] flex flex-wrap gap-x-4 gap-y-1 tabular-nums">
                      <span>Sample: <strong>n = {fmtInt(spec.n_obs)}</strong></span>
                      <span>SE: <strong>{meta?.seNote ?? spec.se_type}</strong></span>
                      <span>R²: <strong>{spec.r2.toFixed(4)}</strong></span>
                    </div>
                    <Collapsible title="Technical equation" defaultOpen={false}>
                      <code className="block text-[12px] text-[#D4DBE6] break-words leading-relaxed font-mono">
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
              <h2 className="text-[24px] font-bold text-[#E6E9EF]">New England 6-State Comparison</h2>
              <p className="text-[15px] text-[#A3B0C2] leading-relaxed">
                Each state is estimated with the same harmonized formula (without Massachusetts-specific sub-state region controls) so cross-state comparisons are strictly apples-to-apples.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setNeOutcome('sc')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${neOutcome === 'sc' ? 'bg-[#2DA89E] text-[#0E141B] font-semibold' : 'bg-[#1C222B] border border-[#3A4454] text-[#C0CAD8]'}`}
              >
                AA vs. Some College
              </button>
              <button
                type="button"
                onClick={() => setNeOutcome('hs')}
                className={`px-3 py-1.5 rounded-lg text-[13px] font-medium ${neOutcome === 'hs' ? 'bg-[#243B55] text-[#E6E9EF]' : 'bg-[#1C222B] border border-[#3A4454] text-[#C0CAD8]'}`}
              >
                AA vs. High School
              </button>
              <button
                type="button"
                onClick={() => downloadCsv('new_england_6state_comparison_2024.csv', v4.ne_comparison)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] text-[13px] font-medium text-[#E6E9EF]"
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
            caption="Source: 2024 ACS 1-Year PUMS for CT, ME, MA, NH, RI, and VT (workers aged 25–64, PWGTP-weighted, harmonized specification without MA sub-state region dummies). Massachusetts shows +9.52% here rather than the +9.94% headline M3 estimate (which adds MA 6-region fixed effects). All intervals in this 6-state table use HC3 robust standard errors (z = 1.96; scripts/09_replicate_weights_and_ne.py). For MA (+9.52%), HC3 yields [+4.27%, +15.03%] (implied SE ≈ 0.02505), whereas Methodology & Model R4 report the official 80-replicate Census SDR CI [+4.99%, +14.25%] (SE = 0.02157, z = 1.96)."
          />

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] overflow-x-auto shadow-none">
            <table className="w-full text-[14px] tabular-nums">
              <thead className="bg-[#252C38] border-b border-[#2D3543] text-[#A3B0C2]">
                <tr>
                  <th className="text-left p-3 font-semibold">State</th>
                  <th className="text-right p-3 font-semibold">Sample (n)</th>
                  <th className="text-right p-3 font-semibold">Median HS (FTFY)</th>
                  <th className="text-right p-3 font-semibold">Median SC (FTFY)</th>
                  <th className="text-right p-3 font-semibold">Median AA (FTFY)</th>
                  <th className="text-right p-3 font-semibold">Adj. AA vs. SC (Harmonized)</th>
                  <th className="text-right p-3 font-semibold">Adj. AA vs. HS</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#252C38]">
                {v4.ne_comparison.map((s) => (
                  <tr key={s.state} className={s.state === 'MA' ? 'bg-[#193033] font-semibold' : 'hover:bg-[#252C38]'}>
                    <td className="p-3 text-[#E6E9EF]">{s.state === 'MA' ? 'Massachusetts (MA)' : s.state}</td>
                    <td className="p-3 text-right">{fmtInt(s.prime_worker_n)}</td>
                    <td className="p-3 text-right">{fmtUsd(s.hs_ftfy_med)}</td>
                    <td className="p-3 text-right">{fmtUsd(s.sc_ftfy_med)}</td>
                    <td className="p-3 text-right">{fmtUsd(s.aa_ftfy_med)}</td>
                    <td className="p-3 text-right text-[#4FC3B9]">+{s.aa_vs_sc_cond_hp_pct.toFixed(2)}%</td>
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
