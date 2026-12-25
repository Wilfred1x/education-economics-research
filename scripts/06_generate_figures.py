#!/usr/bin/env python3
"""
Generate 8 publication-grade academic figures (300 DPI PNG) from authentic
processed datasets and microdata for the Massachusetts Education & Earnings manuscript.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
import statsmodels.formula.api as smf

REPO = Path(__file__).resolve().parent.parent
PROC = REPO / "data" / "processed"
FIG = REPO / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = "#0f294a"
TEAL = "#0f766e"
SLATE = "#64748b"
AMBER = "#b45309"
CRIMSON = "#991b1b"
LIGHT_BG = "#f8fafc"
GRID = "#e2e8f0"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": NAVY,
    "axes.labelsize": 9.5,
    "axes.edgecolor": "#cbd5e1",
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

TIER_ORDER = [
    "Less than High School",
    "High School / GED",
    "Some College, No Degree",
    "Associate Degree",
    "Bachelor's Degree",
    "Graduate / Professional",
]
TIER_SHORT = ["LTHS", "HS/GED", "Some\nCollege", "Associate", "Bachelor's", "Grad/\nProf."]


def fig1_ma_vs_us():
    df = pd.read_csv(PROC / "education_earnings_2024_ma_vs_us.csv")
    df["order"] = df["edu_tier"].map({k: i for i, k in enumerate(TIER_ORDER)})
    df = df.sort_values("order")

    x = np.arange(len(df))
    w = 0.36
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1), gridspec_kw={"width_ratios": [1.55, 1]})

    b1 = ax1.bar(x - w/2, df["ftfy_median"] / 1000, w, label="MA FTFY Median (ACS 2024)", color=NAVY)
    b2 = ax1.bar(x + w/2, df["us_bls_annualized_2024"] / 1000, w, label="U.S. Annualized (BLS CPS 2024)", color=TEAL)
    ax1.set_xticks(x)
    ax1.set_xticklabels(TIER_SHORT)
    ax1.set_ylabel("Annual Wage Earnings ($ Thousands, 2024 USD)")
    ax1.set_title("A. 2024 Median Earnings: MA vs. U.S.")
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax1.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.3, loc="upper left")
    ax1.set_ylim(0, 132)
    for bar in b1:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.8, f"${bar.get_height():.0f}k", ha="center", va="bottom", fontsize=7.0, color=NAVY, fontweight="bold")
    for bar in b2:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.8, f"${bar.get_height():.0f}k", ha="center", va="bottom", fontsize=7.0, color=TEAL)

    colors = [TEAL if t == "Associate Degree" else NAVY for t in df["edu_tier"]]
    bars = ax2.barh(x, df["ma_vs_us_ftfy_pct_diff"], color=colors, height=0.58)
    ax2.set_yticks(x)
    ax2.set_yticklabels(TIER_SHORT)
    ax2.set_xlabel("MA Advantage Over U.S. Benchmark (%)")
    ax2.set_title("B. MA Regional Wage Advantage (%)")
    ax2.xaxis.set_major_formatter(mtick.FormatStrFormatter("+%.0f%%"))
    ax2.set_xlim(0, 40)
    for bar, val in zip(bars, df["ma_vs_us_ftfy_pct_diff"]):
        ax2.text(val + 0.8, bar.get_y() + bar.get_height()/2, f"+{val:.1f}%", va="center", fontsize=8.0, fontweight="bold", color=NAVY)

    fig.tight_layout()
    fig.savefig(FIG / "fig1_ma_vs_us_earnings.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig2_distributions():
    df = pd.read_csv(PROC / "education_earnings_2024_ma_vs_us.csv")
    df["order"] = df["edu_tier"].map({k: i for i, k in enumerate(TIER_ORDER)})
    df = df.sort_values("order")

    y = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    for i, r in df.iterrows():
        pos = int(r["order"])
        p10, p25, med, p75, p90 = r["prime_p10"]/1000, r["prime_p25"]/1000, r["prime_median"]/1000, r["prime_p75"]/1000, r["prime_p90"]/1000
        color = TEAL if r["edu_tier"] == "Associate Degree" else NAVY
        ax.plot([p10, p90], [pos, pos], color=SLATE, linewidth=1.6, zorder=1)
        ax.plot([p10, p10], [pos-0.12, pos+0.12], color=SLATE, linewidth=1.4, zorder=1)
        ax.plot([p90, p90], [pos-0.12, pos+0.12], color=SLATE, linewidth=1.4, zorder=1)
        ax.barh(pos, p75 - p25, left=p25, height=0.42, color=color, alpha=0.82, edgecolor=NAVY, linewidth=0.8, zorder=2)
        ax.plot([med, med], [pos-0.21, pos+0.21], color="white", linewidth=2.2, zorder=3)
        ax.text(p90 + 3.5, pos, f"P50: ${med:.1f}k  (P90: ${p90:.0f}k)", va="center", fontsize=8.0, color="#1e293b", parse_math=False)

    ax.set_yticks(y)
    ax.set_yticklabels(TIER_ORDER)
    ax.set_xlabel("Annual Real Wage Earnings ($ Thousands, 2024 USD)")
    ax.set_title("2024 Massachusetts Prime-Age Worker Earnings Distributions (P10–P25–Median–P75–P90)")
    ax.xaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax.set_xlim(0, 315)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_earnings_distributions.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig3_historical_trends():
    df = pd.read_csv(PROC / "education_trends_2019_2024.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1))
    palette = {
        "High School / GED": SLATE,
        "Some College, No Degree": AMBER,
        "Associate Degree": TEAL,
        "Bachelor's Degree": NAVY,
        "Graduate / Professional": CRIMSON,
    }
    for tier, color in palette.items():
        sub = df[df["edu_tier"] == tier].sort_values("year")
        lw = 2.6 if tier == "Associate Degree" else 1.8
        ax1.plot(sub["year"], sub["ftfy_median_real2024"] / 1000, marker="o", linewidth=lw, label=tier, color=color)
        ax2.plot(sub["year"], sub["unemployment_rate_pct"], marker="o", linewidth=lw, label=tier, color=color)

    ax1.set_title("A. Real FTFY Median Wages (2024 USD)")
    ax1.set_ylabel("Median Annual Wages ($ Thousands)")
    ax1.set_xticks([2019, 2021, 2022, 2023, 2024])
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax1.text(2020.0, 48, "2020\nomitted*", ha="center", va="center", fontsize=7.2, color=SLATE, style="italic")
    ax1.axvline(2020, color=SLATE, linestyle=":", linewidth=1.0, alpha=0.6)

    ax2.set_title("B. Unemployment Rate by Degree Tier (%)")
    ax2.set_ylabel("Unemployment Rate (%)")
    ax2.set_xticks([2019, 2021, 2022, 2023, 2024])
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax2.axvline(2020, color=SLATE, linestyle=":", linewidth=1.0, alpha=0.6)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=7.8, loc="upper right")

    fig.tight_layout()
    fig.savefig(FIG / "fig3_historical_trends_2019_2024.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig4_forest_and_robustness():
    rob = pd.read_csv(PROC / "robustness_checks.csv")
    with open(PROC / "econometric_models_results.json") as f:
        mres = json.load(f)

    # Extract M3 education coefs
    m3_coefs = next(m["coefficients"] for m in mres["models"] if m["id"] == "M3") if isinstance(mres.get("models"), list) else mres["M3"]["coefficients"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.9))

    # Panel A: M3 education effects (from json)
    labels_a, est_a, lo_a, hi_a, cols_a = [], [], [], [], []
    target_terms = [
        ("C(edu_cat)[T.Less than High School]", "Less than HS", CRIMSON),
        ("C(edu_cat)[T.Some College, No Degree]", "Some College", SLATE),
        ("C(edu_cat)[T.Associate Degree]", "Associate Degree", TEAL),
        ("C(edu_cat)[T.Bachelor's Degree]", "Bachelor's Degree", NAVY),
        ("C(edu_cat)[T.Graduate / Professional]", "Graduate / Prof.", NAVY),
    ]
    for row in m3_coefs:
        term = row.get("term", "")
        for tkey, tlabel, tcol in target_terms:
            if term == tkey:
                b = row["coef"]
                se = row["se"]
                labels_a.append(tlabel)
                est_a.append((np.exp(b) - 1) * 100)
                lo_a.append((np.exp(b - 1.96 * se) - 1) * 100)
                hi_a.append((np.exp(b + 1.96 * se) - 1) * 100)
                cols_a.append(tcol)

    y = np.arange(len(labels_a))
    ax1.axvline(0, color="#64748b", linewidth=1.0, linestyle="--")
    for i in range(len(labels_a)):
        ax1.plot([lo_a[i], hi_a[i]], [y[i], y[i]], color=cols_a[i], linewidth=2.2)
        ax1.scatter(est_a[i], y[i], color=cols_a[i], s=55, zorder=3)
        ax1.text(hi_a[i] + 2.5, y[i], f"{est_a[i]:+.1f}%", va="center", fontsize=8.0, fontweight="bold", color=cols_a[i])
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels_a)
    ax1.set_xlabel("Conditional Earnings Premium vs. HS/GED (%, 95% HC3 CI)")
    ax1.set_title("A. M3 WLS Education Premiums (N = 28,508)")
    ax1.set_xlim(-35, 125)

    # Panel B: Robustness checks for Associate Degree
    yr = np.arange(len(rob))
    aa_pct = rob["associate_pct"].values
    aa_lo = ((np.exp(rob["associate_coef"] - 1.96 * rob["associate_se"]) - 1) * 100).values
    aa_hi = ((np.exp(rob["associate_coef"] + 1.96 * rob["associate_se"]) - 1) * 100).values
    spec_short = [
        "Main M3 (WLS)",
        "Unweighted OLS",
        "FTFY Only",
        "Trim 0.5–99.5%",
        "Hourly Wage DV",
    ]
    ax2.axvline(aa_pct[0], color=TEAL, linewidth=1.1, linestyle=":", alpha=0.7)
    for i in range(len(rob)):
        ax2.plot([aa_lo[i], aa_hi[i]], [yr[i], yr[i]], color=NAVY if i > 0 else TEAL, linewidth=2.2)
        ax2.scatter(aa_pct[i], yr[i], color=NAVY if i > 0 else TEAL, s=55, zorder=3)
        ax2.text(aa_hi[i] + 0.6, yr[i], f"+{aa_pct[i]:.2f}%", va="center", fontsize=8.0, fontweight="bold", color=NAVY if i > 0 else TEAL)
    ax2.set_yticks(yr)
    ax2.set_yticklabels(spec_short)
    ax2.invert_yaxis()
    ax2.set_xlabel("Associate Degree Premium vs. HS/GED (%, 95% CI)")
    ax2.set_title("B. Associate Degree Robustness Checks")
    ax2.set_xlim(8, 30)

    fig.tight_layout()
    fig.savefig(FIG / "fig4_regression_forest_plot.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig5_quantile():
    qdf = pd.read_csv(PROC / "quantile_regression_results.csv")
    tiers = [
        ("C(edu_cat)[T.Some College, No Degree]", "Some College", AMBER),
        ("C(edu_cat)[T.Associate Degree]", "Associate Degree", TEAL),
        ("C(edu_cat)[T.Bachelor's Degree]", "Bachelor's Degree", NAVY),
        ("C(edu_cat)[T.Graduate / Professional]", "Graduate / Prof.", CRIMSON),
    ]
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    qs = [0.25, 0.50, 0.75]
    for term, label, color in tiers:
        sub = qdf[qdf["term"] == term].sort_values("quantile")
        lw = 2.6 if "Associate" in label else 2.0
        ax.plot(sub["quantile"], sub["pct_effect_exact"], marker="o", linewidth=lw, label=label, color=color)
        for _, r in sub.iterrows():
            ax.text(r["quantile"], r["pct_effect_exact"] + 3.5, f"+{r['pct_effect_exact']:.1f}%", ha="center", fontsize=7.6, color=color, fontweight="bold")
    ax.set_xticks(qs)
    ax.set_xticklabels(["25th Percentile\n(q = 0.25)", "Median\n(q = 0.50)", "75th Percentile\n(q = 0.75)"])
    ax.set_ylabel("Conditional Premium vs. HS/GED (%)")
    ax.set_title("Unweighted Quantile Regression Premiums Across the Earnings Distribution (2024)")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("+%.0f%%"))
    ax.set_ylim(0, 160)
    ax.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1", loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG / "fig5_quantile_regression.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig6_diagnostics():
    df = pd.read_csv(PROC / "ma_pums_clean_all_years.csv.gz")
    sub = df[(df["ACS_YEAR"] == 2024) & (df["sample_prime_workers"] == 1)].copy()
    sub = sub.dropna(subset=["wagp_real2024", "edu_tier", "pot_exp", "female", "WKHP"])
    sub["ln_wagp"] = np.log(sub["wagp_real2024"])
    sub["ln_wkhp"] = np.log(np.clip(sub["WKHP"], 1, None))
    sub["pot_exp_sq"] = sub["pot_exp"] ** 2
    model = smf.ols(
        "ln_wagp ~ C(edu_tier, Treatment('High School / GED')) + pot_exp + pot_exp_sq + female + ln_wkhp",
        data=sub,
    ).fit()
    resid = model.resid.values
    fitted = model.fittedvalues.values
    # Sample 4,000 points for crisp, fast scatter without blobbing
    rng = np.random.default_rng(42)
    idx = rng.choice(len(resid), size=min(4000, len(resid)), replace=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 3.9))
    ax1.scatter(fitted[idx], resid[idx], s=7, alpha=0.22, color=NAVY, edgecolors="none")
    ax1.axhline(0, color=CRIMSON, linestyle="--", linewidth=1.2)
    ax1.set_xlabel("Fitted Values (ln Real Annual Wages)")
    ax1.set_ylabel("Residuals")
    ax1.set_title("A. Residuals vs. Fitted Values (n = 4,000 sample)")
    ax1.set_ylim(-4, 4)

    (osm, osr), (slope, intercept, _) = stats.probplot(resid, dist="norm")
    idx_qq = rng.choice(len(osm), size=min(2500, len(osm)), replace=False)
    ax2.scatter(osm[idx_qq], osr[idx_qq], s=7, alpha=0.30, color=TEAL, edgecolors="none")
    line_x = np.linspace(osm.min(), osm.max(), 100)
    ax2.plot(line_x, slope * line_x + intercept, color=CRIMSON, linewidth=1.4, linestyle="--", label="Normal Reference")
    ax2.set_xlabel("Theoretical Normal Quantiles")
    ax2.set_ylabel("Sample Residual Quantiles")
    ax2.set_title("B. Normal Q–Q Plot (Jarque–Bera = 19,462.45)")
    ax2.legend(fontsize=8.0, loc="upper left")

    fig.tight_layout()
    fig.savefig(FIG / "fig6_diagnostics_residuals_qq.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig7_regions_pumas():
    pumas = pd.read_csv(PROC / "ma_puma_analysis_2024.csv")
    regs = pd.read_csv(PROC / "ma_region_analysis_2024.csv").sort_values("median_earnings", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), gridspec_kw={"width_ratios": [1.15, 1]})
    # Scatter of all 54 PUMAs
    ba_col = [c for c in pumas.columns if "ba" in c.lower() and "share" in c.lower()][0]
    med_col = [c for c in pumas.columns if "median" in c.lower() and "earn" in c.lower()][0]
    name_col = [c for c in pumas.columns if "name" in c.lower()][0]

    x_p = pumas[ba_col].values
    y_p = pumas[med_col].values / 1000
    slope, intercept, r_val, _, _ = stats.linregress(x_p, y_p)
    ax1.scatter(x_p, y_p, color=TEAL, edgecolor=NAVY, s=48, alpha=0.88, zorder=3)
    lx = np.linspace(x_p.min() - 2, x_p.max() + 2, 100)
    ax1.plot(lx, slope * lx + intercept, color=NAVY, linestyle="--", linewidth=1.4, label=f"OLS Fit (r = {r_val:.2f}, R² = {r_val**2:.2f})")
    # Annotate top & bottom
    top = pumas.loc[pumas[med_col].idxmax()]
    bot = pumas.loc[pumas[med_col].idxmin()]
    ax1.annotate("Needham / Wellesley\n($139.8k, 82.3% BA+)", xy=(top[ba_col], top[med_col]/1000), xytext=(top[ba_col]-28, top[med_col]/1000-4), fontsize=7.2, arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.8), color=NAVY, fontweight="bold")
    ax1.annotate("Mattapan / Roxbury\n($48.2k, 25.3% BA+)", xy=(bot[ba_col], bot[med_col]/1000), xytext=(bot[ba_col]+4, bot[med_col]/1000-8), fontsize=7.2, arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.8), color=CRIMSON, fontweight="bold")
    ax1.set_xlabel("Adults 25+ with Bachelor's Degree or Higher (%)")
    ax1.set_ylabel("Median Prime-Age Earnings ($ Thousands)")
    ax1.set_title("A. All 54 Massachusetts PUMAs (2024)")
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax1.xaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax1.legend(loc="upper left", fontsize=8.0)

    # Regional bar chart
    yr = np.arange(len(regs))
    ax2.barh(yr, regs["median_earnings"] / 1000, color=NAVY, height=0.6)
    ax2.set_yticks(yr)
    ax2.set_yticklabels([r.replace(" / ", "\n") for r in regs["ma_region"]], fontsize=8.0)
    ax2.set_xlabel("Median Prime-Age Earnings ($ Thousands)")
    ax2.set_title("B. Six Massachusetts Regions (2024)")
    ax2.xaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax2.set_xlim(0, 108)
    for i, (_, r) in enumerate(regs.iterrows()):
        ax2.text(r["median_earnings"]/1000 + 1.5, i, f"${r['median_earnings']/1000:.1f}k\n(AA: {r['aa_share_pct']:.1f}%)", va="center", fontsize=6.9, color=NAVY)

    fig.tight_layout()
    fig.savefig(FIG / "fig7_ma_regions_pumas.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig8_nces_and_qcew():
    sc_sum = json.loads((PROC / "ma_college_scorecard_summary.json").read_text())["sector_summary"]
    qcew = pd.read_csv(PROC / "ma_qcew_counties_2024.csv").sort_values("avg_annual_pay", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3), gridspec_kw={"width_ratios": [1, 1.15]})
    # Panel A: College Scorecard sectors
    slabels = [s["sector_group"].replace(" — ", "\n").replace("Private ", "Priv. ") for s in sc_sum]
    svals = [s["median_of_10yr_earnings"] / 1000 for s in sc_sum]
    scols = [TEAL if "Public\nAssociate" in sl else NAVY for sl in slabels]
    y1 = np.arange(len(slabels))
    ax1.barh(y1, svals, color=scols, height=0.58)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(slabels, fontsize=8.0)
    ax1.set_xlabel("Median 10-Year Post-Entry Earnings ($ Thousands)")
    ax1.set_title("A. MA College Scorecard by Sector (IPEDS/NCES)")
    ax1.xaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax1.set_xlim(0, 108)
    for i, s in enumerate(sc_sum):
        ax1.text(s["median_of_10yr_earnings"]/1000 + 1.5, i, f"${s['median_of_10yr_earnings']/1000:.1f}k (n={s['n_institutions']})", va="center", fontsize=7.2, color=NAVY)

    # Panel B: All 14 MA Counties QCEW 2024 Avg Annual Pay
    y2 = np.arange(len(qcew))
    ccols = [CRIMSON if c in ["Suffolk County", "Middlesex County"] else TEAL if c == "Franklin County" else NAVY for c in qcew["county"]]
    ax2.barh(y2, qcew["avg_annual_pay"] / 1000, color=ccols, height=0.65)
    ax2.axvline(96.109, color=AMBER, linestyle="--", linewidth=1.2, label="MA State Avg ($96.1k)")
    ax2.set_yticks(y2)
    ax2.set_yticklabels([c.replace(" County", "") for c in qcew["county"]], fontsize=7.7)
    ax2.set_xlabel("Average Annual Covered Pay ($ Thousands, 2024)")
    ax2.set_title("B. MA County UI Payroll Wages (EOLWD/BLS QCEW)")
    ax2.xaxis.set_major_formatter(mtick.FormatStrFormatter("$%dk"))
    ax2.set_xlim(0, 152)
    ax2.legend(loc="lower right", fontsize=7.6)

    fig.tight_layout()
    fig.savefig(FIG / "fig8_nces_scorecard_qcew.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    steps = [
        ("fig1_ma_vs_us_earnings.png", fig1_ma_vs_us),
        ("fig2_earnings_distributions.png", fig2_distributions),
        ("fig3_historical_trends_2019_2024.png", fig3_historical_trends),
        ("fig4_regression_forest_plot.png", fig4_forest_and_robustness),
        ("fig5_quantile_regression.png", fig5_quantile),
        ("fig6_diagnostics_residuals_qq.png", fig6_diagnostics),
        ("fig7_ma_regions_pumas.png", fig7_regions_pumas),
        ("fig8_nces_scorecard_qcew.png", fig8_nces_and_qcew),
    ]
    for name, fn in steps:
        fn()
        print(f"Generated paper/figures/{name}")


if __name__ == "__main__":
    main()
