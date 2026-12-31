"""
10_generate_v3_figures.py
Generates 5 publication-grade 300-DPI figures directly from data/processed/v3/platform_data_v3.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
V3_JSON = REPO_ROOT / "data" / "processed" / "v3" / "platform_data_v3.json"
FIG_DIR = REPO_ROOT / "paper" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

NAVY = "#0f2942"
TEAL = "#0d9488"
SLATE = "#64748b"
AMBER = "#d97706"
CORAL = "#dc2626"
LIGHT_BG = "#f8fafc"


def main() -> None:
    d = json.loads(V3_JSON.read_text(encoding="utf-8"))

    # --- FIG 1: M3 Forest Plot (SDR vs HC3 vs Naive OLS 95% CIs) ---
    m3 = d["models_sdr_comparison"]["M3"]["coefficients"]
    order_terms = [
        ("C(edu_cat)[T.Less than High School]", "Less than HS"),
        ("C(edu_cat)[T.Some College, No Degree]", "Some College,\nNo Degree"),
        ("C(edu_cat)[T.Associate Degree]", "Associate Degree"),
        ("C(edu_cat)[T.Bachelor's Degree]", "Bachelor's Degree"),
        ("C(edu_cat)[T.Graduate / Professional]", "Graduate /\nProfessional"),
    ]
    lookup = {c["term"]: c for c in m3}
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=300)
    y_pos = np.arange(len(order_terms))
    for i, (term, lbl) in enumerate(order_terms):
        c = lookup[term]
        b = c["beta"]
        for dy, se_k, col, label_txt, mk in [
            (0.20, "ols_se", SLATE, "Naive OLS 95% CI", "s"),
            (0.00, "hc3_se", AMBER, "HC3 Robust 95% CI", "^"),
            (-0.20, "sdr_se", NAVY, "Official 80-Rep SDR 95% CI", "o"),
        ]:
            se = c[se_k]
            hp = (math.exp(b) - 1) * 100
            lo = (math.exp(b - 1.96 * se) - 1) * 100
            hi = (math.exp(b + 1.96 * se) - 1) * 100
            ax.errorbar(
                hp, i + dy, xerr=[[hp - lo], [hi - hp]],
                fmt=mk, color=col, capsize=3.5, elinewidth=1.8, markersize=5.5,
                label=label_txt if i == 0 else None,
            )
        ax.text(
            (math.exp(b + 1.96 * c["sdr_se"]) - 1) * 100 + 2.5, i,
            f"+{(math.exp(b)-1)*100:.1f}%" if b >= 0 else f"{(math.exp(b)-1)*100:.1f}%",
            va="center", fontsize=8.3, color=NAVY, fontweight="bold",
        )
    ax.axvline(0, color="#94a3b8", linestyle="--", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([x[1] for x in order_terms])
    ax.set_xlabel("Halvorsen-Palmquist Earnings Difference vs. High School / GED (%)")
    ax.set_title("Model M3: Official 80-Replicate SDR vs. HC3 vs. Naive OLS 95% CIs (MA 2024, N = 28,508)")
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.5)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.7)
    ax.set_xlim(-30, 128)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v3_fig1_se_comparison_forest.png", dpi=300)
    plt.close(fig)

    # --- FIG 2: New England 6-State Associate vs Some College Comparison ---
    ne = sorted(d["new_england_2024"], key=lambda r: r["aa_vs_sc_cond_hp_pct"])
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=300)
    yp = np.arange(len(ne))
    for i, r in enumerate(ne):
        val = r["aa_vs_sc_cond_hp_pct"]
        lo, hi = r["aa_vs_sc_ci95_lo"], r["aa_vs_sc_ci95_hi"]
        sig = lo > 0
        col = TEAL if r["state"] == "MA" else (NAVY if sig else SLATE)
        ax.errorbar(
            val, i, xerr=[[val - lo], [hi - val]],
            fmt="o", color=col, capsize=4, elinewidth=2.1, markersize=7.5,
        )
        ax.text(hi + 1.1, i, f"{val:+.2f}%  (n={r['prime_worker_n']:,})", va="center", fontsize=8.3, color=col, fontweight="bold" if r["state"] == "MA" else "normal")
    ax.axvline(0, color=CORAL, linestyle="--", linewidth=1.1, label="Null (0% difference)")
    ax.set_yticks(yp)
    ax.set_yticklabels([f"{r['state']}" for r in ne], fontweight="bold")
    ax.set_xlabel("Conditional Associate vs. Some College Earnings Difference (%, 95% HC3 CI)")
    ax.set_title("New England 2024: Associate Degree vs. Some College, No Degree (ACS 1-Year PUMS)")
    ax.set_xlim(-5, 58)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.7)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v3_fig2_new_england_aa_vs_sc.png", dpi=300)
    plt.close(fig)

    # --- FIG 3: Subgroup Heterogeneity & BH-FDR Significance ---
    het = d["heterogeneity_fdr"]
    fig, ax = plt.subplots(figsize=(9.0, 6.2), dpi=300)
    yp = np.arange(len(het))[::-1]
    for i, r in enumerate(het):
        y = yp[i]
        val = r["hp_pct"]
        lo, hi = r["hp_ci95_lo"], r["hp_ci95_hi"]
        col = TEAL if r["sig_fdr_05"] else SLATE
        ax.errorbar(
            val, y, xerr=[[val - lo], [hi - val]],
            fmt="o", color=col, capsize=3.5, elinewidth=1.8, markersize=6.0,
            label=("Significant (BH-FDR q < 0.05)" if r["sig_fdr_05"] else "Inconclusive / Null (q ≥ 0.05)") if i in (0, 4) else None,
        )
        ax.text(hi + 1.0, y, f"{val:+.1f}% (q={r['p_bh_fmt']})", va="center", fontsize=7.6, color=col)
    ax.axvline(0, color=CORAL, linestyle="--", linewidth=1.0)
    ax.set_yticks(yp)
    ax.set_yticklabels([f"{r['dimension']}: {r['subgroup']}" for r in het], fontsize=8.3)
    ax.set_xlabel("Conditional Associate vs. Some College Earnings Difference (%, 95% HC3 CI)")
    ax.set_title("Subgroup Heterogeneity with Benjamini-Hochberg FDR Correction (15 Tests, MA 2024)")
    ax.set_xlim(-38, 52)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.7)
    ax.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v3_fig3_heterogeneity_fdr.png", dpi=300)
    plt.close(fig)

    # --- FIG 4: Quantile Regression Profile (q = 0.10..0.90) ---
    qr = d["quantile_regressions"]
    fig, ax = plt.subplots(figsize=(8.2, 4.5), dpi=300)
    qs = [0.10, 0.25, 0.50, 0.75, 0.90]
    series_cfg = [
        ("Some College, No Degree", SLATE, "^"),
        ("Associate Degree", TEAL, "o"),
        ("Bachelor's Degree", NAVY, "s"),
        ("Graduate / Professional", AMBER, "D"),
    ]
    for tier, col, mk in series_cfg:
        pts = sorted([r for r in qr if r["edu_tier"] == tier], key=lambda x: x["quantile"])
        xs = [p["quantile"] for p in pts]
        ys = [p["hp_pct"] for p in pts]
        lo = [p["hp_pct"] - p["hp_ci95_lo"] for p in pts]
        hi = [p["hp_ci95_hi"] - p["hp_pct"] for p in pts]
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt=f"-{mk}", color=col, linewidth=2.0, markersize=6, capsize=3, label=tier)
    ax.set_xticks(qs)
    ax.set_xticklabels([f"q={q:.2f}" for q in qs])
    ax.set_ylabel("Earnings Difference vs. High School / GED (%)")
    ax.set_title("MA 2024 Quantile Regression Earnings Profile (95% CIs, Halvorsen-Palmquist %)")
    ax.grid(axis="y", color="#e2e8f0", linewidth=0.7)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "v3_fig4_quantile_profile.png", dpi=300)
    plt.close(fig)

    # --- FIG 5: Top-Coding Sensitivity & Employment Selection ---
    tc = d["topcoding_audit"]
    emp = d["employment_selection_2024"]["by_edu"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.1), dpi=300)

    labels_tc = ["Full Sample\n(n=28,508)", "Winsorized 99th\n(n=28,508)", "Excl. $740k Replacement\n(n=28,137)"]
    aa_vals = [tc["m3_aa_full_hp"], tc["m3_aa_winsor99_hp"], tc["m3_aa_excl_top_hp"]]
    ba_vals = [tc["m3_ba_full_hp"], tc["m3_ba_winsor99_hp"], tc["m3_ba_excl_top_hp"]]
    x = np.arange(3)
    w = 0.34
    b1 = ax1.bar(x - w/2, aa_vals, w, color=TEAL, label="Associate Degree")
    b2 = ax1.bar(x + w/2, ba_vals, w, color=NAVY, label="Bachelor's Degree")
    for bars in (b1, b2):
        for bar in bars:
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.2, f"+{bar.get_height():.1f}%", ha="center", fontsize=7.6, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels_tc, fontsize=8.0)
    ax1.set_ylabel("M3 Conditional Premium vs. HS (%)")
    ax1.set_title("A. Sensitivity (1.30% at $740k replacement)")
    ax1.set_ylim(0, 78)
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True)
    ax1.grid(axis="y", color="#e2e8f0", linewidth=0.7)

    order_e = ["Less than High School", "High School / GED", "Some College, No Degree", "Associate Degree", "Bachelor's Degree", "Graduate / Professional"]
    short_e = ["LTHS", "HS/GED", "Some Coll.", "Associate", "Bachelor's", "Grad/Prof"]
    elut = {r["edu_tier"]: r["emp_rate_pct"] for r in emp}
    ev = [elut[t] for t in order_e]
    cols_e = [SLATE, SLATE, AMBER, TEAL, NAVY, NAVY]
    bars_e = ax2.bar(np.arange(len(ev)), ev, color=cols_e, width=0.62)
    for bar in bars_e:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8, f"{bar.get_height():.1f}%", ha="center", fontsize=7.6, fontweight="bold")
    ax2.set_xticks(np.arange(len(ev)))
    ax2.set_xticklabels(short_e, fontsize=7.8, rotation=15)
    ax2.set_ylabel("Weighted Employment Rate (%)")
    ax2.set_title("B. Employment Rate, Ages 25–64 (N=37,349)")
    ax2.set_ylim(45, 97)
    ax2.grid(axis="y", color="#e2e8f0", linewidth=0.7)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "v3_fig5_topcoding_and_employment.png", dpi=300)
    plt.close(fig)

    print("Generated 5 v3.0 publication figures in paper/figures/:")
    for fn in sorted(FIG_DIR.glob("v3_*.png")):
        print(f"  {fn.name} ({fn.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
