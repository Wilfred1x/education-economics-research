import { CheckCircle2, Download } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { MANUSCRIPT_VERSION, PLATFORM_VERSION, REPO_URL } from '../constants'
import { Callout, Collapsible } from '../components/ui'
import { downloadBlob, fmtInt, fmtUsd } from '../utils'

export function MethodologyPage() {
  const rec = v4.reconciliation_994_vs_952
  const tc = v4.econometrics_lab.topcoding_audit

  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          Methodology &amp; Reproducibility
        </h1>
        <p className="text-[16px] text-[#A3B0C2] prose-measure">
          How the datasets are constructed, how headline regression estimates are calculated and reconciled, what limitations apply, and how to verify every table locally.
        </p>
        <div className="flex flex-wrap gap-2 pt-1 text-[13px]">
          <span className="px-2.5 py-1 rounded-md bg-[#252C38] border border-[#2D3543] text-[#E6E9EF] font-medium">
            Platform v{PLATFORM_VERSION} · Working Paper v{MANUSCRIPT_VERSION} (Unpublished)
          </span>
          <span className="px-2.5 py-1 rounded-md bg-[#193033] border border-[#255754] text-[#4FC3B9] font-medium inline-flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
            Pure-NumPy QR Verified
          </span>
        </div>
      </div>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 shadow-none space-y-4">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">
          Reconciling +9.94% vs. +9.52% (Associate Degree vs. Some College)
        </h2>
        <p className="text-[16px] text-[#C0CAD8] leading-relaxed prose-measure">
          {rec.explanation}
        </p>
        <div className="grid md:grid-cols-2 gap-4 pt-1">
          <div className="rounded-xl border border-[#255754] bg-[#193033] p-4 space-y-1.5 tabular-nums">
            <p className="text-[13px] font-semibold text-[#4FC3B9]">Headline Model M3 (With 6-Region Fixed Effects)</p>
            <p className="text-[28px] font-bold text-[#E6E9EF]">+{rec.m3_with_region_fe.aa_vs_sc_hp_pct.toFixed(2)}%</p>
            <p className="text-[13px] text-[#A3B0C2]">
              95% SDR CI: [+{rec.m3_with_region_fe.aa_vs_sc_ci95_lo.toFixed(2)}%, +{rec.m3_with_region_fe.aa_vs_sc_ci95_hi.toFixed(2)}%] · n = {fmtInt(rec.m3_with_region_fe.n_obs)} · R² = {rec.m3_with_region_fe.r2.toFixed(4)}
            </p>
          </div>
          <div className="rounded-xl border border-[#2D3543] bg-[#252C38] p-4 space-y-1.5 tabular-nums">
            <p className="text-[13px] font-semibold text-[#A3B0C2]">New England Harmonized Spec (No MA Region Dummies)</p>
            <p className="text-[28px] font-bold text-[#E6E9EF]">+{rec.ne_harmonized_no_region_fe.aa_vs_sc_hp_pct.toFixed(2)}%</p>
            <p className="text-[13px] text-[#A3B0C2]">
              95% SDR CI: [+{rec.ne_harmonized_no_region_fe.aa_vs_sc_ci95_lo.toFixed(2)}%, +{rec.ne_harmonized_no_region_fe.aa_vs_sc_ci95_hi.toFixed(2)}%] · n = {fmtInt(rec.ne_harmonized_no_region_fe.n_obs)} · R² = {rec.ne_harmonized_no_region_fe.r2.toFixed(4)}
            </p>
          </div>
        </div>
        <p className="text-[14px] text-[#A3B0C2] tabular-nums">
          Difference between specifications: <strong>{rec.delta_pp.toFixed(2)} percentage points</strong>.
        </p>
        <p className="text-[13px] text-[#A3B0C2] leading-relaxed rounded-lg bg-[#262116] border border-[#5E471A] px-3.5 py-2.5">
          <strong>Why two confidence intervals appear for +9.52%:</strong> Both intervals are verified from repository code for the identical no-region-FE spec (+9.52%, β = 0.090944, n = 28,508, R² = 0.4218): the reconciliation card above and Model R4 report the <strong>official 80-replicate Census SDR</strong> interval <strong>[+4.99%, +14.25%]</strong> (<code>SE = 0.02157</code>, z = 1.96). The 6-state New England comparison table (<code>scripts/09_replicate_weights_and_ne.py</code>) uses <strong>HC3 robust standard errors</strong> across all six states, giving <strong>[+4.27%, +15.03%]</strong> (implied SE ≈ 0.02505, z = 1.96).
        </p>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 shadow-none space-y-4">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">Datasets &amp; Sample Construction</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-[14px] tabular-nums">
            <thead className="bg-[#252C38] border-y border-[#2D3543] text-[#A3B0C2]">
              <tr>
                <th className="text-left p-3 font-semibold">Sample / Source</th>
                <th className="text-right p-3 font-semibold">Count</th>
                <th className="text-left p-3 font-semibold">Role in Study</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#252C38]">
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">Pooled ACS 1-Year PUMS (2019, 2021–2024; 2020 omitted)</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.pooled_all_rows_2019_2024)}</td>
                <td className="p-3 text-[#A3B0C2]">Multi-year descriptive trends</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 Massachusetts raw ACS rows</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.ma_2024_raw_rows)}</td>
                <td className="p-3 text-[#A3B0C2]">Starting population frame</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 MA adults aged 25–64 (employment model)</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.ma_2024_age_25_64_all)}</td>
                <td className="p-3 text-[#A3B0C2]">LPM (PWGTP-weighted, 80-rep SDR) &amp; Logit (unweighted MLE)</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 MA working adults aged 25–64 (wagp_real2024 ≥ $1,000)</td>
                <td className="p-3 text-right font-semibold">{fmtInt(v4.meta.sample_sizes.ma_2024_prime_workers_n)}</td>
                <td className="p-3 text-[#A3B0C2]">Employed, known edu_tier, real 2024 wage ≥ $1,000 (not nominal WAGP)</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">2024 MA full-time, full-year workers</td>
                <td className="p-3 text-right">{fmtInt(v4.meta.sample_sizes.ma_2024_ftfy_n)}</td>
                <td className="p-3 text-[#A3B0C2]">Stability check R5 &amp; simulator wage baselines</td>
              </tr>
              <tr>
                <td className="p-3 font-medium text-[#E6E9EF]">Census SDR replicate weights</td>
                <td className="p-3 text-right">{v4.meta.sample_sizes.replicate_weights_count}</td>
                <td className="p-3 text-[#A3B0C2]">Survey-design standard errors (PWGTP1–PWGTP80)</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="text-[13px] text-[#A3B0C2]">
          Additional integrated sources (via FRED &amp; data.gov): U.S. Census CPS ASEC real median household income (MEHOINUS{'{ST}'}A672N, constant 2025 C-CPI-U dollars), BEA 2024 Regional Price Parities ({'{ST}'}RPPALL, U.S. = 100), BLS LAUS unemployment ({'{ST}'}UR) &amp; LFP (LBSSA{'{FIPS}'}), Census ACS 1-Year BA+ share (GCT1502{'{ST}'}), and U.S. Dept. of Education College Scorecard (140 MA institutions; latest.* snapshot—missing values: tuition 47, Pell 13, median debt 26, 10-yr earnings 14, 150% completion 27; API returns no vintage-year metadata).
        </p>
      </section>

      <section className="space-y-3">
        <h2 className="text-[24px] font-bold text-[#E6E9EF]">Econometric Specifications &amp; Diagnostics</h2>

        <Collapsible title="Primary Earnings Model (M3) & Halvorsen-Palmquist Conversion" defaultOpen>
          <div className="space-y-3 text-[14px] text-[#D4DBE6]">
            <code className="block bg-[#1C222B] border border-[#2D3543] rounded-lg p-3 text-[13px] font-mono break-words">
              {rec.m3_with_region_fe.formula}
            </code>
            <p className="leading-relaxed">
              Dependent variable is natural log of real 2024 annual wage earnings (adjusted using Census ADJINC factor 1,015,250). Dummy coefficients β are converted to exact percentage differences via <strong>(exp(β) − 1) × 100%</strong>.
            </p>
            <code className="block bg-[#1C222B] border border-[#2D3543] rounded-lg p-3 text-[13px] font-mono break-words">
              SDR SE = sqrt((4 / 80) × sum_r=1..80 (θ_r − θ_0)²)
            </code>
            <p className="leading-relaxed">
              A companion specification adds <code>ln(WKWN)</code> to the same M3 controls. On the 2024 Massachusetts sample (<em>N</em> = {fmtInt(v4.weeks_worked_model.n_obs)}), the associate-versus-some-college association is +{v4.weeks_worked_model.aa_vs_sc_hp_pct.toFixed(2)}% (95% SDR CI +{v4.weeks_worked_model.aa_vs_sc_ci95_lo.toFixed(2)}% to +{v4.weeks_worked_model.aa_vs_sc_ci95_hi.toFixed(2)}%) and the associate-versus-high-school association is +{v4.weeks_worked_model.aa_vs_hs_hp_pct.toFixed(2)}% (95% SDR CI +{v4.weeks_worked_model.aa_vs_hs_ci95_lo.toFixed(2)}% to +{v4.weeks_worked_model.aa_vs_hs_ci95_hi.toFixed(2)}%), with R² = {v4.weeks_worked_model.r2.toFixed(4)}. Standard errors use all 80 Census replicate weights. The earnings association remains positive and similar after controlling for weeks worked. These estimates are conditional associations, not causal returns.
            </p>
            <code className="block bg-[#1C222B] border border-[#2D3543] rounded-lg p-3 text-[13px] font-mono break-words">
              {v4.weeks_worked_model.formula}
            </code>
          </div>
        </Collapsible>

        <Collapsible title="Top-Coding & Outlier Audit">
          <p className="text-[14px] text-[#C0CAD8] leading-relaxed tabular-nums">
            In the 2024 Massachusetts regression sample, <strong>{fmtInt(tc.n_at_max)} observations ({tc.pct_at_max.toFixed(2)}%)</strong> sit at the nominal Census wage cap of <strong>{fmtUsd(tc.max_nominal_wagp_2024)}</strong>. Excluding top-coded observations leaves the associate degree estimate essentially unchanged (+{tc.m3_aa_excl_top_hp.toFixed(2)}% vs. +{tc.m3_aa_full_hp.toFixed(2)}% full sample; 99th-percentile winsorizing also yields +{tc.m3_aa_winsor99_hp.toFixed(2)}%).
          </p>
        </Collapsible>

        <Collapsible title="5-Fold Cross-Validation Summary (M1–M3)">
          <div className="overflow-x-auto">
            <table className="w-full text-[13px] tabular-nums bg-[#1C222B] rounded-lg border border-[#2D3543]">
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

      <Callout tone="amber" title="Uncertainty & Limitations">
        <ul className="list-disc pl-5 space-y-1.5 text-[15px]">
          <li><strong>No causal claim:</strong> Cross-sectional regressions compare different people observed in the same year and cannot fully separate degree effects from unobserved ability, career motivation, prior academic preparation, or family wealth.</li>
          <li><strong>Not intergenerational mobility:</strong> {v4.meta.disclaimers.mobility}</li>
          <li><strong>Small-group precision:</strong> Some subgroup cells in Massachusetts and smaller New England states (such as Rhode Island and Vermont) have wide confidence intervals crossing zero.</li>
          <li><strong>2020 omitted:</strong> The 2020 ACS 1-Year PUMS is excluded from trend series due to pandemic-era collection disruptions.</li>
        </ul>
      </Callout>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 shadow-none space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-[24px] font-bold text-[#E6E9EF]">Open Reproducibility</h2>
          <button
            type="button"
            onClick={() => downloadBlob(JSON.stringify(v4, null, 2), 'platform_data_v4.json', 'application/json')}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[#2DA89E] hover:bg-[#258f86] text-[#0E141B] font-semibold text-[13px] font-medium"
          >
            <Download className="w-4 h-4" aria-hidden="true" />
            Download platform_data_v4.json
          </button>
        </div>
        <pre className="bg-slate-900 text-slate-100 rounded-lg p-4 text-[13px] overflow-x-auto leading-relaxed">
{`git clone ${REPO_URL}.git
cd education-economics-research
make all
cd web-react && npm install && npm run build`}
        </pre>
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
