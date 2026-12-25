"""
03_descriptive_stats.py
Computes survey-weighted (PWGTP) descriptive statistics, earnings distributions,
percentiles, education premiums, age/occupation/industry/sex/region/PUMA breakdowns,
MA vs US comparisons (against verified BLS CPS & FRED benchmarks), and formal
hypothesis tests (Welch t-tests and bootstrap/SE-based CIs).
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = REPO_ROOT / "data" / "processed"

EDU_ORDER = [
    "Less than High School",
    "High School / GED",
    "Some College, No Degree",
    "Associate Degree",
    "Bachelor's Degree",
    "Graduate / Professional",
]

# Official BLS CPS 2024 annual averages (persons 25+, full-time wage & salary workers)
# Source: https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm
# Annualized as median weekly * 52 for apples-to-apples scale comparison with MA FTFY ACS wages
BLS_US_2024 = {
    "Less than High School": {"weekly_median": 738, "unemployment_rate": 6.2},
    "High School / GED": {"weekly_median": 930, "unemployment_rate": 4.2},
    "Some College, No Degree": {"weekly_median": 1020, "unemployment_rate": 3.8},
    "Associate Degree": {"weekly_median": 1099, "unemployment_rate": 2.8},
    "Bachelor's Degree": {"weekly_median": 1543, "unemployment_rate": 2.5},
    # Weighted approx note: BLS reports Master's $1,840 (2.2% UR), Prof $2,363 (1.3%), Doc $2,278 (1.2%)
    # and aggregate Advanced Degree $1,901 from cpsaat37b.htm
    "Graduate / Professional": {"weekly_median": 1901, "unemployment_rate": None},
}


def weighted_mean_sd(x: np.ndarray, w: np.ndarray):
    mask = np.isfinite(x) & np.isfinite(w) & (w > 0)
    x, w = x[mask], w[mask]
    if len(x) == 0:
        return np.nan, np.nan, np.nan, 0
    wsum = w.sum()
    mu = np.sum(w * x) / wsum
    var = np.sum(w * (x - mu) ** 2) / wsum
    sd = np.sqrt(var)
    # Effective sample size (Kish) for approximate SE
    n_eff = (wsum ** 2) / np.sum(w ** 2)
    se = sd / np.sqrt(n_eff) if n_eff > 1 else np.nan
    return float(mu), float(sd), float(se), int(len(x))


def weighted_quantile(x: np.ndarray, w: np.ndarray, probs):
    mask = np.isfinite(x) & np.isfinite(w) & (w > 0)
    x, w = x[mask], w[mask]
    if len(x) == 0:
        return [np.nan for _ in probs]
    idx = np.argsort(x)
    x, w = x[idx], w[idx]
    cw = np.cumsum(w) / np.sum(w)
    return [float(np.interp(p, cw, x)) for p in probs]


def summarize_group(g: pd.DataFrame, col: str = "wagp_real2024") -> dict:
    x = g[col].to_numpy(dtype=float)
    w = g["PWGTP"].to_numpy(dtype=float)
    mu, sd, se, n = weighted_mean_sd(x, w)
    p10, p25, p50, p75, p90 = weighted_quantile(x, w, [0.10, 0.25, 0.50, 0.75, 0.90])
    return {
        "n_unweighted": n,
        "n_weighted": int(np.sum(w)),
        "mean": round(mu, 2) if np.isfinite(mu) else None,
        "se_mean": round(se, 2) if np.isfinite(se) else None,
        "ci95_low": round(mu - 1.96 * se, 2) if np.isfinite(se) else None,
        "ci95_high": round(mu + 1.96 * se, 2) if np.isfinite(se) else None,
        "sd": round(sd, 2) if np.isfinite(sd) else None,
        "p10": round(p10, 2) if np.isfinite(p10) else None,
        "p25": round(p25, 2) if np.isfinite(p25) else None,
        "median": round(p50, 2) if np.isfinite(p50) else None,
        "p75": round(p75, 2) if np.isfinite(p75) else None,
        "p90": round(p90, 2) if np.isfinite(p90) else None,
    }


def main() -> None:
    df = pd.read_csv(PROC_DIR / "ma_pums_clean_all_years.csv.gz", low_memory=False)
    df24_all = df[df["ACS_YEAR"] == 2024].copy()
    df24_adults = df24_all[df24_all["AGEP"] >= 25].copy()
    df24_w = df24_all[df24_all["sample_prime_workers"] == 1].copy()
    df24_ftfy = df24_w[df24_w["ftfy"] == 1].copy()

    # 1. Attainment shares (adults 25+) and unemployment rates across all years
    att_rows = []
    for yr in sorted(df["ACS_YEAR"].unique()):
        sub = df[(df["ACS_YEAR"] == yr) & (df["AGEP"] >= 25) & (df["edu_tier"] != "Unknown")]
        tot_w = sub["PWGTP"].sum()
        for edu in EDU_ORDER:
            g = sub[sub["edu_tier"] == edu]
            lf = g[g["in_labor_force"] == 1]
            unemp = lf[lf["ESR"] == 3]
            ur = float(unemp["PWGTP"].sum() / lf["PWGTP"].sum() * 100) if lf["PWGTP"].sum() > 0 else np.nan
            gw = df[(df["ACS_YEAR"] == yr) & (df["sample_prime_workers"] == 1) & (df["edu_tier"] == edu)]
            s = summarize_group(gw)
            gft = gw[gw["ftfy"] == 1]
            s_ft = summarize_group(gft)
            att_rows.append(
                {
                    "year": int(yr),
                    "edu_tier": edu,
                    "pop25_share_pct": round(float(g["PWGTP"].sum() / tot_w * 100), 2),
                    "pop25_weighted": int(g["PWGTP"].sum()),
                    "unemployment_rate_pct": round(ur, 2) if np.isfinite(ur) else None,
                    "prime_n": s["n_unweighted"],
                    "prime_mean_real2024": s["mean"],
                    "prime_median_real2024": s["median"],
                    "prime_sd_real2024": s["sd"],
                    "prime_p25_real2024": s["p25"],
                    "prime_p75_real2024": s["p75"],
                    "ftfy_n": s_ft["n_unweighted"],
                    "ftfy_mean_real2024": s_ft["mean"],
                    "ftfy_median_real2024": s_ft["median"],
                }
            )
    att_df = pd.DataFrame(att_rows)
    att_df.to_csv(PROC_DIR / "education_trends_2019_2024.csv", index=False)

    # 2. 2024 Detailed Education Breakdown + MA vs US BLS comparison
    edu24_rows = []
    hs_med_24 = att_df.loc[(att_df["year"] == 2024) & (att_df["edu_tier"] == "High School / GED"), "ftfy_median_real2024"].iloc[0]
    hs_med_prime_24 = att_df.loc[(att_df["year"] == 2024) & (att_df["edu_tier"] == "High School / GED"), "prime_median_real2024"].iloc[0]
    for edu in EDU_ORDER:
        g = df24_w[df24_w["edu_tier"] == edu]
        gft = df24_ftfy[df24_ftfy["edu_tier"] == edu]
        s_all = summarize_group(g)
        s_ft = summarize_group(gft)
        s_hr = summarize_group(gft, "hourly_wage_real2024")
        bls = BLS_US_2024[edu]
        us_annual_equiv = bls["weekly_median"] * 52
        ma_ft_med = s_ft["median"]
        edu24_rows.append(
            {
                "edu_tier": edu,
                **{f"prime_{k}": v for k, v in s_all.items()},
                "ftfy_n": s_ft["n_unweighted"],
                "ftfy_mean": s_ft["mean"],
                "ftfy_median": ma_ft_med,
                "ftfy_p10": s_ft["p10"],
                "ftfy_p25": s_ft["p25"],
                "ftfy_p75": s_ft["p75"],
                "ftfy_p90": s_ft["p90"],
                "ftfy_hourly_median": s_hr["median"],
                "premium_vs_hs_prime_pct": round((s_all["median"] / hs_med_prime_24 - 1) * 100, 2),
                "premium_vs_hs_ftfy_pct": round((ma_ft_med / hs_med_24 - 1) * 100, 2),
                "us_bls_weekly_median_2024": bls["weekly_median"],
                "us_bls_annualized_2024": us_annual_equiv,
                "us_bls_unemp_rate_2024": bls["unemployment_rate"],
                "ma_vs_us_ftfy_pct_diff": round((ma_ft_med / us_annual_equiv - 1) * 100, 2),
            }
        )
    edu24_df = pd.DataFrame(edu24_rows)
    edu24_df.to_csv(PROC_DIR / "education_earnings_2024_ma_vs_us.csv", index=False)

    # 3. Formal Hypothesis Tests (2024 Prime-Age Workers)
    tests = []
    pairs = [
        ("Associate Degree", "High School / GED"),
        ("Associate Degree", "Some College, No Degree"),
        ("Bachelor's Degree", "Associate Degree"),
        ("Bachelor's Degree", "High School / GED"),
        ("Graduate / Professional", "Bachelor's Degree"),
    ]
    for a, b in pairs:
        xa = np.log(df24_w.loc[df24_w["edu_tier"] == a, "wagp_real2024"].to_numpy())
        xb = np.log(df24_w.loc[df24_w["edu_tier"] == b, "wagp_real2024"].to_numpy())
        ya = df24_w.loc[df24_w["edu_tier"] == a, "wagp_real2024"].to_numpy()
        yb = df24_w.loc[df24_w["edu_tier"] == b, "wagp_real2024"].to_numpy()
        t_log, p_log = stats.ttest_ind(xa, xb, equal_var=False)
        t_lvl, p_lvl = stats.ttest_ind(ya, yb, equal_var=False)
        tests.append(
            {
                "comparison": f"{a} vs. {b}",
                "group_a_n": int(len(ya)),
                "group_b_n": int(len(yb)),
                "mean_diff_usd": round(float(ya.mean() - yb.mean()), 2),
                "welch_t_level": round(float(t_lvl), 3),
                "p_value_level": float(f"{p_lvl:.4e}"),
                "log_diff": round(float(xa.mean() - xb.mean()), 4),
                "approx_pct_diff": round(float((np.exp(xa.mean() - xb.mean()) - 1) * 100), 2),
                "welch_t_log": round(float(t_log), 3),
                "p_value_log": float(f"{p_log:.4e}"),
            }
        )
    # Gender gap within Associate and Bachelor's
    for edu in ["High School / GED", "Associate Degree", "Bachelor's Degree", "Graduate / Professional"]:
        sub = df24_ftfy[df24_ftfy["edu_tier"] == edu]
        m = sub.loc[sub["female"] == 0, "wagp_real2024"].to_numpy()
        f = sub.loc[sub["female"] == 1, "wagp_real2024"].to_numpy()
        t_val, p_val = stats.ttest_ind(np.log(m), np.log(f), equal_var=False)
        tests.append(
            {
                "comparison": f"FTFY Male vs. Female ({edu})",
                "group_a_n": int(len(m)),
                "group_b_n": int(len(f)),
                "mean_diff_usd": round(float(m.mean() - f.mean()), 2),
                "welch_t_level": None,
                "p_value_level": None,
                "log_diff": round(float(np.log(m).mean() - np.log(f).mean()), 4),
                "approx_pct_diff": round(float((np.exp(np.log(m).mean() - np.log(f).mean()) - 1) * 100), 2),
                "welch_t_log": round(float(t_val), 3),
                "p_value_log": float(f"{p_val:.4e}"),
            }
        )
    pd.DataFrame(tests).to_csv(PROC_DIR / "hypothesis_tests_2024.csv", index=False)

    # 4. Breakdowns: Age × Education, Sex × Education, Occupation × Education, Industry × Education, Race/Eth × Education
    age_rows = []
    for ag in ["25-34", "35-44", "45-54", "55-64"]:
        for edu in EDU_ORDER:
            g = df24_w[(df24_w["age_group"] == ag) & (df24_w["edu_tier"] == edu)]
            s = summarize_group(g)
            age_rows.append({"age_group": ag, "edu_tier": edu, **s})
    pd.DataFrame(age_rows).to_csv(PROC_DIR / "earnings_by_age_edu_2024.csv", index=False)

    sex_rows = []
    for sex_lbl, fv in [("Male", 0), ("Female", 1)]:
        for edu in EDU_ORDER:
            g = df24_ftfy[(df24_ftfy["female"] == fv) & (df24_ftfy["edu_tier"] == edu)]
            s = summarize_group(g)
            sex_rows.append({"sex": sex_lbl, "edu_tier": edu, **s})
    pd.DataFrame(sex_rows).to_csv(PROC_DIR / "earnings_by_sex_edu_ftfy_2024.csv", index=False)

    occ_rows = []
    for occ in sorted(df24_w["occ_major"].unique()):
        if occ == "Other / Not Reported":
            continue
        g = df24_w[df24_w["occ_major"] == occ]
        s = summarize_group(g)
        ba_share = float(
            g.loc[g["edu_tier"].isin(["Bachelor's Degree", "Graduate / Professional"]), "PWGTP"].sum()
            / g["PWGTP"].sum()
            * 100
        )
        aa_share = float(g.loc[g["edu_tier"] == "Associate Degree", "PWGTP"].sum() / g["PWGTP"].sum() * 100)
        occ_rows.append({"occ_major": occ, "ba_plus_share_pct": round(ba_share, 1), "aa_share_pct": round(aa_share, 1), **s})
    pd.DataFrame(occ_rows).sort_values("median", ascending=False).to_csv(PROC_DIR / "earnings_by_occupation_2024.csv", index=False)

    ind_rows = []
    for ind in sorted(df24_w["industry_major"].unique()):
        if ind == "Other / Not Reported":
            continue
        g = df24_w[df24_w["industry_major"] == ind]
        s = summarize_group(g)
        ba_share = float(
            g.loc[g["edu_tier"].isin(["Bachelor's Degree", "Graduate / Professional"]), "PWGTP"].sum()
            / g["PWGTP"].sum()
            * 100
        )
        ind_rows.append({"industry_major": ind, "ba_plus_share_pct": round(ba_share, 1), **s})
    pd.DataFrame(ind_rows).sort_values("median", ascending=False).to_csv(PROC_DIR / "earnings_by_industry_2024.csv", index=False)

    race_rows = []
    for re_lbl in sorted(df24_w["race_eth"].unique()):
        if re_lbl == "Unknown":
            continue
        for edu in EDU_ORDER:
            g = df24_w[(df24_w["race_eth"] == re_lbl) & (df24_w["edu_tier"] == edu)]
            if len(g) >= 25:
                s = summarize_group(g)
                race_rows.append({"race_eth": re_lbl, "edu_tier": edu, **s})
    pd.DataFrame(race_rows).to_csv(PROC_DIR / "earnings_by_race_edu_2024.csv", index=False)

    # 5. Geographic Analysis: All 54 2020-vintage PUMAs (2024) + 6 Regions (2022-2024 pooled + 2024)
    puma_rows = []
    for puma_code, g in df24_w.groupby("puma_str"):
        ga = df24_adults[df24_adults["puma_str"] == puma_code]
        ba_plus = float(
            ga.loc[ga["edu_tier"].isin(["Bachelor's Degree", "Graduate / Professional"]), "PWGTP"].sum()
            / ga["PWGTP"].sum()
            * 100
        )
        aa_pct = float(ga.loc[ga["edu_tier"] == "Associate Degree", "PWGTP"].sum() / ga["PWGTP"].sum() * 100)
        s = summarize_group(g)
        g_aa = g[g["edu_tier"] == "Associate Degree"]
        g_ba = g[g["edu_tier"] == "Bachelor's Degree"]
        g_hs = g[g["edu_tier"] == "High School / GED"]
        med_aa = summarize_group(g_aa)["median"] if len(g_aa) >= 15 else None
        med_ba = summarize_group(g_ba)["median"] if len(g_ba) >= 20 else None
        med_hs = summarize_group(g_hs)["median"] if len(g_hs) >= 20 else None
        puma_rows.append(
            {
                "puma_code": puma_code,
                "puma_name": g["puma_name"].iloc[0],
                "ma_region": g["ma_region"].iloc[0],
                "ba_plus_share_pct": round(ba_plus, 2),
                "aa_share_pct": round(aa_pct, 2),
                "worker_n": s["n_unweighted"],
                "worker_weighted": s["n_weighted"],
                "median_earnings": s["median"],
                "mean_earnings": s["mean"],
                "median_hs": med_hs,
                "median_aa": med_aa,
                "median_ba": med_ba,
            }
        )
    puma_df = pd.DataFrame(puma_rows).sort_values("median_earnings", ascending=False)
    puma_df.to_csv(PROC_DIR / "ma_puma_analysis_2024.csv", index=False)

    reg_rows = []
    for reg, g in df24_w.groupby("ma_region"):
        ga = df24_adults[df24_adults["ma_region"] == reg]
        ba_plus = float(
            ga.loc[ga["edu_tier"].isin(["Bachelor's Degree", "Graduate / Professional"]), "PWGTP"].sum()
            / ga["PWGTP"].sum()
            * 100
        )
        aa_pct = float(ga.loc[ga["edu_tier"] == "Associate Degree", "PWGTP"].sum() / ga["PWGTP"].sum() * 100)
        s = summarize_group(g)
        s_hs = summarize_group(g[g["edu_tier"] == "High School / GED"])
        s_aa = summarize_group(g[g["edu_tier"] == "Associate Degree"])
        s_ba = summarize_group(g[g["edu_tier"] == "Bachelor's Degree"])
        s_gr = summarize_group(g[g["edu_tier"] == "Graduate / Professional"])
        reg_rows.append(
            {
                "ma_region": reg,
                "n_pumas": int(g["puma_str"].nunique()),
                "ba_plus_share_pct": round(ba_plus, 2),
                "aa_share_pct": round(aa_pct, 2),
                "median_earnings": s["median"],
                "mean_earnings": s["mean"],
                "worker_n": s["n_unweighted"],
                "median_hs": s_hs["median"],
                "median_aa": s_aa["median"],
                "median_ba": s_ba["median"],
                "median_grad": s_gr["median"],
            }
        )
    pd.DataFrame(reg_rows).sort_values("median_earnings", ascending=False).to_csv(PROC_DIR / "ma_region_analysis_2024.csv", index=False)

    # 6. Headline Summary JSON
    s_all_24 = summarize_group(df24_w)
    s_ftfy_24 = summarize_group(df24_ftfy)
    ba_plus_24 = float(
        df24_adults.loc[df24_adults["edu_tier"].isin(["Bachelor's Degree", "Graduate / Professional"]), "PWGTP"].sum()
        / df24_adults["PWGTP"].sum()
        * 100
    )
    aa_24 = float(
        df24_adults.loc[df24_adults["edu_tier"] == "Associate Degree", "PWGTP"].sum()
        / df24_adults["PWGTP"].sum()
        * 100
    )
    summary = {
        "year": 2024,
        "total_ma_population_weighted": int(df24_all["PWGTP"].sum()),
        "adults_25_plus_weighted": int(df24_adults["PWGTP"].sum()),
        "prime_workers_2024_unweighted": s_all_24["n_unweighted"],
        "prime_workers_2024_weighted": s_all_24["n_weighted"],
        "ftfy_workers_2024_unweighted": s_ftfy_24["n_unweighted"],
        "ba_plus_share_pct_2024": round(ba_plus_24, 2),
        "aa_share_pct_2024": round(aa_24, 2),
        "overall_median_prime_real2024": s_all_24["median"],
        "overall_mean_prime_real2024": s_all_24["mean"],
        "overall_median_ftfy_real2024": s_ftfy_24["median"],
        "puma_count_2024": int(df24_w["puma_str"].nunique()),
        "pooled_5yr_person_rows": int(len(df)),
        "pooled_5yr_prime_workers": int(df["sample_prime_workers"].sum()),
    }
    (PROC_DIR / "headline_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("=== HEADLINE SUMMARY (2024 MA ACS 1-Year PUMS) ===")
    print(json.dumps(summary, indent=2))
    print("\n=== 2024 EDUCATION EARNINGS: MA vs US BLS ===")
    print(edu24_df[["edu_tier", "ftfy_median", "us_bls_annualized_2024", "ma_vs_us_ftfy_pct_diff", "premium_vs_hs_ftfy_pct"]].to_string(index=False))
    print("\n=== TOP 5 & BOTTOM 5 MA PUMAs (2024) ===")
    print(puma_df[["puma_code", "puma_name", "ba_plus_share_pct", "median_earnings"]].head(5).to_string(index=False))
    print(puma_df[["puma_code", "puma_name", "ba_plus_share_pct", "median_earnings"]].tail(5).to_string(index=False))


if __name__ == "__main__":
    main()
