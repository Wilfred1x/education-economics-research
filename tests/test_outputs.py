"""Pytest test suite verifying processed datasets, reconciliation, and supplementary sources."""
import json
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
PROC = REPO / "data" / "processed"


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
    assert aic_m2 < aic_m1  # Sheepskin model improves penalized fit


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
