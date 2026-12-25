"""
13_generate_v4_figures_and_pdfs.py
Generates 4 publication-grade 300-DPI v4.0 figures + compiles:
  1. output/ma_education_earnings_manuscript_v4.pdf (Working Paper v4.0)
  2. output/MA_Research_Brief_1_AA_vs_Some_College.pdf (Concise 2-page Policy Brief)
Author: Wilfred ONLY. Zero last name.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pypdf
import weasyprint

REPO_ROOT = Path(__file__).resolve().parents[1]
V4_JSON = REPO_ROOT / "data" / "processed" / "v4" / "platform_data_v4.json"
FIG_DIR = REPO_ROOT / "paper" / "figures"
OUT_DIR = REPO_ROOT / "paper" / "output"
FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.8,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
})
NAVY, TEAL, SLATE, AMBER, CORAL = "#0f2942", "#0d9488", "#64748b", "#d97706", "#dc2626"


def b64(name: str) -> str:
    return "data:image/png;base64," + base64.b64encode((FIG_DIR / name).read_bytes()).decode("ascii")


def main() -> None:
    d = json.loads(V4_JSON.read_text(encoding="utf-8"))

    # --- FIG 1: 80-Replicate SDR Subgroup Forest Plot (27 tests) ---
    subs = d["ma_sdr_subgroups"]["subgroups"]
    fig, ax = plt.subplots(figsize=(9.2, 8.2), dpi=300)
    yp = np.arange(len(subs))[::-1]
    for i, r in enumerate(subs):
        y = yp[i]
        val, lo, hi = r["hp_pct"], r["hp_ci95_lo"], r["hp_ci95_hi"]
        sig = r["q_bh_fdr"] < 0.05
        col = TEAL if sig else SLATE
        ax.errorbar(val, y, xerr=[[val - lo], [hi - val]], fmt="o", color=col, capsize=2.8, elinewidth=1.5, markersize=5)
        ax.text(hi + 0.9, y, f"{val:+.1f}% (q={r['q_bh_fmt']})", va="center", fontsize=6.9, color=col)
    ax.axvline(0, color=CORAL, linestyle="--", linewidth=1.0)
    ax.set_yticks(yp)
    ax.set_yticklabels([f"{r['dimension']}: {r['subgroup']}" for r in subs], fontsize=7.6)
    ax.set_xlabel("Associate vs. Some College Earnings Difference (%, 95% Official 80-Replicate SDR CI)")
    ax.set_title("MA 2024: All 27 Subgroups with Official 80-Replicate SDR CIs & BH-FDR Control")
    ax.set_xlim(-35, 68)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v4_fig1_sdr_subgroups_forest.png", dpi=300)
    plt.close(fig)

    # --- FIG 2: 9-Specification Robustness Matrix ---
    rm = d["econometrics_lab"]["robustness_matrix"][::-1]
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=300)
    yp = np.arange(len(rm))
    for i, r in enumerate(rm):
        v1, l1, h1 = r["aa_vs_hs_hp"], r["aa_vs_hs_ci"][0], r["aa_vs_hs_ci"][1]
        v2, l2, h2 = r["aa_vs_sc_hp"], r["aa_vs_sc_ci"][0], r["aa_vs_sc_ci"][1]
        ax.errorbar(v1, i + 0.16, xerr=[[v1 - l1], [h1 - v1]], fmt="s", color=NAVY, capsize=3, elinewidth=1.6, markersize=5, label="AA vs. HS/GED" if i == 0 else None)
        ax.errorbar(v2, i - 0.16, xerr=[[v2 - l2], [h2 - v2]], fmt="o", color=TEAL, capsize=3, elinewidth=1.6, markersize=5, label="AA vs. Some College" if i == 0 else None)
    ax.axvline(0, color="#94a3b8", linestyle="--", linewidth=0.9)
    ax.set_yticks(yp)
    ax.set_yticklabels([f"{r['spec_id']}: {r['label']}" for r in rm], fontsize=8.0)
    ax.set_xlabel("Conditional Halvorsen-Palmquist Earnings Difference (%, 95% CI)")
    ax.set_title("Robustness Matrix Across 9 Specifications (MA 2024)")
    ax.legend(loc="lower right", frameon=True, fontsize=8.2)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v4_fig2_robustness_matrix.png", dpi=300)
    plt.close(fig)

    # --- FIG 3: National 50-State + DC Nominal vs BEA RPP-Adjusted Median HH Income ---
    atlas = sorted(d["national_atlas"], key=lambda x: x["median_hh_income_rpp_2024"], reverse=True)
    top_sel = atlas[:12] + [r for r in atlas if r["abbr"] in ("MS", "AR", "WV", "ME", "VT", "RI") and r not in atlas[:12]]
    fig, ax = plt.subplots(figsize=(9.0, 5.2), dpi=300)
    yp = np.arange(len(top_sel))[::-1]
    for i, r in enumerate(top_sel):
        y = yp[i]
        c_rpp = TEAL if r["abbr"] == "MA" else NAVY
        ax.barh(y + 0.17, r["median_hh_income_nom_2024"] / 1000, height=0.32, color="#94a3b8", label="Real median HH income, constant 2025 $, before RPP ($k)" if i == 0 else None)
        ax.barh(y - 0.17, r["median_hh_income_rpp_2024"] / 1000, height=0.32, color=c_rpp, label="BEA RPP-Adjusted ($k)" if i == 0 else None)
    ax.set_yticks(yp)
    ax.set_yticklabels([f"{r['abbr']} (RPP {r['rpp_2024']:.1f}, #{r['hh_rank_rpp']})" for r in top_sel], fontsize=7.6)
    ax.set_xlabel("Real median household income in constant 2025 dollars, before regional price adjustment, vs. BEA RPP-adjusted ($ thousands)")
    ax.set_title("50 States + D.C.: Top 12 & Selected Comparison States (FRED + BEA 2024 RPP)")
    ax.legend(loc="lower right", frameon=True, fontsize=8.2)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v4_fig3_national_rpp_atlas.png", dpi=300)
    plt.close(fig)

    # --- FIG 4: Survey-Weighted Percentile Gaps (q10..q90) ---
    pg = d["weighted_percentile_gaps"]
    qs = [r["quantile"] for r in pg]
    fig, ax = plt.subplots(figsize=(8.0, 4.2), dpi=300)
    ax.errorbar(qs, [r["aa_vs_hs_pct"] for r in pg], yerr=[1.96 * r["aa_vs_hs_sdr_se"] for r in pg], fmt="-s", color=NAVY, linewidth=2, capsize=3.5, label="Associate vs. HS/GED (%)")
    ax.errorbar(qs, [r["aa_vs_sc_pct"] for r in pg], yerr=[1.96 * r["aa_vs_sc_sdr_se"] for r in pg], fmt="-o", color=TEAL, linewidth=2, capsize=3.5, label="Associate vs. Some College (%)")
    ax.axhline(0, color=CORAL, linestyle="--", linewidth=0.9)
    ax.set_xticks(qs)
    ax.set_xticklabels([f"q={q:.2f}" for q in qs])
    ax.set_ylabel("Weighted Percentile Wage Gap (%, 95% SDR CI)")
    ax.set_title("MA 2024 Survey-Weighted Percentile Gaps: Associate Degree Advantage")
    ax.legend(loc="upper left", frameon=True, fontsize=8.4)
    ax.grid(axis="y", color="#e2e8f0", linewidth=0.6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v4_fig4_weighted_percentiles.png", dpi=300)
    plt.close(fig)

    # Build Manuscript v4.0 PDF
    rec = d["reconciliation_994_vs_952"]
    em = d["employment_model_verified"]
    sc = d["scorecard_debt"]
    rm_rows = "".join(
        f"<tr class='{'hi' if r['spec_id']=='R1' else ''}'><td><strong>{r['spec_id']}</strong> {r['label']}</td><td class='num'>{r['n_obs']:,}</td><td>{r['se_type']}</td>"
        f"<td class='num'>{r['aa_vs_hs_hp']:+.2f}% [{r['aa_vs_hs_ci'][0]:+.2f}, {r['aa_vs_hs_ci'][1]:+.2f}]</td>"
        f"<td class='num'>{r['aa_vs_sc_hp']:+.2f}% [{r['aa_vs_sc_ci'][0]:+.2f}, {r['aa_vs_sc_ci'][1]:+.2f}]</td>"
        f"<td class='num'>{r['r2']:.4f}</td></tr>"
        for r in d["econometrics_lab"]["robustness_matrix"]
    )
    sc_rows = "".join(
        f"<tr class='{'hi' if 'Public - Associate' in r['sector'] else ''}'><td>{r['sector']}</td><td class='num'>{r['n_schools']}</td>"
        f"<td class='num'>${r['median_earnings_10yr']:,.0f}</td><td class='num'>${r['median_debt_completers']:,.0f}</td>"
        f"<td class='num'>${r['median_tuition_in_state']:,.0f}</td><td class='num'>{r['median_completion_pct']:.1f}%</td><td class='num'>{r['median_pell_pct']:.1f}%</td></tr>"
        for r in sc
    )
    top5_rpp = "".join(
        f"<tr class='{'hi' if r['abbr']=='MA' else ''}'><td><strong>{r['hh_rank_rpp']}</strong></td><td>{r['name']} ({r['abbr']})</td>"
        f"<td class='num'>${r['median_hh_income_nom_2024']:,.0f} (#{r['hh_rank_nom']})</td><td class='num'>{r['rpp_2024']:.3f}</td>"
        f"<td class='num'>${r['median_hh_income_rpp_2024']:,.0f}</td><td class='num'>{r['ba_plus_share_25p_pct']:.1f}%</td><td class='num'>{r['unemp_rate_2024']:.2f}%</td></tr>"
        for r in sorted(d["national_atlas"], key=lambda x: x["hh_rank_rpp"])[:10]
    )

    wk = d["weeks_worked_model"]
    html = f"""<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>
