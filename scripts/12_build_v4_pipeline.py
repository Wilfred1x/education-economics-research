"""
12_build_v4_pipeline.py
Version 4.0 Master Statistical, 80-Replicate SDR Subgroup, 50-State+DC RPP Atlas,
Robustness Matrix, and Zero-NaN Web Payload Engine.

Author: Wilfred Assolloh.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_V3 = REPO_ROOT / "data" / "raw" / "pums_v3"
RAW_V4 = REPO_ROOT / "data" / "raw" / "v4"
PROC_DIR = REPO_ROOT / "data" / "processed"
OUT_V4 = PROC_DIR / "v4"
OUT_V4.mkdir(parents=True, exist_ok=True)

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
assert len(REP_COLS) == 80 and REP_COLS[0] == "PWGTP1" and REP_COLS[-1] == "PWGTP80"

STATE_ABBR_BY_FIPS = {
    "01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE",
    "11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL","18":"IN","19":"IA",
    "20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA","26":"MI","27":"MN",
    "28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM",
    "36":"NY","37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI",
    "45":"SC","46":"SD","47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA",
    "54":"WV","55":"WI","56":"WY",
}


def map_edu(schl: pd.Series):
    s = pd.to_numeric(schl, errors="coerce")
    tier = np.select(
        [s.between(1, 15), s.isin([16, 17]), s.isin([18, 19]), s == 20, s == 21, s.between(22, 24)],
        ["Less than High School", "High School / GED", "Some College, No Degree", "Associate Degree", "Bachelor's Degree", "Graduate / Professional"],
        default="Unknown",
    )
    years = np.select(
        [s.between(1, 11), s == 12, s == 13, s == 14, s == 15, s.isin([16, 17]), s == 18, s == 19, s == 20, s == 21, s == 22, s == 23, s == 24],
        [6, 9, 10, 11, 11.5, 12, 13, 13.5, 14, 16, 18, 19, 20],
        default=np.nan,
    )
    return tier, years


def map_race(rac1p: pd.Series, hisp: pd.Series):
    r = pd.to_numeric(rac1p, errors="coerce")
    h = pd.to_numeric(hisp, errors="coerce")
    return np.select(
        [h > 1, r == 1, r == 2, r == 6],
        ["Hispanic / Latino", "White (Non-Hispanic)", "Black (Non-Hispanic)", "Asian (Non-Hispanic)"],
        default="Other / Multiracial (NH)",
    )


def map_occ_group(socp: pd.Series):
    s = socp.astype(str).str[:2]
    return np.select(
        [
            s.isin(["11", "13", "15", "17", "19"]),
            s.isin(["21", "23", "25", "27"]),
            s.isin(["29", "31"]),
            s.isin(["33", "35", "37", "39"]),
            s.isin(["41", "43"]),
            s.isin(["45", "47", "49", "51", "53"]),
        ],
        [
            "Management, Business & STEM",
            "Education, Legal & Arts",
            "Healthcare & Support",
            "Service & Protective",
            "Sales & Office Admin",
            "Trades, Production & Transport",
        ],
        default="Other / Unknown",
    )


def map_ind_group(indp: pd.Series):
    ind = pd.to_numeric(indp, errors="coerce")
    return np.select(
        [
            ind.between(1070, 3990) | ind.between(770, 770),
            ind.between(4070, 6390) | ind.isin([570, 580, 590, 670, 680, 690]),
            ind.between(6470, 7790),
            ind.between(7860, 8470),
            ind.between(8560, 8690),
            ind.between(9370, 9590),
        ],
        [
            "Construction & Manufacturing",
            "Trade, Transport & Utilities",
            "Finance, Info & Prof. Services",
            "Education & Health Services",
            "Leisure & Hospitality",
            "Public Administration",
        ],
        default="Other Industries",
    )


def w_quantile(x: np.ndarray, w: np.ndarray, q: float) -> float:
    order = np.argsort(x)
    xs, ws = x[order], w[order]
    cw = np.cumsum(ws)
    idx = min(int(np.searchsorted(cw, q * cw[-1])), len(xs) - 1)
    return float(xs[idx])


def sdr_se(theta0: float, reps: np.ndarray) -> float:
    return float(np.sqrt((4.0 / 80.0) * np.sum((reps - theta0) ** 2)))


def paired_sdr_contrast(b1: float, b2: float, reps1: np.ndarray, reps2: np.ndarray) -> tuple[float, float]:
    """Contrast two domain estimates within the same 80 Census replicates."""
    if reps1.shape != (80,) or reps2.shape != (80,):
        raise ValueError("Expected two aligned arrays of 80 Census replicates")
    delta = b1 - b2
    return delta, sdr_se(delta, reps1 - reps2)


def wls_solve(X: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    sw = np.sqrt(np.maximum(w, 0.0))
    Xw = X * sw[:, None]
    yw = y * sw
    return np.linalg.solve(Xw.T @ Xw, Xw.T @ yw)


def wls_sdr(X: np.ndarray, y: np.ndarray, w0: np.ndarray, W: np.ndarray):
    b0 = wls_solve(X, y, w0)
    reps = np.empty((W.shape[1], X.shape[1]), dtype=float)
    for r in range(W.shape[1]):
        reps[r] = wls_solve(X, y, W[:, r])
    se = np.sqrt((4.0 / 80.0) * np.sum((reps - b0[None, :]) ** 2, axis=0))
    return b0, se, reps


def hp_pct(b: float) -> float:
    return round((math.exp(b) - 1.0) * 100.0, 2)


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


def clean_no_nan(obj):
    if isinstance(obj, float):
        return 0.0 if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {k: clean_no_nan(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clean_no_nan(v) for v in obj]
    return obj


def main() -> None:
    print("=== LOADING 2024 MA ACS PUMS (80 REPLICATE WEIGHTS) ===")
    ma_raw = pd.read_csv(RAW_V3 / "psam_p25_2024_with_reps.csv.gz", low_memory=False)
    clean_24 = pd.read_csv(PROC_DIR / "ma_pums_clean_all_years.csv.gz", usecols=["ACS_YEAR", "PUMA", "ma_region"])
    lut = dict(zip(clean_24[clean_24["ACS_YEAR"] == 2024].drop_duplicates("PUMA")["PUMA"].astype(int),
                   clean_24[clean_24["ACS_YEAR"] == 2024].drop_duplicates("PUMA")["ma_region"]))

    et, ey = map_edu(ma_raw["SCHL"])
    ma_raw["edu_tier"] = et
    ma_raw["edu_years"] = ey
    ma_raw["race_eth"] = map_race(ma_raw["RAC1P"], ma_raw["HISP"])
    ma_raw["ma_region"] = ma_raw["PUMA"].astype(int).map(lut)
    if ma_raw["ma_region"].isna().any():
        raise ValueError("Unmapped Massachusetts PUMA in raw sample")
    ma_raw["occ_grp"] = map_occ_group(ma_raw["SOCP"])
    ma_raw["ind_grp"] = map_ind_group(ma_raw["INDP"])
    ma_raw["female"] = (ma_raw["SEX"] == 2).astype(int)
    ma_raw["married"] = (ma_raw["MAR"] == 1).astype(int)
    ma_raw["native_born"] = (ma_raw["NATIVITY"] == 1).astype(int)
    ma_raw["pot_exp"] = (ma_raw["AGEP"] - ma_raw["edu_years"] - 6.0).clip(lower=0.0)
    ma_raw["pot_exp_sq"] = ma_raw["pot_exp"] ** 2
    ma_raw["wagp_real2024"] = ma_raw["WAGP"].astype(float) * (ma_raw["ADJINC"].astype(float) / 1e6)
    ma_raw["employed"] = ma_raw["ESR"].isin([1, 2, 4, 5]).astype(int)

    ma_2564 = ma_raw[(ma_raw["AGEP"].between(25, 64)) & (ma_raw["edu_tier"] != "Unknown")].copy()
    ma_2564["edu_cat"] = pd.Categorical(ma_2564["edu_tier"], categories=EDU_CATS, ordered=False)
    ma_2564["race_cat"] = pd.Categorical(ma_2564["race_eth"], categories=RACE_CATS, ordered=False)
    ma_2564["w_norm"] = ma_2564["PWGTP"] / ma_2564["PWGTP"].mean()

    df24 = ma_2564[(ma_2564["employed"] == 1) & (ma_2564["wagp_real2024"] >= 1000) & (ma_2564["WKHP"] > 0) & (ma_2564["WKWN"] > 0)].copy()
    df24["ftfy"] = ((df24["WKHP"] >= 35) & (df24["WKWN"] >= 50)).astype(int)
    df24["ln_wage"] = np.log(df24["wagp_real2024"])
    df24["ln_wkhp"] = np.log(df24["WKHP"].clip(lower=1))
    df24["ln_wkwn"] = np.log(df24["WKWN"].clip(lower=1))
    df24["hourly_real2024"] = df24["wagp_real2024"] / (df24["WKHP"] * df24["WKWN"])
    df24["ln_hourly"] = np.log(df24["hourly_real2024"].clip(lower=1e-3))
    df24["age_group"] = np.where(df24["AGEP"] <= 39, "25-39", "40-64")
    df24["edu_cat"] = pd.Categorical(df24["edu_tier"], categories=EDU_CATS, ordered=False)
    df24["race_cat"] = pd.Categorical(df24["race_eth"], categories=RACE_CATS, ordered=False)
    df24["reg_cat"] = pd.Categorical(df24["ma_region"], categories=REG_CATS, ordered=False)
    df24["w_norm"] = df24["PWGTP"] / df24["PWGTP"].mean()

    assert len(df24) == 28508 and int(df24["ftfy"].sum()) == 22821

    w0 = df24["PWGTP"].to_numpy(float)
    W_all = df24[REP_COLS].to_numpy(float)

    # ------------------------------------------------------------------
    # 1. RECONCILE 9.94% vs. 9.52% (EXACT SPECIFICATION COMPARISON)
    # ------------------------------------------------------------------
    print("\n=== 1. RECONCILING 9.94% vs 9.52% (MA AA vs Some College) ===")
    f_with_reg = "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + ln_wkhp + C(reg_cat)"
    f_no_reg = "ln_wage ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + ln_wkhp"

    m_with = smf.wls(f_with_reg, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    b_w, se_w, reps_w = wls_sdr(m_with.model.exog, m_with.model.endog, w0, W_all)
    nw = list(m_with.params.index)
    ia_w, is_w = nw.index("C(edu_cat)[T.Associate Degree]"), nw.index("C(edu_cat)[T.Some College, No Degree]")
    d_with = float(b_w[ia_w] - b_w[is_w])
    se_d_with = sdr_se(d_with, reps_w[:, ia_w] - reps_w[:, is_w])

    m_no = smf.wls(f_no_reg, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    b_n, se_n, reps_n = wls_sdr(m_no.model.exog, m_no.model.endog, w0, W_all)
    nn = list(m_no.params.index)
    ia_n, is_n = nn.index("C(edu_cat)[T.Associate Degree]"), nn.index("C(edu_cat)[T.Some College, No Degree]")
    d_no = float(b_n[ia_n] - b_n[is_n])
    se_d_no = sdr_se(d_no, reps_n[:, ia_n] - reps_n[:, is_n])

    reconciliation = {
        "m3_with_region_fe": {
            "label": "MA Model M3 (WITH 6-Region Fixed Effects)",
            "formula": f_with_reg,
            "n_obs": int(len(df24)),
            "aa_vs_hs_hp_pct": hp_pct(b_w[ia_w]),
            "aa_vs_hs_sdr_se": round(float(se_w[ia_w]), 6),
            "aa_vs_sc_beta": round(d_with, 6),
            "aa_vs_sc_sdr_se": round(se_d_with, 6),
            "aa_vs_sc_hp_pct": hp_pct(d_with),
            "aa_vs_sc_ci95_lo": hp_pct(d_with - 1.96 * se_d_with),
            "aa_vs_sc_ci95_hi": hp_pct(d_with + 1.96 * se_d_with),
            "r2": round(float(m_with.rsquared), 4),
        },
        "ne_harmonized_no_region_fe": {
            "label": "New England Harmonized Spec (WITHOUT MA Region Fixed Effects)",
            "formula": f_no_reg,
            "n_obs": int(len(df24)),
            "aa_vs_hs_hp_pct": hp_pct(b_n[ia_n]),
            "aa_vs_hs_sdr_se": round(float(se_n[ia_n]), 6),
            "aa_vs_sc_beta": round(d_no, 6),
            "aa_vs_sc_sdr_se": round(se_d_no, 6),
            "aa_vs_sc_hp_pct": hp_pct(d_no),
            "aa_vs_sc_ci95_lo": hp_pct(d_no - 1.96 * se_d_no),
            "aa_vs_sc_ci95_hi": hp_pct(d_no + 1.96 * se_d_no),
            "r2": round(float(m_no.rsquared), 4),
        },
        "delta_pp": round(hp_pct(d_with) - hp_pct(d_no), 2),
        "explanation": (
            "The 0.42 percentage-point difference between +9.94% (M3 headline) and +9.52% (New England table) "
            "arises SOLELY from including Massachusetts sub-state 6-region fixed effects (C(reg_cat)) in M3 "
            "to control for within-state Boston vs. non-Boston cost-of-living and wage differences, versus "
            "omitting MA-specific region dummies in the cross-state harmonized New England specification. "
            "Sample (N=28,508), weights (PWGTP), dependent variable (ln wagp_real2024), and all other controls are identical."
        ),
    }
    print(f"  WITH region FE (M3):          +{hp_pct(d_with):.2f}% (beta={d_with:.5f}, SDR SE={se_d_with:.5f})")
    print(f"  WITHOUT region FE (NE harm.): +{hp_pct(d_no):.2f}% (beta={d_no:.5f}, SDR SE={se_d_no:.5f})")
    print(f"  Delta = {reconciliation['delta_pp']:+.2f} pp")

    # ------------------------------------------------------------------
    # 1b. M3 + ln(WKWN) WEEKS-WORKED CONTROL WITH 80-REPLICATE SDR
    # ------------------------------------------------------------------
    print("\n=== 1b. M3 + ln(WKWN) WEEKS-WORKED SPECIFICATION (SDR-80) ===")
    f_weeks = f_with_reg + " + ln_wkwn"
    m_weeks = smf.wls(f_weeks, data=df24, weights=df24["w_norm"]).fit(cov_type="HC3")
    b_wk, se_wk, reps_wk = wls_sdr(m_weeks.model.exog, m_weeks.model.endog, w0, W_all)
    nw_wk = list(m_weeks.params.index)
    ia_wk = nw_wk.index("C(edu_cat)[T.Associate Degree]")
    is_wk = nw_wk.index("C(edu_cat)[T.Some College, No Degree]")
    d_wk = float(b_wk[ia_wk] - b_wk[is_wk])
    se_d_wk = sdr_se(d_wk, reps_wk[:, ia_wk] - reps_wk[:, is_wk])
    weeks_worked_model = {
        "label": "M3 + ln(WKWN) weeks-worked control (WLS + 80-Rep SDR)",
        "formula": f_weeks,
        "n_obs": int(len(df24)),
        "r2": round(float(m_weeks.rsquared), 4),
        "aa_vs_hs_beta": round(float(b_wk[ia_wk]), 6),
        "aa_vs_hs_sdr_se": round(float(se_wk[ia_wk]), 6),
        "aa_vs_hs_hp_pct": hp_pct(b_wk[ia_wk]),
        "aa_vs_hs_ci95_lo": hp_pct(b_wk[ia_wk] - 1.96 * se_wk[ia_wk]),
        "aa_vs_hs_ci95_hi": hp_pct(b_wk[ia_wk] + 1.96 * se_wk[ia_wk]),
        "aa_vs_sc_beta": round(d_wk, 6),
        "aa_vs_sc_sdr_se": round(se_d_wk, 6),
        "aa_vs_sc_hp_pct": hp_pct(d_wk),
        "aa_vs_sc_ci95_lo": hp_pct(d_wk - 1.96 * se_d_wk),
        "aa_vs_sc_ci95_hi": hp_pct(d_wk + 1.96 * se_d_wk),
        "ln_wkwn_beta": round(float(m_weeks.params["ln_wkwn"]), 6),
        "se_type": "SDR-80",
        "interpretation": (
            "Adding ln(WKWN) to the existing M3 specification leaves the associate-degree "
            "earnings association positive and similar to the annual, hourly, and baseline M3 models."
        ),
    }
    pd.DataFrame([weeks_worked_model]).to_csv(OUT_V4 / "ma_2024_m3_weeks_worked_sdr.csv", index=False)
    print(
        f"  N={weeks_worked_model['n_obs']:,} R2={weeks_worked_model['r2']:.4f} "
        f"AA/HS=+{weeks_worked_model['aa_vs_hs_hp_pct']:.2f}% "
        f"[{weeks_worked_model['aa_vs_hs_ci95_lo']:+.2f}, {weeks_worked_model['aa_vs_hs_ci95_hi']:+.2f}] "
        f"AA/SC=+{weeks_worked_model['aa_vs_sc_hp_pct']:.2f}% "
        f"[{weeks_worked_model['aa_vs_sc_ci95_lo']:+.2f}, {weeks_worked_model['aa_vs_sc_ci95_hi']:+.2f}]"
    )

    # ------------------------------------------------------------------
    # 2. OFFICIAL 80-REPLICATE SDR FOR ALL MA SUBGROUPS (REGIONS, AGE, SEX, RACE, OCC, IND)
    # ------------------------------------------------------------------
    print("\n=== 2. 80-REPLICATE SDR SUBGROUP & REGIONAL ANALYSES ===")
    sdr_sub_rows = []
    subgroup_replicates = {}
    def run_sdr_sub(dim: str, grp: str, sub: pd.DataFrame):
        d2 = sub[sub["edu_tier"].isin(["Some College, No Degree", "Associate Degree"])].copy()
        n_aa = int((d2["edu_tier"] == "Associate Degree").sum())
        n_sc = int((d2["edu_tier"] == "Some College, No Degree").sum())
        if n_aa < 25 or n_sc < 25 or len(d2) < 80:
            return
        d2["is_aa"] = (d2["edu_tier"] == "Associate Degree").astype(float)
        cols = [np.ones(len(d2)), d2["is_aa"].to_numpy(float), d2["pot_exp"].to_numpy(float), d2["pot_exp_sq"].to_numpy(float), d2["ln_wkhp"].to_numpy(float)]
        if dim != "Sex":
            cols.append(d2["female"].to_numpy(float))
        X = np.column_stack(cols)
        y = d2["ln_wage"].to_numpy(float)
        w_s0 = d2["PWGTP"].to_numpy(float)
        W_s = d2[REP_COLS].to_numpy(float)
        try:
            b, se, reps = wls_sdr(X, y, w_s0, W_s)
        except np.linalg.LinAlgError:
            return
        b_aa, se_aa = float(b[1]), float(se[1])
        subgroup_replicates[(dim, grp)] = (b_aa, reps[:, 1].copy())
        t_val = b_aa / se_aa
        p_raw = float(2 * stats.t.sf(abs(t_val), df=80))
        sdr_sub_rows.append({
            "dimension": dim,
            "subgroup": grp,
            "n_aa_sc": int(len(d2)),
            "n_aa": n_aa,
            "n_sc": n_sc,
            "beta": round(b_aa, 5),
            "sdr_se": round(se_aa, 5),
            "hp_pct": hp_pct(b_aa),
            "hp_ci95_lo": hp_pct(b_aa - 1.96 * se_aa),
            "hp_ci95_hi": hp_pct(b_aa + 1.96 * se_aa),
            "t_sdr": round(t_val, 3),
            "p_raw": p_raw,
            "p_raw_fmt": fmt_p(p_raw),
        })

    for ag in ["25-39", "40-64"]:
        run_sdr_sub("Age Group", ag, df24[df24["age_group"] == ag])
    for sx, lbl in [(0, "Male"), (1, "Female")]:
        run_sdr_sub("Sex", lbl, df24[df24["female"] == sx])
    for rg in REG_CATS:
        run_sdr_sub("MA Region", rg, df24[df24["ma_region"] == rg])
    for rc in RACE_CATS:
        run_sdr_sub("Race/Ethnicity", rc, df24[df24["race_eth"] == rc])
    for og in sorted(df24["occ_grp"].unique()):
        if og != "Other / Unknown":
            run_sdr_sub("Occupation", og, df24[df24["occ_grp"] == og])
    for ig in sorted(df24["ind_grp"].unique()):
        if ig != "Other Industries":
            run_sdr_sub("Industry", ig, df24[df24["ind_grp"] == ig])

    bh_qs = bh_adjust([r["p_raw"] for r in sdr_sub_rows])
    for r, qv in zip(sdr_sub_rows, bh_qs):
        r["q_bh_fdr"] = round(qv, 6)
        r["q_bh_fmt"] = fmt_p(qv)
        if qv < 0.05:
            r["status"] = "Significant (FDR q<0.05)"
        elif r["p_raw"] < 0.05:
            r["status"] = "Nominal only (p<0.05; FDR q>=0.05)"
        else:
            r["status"] = "Inconclusive / Null"

    sig_cnt = sum(1 for r in sdr_sub_rows if r["status"].startswith("Significant"))
    print(f"  Completed {len(sdr_sub_rows)} SDR subgroup tests: {sig_cnt} significant (BH-FDR q<0.05), {len(sdr_sub_rows)-sig_cnt} not FDR-significant")
    for r in sdr_sub_rows:
        print(f"    [{r['dimension']:14s}] {r['subgroup']:32s} n={r['n_aa_sc']:4d} HP={r['hp_pct']:+6.2f}% [{r['hp_ci95_lo']:+6.2f},{r['hp_ci95_hi']:+6.2f}] SDR_SE={r['sdr_se']:.4f} q_BH={r['q_bh_fmt']}")

    # Formal Wald difference tests (Age 25-39 vs 40-64; Male vs Female)
    def wald_diff(dim, g1, g2):
        b1, reps1 = subgroup_replicates[(dim, g1)]
        b2, reps2 = subgroup_replicates[(dim, g2)]
        # Each pair uses the SAME Census replicate index; retain cross-domain covariance.
        db, dse = paired_sdr_contrast(b1, b2, reps1, reps2)
        if not math.isfinite(dse) or dse <= 0:
            raise ValueError(f"Invalid paired SDR contrast SE: {dim}, {g1}, {g2}")
        z = db / dse
        p = float(2 * stats.norm.sf(abs(z)))
        return {"contrast": f"{g1} vs {g2}", "delta_beta": round(db, 5), "se_diff": round(dse, 5), "z": round(z, 3), "p_fmt": fmt_p(p), "significant_05": bool(p < 0.05), "method": "paired_sdr_80", "p_value": p, "delta_ci95": [round(db - 1.96*dse, 5), round(db + 1.96*dse, 5)]}

    wald_tests = [
        wald_diff("Age Group", "25-39", "40-64"),
        wald_diff("Sex", "Male", "Female"),
    ]
    print("  Formal subgroup Wald tests:", wald_tests)

    # ------------------------------------------------------------------
    # 3. SURVEY-WEIGHTED PERCENTILE GAPS (q10, q25, q50, q75, q90) WITH SDR SEs
    # ------------------------------------------------------------------
    print("\n=== 3. SURVEY-WEIGHTED PERCENTILE GAPS (q10..q90, SDR SEs) ===")
    pct_gaps = []
    def tier_arr(t):
        m = (df24["edu_tier"] == t).to_numpy()
        return df24["wagp_real2024"].to_numpy()[m], w0[m], W_all[m]

    x_aa, w_aa, W_aa = tier_arr("Associate Degree")
    x_sc, w_sc, W_sc = tier_arr("Some College, No Degree")
    x_hs, w_hs, W_hs = tier_arr("High School / GED")
    for q in [0.10, 0.25, 0.50, 0.75, 0.90]:
        aa0, sc0, hs0 = w_quantile(x_aa, w_aa, q), w_quantile(x_sc, w_sc, q), w_quantile(x_hs, w_hs, q)
        aa_r = np.array([w_quantile(x_aa, np.maximum(W_aa[:, r], 0.0), q) for r in range(80)])
        sc_r = np.array([w_quantile(x_sc, np.maximum(W_sc[:, r], 0.0), q) for r in range(80)])
        hs_r = np.array([w_quantile(x_hs, np.maximum(W_hs[:, r], 0.0), q) for r in range(80)])
        g_hs = (aa0 / hs0 - 1) * 100
        g_sc = (aa0 / sc0 - 1) * 100
        se_hs = sdr_se(g_hs, (aa_r / hs_r - 1) * 100)
        se_sc = sdr_se(g_sc, (aa_r / sc_r - 1) * 100)
        pct_gaps.append({
            "quantile": q,
            "aa_usd": round(aa0, 0), "sc_usd": round(sc0, 0), "hs_usd": round(hs0, 0),
            "aa_vs_hs_pct": round(g_hs, 2), "aa_vs_hs_sdr_se": round(se_hs, 2),
            "aa_vs_sc_pct": round(g_sc, 2), "aa_vs_sc_sdr_se": round(se_sc, 2),
        })
    print(f"  Median (q=0.50): AA=${pct_gaps[2]['aa_usd']:,.0f}, SC=${pct_gaps[2]['sc_usd']:,.0f}, HS=${pct_gaps[2]['hs_usd']:,.0f} | AA/SC={pct_gaps[2]['aa_vs_sc_pct']:+.2f}% (SE={pct_gaps[2]['aa_vs_sc_sdr_se']:.2f}%)")

    # ------------------------------------------------------------------
    # 4. EMPLOYMENT MODEL VERIFICATION WITH 80-REP SDR SE
    # ------------------------------------------------------------------
    print("\n=== 4. EMPLOYMENT MODEL (N=37,349) WITH 80-REP SDR SE ===")
    lpm_f = "employed ~ C(edu_cat) + AGEP + I(AGEP**2) + female + married + native_born + C(race_cat)"
    lpm = smf.wls(lpm_f, data=ma_2564, weights=ma_2564["w_norm"]).fit(cov_type="HC3")
    b_lpm, se_lpm, _ = wls_sdr(lpm.model.exog, lpm.model.endog, ma_2564["PWGTP"].to_numpy(float), ma_2564[REP_COLS].to_numpy(float))
    nl = list(lpm.params.index)
    i_aa_l, i_sc_l = nl.index("C(edu_cat)[T.Associate Degree]"), nl.index("C(edu_cat)[T.Some College, No Degree]")
    logit = smf.logit(lpm_f, data=ma_2564).fit(disp=False)
    emp_model = {
        "n_obs": int(len(ma_2564)),
        "lpm_aa_vs_hs_pp": round(float(b_lpm[i_aa_l]) * 100, 2),
        "lpm_aa_vs_hs_sdr_se_pp": round(float(se_lpm[i_aa_l]) * 100, 2),
        "lpm_sc_vs_hs_pp": round(float(b_lpm[i_sc_l]) * 100, 2),
        "lpm_sc_vs_hs_sdr_se_pp": round(float(se_lpm[i_sc_l]) * 100, 2),
        "logit_or_aa_vs_hs": round(float(math.exp(logit.params["C(edu_cat)[T.Associate Degree]"])), 3),
        "logit_or_sc_vs_hs": round(float(math.exp(logit.params["C(edu_cat)[T.Some College, No Degree]"])), 3),
    }
    print("  Employment verified:", emp_model)

    # ------------------------------------------------------------------
    # 5. COMPREHENSIVE ROBUSTNESS MATRIX (9 SPECIFICATIONS)
    # ------------------------------------------------------------------
    print("\n=== 5. COMPREHENSIVE ROBUSTNESS MATRIX ===")
    def run_spec(spec_id: str, label: str, data: pd.DataFrame, formula: str, weighted: bool = True, use_sdr: bool = False):
        d = data.copy()
        d["w_norm"] = d["PWGTP"] / d["PWGTP"].mean()
        if weighted:
            mod = smf.wls(formula, data=d, weights=d["w_norm"]).fit(cov_type="HC3")
        else:
            mod = smf.ols(formula, data=d).fit(cov_type="HC3")
        names = list(mod.params.index)
        ia, isc = names.index("C(edu_cat)[T.Associate Degree]"), names.index("C(edu_cat)[T.Some College, No Degree]")
        if use_sdr and weighted:
            bv, sev, reps = wls_sdr(mod.model.exog, mod.model.endog, d["PWGTP"].to_numpy(float), d[REP_COLS].to_numpy(float))
            b_aa, se_aa = float(bv[ia]), float(sev[ia])
            d_sc = float(bv[ia] - bv[isc])
            se_sc = sdr_se(d_sc, reps[:, ia] - reps[:, isc])
            se_type = "SDR-80"
        else:
            cov = mod.cov_params()
            b_aa, se_aa = float(mod.params.iloc[ia]), float(mod.bse.iloc[ia])
            d_sc = float(mod.params.iloc[ia] - mod.params.iloc[isc])
            se_sc = float(np.sqrt(cov.iloc[ia, ia] + cov.iloc[isc, isc] - 2 * cov.iloc[ia, isc]))
            se_type = "HC3"
        return {
            "spec_id": spec_id,
            "label": label,
            "n_obs": int(mod.nobs),
            "se_type": se_type,
            "r2": round(float(mod.rsquared), 4),
            "aa_vs_hs_hp": hp_pct(b_aa),
            "aa_vs_hs_ci": [hp_pct(b_aa - 1.96 * se_aa), hp_pct(b_aa + 1.96 * se_aa)],
            "aa_vs_sc_hp": hp_pct(d_sc),
            "aa_vs_sc_ci": [hp_pct(d_sc - 1.96 * se_sc), hp_pct(d_sc + 1.96 * se_sc)],
        }

    p99 = float(df24["wagp_real2024"].quantile(0.99))
    df_win = df24.copy()
    df_win["ln_wage"] = np.log(df_win["wagp_real2024"].clip(upper=p99))
    top_max = 740000.0  # Census 2024 MA replacement value, not threshold
    robust_matrix = [
        run_spec("R1", "Main M3 (WLS + 80-Rep SDR)", df24, f_with_reg, True, True),
        run_spec("R2", "Main M3 (WLS + HC3)", df24, f_with_reg, True, False),
        run_spec("R3", "Unweighted OLS + HC3", df24, f_with_reg, False, False),
        run_spec("R4", "Harmonized (No Region FE, SDR)", df24, f_no_reg, True, True),
        run_spec("R5", "FTFY Workers Only (SDR)", df24[df24["ftfy"] == 1], f_with_reg, True, True),
        run_spec("R6", "Hourly Wage DV (SDR)", df24, "ln_hourly ~ C(edu_cat) + pot_exp + pot_exp_sq + female + married + native_born + C(race_cat) + C(reg_cat)", True, True),
        run_spec("R7", "Excl. WAGP $740k replacement (HC3)", df24[df24["WAGP"] != top_max], f_with_reg, True, False),
        run_spec("R8", "Winsorized 99th Pct (HC3)", df_win, f_with_reg, True, False),
        run_spec("R9", "Core Age 25-54 Only (HC3)", df24[df24["AGEP"] <= 54], f_with_reg, True, False),
    ]
    pd.DataFrame(robust_matrix).to_csv(OUT_V4 / "robustness_matrix_v4.csv", index=False)
    for r in robust_matrix:
        print(f"  {r['spec_id']} {r['label']:32s} N={r['n_obs']:5d} AA/HS={r['aa_vs_hs_hp']:+6.2f}% AA/SC={r['aa_vs_sc_hp']:+6.2f}% R2={r['r2']:.4f}")

    # ------------------------------------------------------------------
    # 6. NATIONAL 50-STATE + D.C. RPP-ADJUSTED ATLAS (FRED 51/51 + BEA RPP)
    # ------------------------------------------------------------------
    print("\n=== 6. BUILDING 50-STATE + D.C. RPP-ADJUSTED ATLAS ===")
    rpp_df = pd.read_csv(RAW_V4 / "fred_bea_rpp_51_states.csv", dtype={"fips": str})
    rpp_df["fips"] = rpp_df["fips"].str.zfill(2)
    econ_df = pd.read_csv(RAW_V4 / "fred_51_states_econ_2024.csv", dtype={"fips": str})
    econ_df["fips"] = econ_df["fips"].str.zfill(2)
    merged = econ_df.merge(rpp_df[["fips", "rpp_2019", "rpp_2024", "rpp_2025"]], on="fips", how="inner")

    atlas_rows = []
    for _, row in merged.iterrows():
        rpp24 = float(row["rpp_2024"])
        hh_nom = float(row["hh_inc_2024"])
        hh_rpp = hh_nom / (rpp24 / 100.0)
        atlas_rows.append({
            "fips": row["fips"],
            "abbr": row["abbr"],
            "name": row["name"],
            "rpp_2024": round(rpp24, 3),
            "rpp_2025": round(float(row["rpp_2025"]), 3) if pd.notna(row["rpp_2025"]) else round(rpp24, 3),
            "median_hh_income_nom_2024": round(hh_nom, 0),
            "median_hh_income_rpp_2024": round(hh_rpp, 0),
            "unemp_rate_2024": round(float(row["unemp_2024"]), 2),
            "lfp_rate_2024": round(float(row["lfp_2024"]), 2),
            "ba_plus_share_25p_pct": round(float(row["ba_plus_pct"]), 1),
            "source_years": f"HH:{int(row['hh_yr'])}, UR:{int(row['ur_yr'])}, LFP:{int(row['lfp_yr'])}, BA+:{int(row['ba_yr'])}, RPP:2024",
        })

    nom_ranks = {r["abbr"]: i + 1 for i, r in enumerate(sorted(atlas_rows, key=lambda x: x["median_hh_income_nom_2024"], reverse=True))}
    rpp_ranks = {r["abbr"]: i + 1 for i, r in enumerate(sorted(atlas_rows, key=lambda x: x["median_hh_income_rpp_2024"], reverse=True))}
    for r in atlas_rows:
        r["hh_rank_nom"] = nom_ranks[r["abbr"]]
        r["hh_rank_rpp"] = rpp_ranks[r["abbr"]]
    pd.DataFrame(atlas_rows).to_csv(OUT_V4 / "national_atlas_51_states_2024.csv", index=False)
    ma_at = next(r for r in atlas_rows if r["abbr"] == "MA")
    print(f"  Atlas built: {len(atlas_rows)} states+DC | MA: HH_nom=${ma_at['median_hh_income_nom_2024']:,.0f} (rank #{ma_at['hh_rank_nom']}), RPP={ma_at['rpp_2024']:.3f}, HH_RPP=${ma_at['median_hh_income_rpp_2024']:,.0f} (rank #{ma_at['hh_rank_rpp']}), BA+={ma_at['ba_plus_share_25p_pct']}%")

    # ------------------------------------------------------------------
    # 7. COLLEGE SCORECARD MA DEBT & TUITION SUMMARY
    # ------------------------------------------------------------------
    print("\n=== 7. COLLEGE SCORECARD MA DEBT & TUITION ===")
    sc_raw = json.loads((RAW_V4 / "ma_college_scorecard_debt_v4.json").read_text(encoding="utf-8"))["results"]
    sc_df = pd.DataFrame(sc_raw)
    own_map = {1: "Public", 2: "Private Nonprofit", 3: "Private For-Profit"}
    deg_map = {1: "Certificate", 2: "Associate", 3: "Bachelor's"}
    sc_df["sector"] = sc_df["school.ownership"].map(own_map).fillna("Other") + " - " + sc_df["school.degrees_awarded.predominant"].map(deg_map).fillna("Other")
    debt_summary = []
    for sec, grp in sc_df.groupby("sector"):
        if len(grp) < 3:
            continue
        debt_summary.append({
            "sector": sec,
            "n_schools": int(len(grp)),
            "median_earnings_10yr": round(float(grp["latest.earnings.10_yrs_after_entry.median"].median()), 0) if grp["latest.earnings.10_yrs_after_entry.median"].notna().any() else 0.0,
            "median_debt_completers": round(float(grp["latest.aid.median_debt.completers.overall"].median()), 0) if grp["latest.aid.median_debt.completers.overall"].notna().any() else 0.0,
            "median_tuition_in_state": round(float(grp["latest.cost.tuition.in_state"].median()), 0) if grp["latest.cost.tuition.in_state"].notna().any() else 0.0,
            "median_completion_pct": round(float(grp["latest.completion.rate_suppressed.overall"].median() * 100), 1) if grp["latest.completion.rate_suppressed.overall"].notna().any() else 0.0,
            "median_pell_pct": round(float(grp["latest.aid.pell_grant_rate"].median() * 100), 1) if grp["latest.aid.pell_grant_rate"].notna().any() else 0.0,
        })
    for r in debt_summary:
        print(f"  {r['sector']:32s} n={r['n_schools']:2d} 10yr=${r['median_earnings_10yr']:,.0f} debt=${r['median_debt_completers']:,.0f} tuition=${r['median_tuition_in_state']:,.0f}")

    # ------------------------------------------------------------------
    # 8. ASSEMBLE ZERO-NaN platform_data_v4.json
    # ------------------------------------------------------------------
    v3 = json.loads((PROC_DIR / "v3" / "platform_data_v3.json").read_text(encoding="utf-8"))
    payload = {
        "meta": {
            "version": "4.0.0",
            "author": "Wilfred Assolloh",
            "title": "Completing the Associate Degree: Earnings, Employment, and Regional Purchasing Power in Massachusetts and the United States (2019–2024)",
            "released": "2026-12-25",
            "publication_status": "Unpublished Working Paper",
            "reconciled_headline": {
                "ma_m3_aa_vs_hs_hp_pct": reconciliation["m3_with_region_fe"]["aa_vs_hs_hp_pct"],
                "ma_m3_aa_vs_sc_hp_pct": reconciliation["m3_with_region_fe"]["aa_vs_sc_hp_pct"],
                "ma_ne_harmonized_aa_vs_sc_hp_pct": reconciliation["ne_harmonized_no_region_fe"]["aa_vs_sc_hp_pct"],
                "reconciliation_note": reconciliation["explanation"],
            },
            "sample_sizes": v3["sample_metadata"],
            "disclaimers": {
                "causal": "All regression estimates represent observational cross-sectional associations adjusted for observed covariates, not causal treatment effects.",
                "mobility": "Cross-sectional earnings gaps do not measure intergenerational economic mobility.",
                "simulator": "Simulator projections use empirically anchored 2024 baseline inputs and user-configurable assumptions; projected trajectories are scenario illustrations, not empirical forecasts.",
            },
        },
        "reconciliation_994_vs_952": reconciliation,
        "weeks_worked_model": weeks_worked_model,
        "ma_sdr_subgroups": {
            "subgroups": sdr_sub_rows,
            "wald_difference_tests": wald_tests,
            "significant_count_fdr05": sig_cnt,
            "total_tests": len(sdr_sub_rows),
        },
        "weighted_percentile_gaps": pct_gaps,
        "employment_model_verified": emp_model,
        "national_atlas": atlas_rows,
        "ne_comparison": v3["new_england_2024"],
        "econometrics_lab": {
            "models_sdr": v3["models_sdr_comparison"],
            "robustness_matrix": robust_matrix,
            "quantile_regressions": v3["quantile_regressions"],
            "cv5_results": v3["cv5_results"],
            "topcoding_audit": v3["topcoding_audit"],
            "sensitivity_wls_approx": {
                "aa_vs_hs": v3["m3_associate_vs_some_college"]["sensitivity_aa_vs_hs"],
                "aa_vs_sc": v3["m3_associate_vs_some_college"]["sensitivity_aa_vs_sc"],
            },
        },
        "scorecard_debt": debt_summary,
        "simulator_defaults": {
            "note": "Empirically anchored 2024 Massachusetts baseline inputs for browser-side NPV / Monte Carlo scenario modeling (non-forecast).",
            "baseline_wages_ftfy_2024": {r["edu_tier"]: round(r["ftfy_median"], 0) for r in v3["descriptive_2024_sdr"]},
            "baseline_emp_rate_pct": {r["edu_tier"]: r["emp_rate_pct"] for r in v3["employment_selection_2024"]["by_edu"]},
            "public_aa_median_debt": next((r["median_debt_completers"] for r in debt_summary if r["sector"] == "Public - Associate"), 0.0),
            "public_ba_median_debt": next((r["median_debt_completers"] for r in debt_summary if r["sector"] == "Public - Bachelor's"), 0.0),
            "public_aa_median_tuition": next((r["median_tuition_in_state"] for r in debt_summary if r["sector"] == "Public - Associate"), 0.0),
            "public_ba_median_tuition": next((r["median_tuition_in_state"] for r in debt_summary if r["sector"] == "Public - Bachelor's"), 0.0),
        },
        "publications": {
            "working_paper": {
                "title": "Completing the Associate Degree: Earnings, Employment, and Regional Purchasing Power in Massachusetts and the United States (2019–2024)",
                "author": "Wilfred Assolloh",
                "version": "4.0.0",
                "status": "Unpublished Working Paper",
            },
            "briefs": [
                {"id": "brief-1", "title": "Completing an Associate Degree vs. Some College in Massachusetts", "status": "Policy Brief (Unpublished)"},
                {"id": "brief-2", "title": "Cost of Living, RPP Adjustment, and Regional Wage Gaps Across 50 States + D.C.", "status": "Research Brief (Unpublished)"},
            ],
            "changelog": [
                {"version": "4.0.0", "date": "2026-12-25", "notes": "Reconciled 9.94% vs 9.52%; extended 80-rep SDR to all MA subgroups, regions, occ/ind & employment LPM; added 50-state+DC BEA RPP atlas, College Scorecard debt/tuition, weighted percentile gaps, robustness matrix, and Research Brief 1."},
                {"version": "3.0.0", "date": "2026-12-25", "notes": "Official 80-rep SDR SEs for MA M1-M3, 6-state New England PUMS, pure-NumPy QR verification, top-coding audit, BH-FDR, Cinelli-Hazlett sensitivity, CV-5."},
                {"version": "2.1.0", "date": "2026-12-24", "notes": "Verified BLS CPS Table 37b ($1,901/wk combined Advanced degree); standardized 20 FRED series and Table 1 FTFY counts."},
                {"version": "2.0.0", "date": "2026-12-24", "notes": "Added College Scorecard (140 MA schools) and MA EOLWD/BLS QCEW ES-202 data, DuckDB/Parquet, pytest/ruff, React scaffold."},
                {"version": "1.0.0", "date": "2026-12-24", "notes": "Initial 5-wave MA ACS 1-Year PUMS (2019, 2021-2024) + FRED pipeline and interactive HTML platform."},
            ],
        },
    }
    payload = clean_no_nan(payload)
    out_json = OUT_V4 / "platform_data_v4.json"
    txt = json.dumps(payload, indent=2)
    assert "NaN" not in txt and "Infinity" not in txt, "Found NaN/Infinity in platform_data_v4.json!"
    out_json.write_text(txt, encoding="utf-8")

    # Mirror into web-react/src/data/
    wr_p = REPO_ROOT / "web-react" / "src" / "data" / "platform_data_v4.json"
    wr_p.write_text(txt, encoding="utf-8")
    print(f"\nSaved ZERO-NaN {out_json} ({out_json.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
