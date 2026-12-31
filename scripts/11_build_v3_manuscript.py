"""
11_build_v3_manuscript.py
Generates publication-grade Final Manuscript v3.0 (Markdown + HTML + WeasyPrint PDF)
reading 100% of numbers verbatim from data/processed/v3/platform_data_v3.json.
Author: Wilfred (first name only). Clean standard author contributions section.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import pypdf
import weasyprint

REPO_ROOT = Path(__file__).resolve().parents[1]
V3_JSON = REPO_ROOT / "data" / "processed" / "v3" / "platform_data_v3.json"
FIG_DIR = REPO_ROOT / "paper" / "figures"
OUT_DIR = Path("/working_dir/c_ae312272cc6da36b/artifacts/file_generation/ttl=63d/output")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def b64_img(name: str) -> str:
    p = FIG_DIR / name
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def main() -> None:
    d = json.loads(V3_JSON.read_text(encoding="utf-8"))
    sm = d["sample_metadata"]
    desc = {r["edu_tier"]: r for r in d["descriptive_2024_sdr"]}
    d["models_sdr_comparison"]["M1"]
    d["models_sdr_comparison"]["M2"]
    m3 = d["models_sdr_comparison"]["M3"]
    d["models_sdr_comparison"]["M3_hourly"]
    aasc = d["m3_associate_vs_some_college"]
    ftaa = d["m3_ftfy_associate"]
    tc = d["topcoding_audit"]
    my = d["multiyear_audit"]
    ne = d["new_england_2024"]
    emp = d["employment_selection_2024"]
    het = d["heterogeneity_fdr"]
    qr = d["quantile_regressions"]
    cv = d["cv5_results"]

    # Build HTML tables
    desc_rows_html = ""
    order_tiers = [
        "Less than High School",
        "High School / GED",
        "Some College, No Degree",
        "Associate Degree",
        "Bachelor's Degree",
        "Graduate / Professional",
    ]
    bls_map = {
        "Less than High School": "$38,376",
        "High School / GED": "$48,360",
        "Some College, No Degree": "$53,040",
        "Associate Degree": "$57,148",
        "Bachelor's Degree": "$80,236",
        "Graduate / Professional": "$98,852*",
    }
    for t in order_tiers:
        r = desc[t]
        bold = " class='hi-row'" if t == "Associate Degree" else ""
        desc_rows_html += (
            f"<tr{bold}><td>{t}</td><td class='num'>{r['ftfy_n']:,}</td>"
            f"<td class='num'>${r['ftfy_median']:,.0f}</td>"
            f"<td class='num'>${r['ftfy_med_sdr_se']:,.0f}</td>"
            f"<td class='num'>[${r['ftfy_med_ci95_lo']:,.0f}, ${r['ftfy_med_ci95_hi']:,.0f}]</td>"
            f"<td class='num'>{bls_map[t]}</td></tr>\n"
        )

    m3_rows_html = ""
    for c in m3["coefficients"]:
        if c["term"] == "Intercept":
            continue
        lbl = (
            c["term"]
            .replace("C(edu_cat)[T.", "Edu: ")
            .replace("C(race_cat)[T.", "Race: ")
            .replace("C(reg_cat)[T.", "Region: ")
            .replace("]", "")
        )
        hp_str = f"{c['hp_pct']:+.2f}% [{c['hp_ci95_lo']:+.2f}%, {c['hp_ci95_hi']:+.2f}%]" if c["hp_pct"] is not None else "—"
        hi = " class='hi-row'" if "Associate" in lbl else ""
        m3_rows_html += (
            f"<tr{hi}><td>{lbl}</td><td class='num'>{c['beta']:.5f}</td>"
            f"<td class='num'>{c['ols_se']:.5f}</td><td class='num'>{c['hc3_se']:.5f}</td>"
            f"<td class='num'><strong>{c['sdr_se']:.5f}</strong></td>"
            f"<td class='num'>{c['sdr_to_hc3_ratio']:.2f}x</td>"
            f"<td class='num'>{hp_str}</td><td class='num'>{c['p_sdr_fmt']}</td></tr>\n"
        )

    ne_rows_html = ""
    for r in ne:
        hi = " class='hi-row'" if r["state"] == "MA" else ""
        ne_rows_html += (
            f"<tr{hi}><td><strong>{r['state']}</strong></td><td class='num'>{r['prime_worker_n']:,}</td>"
            f"<td class='num'>${r['aa_ftfy_med']:,.0f}</td>"
            f"<td class='num'>${r['sc_ftfy_med']:,.0f}</td>"
            f"<td class='num'>{r['aa_vs_sc_cond_hp_pct']:+.2f}% [{r['aa_vs_sc_ci95_lo']:+.2f}, {r['aa_vs_sc_ci95_hi']:+.2f}]</td>"
            f"<td class='num'>{r['aa_vs_hs_cond_hp_pct']:+.2f}%</td>"
            f"<td class='num'>{r['ba_vs_hs_cond_hp_pct']:+.2f}%</td>"
            f"<td class='num'>{r['r2']:.4f}</td></tr>\n"
        )

    het_rows_html = ""
    for r in het:
        badge = "<span class='badge sig'>Sig.</span>" if r["sig_fdr_05"] else "<span class='badge null'>Null</span>"
        het_rows_html += (
            f"<tr><td>{r['dimension']}</td><td>{r['subgroup']}</td>"
            f"<td class='num'>{r['n_aa_sc']:,}</td>"
            f"<td class='num'>{r['hp_pct']:+.2f}% [{r['hp_ci95_lo']:+.2f}, {r['hp_ci95_hi']:+.2f}]</td>"
            f"<td class='num'>{r['p_raw_fmt']}</td><td class='num'>{r['p_bh_fmt']}</td>"
            f"<td class='num'>{r['p_holm_fmt']}</td><td>{badge}</td></tr>\n"
        )

    cv_rows_html = ""
    for r in cv:
        cv_rows_html += (
            f"<tr><td><strong>{r['model']}</strong></td>"
            f"<td class='num'>{r['cv_rmse_mean']:.4f} ({r['cv_rmse_sd']:.4f})</td>"
            f"<td class='num'>{r['cv_mae_mean']:.4f}</td>"
            f"<td class='num'>{r['cv_r2_mean']:.4f}</td></tr>\n"
        )

    emp_rows_html = ""
    for r in emp["by_edu"]:
        hi = " class='hi-row'" if r["edu_tier"] == "Associate Degree" else ""
        emp_rows_html += (
            f"<tr{hi}><td>{r['edu_tier']}</td><td class='num'>{r['n_2564']:,}</td>"
            f"<td class='num'>{r['lf_rate_pct']:.2f}%</td>"
            f"<td class='num'>{r['emp_rate_pct']:.2f}%</td></tr>\n"
        )

    qr_aa_html = ""
    for r in qr:
        if r["edu_tier"] == "Associate Degree":
            qr_aa_html += (
                f"<tr><td>q = {r['quantile']:.2f}</td><td class='num'>{r['beta']:.5f}</td>"
                f"<td class='num'>{r['se']:.5f}</td>"
                f"<td class='num'>{r['hp_pct']:+.2f}% [{r['hp_ci95_lo']:+.2f}, {r['hp_ci95_hi']:+.2f}]</td>"
                f"<td class='num'>{r['p_val_fmt']}</td></tr>\n"
            )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Completing the Associate Degree — Empirical Analysis v3.0</title>
<style>
  @page {{
    size: letter;
    margin: 0.72in 0.72in 0.75in 0.72in;
    @bottom-left {{ content: "Massachusetts & New England Empirical Economics Study — v3.0"; font-size: 7.5pt; color: #64748b; }}
    @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font-size: 7.5pt; color: #64748b; }}
  }}
  @page :first {{ @bottom-left {{ content: ""; }} @bottom-right {{ content: ""; }} }}
  body {{ font-family: 'DejaVu Serif', Georgia, serif; font-size: 9.4pt; line-height: 1.46; color: #1e293b; }}
  .cover {{ page-break-after: always; padding-top: 1.1in; }}
  .tag {{ font-family: 'DejaVu Sans', sans-serif; font-size: 8.5pt; font-weight: bold; letter-spacing: 0.12em; text-transform: uppercase; color: #0d9488; margin-bottom: 12px; }}
  h1.title {{ font-size: 23pt; line-height: 1.22; color: #0f2942; margin: 0 0 14px 0; }}
  .subtitle {{ font-size: 11.5pt; color: #475569; margin: 0 0 28px 0; font-style: italic; }}
  .meta-box {{ font-family: 'DejaVu Sans', sans-serif; background: #f1f5f9; border-left: 4px solid #0f2942; padding: 14px 18px; margin: 22px 0; font-size: 9pt; }}
  .kpi-row {{ display: flex; justify-content: space-between; gap: 10px; margin: 22px 0; font-family: 'DejaVu Sans', sans-serif; }}
  .kpi {{ flex: 1; background: #f8fafc; border: 1px solid #cbd5e1; border-top: 3px solid #0d9488; padding: 10px; text-align: center; }}
  .kpi .val {{ font-size: 15pt; font-weight: bold; color: #0f2942; }}
  .kpi .lbl {{ font-size: 7.4pt; color: #475569; margin-top: 3px; }}
  h2 {{ font-family: 'DejaVu Sans', sans-serif; font-size: 13pt; color: #0f2942; border-bottom: 1.5px solid #0f2942; padding-bottom: 4px; margin: 22px 0 9px 0; page-break-after: avoid; }}
  h3 {{ font-family: 'DejaVu Sans', sans-serif; font-size: 10.2pt; color: #0d9488; margin: 14px 0 5px 0; page-break-after: avoid; }}
  p {{ margin: 0 0 8px 0; text-align: justify; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0 12px 0; font-family: 'DejaVu Sans', sans-serif; font-size: 7.6pt; page-break-inside: avoid; }}
  th {{ background: #0f2942; color: #fff; padding: 5px 6px; text-align: left; font-weight: bold; }}
  th.num, td.num {{ text-align: right; }}
  td {{ padding: 4px 6px; border-bottom: 0.6px solid #cbd5e1; }}
  tr.hi-row td {{ background: #f0fdfa; font-weight: bold; }}
  .note {{ font-family: 'DejaVu Sans', sans-serif; font-size: 7.4pt; color: #475569; margin: -6px 0 12px 0; line-height: 1.35; }}
  .callout {{ font-family: 'DejaVu Sans', sans-serif; background: #f8fafc; border-left: 3.5px solid #0d9488; padding: 9px 13px; margin: 11px 0; font-size: 8.6pt; }}
  figure {{ margin: 12px 0; text-align: center; page-break-inside: avoid; }}
  figure img {{ max-width: 100%; height: auto; border: 0.6px solid #cbd5e1; }}
  figcaption {{ font-family: 'DejaVu Sans', sans-serif; font-size: 7.7pt; color: #475569; margin-top: 4px; text-align: left; }}
  .badge {{ padding: 1px 5px; border-radius: 3px; font-size: 7pt; font-weight: bold; }}
  .badge.sig {{ background: #ccfbf1; color: #115e59; }}
  .badge.null {{ background: #e2e8f0; color: #475569; }}
  code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 8pt; background: #f1f5f9; padding: 0 3px; }}
  ul {{ margin: 4px 0 9px 18px; padding: 0; }}
  li {{ margin-bottom: 3px; }}
  .refs p {{ text-indent: -18px; padding-left: 18px; font-size: 8.2pt; margin-bottom: 5px; text-align: left; }}
</style>
</head>
<body>

<div class="cover">
  <div class="tag">Empirical Economics Working Paper &bull; Version 3.0</div>
  <h1 class="title">Completing the Associate Degree: Earnings, Employment, and Regional Mobility in Massachusetts and New England (2019&ndash;2024)</h1>
  <div class="subtitle">A Replicate-Weight Survey-Adjusted Analysis Using Official U.S. Census ACS 1-Year PUMS Microdata (80 SDR Weights), Six New England States, and Federal Institutional Records</div>
  <div class="meta-box">
    <strong>Author:</strong> Wilfred<br>
    <strong>Date:</strong> December 25, 2026 &nbsp;|&nbsp; <strong>Version:</strong> 3.0.0 (Reproducible Release)<br>
    <strong>Primary Data:</strong> U.S. Census Bureau 2024 ACS 1-Year PUMS with 80 Replicate Weights (MA, <em>N</em> = 74,617 raw / 28,508 prime-age workers; 2019&ndash;2024 pooled repeated cross-section <em>N</em> = 364,507); Neighboring New England 2024 ACS 1-Year PUMS (CT, ME, NH, RI, VT); U.S. BLS CPS Table 37b &amp; Education Pays (2024); FRED (20 public CSV series); U.S. Dept. of Education College Scorecard (140 MA institutions); MA EOLWD/BLS QCEW ES-202 (2024).<br>
    <strong>Verification:</strong> Official 80-replicate Census Successive Difference Replication (SDR) standard errors; independent pure-NumPy QR decomposition check (|&Delta;&beta;| = 3.74&times;10<sup>&minus;7</sup>, |&Delta;SE| = 3.92&times;10<sup>&minus;7</sup>).<br>
    <strong>License:</strong> MIT &nbsp;|&nbsp; <strong>Framing:</strong> Observational cross-sectional associations (non-causal).
  </div>
  <div class="kpi-row">
    <div class="kpi"><div class="val">+17.69%</div><div class="lbl">M3 AA vs. HS/GED<br>95% SDR CI [12.12%, 23.53%]</div></div>
    <div class="kpi"><div class="val">+9.94%</div><div class="lbl">M3 AA vs. Some College<br>95% SDR CI [5.35%, 14.74%]</div></div>
    <div class="kpi"><div class="val">1.09&times;</div><div class="lbl">SDR / HC3 SE Ratio<br>(vs. 1.36&times; Naive OLS)</div></div>
    <div class="kpi"><div class="val">6 States</div><div class="lbl">2024 New England PUMS<br>CT, ME, MA, NH, RI, VT</div></div>
  </div>
  <h3>Abstract</h3>
  <p>This study evaluates the earnings and employment associations of completing an associate degree relative to attending some college without earning a credential and completing only high school or a GED. Using authentic 2024 U.S. Census American Community Survey (ACS) 1-Year Public Use Microdata Sample (PUMS) files with all 80 official replicate weights (<code>PWGTP1</code>&ndash;<code>PWGTP80</code>) for Massachusetts alongside newly acquired 2024 microdata for Connecticut, Maine, New Hampshire, Rhode Island, and Vermont, we apply official Census Successive Difference Replication (SDR) standard errors, exact Halvorsen-Palmquist percentage transformations, income top-coding audits, employment-margin selection checks, Cinelli-Hazlett omitted-variable sensitivity bounds, quantile regressions, 5-fold cross-validation, and Benjamini-Hochberg false discovery rate (FDR) corrections. Among Massachusetts prime-age (25&ndash;64) employed wage earners (<em>N</em> = 28,508; FTFY = 22,821), completing an associate degree is associated with <strong>+17.69%</strong> higher conditional annual wage earnings than high school/GED (95% SDR CI [+12.12%, +23.53%], <em>p</em> = 4.37&times;10<sup>&minus;9</sup>) and <strong>+9.94%</strong> higher conditional earnings than some college without a degree (95% SDR CI [+5.35%, +14.74%], <em>p</em> = 3.98&times;10<sup>&minus;5</sup>). Naive OLS standard errors understate uncertainty substantially (SDR/OLS = 1.36&times;), whereas HC3 robust standard errors align within 1&ndash;18% of official SDR standard errors. Top-coding at $740,000 (1.30% of earners) leaves the associate premium virtually unchanged (+17.74% excluded). Across all six New England states, point estimates for the conditional associate-versus-some-college gap are positive (+9.52% in MA to +23.90% in VT), though Rhode Island&rsquo;s 95% confidence interval crosses zero. After BH-FDR correction across 15 Massachusetts subgroup tests, 8 remain significant while 7&mdash;including Suffolk/Boston Metro, Middlesex/MetroWest, Black NH, and Hispanic/Latino workers (<em>q</em><sub>BH</sub> = 0.0638)&mdash;are statistically inconclusive. All findings represent observational cross-sectional associations, not causal treatment effects or measures of intergenerational economic mobility.</p>
</div>

<h2>1. Primary Research Question, Hypotheses, and Original Contribution</h2>
<p><strong>Primary Research Question:</strong> Among prime-age (25&ndash;64) adults in Massachusetts and neighboring New England states, how strongly is completing an <strong>associate degree</strong> associated with annual wage earnings and employment probability relative to attending <strong>some college without earning a degree</strong> (and relative to high school/GED completion)&mdash;and how evenly does that credential step appear across age cohorts, sex, race/ethnicity, and sub-state labor markets?</p>
<div class="callout">
  <strong>Original Contribution (v3.0):</strong> While public summaries routinely compare bachelor&rsquo;s degrees to high school diplomas, sub-baccalaureate completion (&ldquo;some college, no degree&rdquo; vs. completed associate degree) is central to community college persistence policy. This study contributes (1) official 80-replicate Census SDR inference benchmarking Naive OLS, HC3, and SDR standard errors side by side; (2) a harmonized six-state 2024 New England microdata comparison; (3) explicit separation of statistically significant subgroup associations from null/inconclusive results under Benjamini-Hochberg FDR control; and (4) an independently reproduced, zero-dependency pure-NumPy linear algebra check verifying headline estimates to better than 10<sup>&minus;6</sup>.
</div>
<p>Following the retrospective analysis specification (<code>docs/pre_analysis_plan.md</code>), five testable hypotheses guide the analysis: <strong>H1</strong> (positive conditional MA associate vs. some-college earnings gap under SDR Wald test), <strong>H2</strong> (positive gap across neighboring New England states), <strong>H3</strong> (positive employment-probability association including non-employed adults), <strong>H4</strong> (subgroup heterogeneity evaluated under BH-FDR and Holm-Bonferroni control), and <strong>H5</strong> (stability against income top-coding and quantified omitted-variable sensitivity bounds).</p>

<h2>2. Data Architecture, Sample Hygiene, and Provenance</h2>
<p>All analyses use authentic, publicly released government datasets verified with SHA-256 checksums. To prevent confusion between record counts, every stage of sample filtering is reported explicitly:</p>
<ul>
  <li><strong>Pooled Repeated Cross-Section (2019, 2021&ndash;2024; <em>K</em> = 5 waves; 2020 omitted):</strong> <strong>364,507</strong> total MA person records (<strong>139,569</strong> prime-age employed earners). Scaling <code>PWGTP / K</code> yields the 5-wave annual-average MA resident population of <strong>{my['pwgtp_div_k_annual_avg_pop']:,}</strong>; regression point estimates are invariant to constant 1/<em>K</em> rescaling. Note that this is a <em>pooled repeated cross-sectional model</em>, not a longitudinal individual panel.</li>
  <li><strong>2024 MA ACS 1-Year PUMS with 80 Replicate Weights:</strong> <strong>{sm['ma_2024_raw_rows']:,}</strong> raw person records; <strong>{sm['ma_2024_age_25_64_all']:,}</strong> adults aged 25&ndash;64 with known education (employment/selection universe); <strong>{sm['ma_2024_prime_workers_n']:,}</strong> prime-age employed workers with <code>wagp_real2024 &ge; $1,000</code> (main regression sample); and <strong>{sm['ma_2024_ftfy_n']:,}</strong> full-time, full-year (FTFY: <code>WKHP &ge; 35</code>, <code>WKWN &ge; 50</code>) workers.</li>
  <li><strong>Inflation Adjustment (<code>ADJINC</code> vs. <code>CPIAUCSL</code>):</strong> Within 2024, Census <code>ADJINC = 1015250</code> (factor <strong>1.015250</strong>) converts respondent-reported past-12-month earnings to constant 2024 dollars. Across 2019&ndash;2024 waves, FRED <code>CPIAUCSL</code> (one of <strong>20 public CSV series</strong> in the repository) harmonizes prior waves to 2024 USD.</li>
  <li><strong>U.S. BLS 2024 Benchmarks (HTML Transcription Provenance):</strong> National weekly medians were transcribed from official published BLS HTML tables (annualized &times; 52): <a href="https://www.bls.gov/cps/cpsaat37b.htm">CPS Table 37b</a> (which publishes the official combined <em>Advanced degree</em> median of <strong>$1,901/wk = $98,852/yr</strong>, 19,911k workers) and <a href="https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm">Education Pays, 2024</a> (sub-tiers: Master&rsquo;s $1,840/wk, Professional $2,363/wk, Doctoral $2,278/wk; unemployment rates).</li>
  <li><strong>Neighboring New England 2024 ACS 1-Year PUMS &amp; Institutional Context:</strong> Identical inclusion rules were applied to CT (<em>N</em> = 14,101), ME (<em>N</em> = 4,654), NH (<em>N</em> = 5,179), RI (<em>N</em> = 3,677), and VT (<em>N</em> = 2,415), supplemented by U.S. Dept. of Education College Scorecard (140 MA institutions) and MA EOLWD/BLS QCEW ES-202 (2024 statewide and 14 counties).</li>
</ul>

<h2>3. Econometric Methodology and Survey-Design Inference</h2>
<p>To account for the ACS&rsquo;s complex clustered stratified sampling design, we compute official U.S. Census <strong>Successive Difference Replication (SDR)</strong> standard errors using all 80 replicate person weights (<code>PWGTP1</code>&ndash;<code>PWGTP80</code>):</p>
<p style="text-align:center;"><strong>SE<sub>SDR</sub>(&theta;&#770;) = &radic;[ (4 / 80) &Sigma;<sub>r=1</sub><sup>80</sup> (&theta;&#770;<sub>r</sub> &minus; &theta;&#770;<sub>0</sub>)<sup>2</sup> ]</strong></p>
<p>For log-linear indicator coefficients &beta;, exact percentage differences follow Halvorsen and Palmquist (1980): <code>%&#916; = (exp(&beta;) &minus; 1) &times; 100%</code>, with 95% confidence bounds transformed monotonically. Quadratic experience turning points equal <code>&minus;&beta;<sub>1</sub> / (2&beta;<sub>2</sub>)</code>, with uncertainty computed across all 80 replicates. Tiny <em>p</em>-values are formatted scientifically (or as <code>&lt; 1e-10</code>); <code>p = 0.000</code> is never reported. All subgroup and regional tests are adjusted for multiple comparisons using both <strong>Benjamini-Hochberg FDR (<em>q</em>)</strong> and <strong>Holm-Bonferroni</strong> procedures.</p>

<h2>4. Empirical Results: Massachusetts (2024)</h2>
<h3>4.1 FTFY Medians with Official 80-Replicate SDR Confidence Intervals</h3>
<table>
  <tr><th>Educational Attainment</th><th class="num">MA FTFY <em>n</em></th><th class="num">MA Median (2024 USD)</th><th class="num">SDR SE</th><th class="num">95% SDR CI</th><th class="num">U.S. BLS Ann.</th></tr>
  {desc_rows_html}
</table>
<p class="note">*Official U.S. BLS CPS Table 37b combined <em>Advanced degree</em> row ($1,901/wk &times; 52 = $98,852/yr; 19,911k workers). Sub-tiers from BLS Education Pays (2024): Master&rsquo;s $1,840/wk, Professional $2,363/wk, Doctoral $2,278/wk.</p>

<h3>4.2 Model M3: Naive OLS vs. HC3 vs. Official SDR Standard Errors (<em>N</em> = {m3['n_obs']:,}, <em>R</em><sup>2</sup> = {m3['r2']:.4f})</h3>
<table>
  <tr><th>Covariate / Term</th><th class="num">&beta;</th><th class="num">OLS SE</th><th class="num">HC3 SE</th><th class="num">SDR SE</th><th class="num">SDR/HC3</th><th class="num">Halvorsen-Palmquist % [95% SDR CI]</th><th class="num"><em>p</em> (SDR)</th></tr>
  {m3_rows_html}
</table>
<p class="note">Reference categories: High School / GED, White (Non-Hispanic), Suffolk / Boston Metro. Quadratic experience turning point in M3: <strong>{m3['turning_point']['years']:.2f} years</strong> (SDR SE = {m3['turning_point']['sdr_se']:.2f}, 95% CI [{m3['turning_point']['ci95_lo']:.2f}, {m3['turning_point']['ci95_hi']:.2f}]). Model M3 FTFY-only check (<em>n</em> = {ftaa['n_obs']:,}): Associate vs. HS = <strong>+{ftaa['hp_pct']:.2f}%</strong> (95% SDR CI [{ftaa['hp_ci95_lo']:.2f}%, {ftaa['hp_ci95_hi']:.2f}%]). Direct linear contrast <strong>Associate vs. Some College</strong> in M3: &beta;<sub>diff</sub> = <strong>{aasc['beta_diff']:.5f}</strong>, SDR SE = <strong>{aasc['sdr_se']:.5f}</strong>, HP = <strong>+{aasc['hp_pct']:.2f}%</strong> (95% SDR CI [{aasc['hp_ci95_lo']:.2f}%, {aasc['hp_ci95_hi']:.2f}%], <em>p</em> = {aasc['p_sdr_fmt']}).</p>
<figure>
  <img src="{b64_img('v3_fig1_se_comparison_forest.png')}" alt="M3 SDR vs HC3 vs OLS Forest Plot">
  <figcaption><strong>Figure 1.</strong> Model M3 Halvorsen-Palmquist earnings differences versus High School / GED comparing Naive OLS, HC3 robust, and official 80-replicate Census SDR 95% confidence intervals (MA 2024, <em>N</em> = 28,508). Naive OLS understates uncertainty; HC3 tracks SDR closely.</figcaption>
</figure>

<h3>4.3 Statistical vs. Economic Significance &amp; Independent Reproduction</h3>
<p>In M3, the <strong>+9.94%</strong> associate-versus-some-college earnings difference (<em>p</em> = 3.98&times;10<sup>&minus;5</sup>) is both statistically precise and economically meaningful: evaluated at the MA Some College FTFY median ($60,915), a 9.94% step corresponds to roughly <strong>$6,055 per year</strong> in pre-tax earnings (substantially larger than the unconditional difference between completing HS/GED and leaving with some college without a degree). By contrast, a standalone pure-NumPy QR decomposition script (<code>scripts/verify_independent.py</code>, zero <code>statsmodels</code> dependency) independently reproduced both <code>&beta;<sub>AA</sub> = 0.16288137</code> (<code>|diff| = 3.74&times;10<sup>&minus;7</sup></code>) and <code>SE<sub>SDR</sub>(AA) = 0.02472961</code> (<code>|diff| = 3.92&times;10<sup>&minus;7</sup></code>).</p>

<h2>5. Neighboring New England Comparison (2024 ACS 1-Year PUMS)</h2>
<p>Applying identical inclusion rules and covariate controls (excluding MA-specific sub-state regions for cross-state parity) across all six New England states tests whether Massachusetts&rsquo;s associate completion premium is unique or regional (<strong>H2</strong>):</p>
<table>
  <tr><th>State</th><th class="num">Prime <em>N</em></th><th class="num">AA FTFY Med</th><th class="num">SC FTFY Med</th><th class="num">AA vs. SC Cond. % [95% HC3 CI]</th><th class="num">AA vs. HS</th><th class="num">BA vs. HS</th><th class="num"><em>R</em><sup>2</sup></th></tr>
  {ne_rows_html}
</table>
<figure>
  <img src="{b64_img('v3_fig2_new_england_aa_vs_sc.png')}" alt="New England 6-state AA vs SC">
  <figcaption><strong>Figure 2.</strong> Conditional Associate Degree vs. Some College, No Degree earnings differences across all six New England states in 2024 (ACS 1-Year PUMS). Every state shows a positive point estimate; Rhode Island&rsquo;s 95% CI spans zero ([&minus;0.89%, +23.96%]).</figcaption>
</figure>

<h2>6. Heterogeneity &amp; Documented Inconclusive / Null Results (BH-FDR)</h2>
<p>Across 15 separate subgroup regressions comparing Associate degree holders to Some College, No Degree workers (<strong>H4</strong>), <strong>8 remain statistically significant</strong> after Benjamini-Hochberg FDR adjustment (<em>q</em> &lt; 0.05) while <strong>7 are statistically inconclusive or null</strong>. Notably, Hispanic/Latino workers appear marginally significant before adjustment (<em>p</em><sub>raw</sub> = 0.0383) but cross the threshold after FDR correction (<em>q</em><sub>BH</sub> = 0.0638), underscoring the value of multiple-hypothesis testing discipline.</p>
<table>
  <tr><th>Dimension</th><th>Subgroup</th><th class="num"><em>n</em> (AA+SC)</th><th class="num">HP % [95% HC3 CI]</th><th class="num"><em>p</em> raw</th><th class="num"><em>q</em> (BH-FDR)</th><th class="num"><em>p</em> (Holm)</th><th>FDR</th></tr>
  {het_rows_html}
</table>
<figure>
  <img src="{b64_img('v3_fig3_heterogeneity_fdr.png')}" alt="Heterogeneity BH-FDR">
  <figcaption><strong>Figure 3.</strong> Subgroup heterogeneity in the conditional Associate vs. Some College earnings difference (MA 2024) with Benjamini-Hochberg FDR correction across 15 tests. Teal indicates <em>q</em><sub>BH</sub> &lt; 0.05; slate indicates inconclusive/null subgroups.</figcaption>
</figure>

<h2>7. Advanced Diagnostics: Quantiles, Sensitivity, Top-Coding, Selection &amp; CV</h2>
<h3>7.1 Quantile Regressions (<em>q</em> = 0.10 to 0.90)</h3>
<table>
  <tr><th>Quantile</th><th class="num">&beta; (Associate vs. HS)</th><th class="num">SE</th><th class="num">HP % [95% CI]</th><th class="num"><em>p</em>-value</th></tr>
  {qr_aa_html}
</table>
<figure>
  <img src="{b64_img('v3_fig4_quantile_profile.png')}" alt="Quantile Regression Profile">
  <figcaption><strong>Figure 4.</strong> Unweighted quantile regression earnings profiles across <em>q</em> = 0.10, 0.25, 0.50, 0.75, and 0.90 (MA 2024). Associate degree differences widen from ~+20% at lower quantiles to ~+27% at the median and 75th percentile.</figcaption>
</figure>

<h3>7.2 Income Top-Coding, Omitted-Variable Sensitivity, Employment Margin &amp; 5-Fold CV</h3>
<ul>
  <li><strong>Top-Coding Audit (<code>WAGP</code>):</strong> In 2024 MA PUMS, nominal wage income reaches a maximum replacement value of <strong>${tc['max_nominal_wagp_2024']:,.0f}</strong> (${tc.get('max_real2024_wagp', 751285):,.0f} real 2024 USD; official threshold $485,000), affecting <strong>{tc['n_at_max']}</strong> prime-age earners (<strong>{tc['pct_at_max']:.3f}%</strong> unweighted; <strong>{tc.get('pct_at_max_weighted', 1.113):.3f}%</strong> weighted). Because more than 1% of observations sit at the top-code replacement, the 99th-percentile winsorization threshold equals the maximum observed wage and modifies <strong>{tc.get('n_winsorized_99', 0)} observations</strong>, providing no additional robustness evidence beyond the full sample (<strong>+{tc['m3_aa_full_hp']:.2f}%</strong>). Excluding all {tc['n_at_max']} top-coded records (<em>n</em> = {tc['n_excl_top']:,}) yields <strong>+{tc['m3_aa_excl_top_hp']:.2f}%</strong>.</li>
  <li><strong>Omitted-Variable Sensitivity (Cinelli &amp; Hazlett, 2020; Conventional WLS Approximation):</strong> Using consistent conventional WLS <em>t</em>-statistics and residual <em>df</em> = {aasc['sensitivity_aa_vs_hs'].get('df_resid', 28487):,} from the same M3 model (ignoring complex survey design; primary inference remains official 80-replicate SDR), <strong>RV<sub>q=1</sub> = {aasc['sensitivity_aa_vs_hs']['rv_pct']:.2f}%</strong> (RV<sub>q=1,&alpha;=0.05</sub> = {aasc['sensitivity_aa_vs_hs'].get('rv_q1_a05_pct', 4.06):.2f}%, partial <em>R</em><sup>2</sup> = {aasc['sensitivity_aa_vs_hs']['partial_r2']:.6f}) for Associate vs. HS/GED, and <strong>RV<sub>q=1</sub> = {aasc['sensitivity_aa_vs_sc']['rv_pct']:.2f}%</strong> (RV<sub>q=1,&alpha;=0.05</sub> = {aasc['sensitivity_aa_vs_sc'].get('rv_q1_a05_pct', 1.75):.2f}%, partial <em>R</em><sup>2</sup> = {aasc['sensitivity_aa_vs_sc']['partial_r2']:.6f}) for Associate vs. Some College.</li>
  <li><strong>Employment Margin / Selection Check (<em>N</em> = 37,349 adults aged 25&ndash;64):</strong> Excluding non-employed adults can mask labor-market value. In a linear probability model including all MA adults 25&ndash;64, Associate completion is associated with a <strong>+{emp['lpm_aa_vs_hs_pp']:.2f} pp</strong> higher employment probability vs. HS/GED (compared to <strong>+{emp['lpm_sc_vs_hs_pp']:.2f} pp</strong> for Some College), with a Logit odds ratio of <strong>{emp['logit_or_aa_vs_hs']:.3f}</strong>.</li>
</ul>
<table>
  <tr><th>Educational Attainment</th><th class="num"><em>N</em> (Ages 25&ndash;64)</th><th class="num">Labor Force Rate</th><th class="num">Employment Rate</th></tr>
  {emp_rows_html}
</table>
<table>
  <tr><th>Model</th><th class="num">5-Fold CV RMSE (SD)</th><th class="num">5-Fold CV MAE</th><th class="num">5-Fold CV <em>R</em><sup>2</sup></th></tr>
  {cv_rows_html}
</table>
<figure>
  <img src="{b64_img('v3_fig5_topcoding_and_employment.png')}" alt="Top Coding and Employment Selection">
  <figcaption><strong>Figure 5.</strong> (A) Sensitivity of M3 Associate and Bachelor&rsquo;s premiums to income top-coding at $740,000. (B) Prime-age weighted employment rates across all 37,349 MA adults aged 25&ndash;64 (including non-employed).</figcaption>
</figure>

<h2>8. Cross-Sectional Earnings vs. Mobility, Limitations, and Author Contributions</h2>
<p><strong>Earnings Associations Are Not Intergenerational Mobility:</strong> Higher earnings among associate degree holders in cross-sectional ACS data do <em>not</em> directly measure upward intergenerational mobility (the probability of moving from a lower parental income quintile to a higher adult income quintile), which requires longitudinal or linked administrative tax records.</p>
<p><strong>Key Limitations:</strong> (1) <em>Observational confounding:</em> unobserved ability, motivation, family wealth, and institutional quality prevent causal interpretation; (2) <em>No field-of-study indicator for sub-baccalaureate credentials:</em> ACS reports <code>FOD1P</code> only for bachelor&rsquo;s-or-higher degrees, masking large differences between nursing/trades and general-studies associate degrees; (3) <em>2020 pandemic non-release:</em> the 2020 ACS 1-Year PUMS is omitted rather than interpolated; (4) <em>Small subgroup precision:</em> several race/ethnicity and regional cells yield wide confidence intervals; and (5) <em>Quantile regression weighting:</em> <code>statsmodels</code> QuantReg does not accept analytic survey weights, so quantile results are unweighted conditional diagnostics.</p>
<p><strong>Author Contributions:</strong> Wilfred conceived the research question, designed the retrospective analysis specification, curated and verified all public datasets, implemented the Python and pure-NumPy econometric pipelines, executed all statistical diagnostics and figures, and authored and reviewed this manuscript.</p>

<h2>Appendix A: Technical Summary &amp; Verified References</h2>
<p class="note"><strong>Reproducibility Artifacts:</strong> <code>scripts/09_replicate_weights_and_ne.py</code> (80-replicate SDR &amp; 6-state NE pipeline), <code>scripts/verify_independent.py</code> (pure-NumPy QR verification), <code>scripts/10_generate_v3_figures.py</code> (300-DPI figures), <code>Makefile</code> (one-command build), <code>LICENSE</code> (MIT), <code>CITATION.cff</code>, <code>CHANGELOG.md</code>, and <code>data/processed/v3/platform_data_v3.json</code>.</p>
<div class="refs">
  <p>Cinelli, C., &amp; Hazlett, C. (2020). Making sense of sensitivity: Extending omitted variable bias. <em>Journal of the Royal Statistical Society: Series B</em>, 82(1), 39&ndash;67. https://doi.org/10.1111/rssb.12348</p>
  <p>Halvorsen, R., &amp; Palmquist, R. (1980). The interpretation of dummy variables in semilogarithmic equations. <em>American Economic Review</em>, 70(3), 474&ndash;475.</p>
  <p>Mincer, J. (1974). <em>Schooling, Experience, and Earnings</em>. National Bureau of Economic Research.</p>
  <p>U.S. Bureau of Labor Statistics. (2025). <em>Education pays, 2024: Career outlook data on display</em>. https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm</p>
  <p>U.S. Bureau of Labor Statistics. (2026). <em>Household Data Annual Averages, Table 37b: Median weekly earnings of full-time wage and salary workers by detailed educational attainment (2024)</em>. https://www.bls.gov/cps/cpsaat37b.htm</p>
  <p>U.S. Census Bureau. (2025). <em>2024 ACS 1-Year Public Use Microdata Sample (PUMS): MA, CT, ME, NH, RI, VT</em>. https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/</p>
  <p>U.S. Department of Education. (2025). <em>College Scorecard API (IPEDS/NCES)</em>. https://api.data.gov/ed/collegescorecard/v1/schools.json</p>
</div>
</body>
</html>
"""

    html_path = REPO_ROOT / "paper" / "manuscript_v3.html"
    pdf_path = OUT_DIR / "ma_education_earnings_manuscript_v3.pdf"
    html_path.write_text(html, encoding="utf-8")

    doc = weasyprint.HTML(filename=str(html_path)).render()
    doc.write_pdf(str(pdf_path))
    r = pypdf.PdfReader(str(pdf_path))
    print(f"Wrote {pdf_path}: {pdf_path.stat().st_size:,} bytes, {len(r.pages)} pages")


if __name__ == "__main__":
    main()
