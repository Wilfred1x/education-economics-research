#!/usr/bin/env python3
"""
Build the complete 16–22 page publication-grade academic manuscript HTML
with all 8 embedded 300-DPI figures and 100% live CSV-sourced tables,
then compile to PDF via Chromium using compile_and_render.py.
"""
import base64
import html
import json
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
PROC = REPO / "data" / "processed"
FIG = REPO / "paper" / "figures"
INTER = REPO.parent.parent / "intermediate"
OUT_HTML = INTER / "manuscript_full.html"


def img_b64(name: str) -> str:
    b = (FIG / name).read_bytes()
    return f"data:image/png;base64,{base64.b64encode(b).decode('ascii')}"


def fmt_usd(x):
    if pd.isna(x) or x is None or x == "":
        return "—"
    return f"${float(x):,.0f}"


def fmt_pct(x, sign=False, dec=1):
    if pd.isna(x) or x is None or x == "":
        return "—"
    return f"{float(x):+{'.' + str(dec) + 'f'}}%" if sign else f"{float(x):.{dec}f}%"


def build_html():
    edu = pd.read_csv(PROC / "education_earnings_2024_ma_vs_us.csv")
    trends = pd.read_csv(PROC / "education_trends_2019_2024.csv")
    occ = pd.read_csv(PROC / "earnings_by_occupation_2024.csv")
    htest = pd.read_csv(PROC / "hypothesis_tests_2024.csv")
    mcomp = pd.read_csv(PROC / "econometric_model_comparison.csv")
    mjson = json.loads((PROC / "econometric_models_results.json").read_text())
    m3_coefs = next(m["coefficients"] for m in mjson["models"] if m["id"] == "M3")
    qdf = pd.read_csv(PROC / "quantile_regression_results.csv")
    rob = pd.read_csv(PROC / "robustness_checks.csv")
    regs = pd.read_csv(PROC / "ma_region_analysis_2024.csv")
    pumas = pd.read_csv(PROC / "ma_puma_analysis_2024.csv").sort_values("median_earnings", ascending=False)
    sc_sum = json.loads((PROC / "ma_college_scorecard_summary.json").read_text())
    qcew_ind = pd.read_csv(PROC / "ma_qcew_industries_2024.csv")
    qcew_cnt = pd.read_csv(PROC / "ma_qcew_counties_2024.csv").sort_values("avg_annual_pay", ascending=False)
    val_rep = json.loads((PROC / "testing_validation_report.json").read_text())

    # Build table rows
    t1_rows = ""
    for _, r in edu.iterrows():
        cls = ' class="hl"' if r["edu_tier"] == "Associate Degree" else ""
        t1_rows += f"<tr{cls}><td>{html.escape(str(r['edu_tier']))}</td><td class='num'>{int(r['prime_n_unweighted']):,}</td><td class='num'>{int(r['ftfy_n']):,}</td><td class='num'>{fmt_usd(r['ftfy_median'])}</td><td class='num'>{fmt_pct(r['premium_vs_hs_ftfy_pct'], True, 2)}</td><td class='num'>{fmt_usd(r['us_bls_annualized_2024'])}</td><td class='num'>{fmt_pct(r['ma_vs_us_ftfy_pct_diff'], True, 2)}</td></tr>"

    t2_rows = ""
    ba_key = "Bachelor's Degree"
    for yr in [2019, 2021, 2022, 2023, 2024]:
        sub = trends[trends["year"] == yr].set_index("edu_tier")
        t2_rows += (
            f"<tr><td class='num'><strong>{yr}</strong></td>"
            f"<td class='num'>{fmt_usd(sub.loc['High School / GED','ftfy_median_real2024'])}</td>"
            f"<td class='num'>{fmt_usd(sub.loc['Some College, No Degree','ftfy_median_real2024'])}</td>"
            f"<td class='num'><strong>{fmt_usd(sub.loc['Associate Degree','ftfy_median_real2024'])}</strong></td>"
            f"<td class='num'>{fmt_usd(sub.loc[ba_key,'ftfy_median_real2024'])}</td>"
            f"<td class='num'>{fmt_usd(sub.loc['Graduate / Professional','ftfy_median_real2024'])}</td>"
            f"<td class='num'>{sub.loc['Associate Degree','unemployment_rate_pct']:.2f}%</td></tr>"
        )

    t3_rows = ""
    for _, r in occ.iterrows():
        t3_rows += f"<tr><td>{html.escape(str(r['occ_major']))}</td><td class='num'>{int(r['n_unweighted']):,}</td><td class='num'>{r['ba_plus_share_pct']:.1f}%</td><td class='num'>{r['aa_share_pct']:.1f}%</td><td class='num'>{fmt_usd(r['median'])}</td><td class='num'>{fmt_usd(r['mean'])}</td><td class='num'>{fmt_usd(r['p90'])}</td></tr>"

    t4_rows = ""
    for _, r in htest.iterrows():
        p_str = f"{r['p_value_log']:.2e}" if pd.notna(r["p_value_log"]) else "—"
        t4_rows += f"<tr><td>{html.escape(str(r['comparison']))}</td><td class='num'>{int(r['group_a_n']):,} vs {int(r['group_b_n']):,}</td><td class='num'>{fmt_usd(r['mean_diff_usd'])}</td><td class='num'>{r['log_diff']:+.4f}</td><td class='num'>{r['welch_t_log']:.2f}</td><td class='num'>{p_str}</td></tr>"

    t5_rows = ""
    for _, r in mcomp.iterrows():
        t5_rows += f"<tr><td><strong>{r['id']}</strong></td><td>{html.escape(str(r['label']))}</td><td class='num'>{int(r['n_obs']):,}</td><td class='num'>{r['r2']:.4f}</td><td class='num'>{r['adj_r2']:.4f}</td><td class='num'>{r['aic']:,.1f}</td><td class='num'>{r['bic']:,.1f}</td><td class='num'>{r['rmse']:.4f}</td></tr>"

    t6_rows = ""
    for c in m3_coefs:
        term = c["term"].replace("C(edu_cat)[T.", "Edu: ").replace("C(race_cat)[T.", "Race: ").replace("C(race_eth)[T.", "Race: ").replace("C(region)[T.", "Region: ").replace("C(reg_cat)[T.", "Region: ").replace("C(ma_region)[T.", "Region: ").replace("]", "")
        pe = f"{c['pct_effect_exact']:+.2f}%" if c["pct_effect_exact"] is not None else "—"
        pv = "< 0.001" if c["p"] < 0.001 else f"{c['p']:.4f}"
        cls = ' class="hl"' if "Associate" in term else ""
        t6_rows += f"<tr{cls}><td>{html.escape(term)}</td><td class='num'>{c['coef']:.5f}</td><td class='num'>{c['se']:.5f}</td><td class='num'>{c['t']:.2f}</td><td class='num'>{pv}</td><td class='num'>{pe}</td></tr>"

    t7_rows = ""
    for term_key, label in [
        ("C(edu_cat)[T.Less than High School]", "Less than High School"),
        ("C(edu_cat)[T.Some College, No Degree]", "Some College, No Degree"),
        ("C(edu_cat)[T.Associate Degree]", "Associate Degree"),
        ("C(edu_cat)[T.Bachelor's Degree]", "Bachelor's Degree"),
        ("C(edu_cat)[T.Graduate / Professional]", "Graduate / Professional"),
    ]:
        sub = qdf[qdf["term"] == term_key].set_index("quantile")
        cls = ' class="hl"' if "Associate" in label else ""
        t7_rows += (
            f"<tr{cls}><td>{label}</td>"
            f"<td class='num'>{sub.loc[0.25,'coef']:+.4f} ({sub.loc[0.25,'pct_effect_exact']:+.1f}%)</td>"
            f"<td class='num'>{sub.loc[0.50,'coef']:+.4f} ({sub.loc[0.50,'pct_effect_exact']:+.1f}%)</td>"
            f"<td class='num'>{sub.loc[0.75,'coef']:+.4f} ({sub.loc[0.75,'pct_effect_exact']:+.1f}%)</td></tr>"
        )

    t8_rows = ""
    for s in sc_sum["sector_summary"]:
        cls = ' class="hl"' if s["sector_group"] == "Public — Associate" else ""
        cp = f"{s['median_completion_pct']:.1f}%" if s["median_completion_pct"] is not None else "—"
        pl = f"{s['median_pell_pct']:.1f}%" if s["median_pell_pct"] is not None else "—"
        tu = fmt_usd(s["median_tuition_in_state"]) if s["median_tuition_in_state"] is not None else "—"
        t8_rows += f"<tr{cls}><td>{html.escape(s['sector_group'])}</td><td class='num'>{s['n_institutions']}</td><td class='num'>{fmt_usd(s['median_of_10yr_earnings'])}</td><td class='num'>{cp}</td><td class='num'>{pl}</td><td class='num'>{tu}</td><td class='num'>{s['total_enrollment']:,}</td></tr>"

    t9_rows = ""
    for _, r in qcew_ind[qcew_ind["industry_code"] != "1029"].iterrows():
        cls = ' class="hl"' if str(r["industry_code"]) == "10" else ""
        t9_rows += f"<tr{cls}><td>{html.escape(str(r['industry_name']))}</td><td class='num'>{int(r['employment']):,}</td><td class='num'>{fmt_usd(r['avg_annual_pay'])}</td><td class='num'>{r['avg_weekly_wage']:,.0f}</td><td class='num'>{r['oty_pay_pct']:+.1f}%</td><td class='num'>{r['oty_emp_pct']:+.1f}%</td></tr>"

    t10_rows = ""
    for _, r in rob.iterrows():
        t10_rows += f"<tr><td>{html.escape(str(r['specification']))}</td><td class='num'>{int(r['n_obs']):,}</td><td class='num'>{r['r2']:.4f}</td><td class='num'>{r['associate_coef']:.4f} ({r['associate_se']:.4f})</td><td class='num'><strong>+{r['associate_pct']:.2f}%</strong></td><td class='num'>+{r['bachelor_pct']:.2f}%</td><td class='num'>+{r['grad_pct']:.2f}%</td></tr>"

    t11_rows = ""
    for _, r in regs.sort_values("median_earnings", ascending=False).iterrows():
        t11_rows += f"<tr><td>{html.escape(str(r['ma_region']))}</td><td class='num'>{int(r['n_pumas'])}</td><td class='num'>{r['ba_plus_share_pct']:.2f}%</td><td class='num'>{r['aa_share_pct']:.2f}%</td><td class='num'>{fmt_usd(r['median_earnings'])}</td><td class='num'>{fmt_usd(r['mean_earnings'])}</td><td class='num'>{int(r['worker_n']):,}</td></tr>"

    t12_rows = ""
    for _, r in qcew_cnt.iterrows():
        t12_rows += f"<tr><td>{html.escape(str(r['county']))}</td><td class='num'>{int(r['employment']):,}</td><td class='num'>{fmt_usd(r['avg_annual_pay'])}</td><td class='num'>{r['lq_avg_annual_pay']:.2f}</td><td class='num'>{r['oty_emp_pct']:+.1f}%</td><td class='num'>{r['oty_pay_pct']:+.1f}%</td></tr>"

    app_a_rows = ""
    for i, (_, r) in enumerate(pumas.iterrows(), start=1):
        app_a_rows += f"<tr><td class='num'>{i}</td><td>{html.escape(str(r['puma_name']))}</td><td>{html.escape(str(r['ma_region']).split(' / ')[0])}</td><td class='num'>{r['ba_plus_share_pct']:.1f}%</td><td class='num'>{r['aa_share_pct']:.1f}%</td><td class='num'>{int(r['worker_n']):,}</td><td class='num'>{fmt_usd(r['median_earnings'])}</td></tr>"

    app_b_rows = ""
    for c in sc_sum["public_community_colleges"]:
        cp = f"{c['completion_rate_150pct']*100:.1f}%" if c.get("completion_rate_150pct") is not None else "—"
        pl = f"{c['pell_grant_rate']*100:.1f}%" if c.get("pell_grant_rate") is not None else "—"
        sz = f"{int(c['student_size']):,}" if c.get("student_size") is not None else "—"
        app_b_rows += f"<tr><td>{html.escape(str(c['name']))}</td><td>{html.escape(str(c['city']))}</td><td class='num'>{sz}</td><td class='num'>{pl}</td><td class='num'>{cp}</td><td class='num'>{fmt_usd(c.get('earnings_6yr_median'))}</td><td class='num'><strong>{fmt_usd(c.get('earnings_10yr_median'))}</strong></td></tr>"

    app_c_rows = ""
    for r in val_rep["results"]:
        app_c_rows += f"<tr><td><strong>{r['test_id']}</strong></td><td>{html.escape(r['category'])}</td><td>{html.escape(r['check'])}</td><td class='num'><span class='badge-pass'>{r['status']}</span></td><td style='font-size:7.6pt'>{html.escape(r['detail'])}</td></tr>"

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Educational Attainment, Earnings, and Economic Mobility: An Empirical Analysis of Massachusetts</title>
<style>
  :root {{
    --navy: #0f294a;
    --teal: #0f766e;
    --slate: #475569;
    --border: #cbd5e1;
    --tint: #f4f7fb;
    --bg: #ffffff;
    --text: #1e293b;
  }}
  @page {{
    size: letter portrait;
    margin: 0.65in 0.72in 0.65in 0.72in;
    @top-left {{
      content: "Educational Attainment, Earnings, and Economic Mobility in Massachusetts";
      font-family: 'Georgia', serif;
      font-size: 7.5pt;
      color: #64748b;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 4pt;
    }}
    @top-right {{
      content: "Applied Economics Working Paper · Dec 2026";
      font-family: 'Georgia', serif;
      font-size: 7.5pt;
      color: #64748b;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 4pt;
    }}
    @bottom-center {{
      content: counter(page);
      font-family: 'Georgia', serif;
      font-size: 8.5pt;
      color: #334155;
    }}
  }}
  @page :first {{
    margin: 0.8in 0.75in;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-center {{ content: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    width: 100%;
    padding-right: 4pt;
    font-family: 'Georgia', 'Liberation Serif', serif;
    font-size: 10.5pt;
    line-height: 1.50;
    color: var(--text);
    margin: 0;
    padding: 0;
    background: var(--bg);
  }}
  .title-page {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 9.2in;
    border-top: 6pt solid var(--navy);
    padding-top: 28pt;
  }}
  .tp-kicker {{
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--teal);
    margin-bottom: 14pt;
  }}
  .tp-title {{
    font-size: 25pt;
    line-height: 1.18;
    color: var(--navy);
    margin: 0 0 12pt 0;
    font-weight: 700;
  }}
  .tp-sub {{
    font-size: 12.5pt;
    line-height: 1.4;
    color: var(--slate);
    margin: 0 0 28pt 0;
    font-style: italic;
  }}
  .tp-meta {{
    background: var(--tint);
    border-left: 4pt solid var(--navy);
    padding: 16pt 20pt;
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 9pt;
    line-height: 1.6;
  }}
  .tp-kpis {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10pt;
    margin-top: 24pt;
  }}
  .tp-kpi {{
    border: 1pt solid var(--border);
    border-top: 3pt solid var(--teal);
    padding: 10pt 8pt;
    text-align: center;
    background: #fff;
  }}
  .tp-kpi .v {{ font-family: 'DejaVu Sans', sans-serif; font-size: 14pt; font-weight: 800; color: var(--navy); }}
  .tp-kpi .l {{ font-family: 'DejaVu Sans', sans-serif; font-size: 7.2pt; text-transform: uppercase; color: var(--slate); margin-top: 3pt; }}
  .tp-foot {{
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.2pt;
    color: var(--slate);
    border-top: 1pt solid var(--border);
    padding-top: 10pt;
  }}
  .abstract-box {{
    background: var(--tint);
    border: 1pt solid var(--border);
    border-top: 3pt solid var(--navy);
    padding: 14pt 18pt;
    margin-bottom: 18pt;
  }}
  .abstract-box h2 {{
    font-size: 11pt;
    margin: 0 0 6pt 0;
    border: none;
    padding: 0;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-family: 'DejaVu Sans', sans-serif;
  }}
  .abstract-box p {{ margin: 0; font-size: 10.0pt; line-height: 1.45; }}
  .toc {{
    border: 1pt solid var(--border);
    padding: 12pt 16pt;
    margin-bottom: 16pt;
    background: #fff;
  }}
  .toc h2 {{ font-size: 10.5pt;
    max-width: 100%;
    overflow-x: hidden; margin: 0 0 8pt 0; border-bottom: 1pt solid var(--border); padding-bottom: 4pt; font-family: 'DejaVu Sans', sans-serif; text-transform: uppercase; letter-spacing: 0.06em; }}
  .toc-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3pt 22pt; font-family: 'DejaVu Sans', sans-serif; font-size: 8.3pt; color: var(--text); }}
  h1 {{ font-size: 14pt; color: var(--navy); margin: 18pt 0 6pt 0; border-bottom: 1.5pt solid var(--navy); padding-bottom: 3pt; break-after: avoid; }}
  h2 {{ font-size: 11.2pt; color: var(--navy); margin: 13pt 0 5pt 0; break-after: avoid; }}
  h3 {{ font-size: 10pt; color: var(--teal); margin: 10pt 0 3pt 0; break-after: avoid; }}
  p {{ margin: 0 0 7.5pt 0; text-align: justify; hyphens: auto; }}
  ul, ol {{ margin: 4pt 0 8pt 0; padding-left: 18pt; }}
  li {{ margin-bottom: 3.5pt; font-size: 10.2pt; }}
  .eq-box {{
    background: var(--tint);
    border-left: 3pt solid var(--teal);
    padding: 8pt 14pt;
    margin: 9pt 0;
    font-family: 'Georgia', serif;
    font-size: 9.6pt;
    text-align: center;
    break-inside: avoid;
  }}
  .callout {{
    background: #ecfdf5;
    border-left: 3.5pt solid var(--teal);
    padding: 8pt 12pt;
    margin: 10pt 0;
    font-size: 9.1pt;
    break-inside: avoid;
  }}
  table {{
    width: 98%;
    border-collapse: collapse;
    margin: 9pt 0 11pt 0;
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.2pt;
    break-inside: avoid;
  }}
  table.compact {{ font-size: 6.9pt; }}
  table.compact th, table.compact td {{ padding: 2.3pt 4pt; }}
  table.allow-break {{ break-inside: auto; }}
  thead {{ display: table-header-group; }}
  tr {{ break-inside: avoid; }}
  th {{
    background: var(--navy);
    color: #fff;
    font-weight: 700;
    text-align: left;
    padding: 4.5pt 5pt;
    border-bottom: 1.5pt solid var(--navy);
  }}
  td {{
    padding: 3.6pt 5pt;
    border-bottom: 0.5pt solid var(--border);
    vertical-align: top;
  }}
  th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tbody tr:nth-child(even) {{ background: #f8fafc; }}
  tbody tr.hl {{ background: #ecfdf5 !important; font-weight: 600; }}
  .tcap {{
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    color: var(--navy);
    margin: 10pt 0 3pt 0;
    break-after: avoid;
  }}
  .tnote {{
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 7.2pt;
    color: var(--slate);
    margin: -7pt 0 9pt 0;
    line-height: 1.35;
  }}
  figure {{
    margin: 10pt 0;
    max-width: 98%;
    padding: 6pt;
    border: 0.75pt solid var(--border);
    background: #fff;
    break-inside: avoid;
  }}
  figure img {{
    max-width: 100%;
    width: auto;
    height: auto;
    display: block;
  }}
  figcaption {{
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 7.6pt;
    color: var(--slate);
    margin-top: 5pt;
    line-height: 1.35;
  }}
  .page-break {{ page-break-before: always; }}
  .refs p {{ padding-left: 20pt; text-indent: -20pt; font-size: 8.8pt; line-height: 1.4; margin-bottom: 5.5pt; text-align: left; }}
  a {{ color: var(--teal); text-decoration: none; }}
  .badge-pass {{ background: #dcfce7; color: #166534; font-weight: 700; padding: 1pt 4pt; border-radius: 3pt; font-size: 6.8pt; }}
  code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 8pt; background: #f1f5f9; padding: 0.5pt 2.5pt; border-radius: 2pt; }}
</style>
</head>
<body>

<!-- ==================== TITLE PAGE ==================== -->
<div class="title-page">
  <div>
    <div class="tp-kicker">Applied Economics Research Paper · Version 2.0</div>
    <h1 class="tp-title" style="border:none; margin:0 0 12pt 0; font-size:25pt;">Educational Attainment, Earnings, and Economic Mobility: An Empirical Analysis of Massachusetts</h1>
    <div class="tp-sub">Evidence from U.S. Census ACS 1-Year Microdata (2019, 2021–2024), U.S. BLS Benchmarks, U.S. Dept. of Education College Scorecard (IPEDS/NCES), and Massachusetts EOLWD Administrative Wage Records</div>

    <div class="tp-meta">
      <strong>Date:</strong> December 2026 &nbsp;|&nbsp; <strong>Geographic Scope:</strong> Massachusetts (54 PUMAs, 14 Counties) vs. United States<br/>
      <strong>JEL Classifications:</strong> I24 (Education &amp; Inequality), I26 (Returns to Education), J24 (Human Capital), J31 (Wage Level &amp; Structure), R12 (Spatial Wage Analysis)<br/>
      <strong>Primary Microdata:</strong> 364,507 person-level ACS PUMS records (139,569 prime-age workers; 28,508 in 2024; 22,821 FTFY)<br/>
      <strong>Institutional &amp; Admin Data:</strong> 140 MA Colleges (IPEDS/College Scorecard) &amp; 3.64M Covered Jobs (MA EOLWD/BLS QCEW ES-202)<br/>
      <strong>Reproducibility:</strong> All raw files SHA-256 verified · Automated test suite: 12/12 PASSED · Constant 2024 USD
    </div>

    <div class="tp-kpis">
      <div class="tp-kpi"><div class="v">48.3%</div><div class="l">MA Adults 25+ with BA+</div></div>
      <div class="tp-kpi"><div class="v">$69,037</div><div class="l">AA FTFY Median (2024)</div></div>
      <div class="tp-kpi"><div class="v">+17.69%</div><div class="l">M3 Conditional AA vs. HS</div></div>
      <div class="tp-kpi"><div class="v">2.9×</div><div class="l">Top vs. Bottom PUMA Gap</div></div>
    </div>
  </div>

  <div class="tp-foot">
    <strong>Methodological Disclosure:</strong> All regression estimates reflect observational conditional associations derived from cross-sectional and pooled repeated-cross-section survey data lacking quasi-experimental instruments. Standard 2020 1-Year ACS PUMS data were not released by the U.S. Census Bureau due to COVID-19 disruptions and are excluded from trend panels. No observations, coefficients, p-values, or citations in this manuscript are simulated or fabricated.
  </div>
</div>

<!-- ==================== ABSTRACT & TOC ==================== -->
<div class="abstract-box">
  <h2>Abstract</h2>
  <p>Massachusetts operates one of the most heavily credentialed labor markets in the United States, with 48.30% of adults aged 25 and older holding at least a bachelor's degree in 2024. That statewide headline obscures two policy-critical questions: how large are earnings premiums for associate degrees relative to incomplete college coursework and high school diplomas, and how evenly do those gains spread across institutions and regions? This study integrates four authentic public data pillars: (1) 364,507 person-level microdata records from five waves of the U.S. Census Bureau ACS 1-Year PUMS for Massachusetts (2019, 2021–2024), deflated to constant 2024 dollars via Census <code>ADJINC</code> and FRED <code>CPIAUCSL</code>; (2) U.S. Bureau of Labor Statistics (BLS) 2024 CPS national benchmarks; (3) U.S. Department of Education College Scorecard (IPEDS/NCES) institutional records covering all 140 Massachusetts colleges and universities; and (4) Massachusetts Executive Office of Labor and Workforce Development (EOLWD) / BLS Quarterly Census of Employment and Wages (QCEW/ES-202) administrative payroll data covering 3,644,805 jobs across all 14 counties. In 2024, full-time, full-year (FTFY) associate degree holders earned a weighted median of <strong>$69,037</strong>—19.30% above high school graduates ($57,869), 13.33% above workers with some college and no degree ($60,915), and 20.80% above annualized U.S. BLS weekly medians for associate holders ($57,148). In survey-weighted least squares (WLS) models controlling for potential experience, sex, marital status, nativity, race/ethnicity, weekly hours, and region (<em>N</em> = 28,508, <em>R</em>² = 0.4285, HC3 robust SEs), an associate degree is associated with <strong>+17.69%</strong> higher annual wage earnings (<em>β</em> = 0.16288, SE = 0.02276, <em>p</em> &lt; 0.001). Institutional Scorecard data reveal sharp equity and completion contrasts: Massachusetts' 16 public community colleges serve a substantially higher share of Pell Grant recipients (43.9% median) than private nonprofit four-year colleges (26.0%), yet post lower 150% completion rates (23.4% vs. 72.5%) and lower 10-year post-entry median earnings ($49,012 vs. $72,840). Spatially, median resident prime-age earnings span a 2.9-fold gap across 54 PUMAs ($139,800 in Needham/Wellesley/Westwood vs. $48,215 in Mattapan/Roxbury), while administrative workplace pay spans from $131,280 in Suffolk County to $54,261 in Franklin County. Because observational microdata cannot fully separate causal human-capital acquisition from ability selection and signaling, results are interpreted strictly as conditional labor-market associations.</p>
</div>

<div class="toc">
  <h2>Table of Contents</h2>
  <div class="toc-grid">
    <div>1. Introduction &amp; Research Motivation</div>
    <div>9. Robustness &amp; Sensitivity Checks</div>
    <div>2. Literature Review</div>
    <div>10. Geographic Stratification &amp; Economic Mobility</div>
    <div>3. Research Hypotheses</div>
    <div>11. Policy Discussion</div>
    <div>4. Theoretical Framework</div>
    <div>12. Limitations &amp; Non-Causal Interpretation</div>
    <div>5. Data Sources &amp; Institutional Context</div>
    <div>13. Future Research Agenda</div>
    <div>6. Econometric Methodology &amp; Specifications</div>
    <div>14. Conclusion</div>
    <div>7. Empirical Results &amp; Benchmarks</div>
    <div>15. Verified References</div>
    <div>8. Econometric Diagnostics</div>
    <div>Appendices A–C: PUMAs, Colleges &amp; Validation</div>
  </div>
</div>

<!-- ==================== SECTION 1 ==================== -->
<h1>1. Introduction &amp; Research Motivation</h1>
<p>Between Needham and Mattapan lies roughly ten miles of commuter rail and a $91,585 chasm in median prime-age resident earnings. That stark contrast captures the central tension of the modern Massachusetts economy. Viewed through statewide averages, the Commonwealth resembles an unmatched human-capital engine: nearly half of adults hold a bachelor's degree or higher, life-sciences and higher-education clusters anchor high-wage payrolls, and median earnings outpace national benchmarks at every educational tier. Yet aggregate statistics conceal sharp non-linearities between degree levels, persistent disparities across demographic groups, stark differences in institutional completion rates, and steep geographic stratification separating knowledge-economy suburbs from post-industrial Gateway Cities and rural western counties.</p>

<p>For prospective students—particularly working adults and Pell-eligible community college entrants—the decision to complete a two-year credential rather than stopping with partial credits carries major financial stakes. Evaluating that choice accurately requires moving beyond headline bachelor's-versus-high-school comparisons to examine the entire credential ladder, the institutional ecosystems that produce those credentials, and the local labor markets where graduates work.</p>

<p>This study organizes its empirical investigation around four linked research questions:</p>
<ol>
  <li><strong>Credential Premiums &amp; National Benchmarks:</strong> How large are conditional and unconditional earnings premiums across educational attainment tiers—especially associate degrees relative to high school diplomas and incomplete college coursework—in Massachusetts, and how do Massachusetts earnings compare with U.S. national BLS benchmarks?</li>
  <li><strong>Distributional Heterogeneity:</strong> Do conditional returns to associate, bachelor's, and graduate degrees stay constant across low, median, and high earners, or do credential gaps widen at the upper tail of the wage distribution?</li>
  <li><strong>Institutional &amp; Administrative Alignment:</strong> How do person-level ACS survey patterns align with U.S. Department of Education College Scorecard institutional outcomes (completion, Pell share, 10-year earnings) and Massachusetts EOLWD/BLS QCEW administrative payroll records across industries and counties?</li>
  <li><strong>Spatial Stratification &amp; Mobility:</strong> How closely does educational attainment align with median earnings across Massachusetts' 54 official 2020-vintage Public Use Microdata Areas (PUMAs), and how do workplace-based county wages diverge from resident-based earnings?</li>
</ol>

<p>Methodologically, the project commits to full reproducibility and transparent epistemic restraint. Every number is produced programmatically from raw, checksum-verified public data files, deflated to constant 2024 U.S. dollars, audited for missingness and duplicates, and tested across alternative econometric estimators, sample restrictions, and functional forms. Crucially, the paper maintains a strict boundary between conditional correlations observed in survey data and causal returns requiring exogenous identification.</p>

<!-- ==================== SECTION 2 ==================== -->
<h1>2. Literature Review</h1>

<h2>2.1 Human Capital Theory and the Mincer Earnings Function</h2>
<p>Modern labor economics begins with <a href="https://www.nber.org/books-and-chapters/human-capital-theoretical-and-empirical-analysis-special-reference-education-first-edition">Becker (1964)</a>, who formalized education and on-the-job training as productive investments analogous to physical capital. Under human-capital theory, individuals incur direct tuition expenses and forgone wages today to acquire cognitive and technical skills that raise their marginal productivity—and equilibrium compensation—tomorrow. <a href="https://econpapers.repec.org/RePEc:nbr:nberbk:minc74-1">Mincer (1974)</a> translated Becker's theoretical optimization into one of the most widely estimated empirical equations in social science, regressing log earnings linearly on years of schooling and quadratically on potential labor-market experience. The quadratic experience profile captures diminishing marginal returns to on-the-job learning and reproduces the concave life-cycle earnings trajectory documented across modern economies.</p>

<h2>2.2 Signaling Theory and Sheepskin Effects</h2>
<p><a href="https://doi.org/10.2307/1882010">Spence (1973)</a> challenged pure productivity interpretations by demonstrating that educational credentials can function as credible market signals under asymmetric information. If acquiring a diploma is less costly (in effort, time, or academic preparation) for higher-ability workers, employers rationally offer higher wages to degree holders even if schooling itself contributes modest incremental skill. Empirically, pure Mincer linearity implies that each additional year of schooling yields the same proportional earnings gain. By contrast, signaling or "sheepskin" effects generate discrete step jumps at graduation thresholds—predicting that completing an associate degree should deliver substantially higher wages than accumulating comparable credits without a credential.</p>

<h2>2.3 Causal Identification and Omitted-Variable Bias</h2>
<p>Ordinary least squares (OLS) regressions of earnings on schooling inevitably risk confounding true returns with unobserved ability, motivation, family wealth, and school quality. <a href="https://davidcard.berkeley.edu/papers/causal_educ_earnings.pdf">Card (1999)</a> synthesized three decades of quasi-experimental evidence—including identical-twin studies, compulsory schooling reforms, and college-proximity instrumental variables (IV)—to quantify that bias. Card concluded that twin comparisons indicate modest upward ability bias (roughly 10%), whereas IV estimates frequently exceed OLS by 20–40%, likely because IV captures higher marginal returns among credit-constrained students while correcting classical measurement error in self-reported schooling. For observational cross-sectional studies using Census microdata, Card's review establishes a clear interpretive standard: OLS and WLS estimates describe conditional associations, not causal treatment effects.</p>

<h2>2.4 Skill-Biased Technical Change and Wage Polarization</h2>
<p><a href="https://www.hup.harvard.edu/books/9780674035300">Goldin and Katz (2008)</a> framed twentieth-century U.S. wage inequality as a dynamic race between educational supply and skill-biased technological change (SBTC). When secondary and postsecondary attainment expanded faster than technology shifted demand toward abstract skills, wage inequality compressed; when college completion growth slowed after 1980, college wage premiums surged sharply. Building on that framework, <a href="https://economics.mit.edu/sites/default/files/publications/trends%20in%20us%20wage%202008.pdf">Autor, Katz, and Kearney (2008)</a> showed that post-1987 U.S. wage dispersion polarized: upper-tail (90/50) inequality expanded relentlessly while lower-tail (50/10) dispersion flattened or reversed. This literature motivates examining education premiums across quantiles rather than focusing exclusively on conditional means.</p>

<h2>2.5 Community College and Associate Degree Returns</h2>
<p>Because public two-year colleges disproportionately enroll lower-income, first-generation, and working-adult learners, evaluating sub-baccalaureate returns carries direct mobility implications. <a href="https://econpapers.repec.org/RePEc:aea:aecrev:v:85:y:1995:i:3:p:600-614">Kane and Rouse (1995)</a> analyzed National Longitudinal Study of the High School Class of 1972 transcript records and found meaningful earnings gains per college credit as well as discrete positive returns to completing two- and four-year degrees. Reviewing two decades of empirical studies, <a href="https://doi.org/10.1177/0091552110395575">Belfield and Bailey (2011)</a> documented consistent positive earnings returns to associate degrees over high school diplomas, while emphasizing dramatic dispersion across fields of study and gender. Using administrative unemployment-insurance wage records linked to Kentucky community college transcripts, <a href="https://doi.org/10.1086/671809">Jepsen, Troske, and Coomes (2014)</a> confirmed substantial returns to associate degrees and diplomas—especially in nursing, allied health, and technical trades—alongside significant positive employment effects for women.</p>

<h2>2.6 Massachusetts and New England Regional Labor Markets</h2>
<p>Regional context matters because local industry composition shapes the demand for credentials. In a Federal Reserve Bank of Boston New England Public Policy Center report analyzing four decades of administrative wage records (1980–2024), <a href="https://www.bostonfed.org/publications/new-england-public-policy-center-research-report/2026/educational-attainment-wage-growth-in-new-england.aspx">Wu and Liu (2026)</a> found that New England achieved the fastest per capita personal income growth among U.S. census divisions alongside rapid expansion in bachelor's and advanced degree attainment. They also documented steeper experience-wage growth trajectories for college-educated workers and localized wage spillovers. The present study complements that long-run macro-regional perspective with micro-level disaggregation across associate degrees, incomplete college, occupational groups, institutional College Scorecard outcomes, county payroll wages, and all 54 Massachusetts PUMAs.</p>

<!-- ==================== SECTION 3 ==================== -->
<h1>3. Research Hypotheses</h1>
<p>Synthesizing the theoretical and empirical literature, five testable hypotheses are pre-specified prior to estimation:</p>
<ul>
  <li><strong>H1 — Credential / Sheepskin Hypothesis:</strong> Holding potential experience and demographic covariates constant, associate degree holders earn statistically significantly more than both high school graduates and workers with "some college, no degree," and a categorical credential specification (M2) provides superior penalized fit over a purely linear schooling model (M1), i.e., <em>AIC</em><sub>M2</sub> &lt; <em>AIC</em><sub>M1</sub>.</li>
  <li><strong>H2 — Regional Wage-Level Hypothesis:</strong> Full-time, full-year Massachusetts workers earn higher real median annual wages than U.S. national BLS CPS medians across every major educational attainment tier.</li>
  <li><strong>H3 — Upper-Tail Widening Hypothesis:</strong> Conditional log-earnings premiums for bachelor's and graduate degrees are larger at the 75th conditional percentile (<em>q</em> = 0.75) than at the 25th percentile (<em>q</em> = 0.25), reflecting convex upper-tail returns consistent with SBTC.</li>
  <li><strong>H4 — Spatial Stratification Hypothesis:</strong> Sub-state median earnings across Massachusetts' 54 official 2020-vintage PUMAs display wide dispersion strongly correlated with local bachelor's-or-higher attainment shares.</li>
  <li><strong>H5 — Institutional Equity &amp; Completion Contrast Hypothesis:</strong> Public community colleges in Massachusetts serve higher shares of low-income (Pell Grant) students while exhibiting lower 150% completion rates and lower unadjusted 10-year post-entry median earnings than public and private nonprofit four-year institutions.</li>
</ul>

<!-- ==================== SECTION 4 ==================== -->
<h1>4. Theoretical Framework</h1>
<p>Consider a utility-maximizing individual selecting schooling duration <em>S</em> to maximize the present discounted value of lifetime earnings net of direct tuition and forgone labor income. Under Becker's (1964) benchmark with constant discount rate <em>r</em> and no credit constraints, optimal schooling equates the marginal internal rate of return to schooling with the market interest rate. Mincer (1974) operationalized this equilibrium as a log-linear relationship linking wages to schooling <em>S</em> and potential experience <em>E</em>:</p>

<div class="eq-box">
  ln(<em>W<sub>i</sub></em>) = <em>β</em><sub>0</sub> + <em>β</em><sub>1</sub> <em>S<sub>i</sub></em> + <em>β</em><sub>2</sub> <em>E<sub>i</sub></em> + <em>β</em><sub>3</sub> <em>E<sub>i</sub></em><sup>2</sup> + <em>ε<sub>i</sub></em>, &nbsp;&nbsp; where <em>E<sub>i</sub></em> = max(0, min(60, Age<sub><em>i</em></sub> &minus; <em>S<sub>i</sub></em> &minus; 6))
</div>

<p>From the quadratic term, the implied peak-experience turning point occurs at <em>E*</em> = &minus;<em>β</em><sub>2</sub> / (2<em>β</em><sub>3</sub>). Under pure Mincer linearity, every year of postsecondary education yields the same approximate proportional gain. However, incorporating Spence (1973) signaling introduces discrete discontinuities at credential completion milestones:</p>

<div class="eq-box">
  <em>γ</em><sub>AA</sub> &minus; <em>γ</em><sub>Some College</sub> &gt; 0 &nbsp;&nbsp;(discrete "sheepskin" premium for completing a two-year degree)
</div>

<p>Because unobservable ability <em>A<sub>i</sub></em> enters both schooling choice and earnings, the OLS probability limit equals the causal return plus an omitted-variable bias term: plim(<em>β̂</em><sub>1</sub>) = <em>β</em><sub>1</sub><sup>causal</sup> + Cov(<em>S<sub>i</sub></em>, <em>A<sub>i</sub></em>)/Var(<em>S<sub>i</sub></em>). Adding demographic controls, hours worked, region fixed effects, and occupation/industry indicators reduces confounding from labor supply and sectoral sorting, yet cannot eliminate latent ability or family-background bias.</p>

<p>Finally, SBTC predicts that technological complementarity amplifies returns disproportionately among workers performing non-routine cognitive tasks (Autor et al., 2008). Consequently, conditional earnings dispersion is expected to be wider among bachelor's and graduate degree holders than among high school graduates, causing quantile regression slopes <em>β</em>(<em>q</em>) to increase monotonically with <em>q</em>.</p>

<!-- ==================== SECTION 5 ==================== -->
<h1>5. Data Sources &amp; Institutional Context</h1>
<p>This study integrates five authentic, publicly accessible federal and state datasets retrieved programmatically and logged with UTC timestamps and SHA-256 checksums:</p>

<ol>
  <li><strong>U.S. Census Bureau ACS 1-Year PUMS (Massachusetts, FIPS 25):</strong> Five person-level microdata waves retrieved from <code>www2.census.gov/programs-surveys/acs/data/pums/</code>: 2019 (<em>n</em> = 70,579), 2021 (<em>n</em> = 73,108), 2022 (<em>n</em> = 73,077), 2023 (<em>n</em> = 73,126), and 2024 (<em>n</em> = 74,617), totaling <strong>364,507</strong> person records. <em>Data gap note:</em> Standard 2020 1-Year ACS PUMS was not released by the Census Bureau due to COVID-19 response disruptions and is excluded from all panels.</li>
  <li><strong>Official 2020 Census PUMA Definitions (Massachusetts):</strong> All 54 2020-vintage Public Use Microdata Area names parsed from <code>2020_PUMA_Names.pdf</code> (applicable to ACS waves 2022–2024).</li>
<li><strong>U.S. Bureau of Labor Statistics (BLS) CPS Benchmarks (2024):</strong> Official annual average median usual weekly earnings for full-time wage and salary workers aged 25+, transcribed from official published BLS HTML tables (annualized &times; 52): <a href="https://www.bls.gov/cps/cpsaat37b.htm">CPS Table 37b</a> (including the official combined <em>Advanced degree</em> row: $1,901/wk = $98,852/yr, 19,911k workers; comprising Master's $1,840/wk, Professional $2,363/wk, and Doctoral $2,278/wk) and <a href="https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm">BLS Education Pays (2024)</a> for unemployment rates and degree sub-tier detail.</li>
  <li><strong>Federal Reserve Economic Data (FRED):</strong> 20 public CSV series including <code>CPIAUCSL</code> (CPI-U, 1947–2026), <code>MAUR</code> / <code>UNRATE</code>, <code>MEHOINUSMAA672N</code> / <code>MEHOINUSA672N</code>, and <code>MANA</code> / <code>PAYEMS</code>.</li>
  <li><strong>U.S. Dept. of Education College Scorecard API (IPEDS/NCES):</strong> Institutional universe of <strong>140 Massachusetts postsecondary institutions</strong> (126 reporting 10-year post-entry median earnings), including ownership sector, predominant degree awarded, enrollment size, Pell Grant share, 150% completion rates, in-state tuition, and 6- and 10-year median earnings. Retrieved from <code>api.data.gov/ed/collegescorecard/v1/schools.json?school.state=MA</code>.</li>
  <li><strong>Massachusetts EOLWD / BLS QCEW (ES-202) 2024 Annual Averages:</strong> Joint federal-state administrative payroll census covering <strong>3,644,805 covered jobs</strong> across 283,752 establishments statewide ($350.3 billion total annual wages) disaggregated across 12 NAICS supersectors and all <strong>14 Massachusetts counties</strong> (<code>data.bls.gov/cew/data/api/2024/a/area/25000.csv</code> and county FIPS 25001–25027).</li>
</ol>

<h2>5.1 Inflation Adjustment and Sample Selection</h2>
<p>Every nominal wage (<code>WAGP</code>) and total personal income (<code>PINCP</code>) record in the ACS PUMS is converted to <strong>constant 2024 U.S. dollars</strong> in two steps—first applying the Census within-year rolling-reference adjustment factor (<code>ADJINC</code>), then scaling by annual average CPI-U:</p>

<div class="eq-box">
  <em>W</em><sub><em>i,t</em></sub><sup>real 2024</sup> = <em>W</em><sub><em>i,t</em></sub><sup>nominal</sup> &times; (ADJINC<sub><em>i,t</em></sub> / 1,000,000) &times; (CPI-U<sub>2024</sub> / CPI-U<sub><em>t</em></sub>)
</div>

<p>Automated duplicate screening confirmed <strong>zero</strong> duplicate composite keys <code>(ACS_YEAR, SERIALNO, SPORDER)</code> across all 364,507 records. The primary econometric sample restricts to prime-age (25–64) employed wage earners with real annual wage earnings ≥ $1,000 and non-missing educational attainment (<strong><em>N</em> = 28,508</strong> in 2024, weighted 2,892,638; <strong><em>N</em> = 139,569</strong> pooled 2019–2024). The full-time, full-year (FTFY) benchmark subsample requires usual weekly hours ≥ 35 and weeks worked ≥ 50 (<strong><em>N</em> = 22,821</strong> in 2024).</p>

<!-- ==================== SECTION 6 ==================== -->
<h1>6. Econometric Methodology &amp; Specifications</h1>
<p>Let <em>y<sub>i</sub></em> = ln(<em>W<sub>i</sub></em><sup>real 2024</sup>) denote log real annual wage earnings. All main models (M1–M6) are estimated by survey-weighted least squares (WLS) using normalized person weights <em>w<sub>i</sub></em> = PWGTP<sub><em>i</em></sub> / mean(PWGTP) and MacKinnon–White <strong>HC3 heteroskedasticity-robust standard errors</strong>, which adjust leverage-weighted squared residuals and outperform classical OLS standard errors under non-constant variance:</p>

<ul>
  <li><strong>M1 (Baseline Mincer):</strong> <em>y<sub>i</sub></em> = <em>β</em><sub>0</sub> + <em>β</em><sub>1</sub><em>S<sub>i</sub></em> + <em>β</em><sub>2</sub><em>E<sub>i</sub></em> + <em>β</em><sub>3</sub><em>E<sub>i</sub></em><sup>2</sup> + <em>ε<sub>i</sub></em></li>
  <li><strong>M2 (Categorical / Sheepskin):</strong> Replaces linear <em>S<sub>i</sub></em> with 5 education indicators (reference: High School / GED) to test credential non-linearity.</li>
  <li><strong>M3 (Extended Demographics &amp; Region — Preferred Main Model):</strong> Adds female, married, and native-born indicators, 4 race/ethnicity indicators, ln(<code>WKHP</code><sub><em>i</em></sub>), and 5 Massachusetts regional dummies (reference: Suffolk / Boston Metro).</li>
  <li><strong>M4 (Full Structural Controls):</strong> Extends M3 with broad SOC occupation and NAICS industry fixed effects to isolate within-sector credential differences (noting potential "bad control" attenuation if education operates partially through occupational access).</li>
  <li><strong>M5 (Interaction Model):</strong> Extends M3 with <code>Education × Female</code> and <code>Education × Experience</code> interaction terms to test differential returns by sex and career stage.</li>
  <li><strong>M6 (Pooled 2019–2024 Panel):</strong> Estimates M3's core demographic and hours specification on all 139,569 pooled prime-age workers with ACS year fixed effects (reference: 2019).</li>
</ul>

<p>For any binary indicator coefficient <em>γ̂<sub>k</sub></em> in a log-earnings equation, interpreting <em>γ̂<sub>k</sub></em> × 100% directly understates large positive effects. Exact percentage differences relative to the reference category are computed via the Halvorsen–Palmquist transformation:</p>

<div class="eq-box">
  %Δ<sub><em>k</em></sub> = (exp(<em>γ̂<sub>k</sub></em>) &minus; 1) &times; 100%
</div>

<p>To characterize effects beyond the conditional mean, we estimate unweighted Koenker–Bassett quantile regressions at <em>q</em> ∈ {0.25, 0.50, 0.75} (explicitly noting that <code>statsmodels.QuantReg</code> does not support analytic survey weights). Finally, we assess diagnostic compliance on M3's unweighted OLS equivalent via Breusch–Pagan LM (heteroskedasticity), Jarque–Bera (residual normality), and Variance Inflation Factors (VIF, multicollinearity).</p>

<!-- ==================== SECTION 7 ==================== -->
<div class="page-break"></div>
<h1>7. Empirical Results &amp; Benchmarks</h1>

<h2>7.1 Descriptive Benchmarks: Massachusetts vs. U.S. (2024)</h2>
<p>In 2024, Massachusetts residents aged 25 and older (5,076,428 weighted) exhibit <strong>48.30%</strong> bachelor's-or-higher attainment and <strong>7.16%</strong> associate degree attainment. Table 1 compares weighted Massachusetts FTFY annual wage medians against annualized U.S. BLS weekly medians across all six credential tiers.</p>

<div class="tcap">Table 1. 2024 Massachusetts Earnings by Educational Attainment vs. U.S. BLS Benchmarks (2024 USD)</div>
<table>
  <thead><tr><th>Educational Attainment Tier</th><th class="num">Prime-Age <em>n</em></th><th class="num">FTFY <em>n</em></th><th class="num">MA FTFY Median</th><th class="num">vs. HS (MA)</th><th class="num">U.S. BLS Ann.</th><th class="num">MA vs. U.S.</th></tr></thead>
  <tbody>{t1_rows}</tbody>
</table>
<div class="tnote">Source: U.S. Census Bureau ACS 1-Year PUMS (2024, Massachusetts) and U.S. BLS CPS (2024 annual average weekly median × 52). Total prime-age <em>N</em> = 28,508; total FTFY <em>N</em> = 22,821.</div>

<p>Every credential tier in Massachusetts outperforms the U.S. national benchmark, confirming <strong>H2</strong>. The state advantage ranges from +12.97% for graduate/professional workers to +32.28% for workers without a high school diploma, with associate degree holders earning <strong>+20.80%</strong> above the U.S. median ($69,037 vs. $57,148). Crucially, completing an associate degree in Massachusetts adds <strong>+$8,122 (+13.33%)</strong> over "some college, no degree" among FTFY workers—nearly triple the +$3,046 (+5.26%) gap separating incomplete college from a high school diploma.</p>

<figure>
  <img src="{img_b64('fig1_ma_vs_us_earnings.png')}" alt="2024 MA vs US Earnings" />
  <figcaption><strong>Figure 1.</strong> Panel A compares 2024 Massachusetts weighted FTFY median annual wage earnings (ACS PUMS) with annualized U.S. BLS CPS weekly medians. Panel B reports the exact percentage wage advantage of Massachusetts over national benchmarks for each tier.</figcaption>
</figure>

<figure>
  <img src="{img_b64('fig2_earnings_distributions.png')}" alt="2024 Earnings Distributions" />
  <figcaption><strong>Figure 2.</strong> Weighted prime-age (25–64) Massachusetts wage distributions across P10–P25–Median–P75–P90 bands (constant 2024 USD). Boxes span the interquartile range (IQR), white bars mark weighted medians, and whiskers extend to P10 and P90.</figcaption>
</figure>

<p>Figure 2 highlights substantial within-tier dispersion: the 90th-percentile worker with an associate degree ($121,830) out-earns the median bachelor's degree holder ($86,296) by more than $35,000, underscoring why degree medians never tell the full earnings story without distributional context.</p>

<h2>7.2 Historical Trends in Real Earnings &amp; Unemployment (2019–2024)</h2>
<p>Deflating all five ACS waves into constant 2024 dollars isolates genuine purchasing-power movements across the pandemic shock and post-2021 inflation wave. Table 2 tracks FTFY real median annual earnings and unemployment rates across waves.</p>

<div class="tcap">Table 2. Real FTFY Median Earnings (Constant 2024 USD) &amp; Associate Unemployment, 2019–2024</div>
<table>
  <thead><tr><th class="num">Year</th><th class="num">HS / GED</th><th class="num">Some College</th><th class="num">Associate</th><th class="num">Bachelor's</th><th class="num">Grad / Prof.</th><th class="num">AA Unemp.</th></tr></thead>
  <tbody>{t2_rows}</tbody>
</table>
<div class="tnote">Source: U.S. Census Bureau ACS 1-Year PUMS (2019, 2021–2024). Standard 2020 1-Year ACS PUMS was not released due to COVID-19 disruptions.</div>

<figure>
  <img src="{img_b64('fig3_historical_trends_2019_2024.png')}" alt="Historical Trends 2019-2024" />
  <figcaption><strong>Figure 3.</strong> Panel A displays CPI-adjusted real FTFY median wages (2024 USD) by credential tier across 2019 and 2021–2024. Panel B tracks survey-weighted unemployment rates across the same waves, illustrating rapid post-2021 labor-market recovery and persistently lower unemployment among college-credentialed workers.</figcaption>
</figure>

<p>Across the five-year span, associate degree unemployment fell from 6.99% during the 2021 pandemic recovery to just <strong>2.40%</strong> in 2024—below high school graduates (4.37%) and incomplete college workers (4.44%), and even slightly below bachelor's holders (2.80%). Real associate FTFY median earnings proved resilient, edging from $68,172 in 2019 to $69,037 in 2024 despite high inflation between 2021 and 2023.</p>

<h2>7.3 Occupational Composition &amp; Hypothesis Tests</h2>
<p>Table 3 disaggregates 2024 prime-age earnings across eight major SOC occupational groups. Notice where associate degree workers cluster: <strong>Healthcare Practitioners &amp; Technical occupations</strong> (13.0% associate share, $69,037 median), <strong>Sales &amp; Office Administration</strong> (10.0%), and <strong>Construction &amp; Maintenance</strong> (8.5%, $65,991 median).</p>

<div class="tcap">Table 3. 2024 Massachusetts Prime-Age Earnings &amp; Degree Mix by Major Occupation Group</div>
<table>
  <thead><tr><th>Major Occupation Group (SOC)</th><th class="num">Prime-Age <em>n</em></th><th class="num">BA+ Share</th><th class="num">AA Share</th><th class="num">Median</th><th class="num">Mean</th><th class="num">P90</th></tr></thead>
  <tbody>{t3_rows}</tbody>
</table>

<div class="tcap">Table 4. Unconditional Welch Two-Sample <em>t</em>-Tests on Log Real Wages (2024)</div>
<table>
  <thead><tr><th>Pairwise Comparison</th><th class="num">Sample Sizes</th><th class="num">Mean Diff ($)</th><th class="num">Log Diff</th><th class="num">Welch <em>t</em></th><th class="num"><em>p</em>-value</th></tr></thead>
  <tbody>{t4_rows}</tbody>
</table>
<div class="tnote">Source: Computed on 2024 ACS 1-Year PUMS microdata (<code>hypothesis_tests_2024.csv</code>). All adjacent credential boundaries and gender gaps reject equal means at <em>p</em> &lt; 10<sup>&minus;8</sup>.</div>

<h2>7.4 Econometric Model Comparison (M1–M6)</h2>
<p>Table 5 summarizes model fit across all six WLS specifications estimated with HC3 heteroskedasticity-robust standard errors. Moving from linear years of schooling (M1) to categorical indicators (M2) reduces AIC by <strong>382.2 points</strong> (77,219.3 to 76,837.1), strongly rejecting pure Mincer linearity in favor of discrete credential ("sheepskin") effects (<strong>H1</strong>).</p>

<div class="tcap">Table 5. Econometric Model Comparison (WLS with Normalized PWGTP Weights &amp; HC3 Robust SEs)</div>
<table>
  <thead><tr><th>ID</th><th>Specification</th><th class="num"><em>N</em></th><th class="num"><em>R</em>²</th><th class="num">Adj. <em>R</em>²</th><th class="num">AIC</th><th class="num">BIC</th><th class="num">RMSE</th></tr></thead>
  <tbody>{t5_rows}</tbody>
</table>

<p>Adding demographic covariates, usual weekly hours, and region fixed effects (M3) lifts explanatory power from <em>R</em>² = 0.1606 to <strong><em>R</em>² = 0.4285</strong> while lowering RMSE from 0.8338 to 0.6881 log points. Further controlling for broad occupation and industry fixed effects (M4) raises <em>R</em>² to 0.4904—reflecting substantial sorting of degree holders into higher-paying sectors. Estimating M3's core structure on the pooled 2019–2024 panel (M6, <em>N</em> = 139,569) yields remarkably stable fit (<em>R</em>² = 0.4220, <em>F</em> = 1,987.79).</p>

<div class="tcap">Table 6. Complete Coefficient Estimates for Preferred Extended Model M3 (2024, <em>N</em> = 28,508, WLS + HC3)</div>
<table class="compact">
  <thead><tr><th>Term / Covariate (vs. Ref: HS/GED, Suffolk)</th><th class="num">Coef (<em>β</em>)</th><th class="num">HC3 SE</th><th class="num"><em>t</em>-stat</th><th class="num"><em>p</em>-value</th><th class="num">Exact %Δ</th></tr></thead>
  <tbody>{t6_rows}</tbody>
</table>
<div class="tnote">Reference categories: High School / GED, Male, Not Married, Non-Native/Foreign-Born = 0, White Non-Hispanic, Suffolk / Boston Metro. Exact %Δ computed via (exp(<em>β</em>) &minus; 1) × 100%.</div>

<figure>
  <img src="{img_b64('fig4_regression_forest_plot.png')}" alt="Regression Forest Plot and Robustness" />
  <figcaption><strong>Figure 4.</strong> Panel A plots exact Halvorsen–Palmquist conditional earnings premiums with 95% HC3 confidence intervals from M3 (2024 WLS, <em>N</em> = 28,508). Panel B evaluates the stability of the associate degree premium across five alternative specifications and sample definitions.</figcaption>
</figure>

<h2>7.5 Distributional Heterogeneity (Quantile Regression)</h2>
<p>Unweighted Koenker–Bassett quantile regressions confirm <strong>H3</strong>: conditional wage premiums expand systematically toward the upper tail of the earnings distribution. For bachelor's degree holders, the premium widens by nearly 35 percentage points between the 25th (+64.4%) and 75th (+99.0%) percentiles; for graduate/professional holders, it widens from +107.4% to +140.7%. Even associate degree holders experience a meaningful rise from +20.0% (<em>q</em> = 0.25) to +27.2% (<em>q</em> = 0.75).</p>

<div class="tcap">Table 7. Unweighted Quantile Regression Conditional Premiums vs. HS/GED (2024, <em>N</em> = 28,508)</div>
<table>
  <thead><tr><th>Education Tier (vs. HS/GED)</th><th class="num">25th Percentile (<em>q</em> = 0.25)</th><th class="num">Median (<em>q</em> = 0.50)</th><th class="num">75th Percentile (<em>q</em> = 0.75)</th></tr></thead>
  <tbody>{t7_rows}</tbody>
</table>

<figure>
  <img src="{img_b64('fig5_quantile_regression.png')}" alt="Quantile Regression Results" />
  <figcaption><strong>Figure 5.</strong> Conditional earnings premiums across the 25th, 50th, and 75th percentiles (Koenker–Bassett unweighted quantile regression, 2024). All estimates control for potential experience, experience squared, sex, and log weekly hours.</figcaption>
</figure>

<h2>7.6 Institutional &amp; Administrative Context: NCES Scorecard &amp; MA QCEW</h2>
<p>Integrating U.S. Department of Education College Scorecard (IPEDS/NCES) institutional records illuminates the supply side behind Massachusetts' credential ladder. Across 140 Massachusetts colleges and universities (126 reporting 10-year post-entry earnings), Table 8 contrasts key outcomes by ownership and predominant degree awarded—confirming <strong>H5</strong>.</p>

<div class="tcap">Table 8. Massachusetts Postsecondary Institutions by Sector (U.S. Dept. of Education College Scorecard / IPEDS)</div>
<table>
  <thead><tr><th>Institutional Sector &amp; Predominant Degree</th><th class="num"><em>n</em></th><th class="num">10-Yr Med. Earn.</th><th class="num">150% Comp.</th><th class="num">Pell Share</th><th class="num">In-State Tuition</th><th class="num">Enrollment</th></tr></thead>
  <tbody>{t8_rows}</tbody>
</table>
<div class="tnote">Source: U.S. Dept. of Education College Scorecard API (IPEDS/NCES), retrieved December 2026. Only institutions with non-suppressed 10-year median earnings are included.</div>

<p>Two structural facts stand out immediately. First, Massachusetts' 16 public community colleges enroll a median <strong>43.9% Pell Grant share</strong>—nearly 18 percentage points higher than private nonprofit four-year colleges (26.0%)—at a fraction of the tuition cost. Yet their median 150% completion rate stands at just <strong>23.4%</strong>, reflecting higher rates of part-time enrollment, work-family obligations, and transfer exits prior to formal associate conferral. Second, private for-profit certificate institutions enroll the highest Pell share (51.8%) and report high completion rates (79.2%), yet yield the lowest 10-year post-entry median earnings ($34,472)—well below public community colleges ($49,012).</p>

<p>On the employer demand side, Table 9 presents 2024 administrative UI payroll data from the joint Massachusetts EOLWD / BLS QCEW (ES-202) program. Statewide covered employment totaled 3,644,805 jobs earning an average annual pay of <strong>$96,109</strong> (+5.0% YoY). Sectoral pay dispersion exceeds nearly 5-to-1—from <strong>$193,162</strong> in Information (+11.9% YoY) and $179,851 in Financial Activities down to $39,327 in Leisure &amp; Hospitality.</p>

<div class="tcap">Table 9. 2024 Massachusetts Covered Employment &amp; Average Annual Pay by Supersector (EOLWD/BLS QCEW)</div>
<table>
  <thead><tr><th>NAICS Supersector</th><th class="num">Avg. Employment</th><th class="num">Avg. Annual Pay</th><th class="num">Avg. Weekly</th><th class="num">Pay YoY</th><th class="num">Emp. YoY</th></tr></thead>
  <tbody>{t9_rows}</tbody>
</table>

<figure>
  <img src="{img_b64('fig8_nces_scorecard_qcew.png')}" alt="NCES Scorecard and MA QCEW" />
  <figcaption><strong>Figure 6.</strong> Panel A summarizes median 10-year post-entry earnings across Massachusetts College Scorecard institutional sectors (IPEDS/NCES). Panel B displays 2024 average annual covered pay across all 14 Massachusetts counties from administrative UI payroll records (MA EOLWD / BLS QCEW ES-202).</figcaption>
</figure>

<!-- ==================== SECTION 8 ==================== -->
<h1>8. Econometric Diagnostics</h1>
<p>To verify regression assumptions rigorously, diagnostic tests were executed on the unweighted OLS equivalent of preferred model M3 (<em>N</em> = 28,508, residual SD = 0.6886):</p>
<ul>
  <li><strong>Heteroskedasticity (Breusch–Pagan LM = 721.90, <em>p</em> = 5.13 &times; 10<sup>&minus;140</sup>):</strong> Overwhelmingly rejects homoskedastic errors. Variance widens substantially among college-educated and high-fitted-value workers. This validates our use of MacKinnon–White <strong>HC3 robust standard errors</strong> for all inference.</li>
  <li><strong>Residual Normality (Jarque–Bera = 19,462.45, <em>p</em> &lt; 10<sup>&minus;300</sup>):</strong> Log-wage residuals exhibit leptokurtic heavy tails and mild negative skewness (consistent with minimum-wage floors, partial-year earners, and Census top-coding at the upper tail). Asymptotic inference remains valid given <em>N</em> = 28,508, and Koenker–Bassett quantile regressions provide distribution-free corroboration.</li>
  <li><strong>Multicollinearity (Max non-polynomial VIF = 2.55):</strong> Outside the structurally expected correlation between linear <code>pot_exp</code> and quadratic <code>pot_exp_sq</code>, no regressor exceeds a VIF of 2.55—well below conventional concern thresholds (5.0 or 10.0).</li>
</ul>

<figure>
  <img src="{img_b64('fig6_diagnostics_residuals_qq.png')}" alt="Residual and QQ Diagnostics" />
  <figcaption><strong>Figure 7.</strong> Panel A displays residuals against fitted log real annual wages (4,000-observation random subsample for visual clarity), showing widening dispersion at higher predicted wages consistent with Breusch–Pagan rejection. Panel B presents the Normal Q–Q plot highlighting heavy tails at both extremes.</figcaption>
</figure>

<!-- ==================== SECTION 9 ==================== -->
<h1>9. Robustness &amp; Sensitivity Checks</h1>
<p>To confirm that headline findings are not artifacts of survey weighting, extreme wage outliers, part-time labor supply, or annual-vs-hourly scaling, Table 10 re-estimates M3 across five distinct specifications.</p>

<div class="tcap">Table 10. Sensitivity of Conditional Degree Premiums Across Alternative Specifications (vs. HS/GED, 2024)</div>
<table>
  <thead><tr><th>Specification</th><th class="num"><em>N</em></th><th class="num"><em>R</em>²</th><th class="num">AA Coef (SE)</th><th class="num">AA Exact %Δ</th><th class="num">BA Exact %Δ</th><th class="num">Grad Exact %Δ</th></tr></thead>
  <tbody>{t10_rows}</tbody>
</table>

<p>The conditional associate degree premium remains tightly bounded within a six-percentage-point corridor across every check: from <strong>+15.27%</strong> among full-time, full-year workers to <strong>+21.23%</strong> in unweighted OLS, with outlier trimming (0.5%–99.5%, <em>N</em> = 28,365) yielding <strong>+17.63%</strong>—virtually identical to the main WLS estimate (+17.69%). Similarly, modeling log implied hourly wages (<em>N</em> = 28,169) produces <strong>+16.80%</strong>, confirming that the associate premium reflects higher wage rates rather than simply longer hours worked.</p>

<!-- ==================== SECTION 10 ==================== -->
<h1>10. Geographic Stratification &amp; Economic Mobility</h1>
<p>Massachusetts is frequently analyzed as a single labor market, yet both survey-based resident earnings and administrative workplace payrolls reveal deep spatial inequality (<strong>H4</strong>). Table 11 summarizes 2024 ACS PUMS outcomes across six economic regions.</p>

<div class="tcap">Table 11. 2024 Massachusetts Regional Attainment &amp; Resident Prime-Age Earnings (6 Regions, 54 PUMAs)</div>
<table>
  <thead><tr><th>Massachusetts Economic Region</th><th class="num">PUMAs</th><th class="num">BA+ Share</th><th class="num">AA Share</th><th class="num">Median Earn.</th><th class="num">Mean Earn.</th><th class="num">Worker <em>n</em></th></tr></thead>
  <tbody>{t11_rows}</tbody>
</table>

<figure>
  <img src="{img_b64('fig7_ma_regions_pumas.png')}" alt="MA Regions and All 54 PUMAs" />
  <figcaption><strong>Figure 8.</strong> Panel A plots bachelor's-or-higher attainment against resident median prime-age earnings across all 54 official 2020-vintage Massachusetts PUMAs (2024 ACS). Panel B ranks the six composite economic regions by median earnings alongside each region's associate degree workforce share.</figcaption>
</figure>

<p>Across all 54 PUMAs, bachelor's-or-higher attainment explains a striking share of variation in median resident earnings. The highest-earning PUMA—<strong>Norfolk County NW (Needham, Wellesley &amp; Westwood)</strong>—records an $139,800 median (82.27% BA+), while <strong>Boston City (Mattapan &amp; Roxbury)</strong> records $48,215 (25.25% BA+), a <strong>2.9-fold gap</strong>. Notably, associate degrees represent nearly twice the workforce share in Bristol &amp; Cape/Islands (9.68%) and Central &amp; Western MA (8.99%) as in Suffolk / Boston Metro (4.72%), highlighting community colleges' outsized regional footprint outside the urban core.</p>

<p>Pairing ACS resident data with administrative QCEW workplace data (Table 12) uncovers a classic urban-economics distinction: <strong>Suffolk County ranks #1 in workplace-based average pay ($131,280)</strong> across 713,809 jobs, yet Suffolk ranks #3 in <em>resident</em> median earnings ($71,068). High-wage finance, healthcare, and legal jobs cluster in downtown Boston and draw daily commuters from affluent suburban PUMAs in Middlesex, Norfolk, and Plymouth counties, while Franklin ($54,261), Hampshire ($62,006), and Berkshire ($62,257) anchor the lower tail of administrative wages.</p>

<div class="tcap">Table 12. All 14 Massachusetts Counties — 2024 Administrative UI Payroll Wages (MA EOLWD / BLS QCEW ES-202)</div>
<table class="compact">
  <thead><tr><th>County</th><th class="num">Covered Emp.</th><th class="num">Avg. Annual Pay</th><th class="num">Pay LQ (vs. US)</th><th class="num">Emp. YoY</th><th class="num">Pay YoY</th></tr></thead>
  <tbody>{t12_rows}</tbody>
</table>

<!-- ==================== SECTION 11 ==================== -->
<h1>11. Policy Discussion</h1>
<p>Three evidence-grounded policy implications follow from integrating microdata, Scorecard, and administrative findings:</p>
<ol>
  <li><strong>Completion Matters as Much as Access:</strong> Both ACS wage gaps (associate $69,037 vs. some college $60,915) and College Scorecard records (23.4% median 150% completion across 16 MA public community colleges vs. 43.9% Pell share) underscore that enrolling without finishing captures only a fraction of the credential premium. Advising, emergency financial aid, and structured transfer pathways directly target the highest-friction margin.</li>
  <li><strong>Field-of-Study Transparency and Sub-Baccalaureate Value:</strong> Because associate workers are concentrated in Healthcare Practitioners/Technical (13.0%), Construction/Maintenance (8.5%), and Sales/Office Admin (10.0%)—and because prior literature (Jepsen et al., 2014) shows large cross-major dispersion—Massachusetts' Education-to-Career (E2C) data initiatives should prioritize field-level post-completion wage disclosure so students can compare high-yield public programs against costlier for-profit certificates ($34,472 median 10-year earnings).</li>
  <li><strong>Place-Based Workforce Strategy Outside Greater Boston:</strong> With Suffolk/Middlesex payroll averages ($113k–$131k) running roughly double western counties ($54k–$62k) and associate holders making up nearly one in ten workers in Bristol/Cape and Central/Western MA, regional workforce investments should link community college training tightly to local healthcare, advanced manufacturing ($105,649 avg pay), and clean-energy employers.</li>
</ol>

<!-- ==================== SECTION 12 ==================== -->
<h1>12. Limitations &amp; Non-Causal Interpretation</h1>
<p>Five substantive limitations govern how these results should be interpreted:</p>
<ol>
  <li><strong>No Causal Identification:</strong> ACS PUMS lacks cognitive ability scores, parental income, high school quality, or random/quasi-experimental assignment. Regression estimates reflect <em>conditional associations</em> blending human capital, signaling, and selection.</li>
  <li><strong>Missing Field of Study for Sub-Baccalaureate Credentials:</strong> Census variable <code>FOD1P</code> collects major fields solely for bachelor's degree holders and above, masking substantial return heterogeneity between nursing/IT associate degrees and general-studies associate degrees.</li>
  <li><strong>Top-Coding &amp; Omitted 2020 Wave:</strong> Census top-codes extreme individual wages, slightly compressing upper-tail variances. Standard 2020 1-Year ACS PUMS data were never released due to COVID-19 response disruptions.</li>
  <li><strong>Survey vs. Administrative Frame Differences:</strong> MA medians come from ACS annual self-reported wages (<code>WAGP</code>); U.S. benchmarks come from BLS CPS usual weekly earnings × 52; College Scorecard reports Treasury/IRS W-2 earnings for federally aided cohorts only (excluding non-aided students and suppressing small subgroups); and QCEW tracks workplace-located UI-covered payroll jobs (excluding self-employed workers).</li>
  <li><strong>PUMA Boundary Vintage Shift:</strong> Official Census PUMA boundaries changed from 2010 to 2020 definitions starting in the 2022 ACS. Accordingly, all PUMA-level tables and plots restrict strictly to 2024.</li>
</ol>

<!-- ==================== SECTION 13 ==================== -->
<h1>13. Future Research Agenda</h1>
<p>Three extensions would elevate this observational benchmark into causal policy evidence: (1) linking longitudinal Massachusetts Department of Higher Education (DHE) student transcripts with Department of Unemployment Assistance (DUA) quarterly UI wage records to recover field-specific, institution-level returns and pre-enrollment earnings baselines; (2) deploying quasi-experimental designs—such as regression discontinuity around tuition-free community college eligibility thresholds (e.g., MassEducate/MassReconnect) or distance-based instrumental variables—to separate causal skill acquisition from selection; and (3) tracking longer-horizon (10-year+) transfer and bachelor's completion trajectories for community college entrants.</p>

<!-- ==================== SECTION 14 ==================== -->
<h1>14. Conclusion</h1>
<p>Massachusetts operates a high-wage, heavily credentialed, and sharply stratified labor market. An associate degree does not rival a bachelor's degree in average pay, yet it clears a robust, statistically decisive bar above both high school graduation (+17.69% conditional in M3; $69,037 vs. $57,869 FTFY median) and incomplete college coursework ($69,037 vs. $60,915). Across Massachusetts' 16 public community colleges—which enroll high shares of Pell-eligible students—lifting completion rates represents one of the highest-leverage levers for equitable economic mobility, especially outside Greater Boston's high-BA+ corridor where nearly one in ten workers relies on an associate credential.</p>

<!-- ==================== SECTION 15 ==================== -->
<div class="page-break"></div>
<h1>15. Verified References</h1>
<div class="refs">
  <p>Autor, D. H., Katz, L. F., &amp; Kearney, M. S. (2008). Trends in U.S. wage inequality: Revising the revisionists. <em>The Review of Economics and Statistics</em>, 90(2), 300–323. <a href="https://economics.mit.edu/sites/default/files/publications/trends%20in%20us%20wage%202008.pdf">MIT Economics PDF</a></p>
  <p>Becker, G. S. (1964). <em>Human capital: A theoretical and empirical analysis, with special reference to education</em> (1st ed.). National Bureau of Economic Research. <a href="https://www.nber.org/books-and-chapters/human-capital-theoretical-and-empirical-analysis-special-reference-education-first-edition">NBER</a></p>
  <p>Belfield, C. R., &amp; Bailey, T. (2011). The benefits of attending community college: A review of the evidence. <em>Community College Review</em>, 39(1), 46–68. <a href="https://doi.org/10.1177/0091552110395575">https://doi.org/10.1177/0091552110395575</a></p>
  <p>Card, D. (1999). The causal effect of education on earnings. In O. Ashenfelter &amp; D. Card (Eds.), <em>Handbook of Labor Economics</em> (Vol. 3, pp. 1801–1863). Elsevier. <a href="https://davidcard.berkeley.edu/papers/causal_educ_earnings.pdf">Author PDF</a></p>
  <p>Goldin, C., &amp; Katz, L. F. (2008). <em>The race between education and technology</em>. Harvard University Press. <a href="https://www.hup.harvard.edu/books/9780674035300">Harvard University Press</a></p>
  <p>Jepsen, C., Troske, K., &amp; Coomes, P. (2014). The labor-market returns to community college degrees, diplomas, and certificates. <em>Journal of Labor Economics</em>, 32(1), 95–121. <a href="https://doi.org/10.1086/671809">https://doi.org/10.1086/671809</a></p>
  <p>Kane, T. J., &amp; Rouse, C. E. (1995). Labor-market returns to two- and four-year college. <em>American Economic Review</em>, 85(3), 600–614. <a href="https://econpapers.repec.org/RePEc:aea:aecrev:v:85:y:1995:i:3:p:600-614">RePEc</a></p>
  <p>Mincer, J. A. (1974). <em>Schooling, experience, and earnings</em>. National Bureau of Economic Research. <a href="https://econpapers.repec.org/RePEc:nbr:nberbk:minc74-1">RePEc / NBER</a></p>
  <p>Spence, M. (1973). Job market signaling. <em>The Quarterly Journal of Economics</em>, 87(3), 355–374. <a href="https://doi.org/10.2307/1882010">https://doi.org/10.2307/1882010</a></p>
  <p>U.S. Bureau of Labor Statistics. (2025). <em>Education pays, 2024: Career outlook data on display</em>. <a href="https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm">BLS.gov</a></p>
<p>U.S. Bureau of Labor Statistics. (2026). <em>Household Data Annual Averages, Table 37b: Median weekly earnings of full-time wage and salary workers by detailed educational attainment (2024)</em>. <a href="https://www.bls.gov/cps/cpsaat37b.htm">BLS.gov</a></p>
  <p>U.S. Bureau of Labor Statistics. (2026). <em>Quarterly Census of Employment and Wages (QCEW / ES-202) open data API, 2024 annual averages</em>. <a href="https://www.bls.gov/cew/downloadable-data-files.htm">BLS QCEW</a></p>
  <p>U.S. Department of Education. (2026). <em>College Scorecard institutional data API (IPEDS/NCES)</em>. <a href="https://collegescorecard.ed.gov/data/">College Scorecard</a></p>
  <p>Wu, P., &amp; Liu, A. (2026). <em>Educational attainment and wage growth in New England: Evidence from four decades of administrative wage records</em> (New England Public Policy Center Research Report 26-1). Federal Reserve Bank of Boston. <a href="https://www.bostonfed.org/publications/new-england-public-policy-center-research-report/2026/educational-attainment-wage-growth-in-new-england.aspx">Boston Fed</a></p>
</div>

<!-- ==================== APPENDIX A ==================== -->
<div class="page-break"></div>
<h1>Appendix A. All 54 Massachusetts PUMAs (2020 Vintage, 2024 ACS)</h1>
<p style="font-size:8.5pt;">Ranked from highest to lowest weighted median prime-age (25–64) annual wage earnings in constant 2024 USD. Source: U.S. Census Bureau ACS 1-Year PUMS (2024) and official 2020 Census PUMA names.</p>
<table class="compact allow-break">
  <thead><tr><th class="num">#</th><th>PUMA Name (Official 2020 Census Vintage)</th><th>Region</th><th class="num">BA+</th><th class="num">AA</th><th class="num"><em>n</em></th><th class="num">Median Earn.</th></tr></thead>
  <tbody>{app_a_rows}</tbody>
</table>

<!-- ==================== APPENDIX B ==================== -->
<div class="page-break"></div>
<h1>Appendix B. Massachusetts Public Community Colleges (College Scorecard)</h1>
<p style="font-size:8.5pt;">All 16 public predominantly-associate institutions in Massachusetts from the U.S. Department of Education College Scorecard API (IPEDS/NCES), ranked by median 10-year post-entry earnings.</p>
<table class="compact">
  <thead><tr><th>Institution Name</th><th>City</th><th class="num">Enroll.</th><th class="num">Pell</th><th class="num">150% Comp.</th><th class="num">6-Yr Earn.</th><th class="num">10-Yr Earn.</th></tr></thead>
  <tbody>{app_b_rows}</tbody>
</table>

<!-- ==================== APPENDIX C ==================== -->
<h1>Appendix C. Automated Pipeline Testing &amp; Validation Summary</h1>
<p style="font-size:8.5pt;">Executed programmatically via <code>scripts/test_pipeline.py</code>. Overall result: <strong>{val_rep['passed']}/{val_rep['total_checks']} PASSED</strong> ({val_rep['run_utc'][:19]} UTC).</p>
<table class="compact">
  <thead><tr><th>ID</th><th>Category</th><th>Validation Check</th><th class="num">Status</th><th>Observed Detail</th></tr></thead>
  <tbody>{app_c_rows}</tbody>
</table>

</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({len(doc):,} bytes)")


if __name__ == "__main__":
    build_html()
