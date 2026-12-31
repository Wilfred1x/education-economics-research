"""Publication figures drawn only from verified repository outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

NAVY = "#1f4e79"
BLACK = "#111111"
GRAY = "#5a5a5a"
LIGHT = "#d0d0d0"


def _set_style() -> None:
    available = {f.name for f in font_manager.fontManager.ttflist}
    family = "Liberation Serif" if "Liberation Serif" in available else "DejaVu Serif"
    plt.rcParams.update(
        {
            "font.family": family,
            "font.size": 9.5,
            "axes.titlesize": 11,
            "axes.labelsize": 9.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": BLACK,
            "xtick.color": BLACK,
            "ytick.color": BLACK,
            "text.color": BLACK,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "axes.grid": False,
        }
    )


def forest_main_specs(path: Path, rows: list[dict]) -> None:
    """Forest plot of verified associate-versus-some-college earnings associations."""
    _set_style()
    fig, ax = plt.subplots(figsize=(6.6, 2.85), dpi=300)
    y = np.arange(len(rows))[::-1]
    for i, row in enumerate(rows):
        yi = y[i]
        val, lo, hi = row["est"], row["lo"], row["hi"]
        marker = "o" if row.get("primary") else "s"
        color = NAVY if row.get("primary") else BLACK
        ax.errorbar(
            val,
            yi,
            xerr=[[val - lo], [hi - val]],
            fmt=marker,
            color=color,
            ecolor=GRAY,
            capsize=3.0,
            elinewidth=1.15,
            markersize=5.4,
            markerfacecolor=color if row.get("primary") else "white",
            markeredgecolor=color,
            markeredgewidth=1.1,
        )
        ax.text(hi + 0.35, yi, f"{val:+.2f}%", va="center", fontsize=8.4, color=BLACK)
    ax.axvline(0, color=GRAY, linestyle="--", linewidth=0.9)
    ax.set_yticks(y)
    ax.set_yticklabels([r["label"] for r in rows])
    ax.set_xlabel("Associate degree vs. some college, no degree (%)")
    ax.set_xlim(-1, 20)
    ax.grid(axis="x", color=LIGHT, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)


def median_earnings_bars(path: Path, labels: list[str], values: list[float]) -> None:
    """Descriptive FTFY median annual earnings by education tier."""
    _set_style()
    fig, ax = plt.subplots(figsize=(6.6, 2.55), dpi=300)
    x = np.arange(len(labels))
    colors = [GRAY, GRAY, GRAY, NAVY, GRAY, GRAY]
    hatches = ["", "", "", "///", "", ""]
    bars = ax.bar(x, [v / 1000 for v in values], color=colors, edgecolor=BLACK, linewidth=0.6)
    for bar, hatch in zip(bars, hatches):
        bar.set_hatch(hatch)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=18, ha="right")
    ax.set_ylabel("FTFY median annual\nearnings ($ thousands)")
    ax.set_ylim(0, 130)
    ax.grid(axis="y", color=LIGHT, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)


def subgroup_forest(path: Path, rows: list[dict]) -> None:
    """Appendix forest plot for the 27 verified subgroup associations."""
    _set_style()
    fig, ax = plt.subplots(figsize=(7.1, 8.4), dpi=300)
    y = np.arange(len(rows))[::-1]
    for i, row in enumerate(rows):
        yi = y[i]
        val, lo, hi = row["hp_pct"], row["hp_ci95_lo"], row["hp_ci95_hi"]
        fdr = row["q_bh_fdr"] < 0.05
        nominal = (not fdr) and row["p_raw"] < 0.05
        if fdr:
            marker, face, color = "o", NAVY, NAVY
        elif nominal:
            marker, face, color = "D", "white", BLACK
        else:
            marker, face, color = "s", "white", GRAY
        ax.errorbar(
            val,
            yi,
            xerr=[[val - lo], [hi - val]],
            fmt=marker,
            color=color,
            ecolor=color,
            capsize=2.2,
            elinewidth=1.0,
            markersize=4.6,
            markerfacecolor=face,
            markeredgecolor=color,
        )
    ax.axvline(0, color=BLACK, linestyle="--", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['dimension']}: {r['subgroup']}" for r in rows], fontsize=7.4)
    ax.set_xlabel("Associate vs. some college earnings association (%, 95% SDR CI)")
    ax.set_xlim(-40, 60)
    ax.grid(axis="x", color=LIGHT, linewidth=0.55)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)


def robustness_forest(path: Path, rows: list[dict]) -> None:
    _set_style()
    fig, ax = plt.subplots(figsize=(6.8, 4.4), dpi=300)
    y = np.arange(len(rows))[::-1]
    for i, row in enumerate(rows):
        yi = y[i]
        val, lo, hi = row["aa_vs_sc_hp"], row["aa_vs_sc_ci"][0], row["aa_vs_sc_ci"][1]
        ax.errorbar(
            val,
            yi,
            xerr=[[val - lo], [hi - val]],
            fmt="o",
            color=NAVY,
            ecolor=GRAY,
            capsize=2.6,
            elinewidth=1.05,
            markersize=4.8,
        )
    ax.axvline(0, color=BLACK, linestyle="--", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['spec_id']}: {r['label']}" for r in rows], fontsize=8.0)
    ax.set_xlabel("Associate vs. some college (%, 95% CI)")
    ax.set_xlim(0, 22)
    ax.grid(axis="x", color=LIGHT, linewidth=0.55)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)


def new_england_forest(path: Path, rows: list[dict]) -> None:
    _set_style()
    fig, ax = plt.subplots(figsize=(6.6, 3.3), dpi=300)
    y = np.arange(len(rows))[::-1]
    for i, row in enumerate(rows):
        yi = y[i]
        val = row["aa_vs_sc_cond_hp_pct"]
        lo, hi = row["aa_vs_sc_ci95_lo"], row["aa_vs_sc_ci95_hi"]
        ax.errorbar(
            val,
            yi,
            xerr=[[val - lo], [hi - val]],
            fmt="o",
            color=NAVY if row["state"] == "MA" else BLACK,
            ecolor=GRAY,
            capsize=2.8,
            markersize=5.0,
        )
    ax.axvline(0, color=BLACK, linestyle="--", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([r["state"] for r in rows])
    ax.set_xlabel("Harmonized associate vs. some college (%, 95% CI)")
    ax.grid(axis="x", color=LIGHT, linewidth=0.55)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)


def percentile_gaps(path: Path, rows: list[dict]) -> None:
    _set_style()
    fig, ax = plt.subplots(figsize=(6.6, 2.15), dpi=300)
    qs = [r["quantile"] for r in rows]
    est = [r["aa_vs_sc_pct"] for r in rows]
    se = [r["aa_vs_sc_sdr_se"] for r in rows]
    ax.errorbar(
        qs,
        est,
        yerr=[1.96 * s for s in se],
        fmt="-o",
        color=NAVY,
        ecolor=GRAY,
        capsize=3.0,
        linewidth=1.3,
        markersize=5.0,
    )
    ax.axhline(0, color=BLACK, linestyle="--", linewidth=0.8)
    ax.set_xticks(qs)
    ax.set_xticklabels([f"{q:.2f}" for q in qs])
    ax.set_xlabel("Weighted earnings quantile")
    ax.set_ylabel("Associate vs. some college gap (%)")
    ax.grid(axis="y", color=LIGHT, linewidth=0.55)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)
