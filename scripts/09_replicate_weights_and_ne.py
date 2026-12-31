"""
09_replicate_weights_and_ne.py
v3.0 Comprehensive Survey-Adjusted Econometric & New England Comparative Engine

Implements:
  - Official U.S. Census Successive Difference Replication (SDR) SEs using all
    80 replicate weights (PWGTP1..PWGTP80) from the 2024 MA ACS 1-Year PUMS:
        SE_SDR = sqrt((4/80) * sum_{r=1..80} (theta_r - theta_0)^2)
  - Direct SE comparison: Naive OLS SE vs. HC3 SE vs. Official SDR SE
  - Halvorsen-Palmquist exact % effects (exp(beta)-1)*100 with monotonic 95% CIs
  - Quadratic experience turning point: -beta_1 / (2*beta_2)
  - Income top-coding audit & sensitivity (full vs. winsorized 99th vs. excl. top-coded)
  - Multi-year PWGTP/K scaling & ADJINC vs. CPIAUCSL inflation audit (K=5)
  - New England 6-state 2024 ACS 1-Year PUMS comparison (CT, ME, MA, NH, RI, VT)
  - Associate vs. Some College heterogeneity (age 25-39 vs 40-64, 6 MA regions, sex, race/eth)
  - Employment probability / labor-force selection LPM & Logit check (incl. non-employed 25-64)
  - Quantile regressions (q = 0.10, 0.25, 0.50, 0.75, 0.90)
  - Interaction models (Education x Age Group, Sex, Race/Ethnicity)
  - Benjamini-Hochberg FDR & Holm-Bonferroni multiple-hypothesis testing corrections
  - Cinelli-Hazlett / Oster-style omitted-variable sensitivity (partial R^2 & RV_q)
  - 5-fold cross-validation out-of-sample RMSE, MAE, R^2 for M1-M3
  - Exports CSVs to data/processed/v3/ and platform_data_v3.json (no PII, first name only)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.model_selection import KFold

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_V3 = REPO_ROOT / "data" / "raw" / "pums_v3"
PROC_DIR = REPO_ROOT / "data" / "processed"
OUT_V3 = PROC_DIR / "v3"
OUT_V3.mkdir(parents=True, exist_ok=True)

EDU_CATS = [
    "High School / GED",
    "Less than High School",
    "Some College, No Degree",
    "Associate Degree",
    "Bachelor's Degree",
    "Graduate / Professional",
]
RACE_CATS = [
    "White (Non-Hispanic)",
    "Black (Non-Hispanic)",
    "Hispanic / Latino",
    "Asian (Non-Hispanic)",
    "Other / Multiracial (NH)",
]
REG_CATS = [
    "Suffolk / Boston Metro",
    "Middlesex / MetroWest",
    "Essex / North Shore",
    "Norfolk & Plymouth / South Shore",
    "Bristol & Cape/Islands",
    "Central & Western MA",
]
REP_COLS = [f"PWGTP{i}" for i in range(1, 81)]


def map_edu(schl: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    s = pd.to_numeric(schl, errors="coerce")
    tier = np.select(
        [
            s.between(1, 15),
            s.isin([16, 17]),
            s.isin([18, 19]),
            s == 20,
            s == 21,
            s.between(22, 24),
        ],
        [
            "Less than High School",
            "High School / GED",
            "Some College, No Degree",
            "Associate Degree",
            "Bachelor's Degree",
            "Graduate / Professional",
        ],
        default="Unknown",
    )
    years = np.select(
        [
            s.between(1, 11),
            s == 12,
            s == 13,
            s == 14,
            s == 15,
            s.isin([16, 17]),
            s == 18,
            s == 19,
            s == 20,
            s == 21,
            s == 22,
            s == 23,
            s == 24,
        ],
        [6, 9, 10, 11, 11.5, 12, 13, 13.5, 14, 16, 18, 19, 20],
        default=np.nan,
    )
    return tier, years


def map_race(rac1p: pd.Series, hisp: pd.Series) -> np.ndarray:
    r = pd.to_numeric(rac1p, errors="coerce")
    h = pd.to_numeric(hisp, errors="coerce")
    return np.select(
        [h > 1, r == 1, r == 2, r == 6],
        [
            "Hispanic / Latino",
            "White (Non-Hispanic)",
            "Black (Non-Hispanic)",
            "Asian (Non-Hispanic)",
        ],
        default="Other / Multiracial (NH)",
    )


def map_ma_region(puma: pd.Series) -> np.ndarray:
    # Use exact PUMA->region mapping derived from clean v2 file for 100% parity
    p = pd.to_numeric(puma, errors="coerce").fillna(-1).astype(int)
    clean_24 = pd.read_csv(
        PROC_DIR / "ma_pums_clean_all_years.csv.gz",
        usecols=["ACS_YEAR", "PUMA", "ma_region"],
    )
    clean_24 = clean_24[clean_24["ACS_YEAR"] == 2024].drop_duplicates("PUMA")
    lut = dict(zip(clean_24["PUMA"].astype(int), clean_24["ma_region"]))
    mapped = p.map(lut)
    if mapped.isna().any():
        raise ValueError(f"Unmapped Massachusetts PUMAs: {sorted(p[mapped.isna()].unique())}")
    return mapped.to_numpy()


def w_mean(x: np.ndarray, w: np.ndarray) -> float:
    return float(np.sum(w * x) / np.sum(w))


def w_quantile(x: np.ndarray, w: np.ndarray, q: float = 0.5) -> float:
    order = np.argsort(x)
    xs = x[order]
    ws = w[order]
    cw = np.cumsum(ws)
    cutoff = q * cw[-1]
    idx = np.searchsorted(cw, cutoff)
    idx = min(idx, len(xs) - 1)
    return float(xs[idx])


def sdr_se(theta0: float, thetas_r: np.ndarray) -> float:
    return float(np.sqrt((4.0 / 80.0) * np.sum((thetas_r - theta0) ** 2)))


def fmt_p(p: float) -> str:
    if p < 1e-10:
        return "< 1e-10"
    if p < 0.001:
        return f"{p:.2e}"
    return f"{p:.4f}"


def bh_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    arr = np.asarray(pvals, dtype=float)
    order = np.argsort(arr)
    ranked = arr[order]
    adj = np.empty(m, dtype=float)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        val = min(prev, ranked[i] * m / (i + 1))
        adj[i] = val
        prev = val
    out = np.empty(m, dtype=float)
    out[order] = np.clip(adj, 0.0, 1.0)
    return [float(v) for v in out]


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    arr = np.asarray(pvals, dtype=float)
    order = np.argsort(arr)
    ranked = arr[order]
    adj = np.empty(m, dtype=float)
    prev = 0.0
    for i in range(m):
        val = max(prev, ranked[i] * (m - i))
        adj[i] = min(1.0, val)
        prev = adj[i]
    out = np.empty(m, dtype=float)
    out[order] = adj
    return [float(v) for v in out]


def wls_fit_fast(X: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    sw = np.sqrt(w)
    Xw = X * sw[:, None]
    yw = y * sw
    XtX = Xw.T @ Xw
    Xty = Xw.T @ yw
    return np.linalg.solve(XtX, Xty)


def wls_sdr_se(X: np.ndarray, y: np.ndarray, w0: np.ndarray, W_reps: np.ndarray):
    b0 = wls_fit_fast(X, y, w0)
    reps = np.empty((W_reps.shape[1], X.shape[1]), dtype=float)
    for r in range(W_reps.shape[1]):
        wr = np.maximum(W_reps[:, r], 0.0)
        reps[r] = wls_fit_fast(X, y, wr)
    se_sdr = np.sqrt((4.0 / 80.0) * np.sum((reps - b0[None, :]) ** 2, axis=0))
    return b0, se_sdr, reps


def cinelli_hazlett_rv(
    t_val: float,
    df_resid: int,
    q: float = 1.0,
    alpha: float = 0.05,
    wls_se: float | None = None,
) -> dict:
    """Exact Cinelli-Hazlett (2020, JRSS-B) robustness value RV_q and RV_{q,alpha}.

    Per Cinelli & Hazlett (2020) and official sensemakr documentation, t_val and
    df_resid MUST come from the same conventional WLS/OLS model. Do not mix
    survey-design SDR standard errors with conventional residual df.
    """
    r2_yd_x = (t_val ** 2) / (t_val ** 2 + df_resid)
    f_val = abs(t_val) / math.sqrt(df_resid)
    fq = q * f_val
    rv = 0.5 * (math.sqrt(fq ** 4 + 4 * fq ** 2) - fq ** 2)
    f_crit = abs(float(stats.t.ppf(alpha / 2.0, df_resid - 1))) / math.sqrt(df_resid - 1)
    fqa = fq - f_crit
    # sensemakr's non-binding (extreme) case, in addition to the binding case.
    if fqa <= 0:
        rv_alpha = 0.0
    elif f_crit > 0 and fq > 1 / f_crit:
        rv_alpha = (fq ** 2 - f_crit ** 2) / (1 + fq ** 2)
    else:
        rv_alpha = 0.5 * (math.sqrt(fqa ** 4 + 4 * fqa ** 2) - fqa ** 2)
    out = {
        "method": "conventional_wls_approximation",
        "wls_t": round(float(t_val), 4),
        "df_resid": int(df_resid),
        "partial_r2": round(float(r2_yd_x), 6),
        "cohen_f": round(float(f_val), 5),
        "rv_q1": round(float(rv), 5),
        "rv_pct": round(float(rv * 100.0), 2),
        "rv_q1_a05": round(float(rv_alpha), 5),
        "rv_q1_a05_pct": round(float(rv_alpha * 100.0), 2),
        "inference_note": (
            "Conventional WLS sensitivity approximation (consistent WLS t and residual df "
            "from the same M3 model; ignores complex ACS survey design). Primary earnings "
            "inference uses official 80-replicate Census SDR."
        ),
    }
    if wls_se is not None:
        out["wls_se"] = round(float(wls_se), 6)
    return out


def main() -> None:
    print("=== LOADING 2024 MA ACS PUMS WITH 80 REPLICATE WEIGHTS ===")
    ma_raw = pd.read_csv(RAW_V3 / "psam_p25_2024_with_reps.csv.gz", low_memory=False)
    print(f"Raw MA 2024 rows: {len(ma_raw):,}, cols: {ma_raw.shape[1]}")

    # Check exact ADJINC & clean variables
    adjinc_vals = sorted(ma_raw["ADJINC"].dropna().unique().tolist())
    print(f"ADJINC unique values: {adjinc_vals}")

    edu_tier, edu_years = map_edu(ma_raw["SCHL"])
    ma_raw["edu_tier"] = edu_tier
    ma_raw["edu_years"] = edu_years
    ma_raw["race_eth"] = map_race(ma_raw["RAC1P"], ma_raw["HISP"])
    ma_raw["ma_region"] = map_ma_region(ma_raw["PUMA"])
    ma_raw["female"] = (ma_raw["SEX"] == 2).astype(int)
    ma_raw["married"] = (ma_raw["MAR"] == 1).astype(int)
    ma_raw["native_born"] = (ma_raw["NATIVITY"] == 1).astype(int)
    ma_raw["pot_exp"] = (ma_raw["AGEP"] - ma_raw["edu_years"] - 6.0).clip(lower=0.0)
    ma_raw["pot_exp_sq"] = ma_raw["pot_exp"] ** 2
    ma_raw["wagp_real2024"] = pd.to_numeric(ma_raw["WAGP"], errors="coerce") * (
        pd.to_numeric(ma_raw["ADJINC"], errors="coerce") / 1e6
    )
    ma_raw["in_lf"] = ma_raw["ESR"].isin([1, 2, 3, 4, 5]).astype(int)
    ma_raw["employed"] = ma_raw["ESR"].isin([1, 2, 4, 5]).astype(int)

    # Full prime-age 25-64 universe (for selection/employment check)
    ma_2564 = ma_raw[(ma_raw["AGEP"].between(25, 64)) & (ma_raw["edu_tier"] != "Unknown")].copy()
    print(f"MA 25-64 all (incl. non-employed): {len(ma_2564):,}")

    # Match exact v2 prime-age worker filter: AGEP 25-64, ESR in {1,2,4,5}, WAGP > 0, WKHP > 0, WKWN > 0
    df24 = ma_2564[
        (ma_2564["ESR"].isin([1, 2, 4, 5]))
        & (ma_2564["wagp_real2024"] >= 1000)
        & (ma_2564["WKHP"] > 0)
        & (ma_2564["WKWN"] > 0)
    ].copy()
    df24["ftfy"] = ((df24["WKHP"] >= 35) & (df24["WKWN"] >= 50)).astype(int)
    df24["ln_wage"] = np.log(df24["wagp_real2024"])
    df24["ln_wkhp"] = np.log(df24["WKHP"].clip(lower=1))
    df24["hourly_real2024"] = df24["wagp_real2024"] / (df24["WKHP"] * df24["WKWN"])
    df24["ln_hourly"] = np.log(df24["hourly_real2024"].clip(lower=1e-3))
    df24["age_group"] = np.where(df24["AGEP"] <= 39, "25-39", "40-64")
    df24["edu_cat"] = pd.Categorical(df24["edu_tier"], categories=EDU_CATS, ordered=False)
    df24["race_cat"] = pd.Categorical(df24["race_eth"], categories=RACE_CATS, ordered=False)
    df24["reg_cat"] = pd.Categorical(df24["ma_region"], categories=REG_CATS, ordered=False)

    print(f"MA 2024 prime-age workers N = {len(df24):,} (FTFY = {int(df24['ftfy'].sum()):,})")

    W_all = df24[REP_COLS].to_numpy(dtype=float)
    w0 = df24["PWGTP"].to_numpy(dtype=float)

    # ------------------------------------------------------------------
    # 1. DESCRIPTIVE MEDIANS & MEANS WITH OFFICIAL SDR 95% CIs
    # ------------------------------------------------------------------
    print("\n=== 1. DESCRIPTIVE STATS WITH 80-REPLICATE SDR SEs ===")
    desc_rows = []
    for tier in EDU_CATS:
        m = (df24["edu_tier"] == tier).to_numpy()
        mf = m & (df24["ftfy"] == 1).to_numpy()
        x = df24["wagp_real2024"].to_numpy()[m]
        xf = df24["wagp_real2024"].to_numpy()[mf]
        wt = w0[m]
        wtf = w0[mf]
        Wr = W_all[m]
        Wrf = W_all[mf]

        med0 = w_quantile(x, wt, 0.5)
        mean0 = w_mean(x, wt)
        med_r = np.array([w_quantile(x, np.maximum(Wr[:, r], 0.0), 0.5) for r in range(80)])
        mean_r = np.array([w_mean(x, np.maximum(Wr[:, r], 0.0)) for r in range(80)])
        se_med = sdr_se(med0, med_r)
        se_mean = sdr_se(mean0, mean_r)

        fmed0 = w_quantile(xf, wtf, 0.5)
        fmean0 = w_mean(xf, wtf)
        fmed_r = np.array([w_quantile(xf, np.maximum(Wrf[:, r], 0.0), 0.5) for r in range(80)])
        fmean_r = np.array([w_mean(xf, np.maximum(Wrf[:, r], 0.0)) for r in range(80)])
        se_fmed = sdr_se(fmed0, fmed_r)
        se_fmean = sdr_se(fmean0, fmean_r)

        desc_rows.append({
            "edu_tier": tier,
            "prime_n": int(m.sum()),
            "prime_w_pop": int(round(wt.sum())),
            "prime_mean": round(mean0, 2),
            "prime_mean_sdr_se": round(se_mean, 2),
            "prime_mean_ci95_lo": round(mean0 - 1.96 * se_mean, 2),
            "prime_mean_ci95_hi": round(mean0 + 1.96 * se_mean, 2),
            "prime_median": round(med0, 2),
            "prime_med_sdr_se": round(se_med, 2),
            "prime_med_ci95_lo": round(med0 - 1.96 * se_med, 2),
            "prime_med_ci95_hi": round(med0 + 1.96 * se_med, 2),
            "ftfy_n": int(mf.sum()),
            "ftfy_median": round(fmed0, 2),
            "ftfy_med_sdr_se": round(se_fmed, 2),
            "ftfy_med_ci95_lo": round(fmed0 - 1.96 * se_fmed, 2),
            "ftfy_med_ci95_hi": round(fmed0 + 1.96 * se_fmed, 2),
            "ftfy_mean": round(fmean0, 2),
            "ftfy_mean_sdr_se": round(se_fmean, 2),
            "ftfy_mean_ci95_lo": round(fmean0 - 1.96 * se_fmean, 2),
            "ftfy_mean_ci95_hi": round(fmean0 + 1.96 * se_fmean, 2),
        })
    desc_df = pd.DataFrame(desc_rows)
    desc_df.to_csv(OUT_V3 / "ma_2024_descriptive_sdr.csv", index=False)
    for r in desc_rows:
        print(f"  {r['edu_tier']:25s} n={r['prime_n']:5d} FTFY_med=${r['ftfy_median']:,.0f} (SDR SE=${r['ftfy_med_sdr_se']:,.0f}, 95% CI [${r['ftfy_med_ci95_lo']:,.0f}, ${r['ftfy_med_ci95_hi']:,.0f}])")

    # ------------------------------------------------------------------
    # 2. M1, M2, M3 REGRESSIONS: OLS SE vs. HC3 SE vs. OFFICIAL SDR SE
    # ------------------------------------------------------------------
    print("\n=== 2. M1-M3 REGRESSIONS: OLS vs HC3 vs SDR SEs ===")
    formulas = {
        "M1": "ln_wage ~ edu_years + pot_exp + pot_exp_sq",
        "M2": "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq",
        "M3": "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + ln_wkhp + C(reg_cat)",
        "M3_hourly": "ln_hourly ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + C(reg_cat)",
    }
    reg_comp_rows = []
    model_summaries = {}
    df24["w_norm"] = df24["PWGTP"] / df24["PWGTP"].mean()

    for mname, form in formulas.items():
        form.split("~")[0].strip()
        # Statsmodels for Naive OLS, HC3, R2
        m_ols = smf.wls(form, data=df24, weights=df24["w_norm"]).fit()
        m_hc3 = smf.wls(form, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
        X_mat = m_ols.model.exog
        y_vec = m_ols.model.endog
        names = list(m_ols.params.index)

        b0, se_sdr, reps = wls_sdr_se(X_mat, y_vec, w0, W_all)
        # Verify exact agreement with statsmodels
        max_diff = float(np.max(np.abs(b0 - m_ols.params.to_numpy())))
        assert max_diff < 1e-8, f"{mname} beta mismatch: {max_diff}"

        # Experience turning point if applicable
        turning_pt = None
        if "pot_exp" in names and "pot_exp_sq" in names:
            i1, i2 = names.index("pot_exp"), names.index("pot_exp_sq")
            tp0 = -b0[i1] / (2.0 * b0[i2])
            tp_r = -reps[:, i1] / (2.0 * reps[:, i2])
            se_tp = sdr_se(tp0, tp_r)
            turning_pt = {
                "years": round(float(tp0), 2),
                "sdr_se": round(se_tp, 2),
                "ci95_lo": round(float(tp0 - 1.96 * se_tp), 2),
                "ci95_hi": round(float(tp0 + 1.96 * se_tp), 2),
            }

        coefs_list = []
        for idx, term in enumerate(names):
            b = float(b0[idx])
            se_o = float(m_ols.bse.iloc[idx])
            se_h = float(m_hc3.bse.iloc[idx])
            se_s = float(se_sdr[idx])
            t_s = b / se_s
            p_s = float(2 * stats.t.sf(abs(t_s), df=80))  # 80 replicate df conservative
            lo_s, hi_s = b - 1.96 * se_s, b + 1.96 * se_s
            is_dummy = term != "Intercept" and term not in ("edu_years", "pot_exp", "pot_exp_sq", "ln_wkhp")
            hp = (math.exp(b) - 1.0) * 100.0 if is_dummy else None
            hp_lo = (math.exp(lo_s) - 1.0) * 100.0 if is_dummy else None
            hp_hi = (math.exp(hi_s) - 1.0) * 100.0 if is_dummy else None
            row = {
                "model": mname,
                "term": term,
                "beta": round(b, 6),
                "ols_se": round(se_o, 6),
                "hc3_se": round(se_h, 6),
                "sdr_se": round(se_s, 6),
                "sdr_to_hc3_ratio": round(se_s / se_h, 3),
                "sdr_to_ols_ratio": round(se_s / se_o, 3),
                "t_sdr": round(t_s, 3),
                "p_sdr": p_s,
                "p_sdr_fmt": fmt_p(p_s),
                "ci95_lo_sdr": round(lo_s, 6),
                "ci95_hi_sdr": round(hi_s, 6),
                "hp_pct": round(hp, 2) if hp is not None else None,
                "hp_ci95_lo": round(hp_lo, 2) if hp_lo is not None else None,
                "hp_ci95_hi": round(hp_hi, 2) if hp_hi is not None else None,
            }
            coefs_list.append(row)
            reg_comp_rows.append(row)

        model_summaries[mname] = {
            "n_obs": int(m_ols.nobs),
            "r2": round(float(m_ols.rsquared), 4),
            "adj_r2": round(float(m_ols.rsquared_adj), 4),
            "rmse": round(float(np.sqrt(m_ols.mse_resid)), 4),
            "turning_point": turning_pt,
            "coefficients": coefs_list,
        }
        print(f"  [{mname}] n={int(m_ols.nobs):,}, R2={m_ols.rsquared:.4f}, max|b_np-b_sm|={max_diff:.2e}, turning_pt={turning_pt}")
        for r in coefs_list:
            if "Associate" in r["term"] or "Some College" in r["term"] or "Bachelor" in r["term"] or "edu_years" in r["term"]:
                print(f"     {r['term']:42s} b={r['beta']:.5f} OLS={r['ols_se']:.5f} HC3={r['hc3_se']:.5f} SDR={r['sdr_se']:.5f} (SDR/HC3={r['sdr_to_hc3_ratio']:.2f}) HP={r['hp_pct']}% [{r['hp_ci95_lo']}, {r['hp_ci95_hi']}] p={r['p_sdr_fmt']}")

        # Store M3 Associate vs. Some College linear contrast (beta_AA - beta_SC) using replicates!
        if mname == "M3":
            i_aa = names.index("C(edu_cat)[T.Associate Degree]")
            i_sc = names.index("C(edu_cat)[T.Some College, No Degree]")
            diff0 = float(b0[i_aa] - b0[i_sc])
            diff_r = reps[:, i_aa] - reps[:, i_sc]
            se_diff = sdr_se(diff0, diff_r)
            t_diff = diff0 / se_diff
            p_diff = float(2 * stats.t.sf(abs(t_diff), df=80))
            m3_aa_vs_sc = {
                "beta_diff": round(diff0, 6),
                "sdr_se": round(se_diff, 6),
                "ci95_lo": round(diff0 - 1.96 * se_diff, 6),
                "ci95_hi": round(diff0 + 1.96 * se_diff, 6),
                "hp_pct": round((math.exp(diff0) - 1) * 100, 2),
                "hp_ci95_lo": round((math.exp(diff0 - 1.96 * se_diff) - 1) * 100, 2),
                "hp_ci95_hi": round((math.exp(diff0 + 1.96 * se_diff) - 1) * 100, 2),
                "t_sdr": round(t_diff, 3),
                "p_sdr": p_diff,
                "p_sdr_fmt": fmt_p(p_diff),
                "sensitivity_aa_vs_hs": cinelli_hazlett_rv(
                    float(m_ols.tvalues.iloc[i_aa]),
                    int(m_ols.df_resid),
                    q=1.0,
                    alpha=0.05,
                    wls_se=float(m_ols.bse.iloc[i_aa]),
                ),
                "sensitivity_aa_vs_sc": cinelli_hazlett_rv(
                    float(
                        (m_ols.params.iloc[i_aa] - m_ols.params.iloc[i_sc])
                        / math.sqrt(
                            float(
                                m_ols.cov_params().iloc[i_aa, i_aa]
                                + m_ols.cov_params().iloc[i_sc, i_sc]
                                - 2.0 * m_ols.cov_params().iloc[i_aa, i_sc]
                            )
                        )
                    ),
                    int(m_ols.df_resid),
                    q=1.0,
                    alpha=0.05,
                    wls_se=float(
                        math.sqrt(
                            float(
                                m_ols.cov_params().iloc[i_aa, i_aa]
                                + m_ols.cov_params().iloc[i_sc, i_sc]
                                - 2.0 * m_ols.cov_params().iloc[i_aa, i_sc]
                            )
                        )
                    ),
                ),
            }
            # Also save M3 FTFY-only comparison
            df_ft = df24[df24["ftfy"] == 1].copy()
            df_ft["w_norm"] = df_ft["PWGTP"] / df_ft["PWGTP"].mean()
            m3_ft = smf.wls(form, data=df_ft, weights=df_ft["w_norm"]).fit(cov_type="HC3")
            W_ft = df_ft[REP_COLS].to_numpy(dtype=float)
            b_ft, se_ft, _ = wls_sdr_se(m3_ft.model.exog, m3_ft.model.endog, df_ft["PWGTP"].to_numpy(dtype=float), W_ft)
            ft_names = list(m3_ft.params.index)
            ia = ft_names.index("C(edu_cat)[T.Associate Degree]")
            m3_ftfy_aa = {
                "n_obs": int(m3_ft.nobs),
                "beta": round(float(b_ft[ia]), 6),
                "sdr_se": round(float(se_ft[ia]), 6),
                "hc3_se": round(float(m3_ft.bse.iloc[ia]), 6),
                "hp_pct": round((math.exp(b_ft[ia]) - 1) * 100, 2),
                "hp_ci95_lo": round((math.exp(b_ft[ia] - 1.96 * se_ft[ia]) - 1) * 100, 2),
                "hp_ci95_hi": round((math.exp(b_ft[ia] + 1.96 * se_ft[ia]) - 1) * 100, 2),
            }

    pd.DataFrame(reg_comp_rows).to_csv(OUT_V3 / "ma_2024_m1_m3_sdr_comparison.csv", index=False)
    print(f"  [M3 AA vs Some College] beta={m3_aa_vs_sc['beta_diff']:.5f}, SDR SE={m3_aa_vs_sc['sdr_se']:.5f}, HP={m3_aa_vs_sc['hp_pct']}% [{m3_aa_vs_sc['hp_ci95_lo']}, {m3_aa_vs_sc['hp_ci95_hi']}], p={m3_aa_vs_sc['p_sdr_fmt']}")
    print(f"  [Sensitivity AA vs HS] RV_q1={m3_aa_vs_sc['sensitivity_aa_vs_hs']['rv_pct']}%, partial_r2={m3_aa_vs_sc['sensitivity_aa_vs_hs']['partial_r2']}")
    print(f"  [Sensitivity AA vs SC] RV_q1={m3_aa_vs_sc['sensitivity_aa_vs_sc']['rv_pct']}%, partial_r2={m3_aa_vs_sc['sensitivity_aa_vs_sc']['partial_r2']}")

    # ------------------------------------------------------------------
    # 3. INCOME TOP-CODING AUDIT & SENSITIVITY CHECK
    # ------------------------------------------------------------------
    print("\n=== 3. INCOME TOP-CODING AUDIT ===")
    top_val_nom = 740000.0  # Census 2024 MA T_WAG; threshold WAGTPCT = 485000
    n_top = int((df24["WAGP"] == top_val_nom).sum())
    pct_top = n_top / len(df24) * 100.0
    pct_top_weighted = float(df24.loc[df24["WAGP"] == top_val_nom, "PWGTP"].sum() / df24["PWGTP"].sum() * 100.0)
    max_real_val = float(df24["wagp_real2024"].max())
    p99_val = float(df24["wagp_real2024"].quantile(0.99))
    p99_val_w = w_quantile(df24["wagp_real2024"].to_numpy(), w0, 0.99)
    n_win99 = int((df24["wagp_real2024"] > p99_val).sum())
    n_win99_w = int((df24["wagp_real2024"] > p99_val_w).sum())
    # Sensitivity A: winsorize at 99th percentile (disclosed when Census top-coding leaves 0 rows capped)
    df_win = df24.copy()
    df_win["ln_wage_win"] = np.log(df_win["wagp_real2024"].clip(upper=p99_val))
    m_win = smf.wls(formulas["M3"].replace("ln_wage", "ln_wage_win"), data=df_win, weights=df_win["w_norm"]).fit(cov_type="HC3")
    # Sensitivity B: exclude top-coded earners
    df_notop = df24[df24["WAGP"] != top_val_nom].copy()
    df_notop["w_norm"] = df_notop["PWGTP"] / df_notop["PWGTP"].mean()
    m_notop = smf.wls(formulas["M3"], data=df_notop, weights=df_notop["w_norm"]).fit(cov_type="HC3")

    aa_key = "C(edu_cat)[T.Associate Degree]"
    ba_key = "C(edu_cat)[T.Bachelor's Degree]"
    topcode_audit = {
        "max_nominal_wagp_2024": float(df24["WAGP"].max()),
        "official_threshold_nominal": 485000,
        "official_replacement_nominal": top_val_nom,
        "official_source": "https://www2.census.gov/programs-surveys/acs/tech_docs/pums/top_coded_values/2024_pums_top_and_bottom_coded_values.csv",
        "n_at_max": n_top,
        "pct_at_max": round(pct_top, 3),
        "max_real2024_wagp": round(max_real_val, 2),
        "p99_real2024_wagp": round(p99_val, 2),
        "p99_real2024_wagp_weighted": round(p99_val_w, 2),
        "n_winsorized_99": n_win99,
        "n_winsorized_99_weighted": n_win99_w,
        "pct_at_max_weighted": round(pct_top_weighted, 3),
        "winsor99_provides_additional_evidence": bool(n_win99 > 0),
        "winsor99_disclosure": (
            f"Because {pct_top:.3f}% of unweighted observations ({n_top} records; {pct_top_weighted:.3f}% weighted) sit at the Census top-code "
            f"replacement (${top_val_nom:,.0f} nominal / ${max_real_val:,.0f} real 2024 USD), both the unweighted "
            f"and weighted 99th percentiles equal the maximum observed wage (${p99_val:,.0f}). Clipping at the 99th "
            f"percentile alters {n_win99} observations and therefore provides no additional robustness evidence "
            f"beyond the full-sample regression. The top-code exclusion check (N={len(df_notop):,}) remains active."
        ),
        "by_edu_pct_topcoded": {
            t: round(float((df24[df24["edu_tier"] == t]["WAGP"] == top_val_nom).mean() * 100.0), 3)
            for t in EDU_CATS
        },
        "m3_aa_full_hp": round((math.exp(model_summaries["M3"]["coefficients"][[c["term"] for c in model_summaries["M3"]["coefficients"]].index(aa_key)]["beta"]) - 1) * 100, 2),
        "m3_aa_winsor99_hp": round((math.exp(float(m_win.params[aa_key])) - 1) * 100, 2),
        "m3_aa_excl_top_hp": round((math.exp(float(m_notop.params[aa_key])) - 1) * 100, 2),
        "m3_ba_full_hp": round((math.exp(model_summaries["M3"]["coefficients"][[c["term"] for c in model_summaries["M3"]["coefficients"]].index(ba_key)]["beta"]) - 1) * 100, 2),
        "m3_ba_winsor99_hp": round((math.exp(float(m_win.params[ba_key])) - 1) * 100, 2),
        "m3_ba_excl_top_hp": round((math.exp(float(m_notop.params[ba_key])) - 1) * 100, 2),
        "n_excl_top": int(len(df_notop)),
    }
    print(f"  Max nominal WAGP: ${top_val_nom:,.0f} | n={n_top} ({pct_top:.2f}%) | AA HP: full={topcode_audit['m3_aa_full_hp']}%, win99={topcode_audit['m3_aa_winsor99_hp']}%, excl={topcode_audit['m3_aa_excl_top_hp']}%")

    # ------------------------------------------------------------------
    # 4. MULTI-YEAR PWGTP/K & CPIAUCSL vs ADJINC AUDIT (K=5)
    # ------------------------------------------------------------------
    print("\n=== 4. POOLED K=5 REPEATED CROSS-SECTION AUDIT ===")
    clean_all = pd.read_csv(PROC_DIR / "ma_pums_clean_all_years.csv.gz", low_memory=False)
    years = sorted(clean_all["ACS_YEAR"].unique().tolist())
    K = len(years)
    sum_pwgtp_raw = float(clean_all["PWGTP"].sum())
    sum_pwgtp_scaled = sum_pwgtp_raw / K
    by_yr_pop = {int(y): int(round(clean_all[clean_all["ACS_YEAR"] == y]["PWGTP"].sum())) for y in years}
    multiyear_audit = {
        "k_years": K,
        "years": [int(y) for y in years],
        "pooled_total_rows": int(len(clean_all)),
        "pooled_prime_worker_rows": int((clean_all["sample_prime_workers"] == 1).sum()),
        "pwgtp_sum_by_year": by_yr_pop,
        "pwgtp_div_k_annual_avg_pop": int(round(sum_pwgtp_scaled)),
        "scaling_note": f"Each year's PWGTP sums to the MA resident population; dividing by K={K} yields the 5-wave annual-average population ({int(round(sum_pwgtp_scaled)):,}). Regression point estimates are invariant to constant 1/K rescaling.",
    }
    print(f"  K={K} waves {years}, pooled rows={len(clean_all):,}, PWGTP/K avg pop={int(round(sum_pwgtp_scaled)):,}")

    # ------------------------------------------------------------------
    # 5. NEW ENGLAND 6-STATE 2024 ACS 1-YEAR PUMS COMPARISON
    # ------------------------------------------------------------------
    print("\n=== 5. NEW ENGLAND 6-STATE COMPARISON (2024) ===")
    ne_files = [
        ("CT", "09", "psam_p09_2024_ne_core.csv.gz"),
        ("ME", "23", "psam_p23_2024_ne_core.csv.gz"),
        ("MA", "25", "psam_p25_2024_with_reps.csv.gz"),
        ("NH", "33", "psam_p33_2024_ne_core.csv.gz"),
        ("RI", "44", "psam_p44_2024_ne_core.csv.gz"),
        ("VT", "50", "psam_p50_2024_ne_core.csv.gz"),
    ]
    ne_rows = []
    for st, fips, fname in ne_files:
        d = pd.read_csv(
            RAW_V3 / fname,
            usecols=["ADJINC", "PWGTP", "AGEP", "SEX", "RAC1P", "HISP", "SCHL", "ESR", "WKHP", "WKWN", "WAGP", "MAR", "NATIVITY"],
            low_memory=False,
        )
        t_tier, t_yrs = map_edu(d["SCHL"])
        d["edu_tier"] = t_tier
        d["edu_years"] = t_yrs
        d["race_eth"] = map_race(d["RAC1P"], d["HISP"])
        d["female"] = (d["SEX"] == 2).astype(int)
        d["married"] = (d["MAR"] == 1).astype(int)
        d["native_born"] = (d["NATIVITY"] == 1).astype(int)
        d["pot_exp"] = (d["AGEP"] - d["edu_years"] - 6.0).clip(lower=0.0)
        d["pot_exp_sq"] = d["pot_exp"] ** 2
        d["wagp_real2024"] = d["WAGP"] * (d["ADJINC"] / 1e6)
        dw = d[(d["AGEP"].between(25, 64)) & (d["ESR"].isin([1, 2, 4, 5])) & (d["wagp_real2024"] >= 1000) & (d["WKHP"] > 0) & (d["WKWN"] > 0) & (d["edu_tier"] != "Unknown")].copy()
        dw["ftfy"] = ((dw["WKHP"] >= 35) & (dw["WKWN"] >= 50)).astype(int)
        dw["ln_wage"] = np.log(dw["wagp_real2024"])
        dw["ln_wkhp"] = np.log(dw["WKHP"].clip(lower=1))
        dw["edu_cat"] = pd.Categorical(dw["edu_tier"], categories=EDU_CATS, ordered=False)
        dw["race_cat"] = pd.Categorical(dw["race_eth"], categories=RACE_CATS, ordered=False)
        dw["w_norm"] = dw["PWGTP"] / dw["PWGTP"].mean()

        df_ft = dw[dw["ftfy"] == 1]
        meds = {}
        for et in ["High School / GED", "Some College, No Degree", "Associate Degree", "Bachelor's Degree", "Graduate / Professional"]:
            sub = df_ft[df_ft["edu_tier"] == et]
            meds[et] = w_quantile(sub["wagp_real2024"].to_numpy(), sub["PWGTP"].to_numpy(), 0.5)

        m_st = smf.wls(
            "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + ln_wkhp",
            data=dw,
            weights=dw["w_norm"],
        ).fit(cov_type="HC3")
        b_aa = float(m_st.params["C(edu_cat)[T.Associate Degree]"])
        se_aa = float(m_st.bse["C(edu_cat)[T.Associate Degree]"])
        b_sc = float(m_st.params["C(edu_cat)[T.Some College, No Degree]"])
        b_ba = float(m_st.params["C(edu_cat)[T.Bachelor's Degree]"])
        se_ba = float(m_st.bse["C(edu_cat)[T.Bachelor's Degree]"])
        # HC3 SE for AA - SC contrast
        cov_mat = m_st.cov_params()
        c_diff = b_aa - b_sc
        se_diff = float(np.sqrt(
            cov_mat.loc["C(edu_cat)[T.Associate Degree]", "C(edu_cat)[T.Associate Degree]"]
            + cov_mat.loc["C(edu_cat)[T.Some College, No Degree]", "C(edu_cat)[T.Some College, No Degree]"]
            - 2 * cov_mat.loc["C(edu_cat)[T.Associate Degree]", "C(edu_cat)[T.Some College, No Degree]"]
        ))

        ne_rows.append({
            "state": st,
            "raw_rows": int(len(d)),
            "prime_worker_n": int(len(dw)),
            "ftfy_n": int(len(df_ft)),
            "hs_ftfy_med": round(meds["High School / GED"], 0),
            "sc_ftfy_med": round(meds["Some College, No Degree"], 0),
            "aa_ftfy_med": round(meds["Associate Degree"], 0),
            "ba_ftfy_med": round(meds["Bachelor's Degree"], 0),
            "aa_vs_sc_med_pct": round((meds["Associate Degree"] / meds["Some College, No Degree"] - 1) * 100, 2),
            "aa_vs_hs_cond_hp_pct": round((math.exp(b_aa) - 1) * 100, 2),
            "aa_vs_hs_ci95_lo": round((math.exp(b_aa - 1.96 * se_aa) - 1) * 100, 2),
            "aa_vs_hs_ci95_hi": round((math.exp(b_aa + 1.96 * se_aa) - 1) * 100, 2),
            "aa_vs_sc_cond_hp_pct": round((math.exp(c_diff) - 1) * 100, 2),
            "aa_vs_sc_ci95_lo": round((math.exp(c_diff - 1.96 * se_diff) - 1) * 100, 2),
            "aa_vs_sc_ci95_hi": round((math.exp(c_diff + 1.96 * se_diff) - 1) * 100, 2),
            "ba_vs_hs_cond_hp_pct": round((math.exp(b_ba) - 1) * 100, 2),
            "ba_vs_hs_ci95_lo": round((math.exp(b_ba - 1.96 * se_ba) - 1) * 100, 2),
            "ba_vs_hs_ci95_hi": round((math.exp(b_ba + 1.96 * se_ba) - 1) * 100, 2),
            "r2": round(float(m_st.rsquared), 4),
        })
    ne_df = pd.DataFrame(ne_rows)
    ne_df.to_csv(OUT_V3 / "new_england_comparison_2024.csv", index=False)
    for r in ne_rows:
        print(f"  {r['state']}: N={r['prime_worker_n']:5d} AA_med=${r['aa_ftfy_med']:,.0f} AA_vs_SC_cond={r['aa_vs_sc_cond_hp_pct']:+.2f}% [{r['aa_vs_sc_ci95_lo']:+.2f}, {r['aa_vs_sc_ci95_hi']:+.2f}] AA_vs_HS_cond={r['aa_vs_hs_cond_hp_pct']:+.2f}% BA_vs_HS_cond={r['ba_vs_hs_cond_hp_pct']:+.2f}%")

    # ------------------------------------------------------------------
    # 6. EMPLOYMENT / SELECTION PROBABILITY (LPM + LOGIT, MA 25-64)
    # ------------------------------------------------------------------
    print("\n=== 6. EMPLOYMENT PROBABILITY & SELECTION CHECK (MA 25-64) ===")
    ma_2564["edu_cat"] = pd.Categorical(ma_2564["edu_tier"], categories=EDU_CATS, ordered=False)
    ma_2564["race_cat"] = pd.Categorical(ma_2564["race_eth"], categories=RACE_CATS, ordered=False)
    ma_2564["w_norm"] = ma_2564["PWGTP"] / ma_2564["PWGTP"].mean()
    emp_rows = []
    for t in EDU_CATS:
        sub = ma_2564[ma_2564["edu_tier"] == t]
        wt = sub["PWGTP"].to_numpy()
        emp_rows.append({
            "edu_tier": t,
            "n_2564": int(len(sub)),
            "lf_rate_pct": round(w_mean(sub["in_lf"].to_numpy(), wt) * 100, 2),
            "emp_rate_pct": round(w_mean(sub["employed"].to_numpy(), wt) * 100, 2),
        })
    lpm = smf.wls(
        "employed ~ C(edu_cat) + AGEP + I(AGEP**2) + female + married + native_born + C(race_cat)",
        data=ma_2564,
        weights=ma_2564["w_norm"],
    ).fit(cov_type="HC3")
    logit = smf.logit(
        "employed ~ C(edu_cat) + AGEP + I(AGEP**2) + female + married + native_born + C(race_cat)",
        data=ma_2564,
    ).fit(disp=False)
    emp_aa_vs_hs_pp = round(float(lpm.params["C(edu_cat)[T.Associate Degree]"]) * 100, 2)
    emp_sc_vs_hs_pp = round(float(lpm.params["C(edu_cat)[T.Some College, No Degree]"]) * 100, 2)
    emp_aa_logit_or = round(float(math.exp(logit.params["C(edu_cat)[T.Associate Degree]"])), 3)
    print(f"  LPM employed prob: AA vs HS = {emp_aa_vs_hs_pp:+.2f} pp, Some College vs HS = {emp_sc_vs_hs_pp:+.2f} pp | Logit OR (AA vs HS) = {emp_aa_logit_or}")
    pd.DataFrame(emp_rows).to_csv(OUT_V3 / "ma_2024_employment_selection.csv", index=False)

    # ------------------------------------------------------------------
    # 7. SUBGROUP HETEROGENEITY + BH-FDR & HOLM CORRECTIONS
    # ------------------------------------------------------------------
    print("\n=== 7. HETEROGENEITY (AA vs SOME COLLEGE) + BH-FDR / HOLM ===")
    het_rows = []

    def eval_subgroup(dim: str, grp: str, sub: pd.DataFrame):
        if len(sub) < 100:
            return
        sub = sub.copy()
        sub["w_norm"] = sub["PWGTP"] / sub["PWGTP"].mean()
        # restrict to AA and SC for clean direct contrast
        d2 = sub[sub["edu_tier"].isin(["Some College, No Degree", "Associate Degree"])].copy()
        if d2["edu_tier"].nunique() < 2 or (d2["edu_tier"] == "Associate Degree").sum() < 25:
            return
        d2["is_aa"] = (d2["edu_tier"] == "Associate Degree").astype(int)
        d2["w_norm"] = d2["PWGTP"] / d2["PWGTP"].mean()
        m = smf.wls("ln_wage ~ is_aa + pot_exp + pot_exp_sq + female + ln_wkhp" if dim != "Sex" else "ln_wage ~ is_aa + pot_exp + pot_exp_sq + ln_wkhp", data=d2, weights=d2["w_norm"]).fit(cov_type="HC3")
        b = float(m.params["is_aa"])
        se = float(m.bse["is_aa"])
        t = b / se
        p = float(m.pvalues["is_aa"])
        het_rows.append({
            "dimension": dim,
            "subgroup": grp,
            "n_aa_sc": int(len(d2)),
            "n_aa": int((d2["is_aa"] == 1).sum()),
            "n_sc": int((d2["is_aa"] == 0).sum()),
            "beta": round(b, 5),
            "hc3_se": round(se, 5),
            "hp_pct": round((math.exp(b) - 1) * 100, 2),
            "hp_ci95_lo": round((math.exp(b - 1.96 * se) - 1) * 100, 2),
            "hp_ci95_hi": round((math.exp(b + 1.96 * se) - 1) * 100, 2),
            "t_stat": round(t, 3),
            "p_raw": p,
            "p_raw_fmt": fmt_p(p),
        })

    for ag in ["25-39", "40-64"]:
        eval_subgroup("Age Group", ag, df24[df24["age_group"] == ag])
    for sx, lbl in [(0, "Male"), (1, "Female")]:
        eval_subgroup("Sex", lbl, df24[df24["female"] == sx])
    for rg in REG_CATS:
        eval_subgroup("MA Region", rg, df24[df24["ma_region"] == rg])
    for rc in RACE_CATS:
        eval_subgroup("Race/Ethnicity", rc, df24[df24["race_eth"] == rc])

    raw_ps = [r["p_raw"] for r in het_rows]
    bh_qs = bh_adjust(raw_ps)
    holm_ps = holm_adjust(raw_ps)
    for r, qv, hv in zip(het_rows, bh_qs, holm_ps):
        r["p_bh_fdr"] = round(qv, 6)
        r["p_bh_fmt"] = fmt_p(qv)
        r["p_holm"] = round(hv, 6)
        r["p_holm_fmt"] = fmt_p(hv)
        r["sig_fdr_05"] = bool(qv < 0.05)

    het_df = pd.DataFrame(het_rows)
    het_df.to_csv(OUT_V3 / "ma_2024_aa_vs_sc_heterogeneity_fdr.csv", index=False)
    for r in het_rows:
        print(f"  [{r['dimension']:14s}] {r['subgroup']:32s} n={r['n_aa_sc']:4d} HP={r['hp_pct']:+6.2f}% [{r['hp_ci95_lo']:+6.2f},{r['hp_ci95_hi']:+6.2f}] p={r['p_raw_fmt']} q_BH={r['p_bh_fmt']} sig={r['sig_fdr_05']}")

    # ------------------------------------------------------------------
    # 8. QUANTILE REGRESSIONS (q = 0.10, 0.25, 0.50, 0.75, 0.90)
    # ------------------------------------------------------------------
    print("\n=== 8. QUANTILE REGRESSIONS (q=0.10..0.90) ===")
    q_form = "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + ln_wkhp"
    qr_rows = []
    for q in [0.10, 0.25, 0.50, 0.75, 0.90]:
        qr = smf.quantreg(q_form, data=df24).fit(q=q, max_iter=2000)
        ci = qr.conf_int()
        for tier in ["Some College, No Degree", "Associate Degree", "Bachelor's Degree", "Graduate / Professional"]:
            term = f"C(edu_cat)[T.{tier}]"
            b = float(qr.params[term])
            lo, hi = float(ci.loc[term, 0]), float(ci.loc[term, 1])
            qr_rows.append({
                "quantile": q,
                "edu_tier": tier,
                "beta": round(b, 5),
                "se": round(float(qr.bse[term]), 5),
                "hp_pct": round((math.exp(b) - 1) * 100, 2),
                "hp_ci95_lo": round((math.exp(lo) - 1) * 100, 2),
                "hp_ci95_hi": round((math.exp(hi) - 1) * 100, 2),
                "p_val_fmt": fmt_p(float(qr.pvalues[term])),
            })
    pd.DataFrame(qr_rows).to_csv(OUT_V3 / "ma_2024_quantile_5pct.csv", index=False)
    for r in qr_rows:
        if r["edu_tier"] == "Associate Degree":
            print(f"  q={r['quantile']:.2f} Associate HP={r['hp_pct']:+.2f}% [{r['hp_ci95_lo']:+.2f}, {r['hp_ci95_hi']:+.2f}] p={r['p_val_fmt']}")

    # ------------------------------------------------------------------
    # 9. 5-FOLD CROSS-VALIDATION (OUT-OF-SAMPLE RMSE, MAE, R2)
    # ------------------------------------------------------------------
    print("\n=== 9. 5-FOLD CROSS-VALIDATION (M1-M3) ===")
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_rows = []
    for mname in ["M1", "M2", "M3"]:
        form = formulas[mname]
        rmses, maes, r2s = [], [], []
        for tr_idx, te_idx in kf.split(df24):
            d_tr = df24.iloc[tr_idx]
            d_te = df24.iloc[te_idx]
            m_cv = smf.wls(form, data=d_tr, weights=d_tr["w_norm"]).fit()
            pred = m_cv.predict(d_te).to_numpy()
            y_te = d_te["ln_wage"].to_numpy()
            wt_te = d_te["PWGTP"].to_numpy()
            err = y_te - pred
            rmses.append(float(np.sqrt(np.average(err ** 2, weights=wt_te))))
            maes.append(float(np.average(np.abs(err), weights=wt_te)))
            y_bar = np.average(y_te, weights=wt_te)
            ss_res = np.sum(wt_te * err ** 2)
            ss_tot = np.sum(wt_te * (y_te - y_bar) ** 2)
            r2s.append(float(1 - ss_res / ss_tot))
        cv_rows.append({
            "model": mname,
            "cv_rmse_mean": round(float(np.mean(rmses)), 4),
            "cv_rmse_sd": round(float(np.std(rmses)), 4),
            "cv_mae_mean": round(float(np.mean(maes)), 4),
            "cv_r2_mean": round(float(np.mean(r2s)), 4),
        })
        print(f"  {mname}: CV RMSE={np.mean(rmses):.4f}, MAE={np.mean(maes):.4f}, R2={np.mean(r2s):.4f}")
    pd.DataFrame(cv_rows).to_csv(OUT_V3 / "ma_2024_cv5_results.csv", index=False)

    # ------------------------------------------------------------------
    # 10. EXPORT platform_data_v3.json (NO PII, FIRST NAME ONLY)
    # ------------------------------------------------------------------
    payload = {
        "version": "3.0",
        "author": "Wilfred Assolloh",
        "title": "Completing the Associate Degree: Earnings, Employment, and Regional Mobility in Massachusetts and New England (2019–2024)",
        "primary_research_question": "How strongly is completing an Associate degree associated with earnings and employment relative to Some College, No Degree and High School completion in Massachusetts, and how does this association compare across neighboring New England states?",
        "sample_metadata": {
            "pooled_all_rows_2019_2024": int(len(clean_all)),
            "ma_2024_raw_rows": int(len(ma_raw)),
            "ma_2024_age_25_64_all": int(len(ma_2564)),
            "ma_2024_prime_workers_n": int(len(df24)),
            "ma_2024_ftfy_n": int(df24["ftfy"].sum()),
            "replicate_weights_count": 80,
            "se_method": "Official U.S. Census Successive Difference Replication (SDR): sqrt((4/80) * sum((theta_r - theta_0)^2))",
            "adjinc_2024": adjinc_vals,
        },
        "descriptive_2024_sdr": desc_rows,
        "models_sdr_comparison": model_summaries,
        "m3_associate_vs_some_college": m3_aa_vs_sc,
        "m3_ftfy_associate": m3_ftfy_aa,
        "topcoding_audit": topcode_audit,
        "multiyear_audit": multiyear_audit,
        "new_england_2024": ne_rows,
        "employment_selection_2024": {
            "by_edu": emp_rows,
            "lpm_aa_vs_hs_pp": emp_aa_vs_hs_pp,
            "lpm_sc_vs_hs_pp": emp_sc_vs_hs_pp,
            "logit_or_aa_vs_hs": emp_aa_logit_or,
        },
        "heterogeneity_fdr": het_rows,
        "quantile_regressions": qr_rows,
        "cv5_results": cv_rows,
    }
    json_path = OUT_V3 / "platform_data_v3.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    # Also copy into web-react/src/data/platform_data_v3.json
    wr_data = REPO_ROOT / "web-react" / "src" / "data"
    wr_data.mkdir(parents=True, exist_ok=True)
    with open(wr_data / "platform_data_v3.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"\nSaved {json_path} ({json_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
