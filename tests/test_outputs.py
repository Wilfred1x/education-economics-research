"""Pytest test suite verifying processed datasets, scripts, statistical invariants, and privacy rules."""
import json
import math
import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
PROC = REPO / "data" / "processed"
RAW = REPO / "data" / "raw"
SCRIPTS = REPO / "scripts"
WEB_DATA = REPO / "web-react" / "src" / "data"


def test_education_earnings_2024_totals():
    df = pd.read_csv(PROC / "education_earnings_2024_ma_vs_us.csv")
    assert len(df) == 6
    assert int(df["prime_n_unweighted"].sum()) == 28508
    assert int(df["ftfy_n"].sum()) == 22821
    assert df["ma_vs_us_ftfy_pct_diff"].gt(0).all()


def test_model_comparison_ordering():
    df = pd.read_csv(PROC / "econometric_model_comparison.csv")
    assert list(df["id"]) == ["M1", "M2", "M3", "M4", "M5", "M6"]
    aic_m1 = float(df.loc[df["id"] == "M1", "aic"].iloc[0])
    aic_m2 = float(df.loc[df["id"] == "M2", "aic"].iloc[0])
    assert aic_m2 < aic_m1  # Categorical credential model improves penalized fit


def test_pumas_and_regions_reconcile():
    pumas = pd.read_csv(PROC / "ma_puma_analysis_2024.csv")
    regs = pd.read_csv(PROC / "ma_region_analysis_2024.csv")
    assert len(pumas) == 54
    assert int(regs["n_pumas"].sum()) == 54
    assert int(regs["worker_n"].sum()) == 28508


def test_nces_scorecard_and_qcew_outputs():
    sc = pd.read_csv(PROC / "ma_college_scorecard_2024.csv")
    qc = pd.read_csv(PROC / "ma_qcew_counties_2024.csv")
    assert len(sc) == 140
    assert len(qc) == 14
    summary = json.loads((PROC / "ma_college_scorecard_summary.json").read_text())
    assert summary["institutions_with_10yr_earnings"] == 126


def test_hypothesis_tests_significant():
    df = pd.read_csv(PROC / "hypothesis_tests_2024.csv")
    assert (df["p_value_log"] < 1e-6).all()


def test_all_v3_v4_scripts_present():
    required = [
        "01_acquire_data.py",
        "02_clean_and_validate.py",
        "03_descriptive_stats.py",
        "04_econometric_models.py",
        "05_acquire_nces_ma_gov.py",
        "06_generate_figures.py",
        "07_build_full_manuscript.py",
        "08_export_duckdb_parquet.py",
        "09_replicate_weights_and_ne.py",
        "10_generate_v3_figures.py",
        "11_build_v3_manuscript.py",
        "12_build_v4_pipeline.py",
        "13_generate_v4_figures_and_pdfs.py",
        "verify_independent.py",
        "test_pipeline.py",
    ]
    for name in required:
        assert (SCRIPTS / name).is_file(), f"Missing script: {name}"


def test_replicate_weights_80_preserved():
    src = (SCRIPTS / "09_replicate_weights_and_ne.py").read_text(encoding="utf-8")
    assert 'range(1, 81)' in src
    assert '4.0 / 80.0' in src
    # Verify logit is unweighted MLE (no weights= argument in smf.logit call)
    match = re.search(r"logit\s*=\s*smf\.logit\((.*?)\)\.fit", src, flags=re.S)
    assert match is not None
    assert "weights=" not in match.group(1)


def test_real_wage_threshold_1000():
    src = (SCRIPTS / "02_clean_and_validate.py").read_text(encoding="utf-8")
    assert 'df["wagp_real2024"] >= 1000' in src


def test_v4_json_subgroups_three_states():
    v4 = json.loads((WEB_DATA / "platform_data_v4.json").read_text(encoding="utf-8"))
    subs = v4["ma_sdr_subgroups"]["subgroups"]
    assert len(subs) == 27
    fdr_sig = [r for r in subs if r["q_bh_fdr"] < 0.05]
    nominal_only = [r for r in subs if r["q_bh_fdr"] >= 0.05 and r["p_raw"] < 0.05]
    inconclusive = [r for r in subs if r["p_raw"] >= 0.05]
    assert len(fdr_sig) == 12
    assert len(nominal_only) == 3
    assert len(inconclusive) == 12
    # Nominal-only 95% CIs must strictly exclude zero
    for r in nominal_only:
        assert r["hp_ci95_lo"] > 0 or r["hp_ci95_hi"] < 0


def test_reconciliation_952_sdr_ci_math():
    v4 = json.loads((WEB_DATA / "platform_data_v4.json").read_text(encoding="utf-8"))
    ne = v4["reconciliation_994_vs_952"]["ne_harmonized_no_region_fe"]
    beta = ne["aa_vs_sc_beta"]
    se = ne["aa_vs_sc_sdr_se"]
    lo = (math.exp(beta - 1.96 * se) - 1.0) * 100.0
    hi = (math.exp(beta + 1.96 * se) - 1.0) * 100.0
    assert abs(lo - ne["aa_vs_sc_ci95_lo"]) < 0.02
    assert abs(hi - ne["aa_vs_sc_ci95_hi"]) < 0.02


def test_national_atlas_51_states_rpp_math():
    df = pd.read_csv(PROC / "v4" / "national_atlas_51_states_2024.csv")
    assert len(df) == 51
    assert df.isna().sum().sum() == 0
    calc_rpp = (df["median_hh_income_nom_2024"] / (df["rpp_2024"] / 100.0)).round(0)
    assert (calc_rpp - df["median_hh_income_rpp_2024"]).abs().max() <= 1.0
    ma = df.loc[df["abbr"] == "MA"].iloc[0]
    assert int(ma["hh_rank_nom"]) == 1
    assert int(ma["hh_rank_rpp"]) == 1


def test_scorecard_v4_debt_missingness():
    raw = json.loads((RAW / "v4" / "ma_college_scorecard_debt_v4.json").read_text(encoding="utf-8"))
    df = pd.DataFrame(raw["results"])
    assert len(df) == 140
    assert int(df["latest.cost.tuition.in_state"].isna().sum()) == 47
    assert int(df["latest.aid.pell_grant_rate"].isna().sum()) == 13
    assert int(df["latest.aid.median_debt.completers.overall"].isna().sum()) == 26
    assert int(df["latest.earnings.10_yrs_after_entry.median"].isna().sum()) == 14
    assert int(df["latest.completion.rate_suppressed.overall"].isna().sum()) == 27


def test_retrospective_plan_terminology():
    txt = (REPO / "docs" / "pre_analysis_plan.md").read_text(encoding="utf-8")
    assert "not externally preregistered" in txt.lower()
    assert "retrospective" in txt.lower()


def test_privacy_no_last_name_or_agency():
    banned = re.compile(r"\b(assolloh|xgate)\b", re.IGNORECASE)
    for folder in ["web-react/src", "docs", "scripts"]:
        for path in (REPO / folder).rglob("*"):
            if path.is_file() and path.suffix in {".ts", ".tsx", ".md", ".py", ".css", ".html"}:
                text = path.read_text(encoding="utf-8", errors="ignore")
                assert not banned.search(text), f"Privacy leak in {path}"
