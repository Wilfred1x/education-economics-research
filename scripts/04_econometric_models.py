"""
04_econometric_models.py
Estimates six formal econometric specifications plus Quantile Regressions (q25, q50, q75)
using authentic 2019-2024 Massachusetts ACS 1-Year PUMS microdata.
Outputs:
  - data/processed/econometric_models_results.json
  - data/processed/econometric_model_comparison.csv
  - data/processed/quantile_regression_results.csv
  - data/processed/diagnostics_payload.json
  - data/processed/robustness_checks.csv
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor

REPO_ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = REPO_ROOT / "data" / "processed"


def extract_model_summary(name: str, label: str, formula: str, res, weighted: bool = True) -> dict:
    coefs = []
    conf = res.conf_int()
    for term in res.params.index:
        b = float(res.params[term])
        se = float(res.bse[term])
        t_val = float(res.tvalues[term])
        p_val = float(res.pvalues[term])
        lo, hi = float(conf.loc[term, 0]), float(conf.loc[term, 1])
        coefs.append(
            {
                "term": term,
                "coef": round(b, 5),
                "se": round(se, 5),
                "t": round(t_val, 3),
                "p": float(f"{p_val:.4e}"),
                "ci95_low": round(lo, 5),
                "ci95_high": round(hi, 5),
                "pct_effect_exact": round((np.exp(b) - 1) * 100, 2) if abs(b) < 2.5 and term != "Intercept" else None,
            }
        )
    return {
        "id": name,
        "label": label,
        "formula": formula,
        "weighted": weighted,
        "cov_type": str(res.cov_type),
        "n_obs": int(res.nobs),
        "r2": round(float(res.rsquared), 4),
        "adj_r2": round(float(res.rsquared_adj), 4),
        "aic": round(float(res.aic), 1),
        "bic": round(float(res.bic), 1),
        "rmse": round(float(np.sqrt(res.mse_resid)), 4),
        "f_stat": round(float(res.fvalue), 2) if res.fvalue is not None and np.isfinite(res.fvalue) else None,
        "f_pvalue": float(f"{res.f_pvalue:.4e}") if res.f_pvalue is not None and np.isfinite(res.f_pvalue) else None,
        "coefficients": coefs,
    }


def main() -> None:
    df = pd.read_csv(PROC_DIR / "ma_pums_clean_all_years.csv.gz", low_memory=False)
    df_p = df[df["sample_prime_workers"] == 1].copy()
    df_p["ln_wage"] = np.log(df_p["wagp_real2024"])
    df_p["pot_exp_sq"] = df_p["pot_exp"] ** 2
    df_p["ln_wkhp"] = np.log(df_p["WKHP"].clip(lower=1))
    df_p["ln_hourly"] = np.log(df_p["hourly_wage_real2024"].clip(lower=1))

    # Clean reference categories
    edu_cats = [
        "High School / GED",
        "Less than High School",
        "Some College, No Degree",
        "Associate Degree",
        "Bachelor's Degree",
        "Graduate / Professional",
    ]
    df_p["edu_cat"] = pd.Categorical(df_p["edu_tier"], categories=edu_cats, ordered=False)

    race_cats = [
        "White (Non-Hispanic)",
        "Black (Non-Hispanic)",
        "Hispanic / Latino",
        "Asian (Non-Hispanic)",
        "Other / Multiracial (NH)",
    ]
    df_p["race_cat"] = pd.Categorical(df_p["race_eth"], categories=race_cats, ordered=False)

    reg_cats = [
        "Suffolk / Boston Metro",
        "Middlesex / MetroWest",
        "Essex / North Shore",
        "Norfolk & Plymouth / South Shore",
        "Bristol & Cape/Islands",
        "Central & Western MA",
    ]
    df24 = df_p[df_p["ACS_YEAR"] == 2024].copy()
    df24["reg_cat"] = pd.Categorical(df24["ma_region"], categories=reg_cats, ordered=False)
    # Normalize weights to mean 1 so WLS AIC/BIC remain comparable in scale
    df24["w_norm"] = df24["PWGTP"] / df24["PWGTP"].mean()
    df_p["w_norm"] = df_p["PWGTP"] / df_p["PWGTP"].mean()

    models_out = []

    # Model 1: Baseline Mincer (Linear Education Years)
    f1 = "ln_wage ~ edu_years + pot_exp + pot_exp_sq"
    m1 = smf.wls(f1, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    models_out.append(extract_model_summary("M1", "Baseline Mincer (Linear Schooling)", f1, m1))

    # Model 2: Categorical Education (Credential Indicators)
    f2 = "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq"
    m2 = smf.wls(f2, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    models_out.append(extract_model_summary("M2", "Categorical Education (Credential Indicators)", f2, m2))

    # Model 3: Extended Demographics + Hours + Region
    f3 = "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + ln_wkhp + C(reg_cat)"
    m3 = smf.wls(f3, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    models_out.append(extract_model_summary("M3", "Extended Demographics & Region", f3, m3))

    # Model 4: Full Structural (+ Occupation & Industry Fixed Effects)
    f4 = (
        "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + "
        "C(race_cat) + ln_wkhp + C(reg_cat) + C(occ_major) + C(industry_major)"
    )
    m4 = smf.wls(f4, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    models_out.append(extract_model_summary("M4", "Full Controls (+ Occ & Industry FE)", f4, m4))

    # Model 5: Interaction Model (Education x Female, Education x Experience)
    f5 = (
        "ln_wage ~ C(edu_cat) * female + C(edu_cat) * pot_exp + pot_exp_sq + married + "
        "native_born + C(race_cat) + ln_wkhp + C(reg_cat)"
    )
    m5 = smf.wls(f5, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    models_out.append(extract_model_summary("M5", "Interactions (Edu × Sex & Edu × Exp)", f5, m5))

    # Model 6: Pooled 2019-2024 Panel with Year Fixed Effects
    f6 = (
        "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + "
        "C(race_cat) + ln_wkhp + C(ACS_YEAR)"
    )
    m6 = smf.wls(f6, data=df_p, weights=df_p["w_norm"]).fit(cov_type="HC3")
    models_out.append(extract_model_summary("M6", "Pooled 2019–2024 Panel (+ Year FE)", f6, m6))

    # Save full JSON + comparison table
    (PROC_DIR / "econometric_models_results.json").write_text(
        json.dumps({"models": models_out}, indent=2), encoding="utf-8"
    )
    comp_rows = [
        {
            "id": m["id"],
            "label": m["label"],
            "n_obs": m["n_obs"],
            "r2": m["r2"],
            "adj_r2": m["adj_r2"],
            "aic": m["aic"],
            "bic": m["bic"],
            "rmse": m["rmse"],
            "f_stat": m["f_stat"],
        }
        for m in models_out
    ]
    pd.DataFrame(comp_rows).to_csv(PROC_DIR / "econometric_model_comparison.csv", index=False)

    # Quantile Regressions (unweighted 2024 prime-age sample; statsmodels QuantReg does not accept analytic weights)
    q_formula = "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + ln_wkhp"
    qr_rows = []
    for q in [0.25, 0.50, 0.75]:
        qr = smf.quantreg(q_formula, data=df24).fit(q=q, max_iter=2000)
        ci = qr.conf_int()
        for term in qr.params.index:
            b = float(qr.params[term])
            qr_rows.append(
                {
                    "quantile": q,
                    "term": term,
                    "coef": round(b, 5),
                    "se": round(float(qr.bse[term]), 5),
                    "p": float(f"{float(qr.pvalues[term]):.4e}"),
                    "ci95_low": round(float(ci.loc[term, 0]), 5),
                    "ci95_high": round(float(ci.loc[term, 1]), 5),
                    "pct_effect_exact": round((np.exp(b) - 1) * 100, 2) if abs(b) < 2.5 and term != "Intercept" else None,
                }
            )
    pd.DataFrame(qr_rows).to_csv(PROC_DIR / "quantile_regression_results.csv", index=False)

    # Diagnostics on unweighted OLS equivalent of Model 3 (standard Breusch-Pagan & VIF)
    m3_ols = smf.ols(f3, data=df24).fit()
    resid = m3_ols.resid.to_numpy()
    fitted = m3_ols.fittedvalues.to_numpy()
    exog = m3_ols.model.exog
    exog_names = list(m3_ols.model.exog_names)

    bp_lm, bp_lm_p, bp_f, bp_f_p = het_breuschpagan(resid, exog)
    jb_stat, jb_p = stats.jarque_bera(resid)

    vif_rows = []
    # Report VIF for core non-constant predictors (excluding pot_exp/pot_exp_sq structural collinearity flagged explicitly)
    for i, col_name in enumerate(exog_names):
        if col_name == "Intercept":
            continue
        vif_val = float(variance_inflation_factor(exog, i))
        vif_rows.append({"term": col_name, "vif": round(vif_val, 2)})

    # Downsampled residuals-vs-fitted (180 random points seeded reproducibly) & 24-bin residual histogram for UI plots
    rng = np.random.default_rng(42)
    sample_idx = rng.choice(len(resid), size=min(220, len(resid)), replace=False)
    scatter_pts = [
        {"fitted": round(float(fitted[i]), 3), "resid": round(float(resid[i]), 3)}
        for i in sample_idx
    ]
    hist_counts, hist_edges = np.histogram(np.clip(resid, -3.0, 3.0), bins=24)
    hist_bins = [
        {"bin_mid": round(float((hist_edges[i] + hist_edges[i + 1]) / 2), 2), "count": int(hist_counts[i])}
        for i in range(len(hist_counts))
    ]
    # Normal QQ sample (40 quantiles)
    qs = np.linspace(0.01, 0.99, 40)
    theo_q = stats.norm.ppf(qs, loc=resid.mean(), scale=resid.std())
    emp_q = np.quantile(resid, qs)
    qq_pts = [{"theoretical": round(float(t), 3), "empirical": round(float(e), 3)} for t, e in zip(theo_q, emp_q)]

    diagnostics = {
        "base_model": "M3 (Unweighted OLS diagnostic equivalent of Extended Demographics & Region, 2024)",
        "n_obs": int(len(resid)),
        "resid_mean": round(float(resid.mean()), 5),
        "resid_sd": round(float(resid.std()), 4),
        "breusch_pagan_lm": round(float(bp_lm), 2),
        "breusch_pagan_p": float(f"{bp_lm_p:.4e}"),
        "breusch_pagan_f": round(float(bp_f), 2),
        "breusch_pagan_f_p": float(f"{bp_f_p:.4e}"),
        "jarque_bera_stat": round(float(jb_stat), 2),
        "jarque_bera_p": float(f"{jb_p:.4e}"),
        "vif_table": vif_rows,
        "scatter_sample": scatter_pts,
        "resid_histogram": hist_bins,
        "qq_sample": qq_pts,
    }
    (PROC_DIR / "diagnostics_payload.json").write_text(json.dumps(diagnostics, indent=2), encoding="utf-8")

    # Robustness Checks (comparing Associate & Bachelor's coefficients across specifications)
    # Trim 0.5th/99.5th percentiles on the final 2024 regression sample, not precomputed flags
    # from a broader wage-earner universe.
    trim_p005 = float(df24["wagp_real2024"].quantile(0.005))
    trim_p995 = float(df24["wagp_real2024"].quantile(0.995))
    df24_trimmed = df24[
        (df24["wagp_real2024"] >= trim_p005) & (df24["wagp_real2024"] <= trim_p995)
    ].copy()
    rob_specs = [
        ("Main M3 (WLS, Prime-Age 25-64)", df24, True, "ln_wage", f3),
        ("Unweighted OLS (Prime-Age 25-64)", df24, False, "ln_wage", f3),
        ("FTFY Only (WKHP>=35, WKWN>=50)", df24[df24["ftfy"] == 1].copy(), True, "ln_wage", f3),
        (
            "Trimmed Outliers (0.5%-99.5%)",
            df24_trimmed,
            True,
            "ln_wage",
            f3,
        ),
        (
            "Hourly Wage DV (ln hourly wage)",
            df24[df24["hourly_wage_real2024"].notna() & (df24["hourly_wage_real2024"] >= 5)].copy(),
            True,
            "ln_hourly",
            f3.replace("ln_wage ~", "ln_hourly ~").replace(" + ln_wkhp", ""),
        ),
    ]
    rob_rows = []
    for lbl, sub_df, is_w, dv, form in rob_specs:
        sub_df = sub_df.copy()
        if is_w:
            sub_df["w_norm"] = sub_df["PWGTP"] / sub_df["PWGTP"].mean()
            res = smf.wls(form, data=sub_df, weights=sub_df["w_norm"]).fit(cov_type="HC3")
        else:
            res = smf.ols(form, data=sub_df).fit(cov_type="HC3")
        aa_t = "C(edu_cat)[T.Associate Degree]"
        ba_t = "C(edu_cat)[T.Bachelor's Degree]"
        gr_t = "C(edu_cat)[T.Graduate / Professional]"
        sc_t = "C(edu_cat)[T.Some College, No Degree]"
        rob_rows.append(
            {
                "specification": lbl,
                "n_obs": int(res.nobs),
                "r2": round(float(res.rsquared), 4),
                "some_college_coef": round(float(res.params[sc_t]), 4),
                "associate_coef": round(float(res.params[aa_t]), 4),
                "associate_se": round(float(res.bse[aa_t]), 4),
                "associate_pct": round((np.exp(float(res.params[aa_t])) - 1) * 100, 2),
                "bachelor_coef": round(float(res.params[ba_t]), 4),
                "bachelor_se": round(float(res.bse[ba_t]), 4),
                "bachelor_pct": round((np.exp(float(res.params[ba_t])) - 1) * 100, 2),
                "grad_coef": round(float(res.params[gr_t]), 4),
                "grad_pct": round((np.exp(float(res.params[gr_t])) - 1) * 100, 2),
            }
        )
    rob_df = pd.DataFrame(rob_rows)
    rob_df.to_csv(PROC_DIR / "robustness_checks.csv", index=False)

    print("=== MODEL COMPARISON ===")
    print(pd.DataFrame(comp_rows).to_string(index=False))
    print("\n=== ROBUSTNESS CHECKS (vs. High School / GED) ===")
    print(rob_df[["specification", "n_obs", "r2", "associate_pct", "bachelor_pct", "grad_pct"]].to_string(index=False))
    print("\n=== DIAGNOSTICS (M3 OLS) ===")
    print(f"Breusch-Pagan LM={diagnostics['breusch_pagan_lm']} (p={diagnostics['breusch_pagan_p']})")
    print(f"Jarque-Bera={diagnostics['jarque_bera_stat']} (p={diagnostics['jarque_bera_p']})")
    print(f"Residual SD={diagnostics['resid_sd']} | Max non-polynomial VIF={max(v['vif'] for v in vif_rows if 'pot_exp' not in v['term'])}")


if __name__ == "__main__":
    main()
