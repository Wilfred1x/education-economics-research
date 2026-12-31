import { Download } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { REPO_URL, REPRODUCIBILITY_GUIDE_URL } from '../constants'
import { Callout, Collapsible } from '../components/ui'
import { downloadBlob, fmtInt, fmtUsd } from '../utils'

export function MethodologyPage() {
  const rec = v4.reconciliation_994_vs_952
  const tc = v4.econometrics_lab.topcoding_audit

  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          Methodology
        </h1>
        <p className="text-[16px] text-[#A3B0C2] prose-measure">
          Data sources and sample construction, the primary statistical model, model reconciliation, robustness checks, research limitations, and how to verify the committed results.
        </p>
      </div>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 space-y-4">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">1. Data sources and sample construction</h2>
        <p className="text-[15px] text-[#C0CAD8] leading-relaxed prose-measure">
          The primary analysis uses 2024 ACS 1-Year PUMS microdata for Massachusetts. The supplementary multiyear analysis uses pooled Massachusetts records from 2019 and 2021–2024. Those two samples answer different questions and are not interchangeable.
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-[14px] tabular-nums min-w-[560px]">
            <thead className="bg-[#252C38] border-y border-[#2D3543] text-[#A3B0C2]">
              <tr>
                <th className="text-left p-3 font-semibold">Sample / Source</th>
                <th className="text-right p-3 font-semibold">Count</th>
                <th className="text-left p-3 font-semibold">Role in Study</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#252C38]">
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 MA employed adults aged 25–64 (known education, wagp_real2024 ≥ $1,000, WKHP &gt; 0, WKWN &gt; 0)</td>
                <td className="p-3 text-right font-semibold">{fmtInt(v4.meta.sample_sizes.ma_2024_prime_workers_n)}</td>
                <td className="p-3 text-[#A3B0C2]">Primary 2024 earnings regression sample</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 MA adults aged 25–64 (employment model)</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.ma_2024_age_25_64_all)}</td>
                <td className="p-3 text-[#A3B0C2]">LPM (PWGTP-weighted, 80-rep SDR) and logit (unweighted MLE)</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 Massachusetts raw ACS rows</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.ma_2024_raw_rows)}</td>
                <td className="p-3 text-[#A3B0C2]">Starting population frame</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 MA full-time, full-year workers</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.ma_2024_ftfy_n)}</td>
                <td className="p-3 text-[#A3B0C2]">Stability check R5 and simulator wage baselines</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">Pooled ACS 1-Year PUMS (2019, 2021–2024; 2020 omitted)</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.pooled_all_rows_2019_2024)}</td>
                <td className="p-3 text-[#A3B0C2]">Supplementary multiyear descriptive trends</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">Census SDR replicate weights</td>
                <td className="p-3 text-right">{v4.meta.sample_sizes.replicate_weights_count}</td>
                <td className="p-3 text-[#A3B0C2]">Survey-design standard errors (PWGTP1–PWGTP80)</td>
              </tr>
            </tbody>
          </table>
        </div>
        <Collapsible title="Additional integrated sources">
          <p className="text-[14px] text-[#C0CAD8] leading-relaxed">
            Additional integrated sources (via FRED and data.gov): U.S. Census CPS ASEC real median household income (MEHOINUS{'{ST}'}A672N, constant 2025 C-CPI-U dollars), BEA 2024 Regional Price Parities ({'{ST}'}RPPALL, U.S. = 100), BLS LAUS unemployment ({'{ST}'}UR) and LFP (LBSSA{'{FIPS}'}), Census ACS 1-Year BA+ share (GCT1502{'{ST}'}), and U.S. Dept. of Education College Scorecard (140 MA institutions; latest.* snapshot—missing values: tuition 47, Pell 13, median debt 26, 10-yr earnings 14, 150% completion 27; API returns no vintage-year metadata). The National Atlas reports household income. The primary Massachusetts regressions report individual earnings.
          </p>
        </Collapsible>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 space-y-4">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">2. Primary statistical model</h2>
        <p className="text-[15px] text-[#C0CAD8] leading-relaxed prose-measure">
          Model M3 is the primary earnings specification. It estimates adjusted earnings associations for employed Massachusetts workers in 2024. The estimates are conditional associations, not causal returns.
        </p>
        <code className="block bg-[#14181F] border border-[#2D3543] rounded-lg p-3 text-[13px] font-mono break-words text-[#D4DBE6]">
          {rec.m3_with_region_fe.formula}
        </code>
        <p className="text-[14px] text-[#C0CAD8] leading-relaxed">
          Dependent variable is the natural log of real 2024 annual wage earnings. Dummy coefficients β are converted to exact percentage differences via <strong>(exp(β) − 1) × 100%</strong>. The primary contrast is associate degree versus some college, no degree: +{rec.m3_with_region_fe.aa_vs_sc_hp_pct.toFixed(2)}% (95% SDR CI [+{rec.m3_with_region_fe.aa_vs_sc_ci95_lo.toFixed(2)}%, +{rec.m3_with_region_fe.aa_vs_sc_ci95_hi.toFixed(2)}%], N = {fmtInt(rec.m3_with_region_fe.n_obs)}).
        </p>
        <Collapsible title="Halvorsen-Palmquist conversion, SDR standard errors, and the weeks-worked companion">
          <div className="space-y-3 text-[14px] text-[#D4DBE6]">
            <p className="leading-relaxed">
              Wages are adjusted using the Census ADJINC factor 1,015,250. Standard errors for the primary Massachusetts models use official Census successive difference replication. Reported 95% intervals use the large-sample normal multiplier 1.96; primary and subgroup coefficient p-values use a conservative t reference with 80 degrees of freedom. Paired between-subgroup Wald tests use the normal reference.
            </p>
            <code className="block bg-[#14181F] border border-[#2D3543] rounded-lg p-3 text-[13px] font-mono break-words">
              SDR SE = sqrt((4 / 80) × sum_r=1..80 (θ_r − θ_0)²)
            </code>
            <p className="leading-relaxed">
              A companion specification adds <code>ln(WKWN)</code> to the same M3 controls. On the 2024 Massachusetts sample (<em>N</em> = {fmtInt(v4.weeks_worked_model.n_obs)}), the associate-versus-some-college association is +{v4.weeks_worked_model.aa_vs_sc_hp_pct.toFixed(2)}% (95% SDR CI +{v4.weeks_worked_model.aa_vs_sc_ci95_lo.toFixed(2)}% to +{v4.weeks_worked_model.aa_vs_sc_ci95_hi.toFixed(2)}%) and the associate-versus-high-school association is +{v4.weeks_worked_model.aa_vs_hs_hp_pct.toFixed(2)}% (95% SDR CI +{v4.weeks_worked_model.aa_vs_hs_ci95_lo.toFixed(2)}% to +{v4.weeks_worked_model.aa_vs_hs_ci95_hi.toFixed(2)}%), with R² = {v4.weeks_worked_model.r2.toFixed(4)}. Standard errors use all 80 Census replicate weights. The earnings association remains positive and similar after controlling for weeks worked.
            </p>
            <code className="block bg-[#14181F] border border-[#2D3543] rounded-lg p-3 text-[13px] font-mono break-words">
              {v4.weeks_worked_model.formula}
            </code>
          </div>
        </Collapsible>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 space-y-4">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">3. Model reconciliation</h2>
        <p className="text-[16px] text-[#C0CAD8] leading-relaxed prose-measure">
          {rec.explanation}
        </p>
        <div className="grid md:grid-cols-2 gap-4 pt-1">
          <div className="rounded-xl border border-[#255754] bg-[#193033] p-4 space-y-1.5 tabular-nums">
            <p className="text-[13px] font-semibold text-[#4FC3B9]">Headline Model M3 (with 6-region fixed effects)</p>
            <p className="text-[28px] font-bold text-[#E6E9EF]">+{rec.m3_with_region_fe.aa_vs_sc_hp_pct.toFixed(2)}%</p>
            <p className="text-[13px] text-[#A3B0C2]">
              95% SDR CI: [+{rec.m3_with_region_fe.aa_vs_sc_ci95_lo.toFixed(2)}%, +{rec.m3_with_region_fe.aa_vs_sc_ci95_hi.toFixed(2)}%] · n = {fmtInt(rec.m3_with_region_fe.n_obs)} · R² = {rec.m3_with_region_fe.r2.toFixed(4)}
            </p>
          </div>
          <div className="rounded-xl border border-[#2D3543] bg-[#252C38] p-4 space-y-1.5 tabular-nums">
            <p className="text-[13px] font-semibold text-[#A3B0C2]">New England harmonized spec (no MA region dummies)</p>
            <p className="text-[28px] font-bold text-[#E6E9EF]">+{rec.ne_harmonized_no_region_fe.aa_vs_sc_hp_pct.toFixed(2)}%</p>
            <p className="text-[13px] text-[#A3B0C2]">
              95% SDR CI: [+{rec.ne_harmonized_no_region_fe.aa_vs_sc_ci95_lo.toFixed(2)}%, +{rec.ne_harmonized_no_region_fe.aa_vs_sc_ci95_hi.toFixed(2)}%] · n = {fmtInt(rec.ne_harmonized_no_region_fe.n_obs)} · R² = {rec.ne_harmonized_no_region_fe.r2.toFixed(4)}
            </p>
          </div>
        </div>
        <p className="text-[14px] text-[#A3B0C2] tabular-nums">
          Difference between specifications: <strong>{rec.delta_pp.toFixed(2)} percentage points</strong>.
        </p>
        <Collapsible title="Why two confidence intervals appear for +9.52%">
          <p className="text-[14px] text-[#C0CAD8] leading-relaxed">
            Both intervals are verified from repository code for the identical no-region-FE spec (+9.52%, β = 0.090944, n = 28,508, R² = 0.4218): the reconciliation card above and Model R4 report the official 80-replicate Census SDR interval [+4.99%, +14.25%] (SE = 0.02157, z = 1.96). The 6-state New England comparison table (scripts/09_replicate_weights_and_ne.py) uses HC3 robust standard errors across all six states, giving [+4.27%, +15.03%] (implied SE ≈ 0.02505, z = 1.96).
          </p>
        </Collapsible>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 space-y-4">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">4. Robustness and diagnostics</h2>
        <p className="text-[15px] text-[#C0CAD8] leading-relaxed prose-measure">
          Robustness checks test whether the primary adjusted earnings association depends on top-coding, sample restrictions, or alternative standard-error methods. The Findings page reports the full robustness matrix.
        </p>
        <Collapsible title="Top-coding and outlier audit">
          <p className="text-[14px] text-[#C0CAD8] leading-relaxed tabular-nums">
            In the 2024 Massachusetts regression sample, <strong>{fmtInt(tc.n_at_max)} observations ({tc.pct_at_max.toFixed(3)}% unweighted; {tc.pct_at_max_weighted.toFixed(3)}% weighted)</strong> report the official nominal WAGP replacement value of <strong>{fmtUsd(tc.official_replacement_nominal)}</strong> ({fmtUsd(tc.max_real2024_wagp)} real 2024 USD; official threshold {fmtUsd(tc.official_threshold_nominal)}). Because more than 1% of observations sit at the Census top-code replacement, both the unweighted and weighted 99th percentiles equal the maximum observed wage ({fmtUsd(tc.p99_real2024_wagp)}). 99th-percentile winsorizing therefore alters <strong>{fmtInt(tc.n_winsorized_99)} observations</strong> and provides no additional robustness evidence beyond the full sample (+{tc.m3_aa_full_hp.toFixed(2)}%). Excluding all {fmtInt(tc.n_at_max)} records at the replacement value (N = {fmtInt(tc.n_excl_top)}) leaves the associate degree estimate essentially unchanged (+{tc.m3_aa_excl_top_hp.toFixed(2)}%).
          </p>
        </Collapsible>
        <Collapsible title="5-fold cross-validation summary (M1–M3)">
          <div className="overflow-x-auto">
            <table className="w-full text-[13px] tabular-nums bg-[#1C222B] rounded-lg border border-[#2D3543] min-w-[520px]">
              <thead className="bg-[#252C38] border-b border-[#2D3543] text-[#A3B0C2]">
                <tr>
                  <th className="text-left p-2.5">Model</th>
                  <th className="text-right p-2.5">CV RMSE (mean)</th>
                  <th className="text-right p-2.5">CV RMSE (SD)</th>
                  <th className="text-right p-2.5">CV MAE (mean)</th>
                  <th className="text-right p-2.5">CV R² (mean)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#252C38]">
                {v4.econometrics_lab.cv5_results.map((c) => (
                  <tr key={c.model}>
                    <td className="p-2.5 font-semibold text-[#E6E9EF]">{c.model}</td>
                    <td className="p-2.5 text-right">{c.cv_rmse_mean.toFixed(4)}</td>
                    <td className="p-2.5 text-right">{c.cv_rmse_sd.toFixed(4)}</td>
                    <td className="p-2.5 text-right">{c.cv_mae_mean.toFixed(4)}</td>
                    <td className="p-2.5 text-right">{c.cv_r2_mean.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Collapsible>
      </section>

      <section className="space-y-3">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">5. Research limitations</h2>
        <Callout tone="amber" title="Uncertainty and limitations">
          <ul className="list-disc pl-5 space-y-1.5 text-[15px]">
            <li><strong>No causal claim:</strong> Cross-sectional regressions compare different people observed in the same year and cannot fully separate degree completion from unobserved ability, career motivation, prior academic preparation, or family wealth. Observed earnings differences do not establish causation.</li>
            <li><strong>Some college, no degree:</strong> This ACS cross-sectional category captures adults with some college credit and no degree, including both individuals who left college without a credential and some who may be currently enrolled or temporarily paused. It does not establish that every person in the group permanently left college.</li>
            <li><strong>Not intergenerational mobility:</strong> {v4.meta.disclaimers.mobility}</li>
            <li><strong>Small-group precision:</strong> Some subgroup cells in Massachusetts and smaller New England states (such as Rhode Island and Vermont) have wide confidence intervals crossing zero.</li>
            <li><strong>Primary versus supplementary samples:</strong> The primary estimates use the 2024 Massachusetts regression sample. The pooled 2019 and 2021–2024 records support supplementary multiyear descriptive analysis.</li>
            <li><strong>2020 omitted:</strong> The 2020 ACS 1-Year PUMS is excluded from trend series due to pandemic-era collection disruptions.</li>
          </ul>
        </Callout>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-[24px] font-bold text-[#E6E9EF]">6. Reproducibility</h2>
          <button
            type="button"
            onClick={() => downloadBlob(JSON.stringify(v4, null, 2), 'platform_data_v4.json', 'application/json')}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[#2DA89E] hover:bg-[#258f86] text-[#0E141B] font-semibold text-[13px]"
          >
            <Download className="w-4 h-4" aria-hidden="true" />
            Download platform_data_v4.json
          </button>
        </div>
        <p className="text-[15px] text-[#C0CAD8] leading-relaxed prose-measure">
          <code>make all</code> validates the committed outputs: it runs lint, the automated statistical tests, and the website build. It does not regenerate models from raw Census microdata. <code>make reproduce</code> requires the prepared raw microdata listed in the reproducibility guide and regenerates the statistical results.
        </p>
        <p className="text-[15px] text-[#C0CAD8] leading-relaxed">
          Full download, preparation, and verification steps are in the{' '}
          <a href={REPRODUCIBILITY_GUIDE_URL} target="_blank" rel="noreferrer" className="text-[#4FC3B9] hover:underline font-medium">
            reproducibility guide
          </a>
          .
        </p>
        <pre className="bg-[#14181F] text-[#D6DDE8] border border-[#2D3543] rounded-lg p-4 text-[13px] overflow-x-auto leading-relaxed">
{`git clone ${REPO_URL}.git
cd education-economics-research
make all`}
        </pre>
        <Collapsible title="Full regeneration commands">
          <pre className="bg-[#14181F] text-[#D6DDE8] border border-[#2D3543] rounded-lg p-4 text-[13px] overflow-x-auto leading-relaxed">
{`make acquire
# download and prepare the raw microdata listed in docs/reproducibility.md
make reproduce`}
          </pre>
        </Collapsible>
        <div className="flex flex-wrap gap-2 text-[14px]">
          <a href={`${REPO_URL}/actions`} target="_blank" rel="noreferrer" className="px-3.5 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] font-medium text-[#E6E9EF]">CI Checks</a>
          <a href={`${REPO_URL}/blob/main/CITATION.cff`} target="_blank" rel="noreferrer" className="px-3.5 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] font-medium text-[#E6E9EF]">CITATION.cff</a>
          <a href={`${REPO_URL}/blob/main/CHANGELOG.md`} target="_blank" rel="noreferrer" className="px-3.5 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] font-medium text-[#E6E9EF]">CHANGELOG.md</a>
          <a href={`${REPO_URL}/blob/main/LICENSE`} target="_blank" rel="noreferrer" className="px-3.5 py-1.5 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] font-medium text-[#E6E9EF]">MIT License</a>
        </div>
      </section>
    </div>
  )
}