<title>Completing the Associate Degree — Working Paper v4.0</title>
<style>
@page {{ size: letter; margin: 0.68in; @bottom-left {{ content: "Unpublished Working Paper — v4.0 (Wilfred)"; font-size: 7.5pt; color: #64748b; }} @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font-size: 7.5pt; color: #64748b; }} }}
@page :first {{ @bottom-left {{ content: ""; }} @bottom-right {{ content: ""; }} }}
body {{ font-family: 'DejaVu Serif', Georgia, serif; font-size: 9.2pt; line-height: 1.44; color: #1e293b; }}
.cover {{ page-break-after: always; padding-top: 1.1in; }}
.tag {{ font-family: 'DejaVu Sans', sans-serif; font-size: 8.5pt; font-weight: bold; letter-spacing: 0.12em; text-transform: uppercase; color: #0d9488; }}
h1 {{ font-size: 22pt; color: #0f2942; margin: 10px 0 12px 0; line-height: 1.2; }}
h2 {{ font-family: 'DejaVu Sans', sans-serif; font-size: 12.5pt; color: #0f2942; border-bottom: 1.5px solid #0f2942; padding-bottom: 3px; margin: 18px 0 8px 0; }}
.box {{ font-family: 'DejaVu Sans', sans-serif; background: #f1f5f9; border-left: 4px solid #0f2942; padding: 12px 16px; margin: 18px 0; font-size: 8.6pt; }}
.callout {{ font-family: 'DejaVu Sans', sans-serif; background: #f0fdfa; border-left: 3.5px solid #0d9488; padding: 9px 12px; margin: 10px 0; font-size: 8.4pt; }}
table {{ width: 100%; border-collapse: collapse; margin: 9px 0 12px 0; font-family: 'DejaVu Sans', sans-serif; font-size: 7.5pt; page-break-inside: avoid; }}
th {{ background: #0f2942; color: #fff; padding: 4.5px 6px; text-align: left; }}
th.num, td.num {{ text-align: right; }}
td {{ padding: 3.8px 6px; border-bottom: 0.6px solid #cbd5e1; }}
tr.hi td {{ background: #f0fdfa; font-weight: bold; }}
figure {{ margin: 10px 0; text-align: center; page-break-inside: avoid; }}
figure img {{ max-width: 100%; height: auto; border: 0.6px solid #cbd5e1; }}
figcaption {{ font-family: 'DejaVu Sans', sans-serif; font-size: 7.6pt; color: #475569; text-align: left; margin-top: 3px; }}
</style></head><body>
<div class='cover'>
  <div class='tag'>Unpublished Working Paper &bull; Version 4.0.0</div>
  <h1>Completing the Associate Degree: Earnings, Employment, and Regional Purchasing Power in Massachusetts and the United States (2019&ndash;2024)</h1>
  <div class='box'>
    <strong>Author:</strong> Wilfred &nbsp;|&nbsp; <strong>Date:</strong> December 25, 2026 &nbsp;|&nbsp; <strong>License:</strong> MIT<br>
    <strong>Status:</strong> Unpublished Working Paper &bull; Observational Cross-Sectional Analysis (Non-Causal)<br>
    <strong>Data Coverage:</strong> 2024 MA ACS 1-Year PUMS (80 official SDR replicate weights, <em>N</em> = 28,508 prime-age workers / 37,349 selection universe); 2019&ndash;2024 pooled repeated cross-section (<em>N</em> = 364,507); New England 6-state 2024 PUMS; 50 States + D.C. FRED &amp; BEA 2024 RPP Atlas (51/51 complete); U.S. Dept. of Education College Scorecard (140 MA institutions incl. debt &amp; tuition).<br>
    <strong>Independent Verification:</strong> Pure-NumPy QR check (<code>scripts/verify_independent.py</code>) matches M3 AA vs. HS, reconciled M3 AA vs. SC, M3 + ln(WKWN), and Employment LPM SDR SE within &lt; 10<sup>&minus;6</sup>.
  </div>
  <p><strong>Abstract:</strong> Version 4.0 reconciles Massachusetts&rsquo;s sub-baccalaureate completion association (+9.94% with MA 6-region fixed effects vs. +9.52% in the cross-state harmonized New England specification), extends official 80-replicate Census Successive Difference Replication (SDR) standard errors across 27 regional, demographic, occupation, and industry subgroups with Benjamini-Hochberg FDR control (12/27 significant (BH-FDR q &lt; 0.05), 3/27 nominal only (p &lt; 0.05; fails BH-FDR), 12/27 inconclusive), adds a 9-specification robustness matrix, reports an M3 specification that adds ln(WKWN) (+{wk['aa_vs_sc_hp_pct']:.2f}% associate vs. some college, 95% SDR CI [+{wk['aa_vs_sc_ci95_lo']:.2f}%, +{wk['aa_vs_sc_ci95_hi']:.2f}%]; +{wk['aa_vs_hs_hp_pct']:.2f}% associate vs. high school, 95% SDR CI [+{wk['aa_vs_hs_ci95_lo']:.2f}%, +{wk['aa_vs_hs_ci95_hi']:.2f}%]; <em>N</em> = {wk['n_obs']:,}; <em>R</em><sup>2</sup> = {wk['r2']:.4f}), verifies employment probability (+11.11 pp LPM, SDR SE = 0.96 pp, Logit OR = 1.993 on <em>N</em> = 37,349), and situates Massachusetts inside a 51-jurisdiction (50 states + D.C.) BEA Regional Price Parity (RPP) purchasing-power atlas. Using real median household income in constant 2025 dollars, before regional price adjustment, Massachusetts ranks #1 nationally ($115,000) and remains #1 after BEA 2024 RPP adjustment ($108,762; RPP = 105.735). Among MA public community colleges (<em>n</em> = 16), median 10-year earnings ($49,012) pair with low median completer debt ($9,000) and in-state tuition ($6,105). Healthcare &amp; Support shows the largest associate-versus-some-college earnings difference (+34.72%, <em>q</em><sub>BH</sub> = 3.41&times;10<sup>&minus;5</sup>), whereas Sales &amp; Office Admin (&minus;1.96%) and Management/STEM (+2.99%) are statistically null. All reported earnings gaps are conditional associations, not causal returns.</p>
</div>

<h2>1. Reconciliation of +9.94% vs. +9.52% (MA Associate vs. Some College)</h2>
<div class='callout'>
  <strong>Exact Reconciliation:</strong> {rec['explanation']}<br>
  &bull; <strong>With 6-region FE (Model M3 headline):</strong> <strong>+{rec['m3_with_region_fe']['aa_vs_sc_hp_pct']:.2f}%</strong> (&beta;<sub>diff</sub> = {rec['m3_with_region_fe']['aa_vs_sc_beta']:.5f}, SDR SE = {rec['m3_with_region_fe']['aa_vs_sc_sdr_se']:.5f}, <em>R</em><sup>2</sup> = {rec['m3_with_region_fe']['r2']:.4f})<br>
  &bull; <strong>Without region FE (NE harmonized):</strong> <strong>+{rec['ne_harmonized_no_region_fe']['aa_vs_sc_hp_pct']:.2f}%</strong> (&beta;<sub>diff</sub> = {rec['ne_harmonized_no_region_fe']['aa_vs_sc_beta']:.5f}, SDR SE = {rec['ne_harmonized_no_region_fe']['aa_vs_sc_sdr_se']:.5f}, <em>R</em><sup>2</sup> = {rec['ne_harmonized_no_region_fe']['r2']:.4f})<br>
  &bull; <strong>Difference:</strong> Exactly <strong>+{rec['delta_pp']:.2f} percentage points</strong>.
</div>

<h2>2. Official 80-Replicate SDR Subgroups, Occupation &amp; BH-FDR Control</h2>
<p>Across 27 subgroup tests using official 80-replicate Census SDR standard errors, <strong>{d['ma_sdr_subgroups']['significant_count_fdr05']}/{d['ma_sdr_subgroups']['total_tests']}</strong> remain significant under BH-FDR (<em>q</em> &lt; 0.05) while <strong>{d['ma_sdr_subgroups']['total_tests']-d['ma_sdr_subgroups']['significant_count_fdr05']}/{d['ma_sdr_subgroups']['total_tests']}</strong> are inconclusive/null. Formal Wald difference tests find no statistically significant gap between younger vs. older workers (25&ndash;39 vs. 40&ndash;64: <em>z</em> = 1.016, <em>p</em> = 0.3098) or men vs. women (<em>z</em> = 0.344, <em>p</em> = 0.7310).</p>
<figure><img src="{b64('v4_fig1_sdr_subgroups_forest.png')}"><figcaption><strong>Figure 1.</strong> Official 80-replicate SDR forest plot for all 27 Massachusetts subgroups (Associate vs. Some College, No Degree, 2024).</figcaption></figure>

<h2>3. Robustness Matrix, Weeks-Worked Control &amp; Weighted Percentile Gaps</h2>
<table><tr><th>Specification</th><th class='num'><em>N</em></th><th>SE Type</th><th class='num'>AA vs. HS [95% CI]</th><th class='num'>AA vs. Some Coll. [95% CI]</th><th class='num'><em>R</em><sup>2</sup></th></tr>{rm_rows}<tr class='hi'><td><strong>M3+WKWN</strong> {wk['label']}</td><td class='num'>{wk['n_obs']:,}</td><td>{wk['se_type']}</td><td class='num'>{wk['aa_vs_hs_hp_pct']:+.2f}% [{wk['aa_vs_hs_ci95_lo']:+.2f}, {wk['aa_vs_hs_ci95_hi']:+.2f}]</td><td class='num'>{wk['aa_vs_sc_hp_pct']:+.2f}% [{wk['aa_vs_sc_ci95_lo']:+.2f}, {wk['aa_vs_sc_ci95_hi']:+.2f}]</td><td class='num'>{wk['r2']:.4f}</td></tr></table>
<p>The annual M3, hourly, full-time/full-year, and M3 + ln(WKWN) specifications are reported side by side as conditional earnings associations. Differences across these specifications are not used to assign a share of the earnings gap to work intensity. After adding ln(WKWN) to M3, the associate-degree association remains positive and similar to the baseline annual model. Standard errors for the weeks-worked specification use all 80 Census replicate weights (<code>PWGTP1</code>&ndash;<code>PWGTP80</code>).</p>
<figure><img src="{b64('v4_fig2_robustness_matrix.png')}"><figcaption><strong>Figure 2.</strong> Stability of Associate degree earnings differences across 9 specifications (R1&ndash;R9, MA 2024).</figcaption></figure>
<figure><img src="{b64('v4_fig4_weighted_percentiles.png')}"><figcaption><strong>Figure 3.</strong> Survey-weighted percentile wage gaps (<em>q</em> = 0.10 to 0.90) with 95% SDR confidence intervals.</figcaption></figure>

<h2>4. National 50-State + D.C. Atlas (BEA 2024 RPP Purchasing Power)</h2>
<p>Because the U.S. Census API requires an API key, state-level indicators were retrieved directly from keyless official FRED public CSV endpoints (51/51 complete, 0 errors): <code>MEHOINUS{{ST}}A672N</code> (U.S. Census CPS ASEC real median household income in constant 2025 C-CPI-U dollars via FRED, not nominal 2024 USD), <code>{{ST}}UR</code>, <code>LBSSA{{FIPS}}</code>, <code>GCT1502{{ST}}</code>, and BEA Regional Price Parities <code>{{ST}}RPPALL</code>. Full 2005&ndash;2024 50-state PUMS microdata (tens of GB) exceeds sandbox limits and is documented transparently.</p>
<table><tr><th>RPP Rank</th><th>State</th><th class='num'>Real median household income in constant 2025 dollars, before regional price adjustment (Rank)</th><th class='num'>2024 RPP</th><th class='num'>RPP-Adj. HH Inc.</th><th class='num'>BA+ %</th><th class='num'>Unemp. %</th></tr>{top5_rpp}</table>
<figure><img src="{b64('v4_fig3_national_rpp_atlas.png')}"><figcaption><strong>Figure 4.</strong> Top 12 states by BEA RPP-adjusted 2024 real median household income in constant 2025 dollars, before regional price adjustment, plus selected comparison states.</figcaption></figure>

<h2>5. College Scorecard MA Debt, Tuition &amp; Employment Verification</h2>
<p>In the employment selection check across all <strong>{em['n_obs']:,}</strong> MA adults aged 25&ndash;64, Associate completion is associated with <strong>+{em['lpm_aa_vs_hs_pp']:.2f} pp</strong> higher employment probability vs. HS/GED (SDR SE = {em['lpm_aa_vs_hs_sdr_se_pp']:.2f} pp; unweighted Logit MLE OR = <strong>{em['logit_or_aa_vs_hs']:.3f}</strong>), compared to +{em['lpm_sc_vs_hs_pp']:.2f} pp for Some College (SDR SE = {em['lpm_sc_vs_hs_sdr_se_pp']:.2f} pp).</p>
<table><tr><th>Sector</th><th class='num'><em>n</em></th><th class='num'>10-Yr Earnings</th><th class='num'>Med. Debt</th><th class='num'>In-State Tuition</th><th class='num'>Comp. %</th><th class='num'>Pell %</th></tr>{sc_rows}</table>

<h2>6. Author Contributions &amp; Disclaimers</h2>
<p><strong>Author Contributions:</strong> Wilfred conceived the research design, acquired and audited all public datasets, implemented the Python and pure-NumPy econometric pipelines, generated all figures and JSON payloads, and wrote and reviewed this working paper.</p>
<p><strong>AI Tools Disclosure:</strong> AI tools were used to assist with code, documentation, and editorial revisions. Wilfred remains responsible for the research question, statistical verification, interpretation, and published findings.</p>
<p><strong>Disclaimers:</strong> All estimates reflect observational cross-sectional conditional earnings associations, not causal treatment effects or measures of intergenerational economic mobility. Simulated NPV figures, where discussed on the accompanying platform, are scenario illustrations with distinct time horizons and assumptions; they are not empirical findings and are not statistical confidence intervals.</p>
</body></html>"""

    hp = REPO_ROOT / "paper" / "manuscript_v4.html"
    pp = OUT_DIR / "ma_education_earnings_manuscript_v4.pdf"
    hp.write_text(html, encoding="utf-8")
    weasyprint.HTML(filename=str(hp)).render().write_pdf(str(pp))
    print(f"Wrote {pp}: {pp.stat().st_size:,} bytes, {len(pypdf.PdfReader(str(pp)).pages)} pages")

    # Build concise Research Brief 1 PDF (2 pages max)
    brief_html = """<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>
<title>Research Brief 1: Completing an Associate Degree vs. Some College in Massachusetts</title>
<style>
@page { size: letter; margin: 0.65in; @bottom-left { content: "Research Brief 1 — Wilfred (2026)"; font-size: 7.5pt; color: #64748b; } @bottom-right { content: "Page " counter(page); font-size: 7.5pt; color: #64748b; } }
body { font-family: 'DejaVu Sans', sans-serif; font-size: 9.2pt; line-height: 1.48; color: #1e293b; }
.tag { font-size: 8pt; font-weight: bold; letter-spacing: 0.1em; text-transform: uppercase; color: #0d9488; }
h1 { font-size: 17pt; color: #0f2942; margin: 6px 0 10px 0; }
.kpis { display: flex; gap: 10px; margin: 14px 0; }
.k { flex: 1; background: #f8fafc; border-top: 3px solid #0d9488; padding: 10px; text-align: center; border: 1px solid #cbd5e1; }
.k .v { font-size: 14pt; font-weight: bold; color: #0f2942; }
.k .l { font-size: 7.3pt; color: #475569; }
h2 { font-size: 11pt; color: #0f2942; border-bottom: 1.2px solid #0f2942; padding-bottom: 2px; margin: 14px 0 6px 0; }
p { margin: 0 0 8px 0; }
ul { margin: 4px 0 8px 18px; }
</style></head><body>
<div class='tag'>Research Brief 1 &bull; Unpublished Policy Summary</div>
<h1>Completing an Associate Degree vs. Some College in Massachusetts</h1>
<p><strong>Author:</strong> Wilfred &nbsp;|&nbsp; <strong>Data:</strong> 2024 U.S. Census ACS 1-Year PUMS (80 SDR replicate weights) &amp; U.S. Dept. of Education College Scorecard</p>
<div class='kpis'>
  <div class='k'><div class='v'>+9.94%</div><div class='l'>M3 AA vs. Some College<br>95% SDR CI [5.35%, 14.74%]</div></div>
  <div class='k'><div class='v'>+11.11 pp</div><div class='l'>Employment Prob. vs. HS<br>(vs. +4.82 pp Some Coll.)</div></div>
  <div class='k'><div class='v'>$9,000</div><div class='l'>Median Debt, MA Public<br>Community Colleges (n=16)</div></div>
  <div class='k'><div class='v'>+34.72%</div><div class='l'>Healthcare &amp; Support<br>AA vs. Some College</div></div>
</div>
<h2>Why Completion Matters Beyond Attendance</h2>
<p>In 2024 Massachusetts ACS microdata (<em>N</em> = 28,508 prime-age employed workers, <code>wagp_real2024 &ge; $1,000</code>), workers who completed an associate degree have a <strong>+9.94%</strong> conditional earnings association relative to observationally similar peers with some college but no degree (95% SDR CI [+5.35%, +14.74%], <em>p</em> = 3.98&times;10<sup>&minus;5</sup>; or <strong>+9.52%</strong> without sub-state region controls) and <strong>+17.69%</strong> relative to high school/GED graduates. Adding ln(WKWN) to M3 leaves the association positive and similar: <strong>+9.79%</strong> versus some college (95% SDR CI [+5.59%, +14.17%]) and <strong>+16.98%</strong> versus high school (95% SDR CI [+11.94%, +22.24%]; <em>R</em><sup>2</sup> = 0.4906). Including all 37,349 adults aged 25&ndash;64, associate completion is also associated with a <strong>+11.11 percentage-point</strong> higher employment probability relative to HS/GED—more than double the +4.82 pp gap for incomplete college. These are conditional associations, not causal returns.</p>
<h2>Where the Completion Step Is Largest — and Where It Is Null</h2>
<ul>
  <li><strong>Strong positive differences (BH-FDR <em>q</em> &lt; 0.05):</strong> Healthcare &amp; Support (+34.72%), Education &amp; Health Services industry (+20.91%), Finance/Info/Prof. Services (+18.15%), Norfolk &amp; Plymouth / South Shore (+18.10%), Essex / North Shore (+16.11%), Trades/Production/Transport (+14.74%), and Central &amp; Western MA (+12.54%).</li>
  <li><strong>Nominal only (<em>p</em> &lt; 0.05; fails BH-FDR; 95% CI excludes zero):</strong> Hispanic/Latino (+14.64%, <em>q</em><sub>BH</sub> = 0.0527), Construction &amp; Manufacturing (+11.46%, <em>q</em><sub>BH</sub> = 0.0860), and Trade, Transport &amp; Utilities (+10.57%, <em>q</em><sub>BH</sub> = 0.0501).</li><li><strong>Inconclusive subgroups (<em>p</em> &ge; 0.05; 95% CI crosses zero):</strong> Sales &amp; Office Admin (&minus;1.96%), Management/Business/STEM (+2.99%), Public Administration (&minus;0.59%), Leisure &amp; Hospitality (&minus;6.76%), Suffolk/Boston Metro (+8.10%), and Middlesex/MetroWest (+7.09%).</li>
</ul>
<h2>Low Debt, High Accessibility</h2>
<p>Across Massachusetts&rsquo;s 16 public two-year colleges in College Scorecard, median completer debt is <strong>$9,000</strong> and median in-state tuition is <strong>$6,105</strong>, paired with <strong>$49,012</strong> median 10-year earnings—substantially lower debt than public bachelor&rsquo;s institutions ($22,250) and private nonprofit bachelor&rsquo;s colleges ($23,335 debt; $52,420 tuition).</p>
<p style='font-size:8pt; color:#475569; margin-top:14px;'><em>Note: Observational cross-sectional associations are not causal treatment effects and do not measure intergenerational economic mobility.</em></p>
</body></html>"""
    bp = OUT_DIR / "MA_Research_Brief_1_AA_vs_Some_College.pdf"
    weasyprint.HTML(string=brief_html).render().write_pdf(str(bp))
    print(f"Wrote {bp}: {bp.stat().st_size:,} bytes, {len(pypdf.PdfReader(str(bp)).pages)} page(s)")


if __name__ == "__main__":
    main()
