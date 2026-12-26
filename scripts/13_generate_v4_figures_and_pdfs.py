"""
13_generate_v4_figures_and_pdfs.py
Generates 4 publication-grade 300-DPI v4.0 figures.
Legacy v4 manuscript and research-brief PDFs are archived under paper/archive/
and are not written to paper/output/.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
V4_JSON = REPO_ROOT / "data" / "processed" / "v4" / "platform_data_v4.json"
FIG_DIR = REPO_ROOT / "paper" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.8,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
})
NAVY, TEAL, SLATE, AMBER, CORAL = "#0f2942", "#0d9488", "#64748b", "#d97706", "#dc2626"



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

    print(f"Wrote v4 figures to {FIG_DIR}")

if __name__ == "__main__":
    main()
