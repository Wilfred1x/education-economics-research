"""Pytest test suite verifying processed datasets, scripts, statistical invariants, and privacy rules."""
import json
import math
import re
import runpy
from pathlib import Path

import numpy as np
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


def test_hypothesis_tests_valid_p_values():
    df = pd.read_csv(PROC / "hypothesis_tests_2024.csv")
    assert df["p_value_log"].between(0, 1).all()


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
    assert len(fdr_sig) + len(nominal_only) + len(inconclusive) == len(subs)
    assert len(fdr_sig) == v4["ma_sdr_subgroups"]["significant_count_fdr05"]
    for r in subs:
        expected = ("Significant (FDR q<0.05)" if r["q_bh_fdr"] < 0.05 else
                    "Nominal only (p<0.05; FDR q>=0.05)" if r["p_raw"] < 0.05 else "Inconclusive / Null")
        assert r["status"] == expected
    for w in v4["ma_sdr_subgroups"]["wald_difference_tests"]:
        assert w["method"] == "paired_sdr_80"
        assert math.isclose(w["p_value"], math.erfc(abs(w["z"]) / math.sqrt(2)), abs_tol=0.0005)



def test_paired_sdr_subgroup_contrast():
    paired = runpy.run_path(str(SCRIPTS / "12_build_v4_pipeline.py"))["paired_sdr_contrast"]
    # Common replicate perturbations cancel in the difference, unlike an independent-SE test.
    shared = np.tile([-0.01, 0.01], 40)
    extra = np.tile([-0.02, 0.02], 40)
    d, se = paired(0.14, 0.08, 0.14 + shared + extra, 0.08 + shared)
    assert math.isclose(d, 0.06)
    assert math.isclose(se, 0.04)
    _, se_common = paired(0.14, 0.08, 0.14 + shared, 0.08 + shared)
    assert math.isclose(se_common, 0.0, abs_tol=1e-12)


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


def test_trimmed_outliers_final_sample_thresholds():
    src = (SCRIPTS / "04_econometric_models.py").read_text(encoding="utf-8")
    assert 'df24["wagp_real2024"].quantile(0.005)' in src
    assert 'df24["wagp_real2024"].quantile(0.995)' in src
    assert "wage_outlier_low" not in src
    df = pd.read_csv(PROC / "robustness_checks.csv")
    row = df.loc[df["specification"] == "Trimmed Outliers (0.5%-99.5%)"].iloc[0]
    assert int(row["n_obs"]) == 28365
    assert abs(float(row["associate_pct"]) - 17.63) < 1e-9


def test_weeks_worked_m3_sdr_specification():
    v4 = json.loads((WEB_DATA / "platform_data_v4.json").read_text(encoding="utf-8"))
    wk = v4["weeks_worked_model"]
    assert int(wk["n_obs"]) == 28508
    assert abs(float(wk["aa_vs_sc_hp_pct"]) - 9.79) < 1e-9
    assert abs(float(wk["aa_vs_sc_ci95_lo"]) - 5.59) < 1e-9
    assert abs(float(wk["aa_vs_sc_ci95_hi"]) - 14.17) < 1e-9
    assert abs(float(wk["aa_vs_hs_hp_pct"]) - 16.98) < 1e-9
    assert abs(float(wk["aa_vs_hs_ci95_lo"]) - 11.94) < 1e-9
    assert abs(float(wk["aa_vs_hs_ci95_hi"]) - 22.24) < 1e-9
    assert abs(float(wk["r2"]) - 0.4906) < 1e-9
    assert "ln_wkwn" in wk["formula"]
    csv_path = PROC / "v4" / "ma_2024_m3_weeks_worked_sdr.csv"
    saved = pd.read_csv(csv_path).iloc[0]
    assert int(saved["n_obs"]) == 28508
    src = (SCRIPTS / "12_build_v4_pipeline.py").read_text(encoding="utf-8")
    assert "ln_wkwn" in src
    assert "range(1, 81)" in src or "PWGTP1" in src


def test_privacy_no_agency():
    banned = re.compile(r"\bxgate\b", re.IGNORECASE)
    for folder in ["web-react/src", "docs", "scripts"]:
        for path in (REPO / folder).rglob("*"):
            if path.is_file() and path.suffix in {".ts", ".tsx", ".md", ".py", ".css", ".html"}:
                text = path.read_text(encoding="utf-8", errors="ignore")
                assert not banned.search(text), f"Privacy leak in {path}"

def test_verified_utility_codes():
    map_ind = runpy.run_path(str(SCRIPTS / "12_build_v4_pipeline.py"))["map_ind_group"]
    assert set(map_ind(pd.Series([570, 580, 590, 670, 680, 690]))) == {"Trade, Transport & Utilities"}


def test_region_mapping_unknown_rejected():
    import pytest
    region = runpy.run_path(str(SCRIPTS / "02_clean_and_validate.py"))["map_ma_region_2020"]
    with pytest.raises(ValueError):
        region("PUMA 99999")


def test_publication_pdfs_match_site():
    for name in ("executive_research_brief", "main_working_paper", "technical_appendix"):
        filename = name + ".pdf"
        rendered = (REPO / "paper" / "output" / filename).read_bytes()
        assert rendered.startswith(b"%PDF-")
        assert rendered == (REPO / "web-react" / "public" / filename).read_bytes()
        html = (REPO / "paper" / "publications" / (name + ".html")).read_text()
        assert "file:///" not in html


def test_cinelli_hazlett_wls_consistency():
    from scipy import stats

    v3 = json.loads((PROC / "v3" / "platform_data_v3.json").read_text(encoding="utf-8"))
    v3_web = json.loads((WEB_DATA / "platform_data_v3.json").read_text(encoding="utf-8"))
    assert v3["m3_associate_vs_some_college"] == v3_web["m3_associate_vs_some_college"]
    v4 = json.loads((PROC / "v4" / "platform_data_v4.json").read_text(encoding="utf-8"))
    assert v4["econometrics_lab"]["sensitivity_wls_approx"] == {
        k: v3["m3_associate_vs_some_college"]["sensitivity_" + k]
        for k in ("aa_vs_hs", "aa_vs_sc")
    }

    src = (SCRIPTS / "09_replicate_weights_and_ne.py").read_text(encoding="utf-8")
    assert "cinelli_hazlett_rv(b0[i_aa] / se_sdr[i_aa]" not in src
    assert "cinelli_hazlett_rv(t_diff," not in src

    for key in ("sensitivity_aa_vs_hs", "sensitivity_aa_vs_sc"):
        s = v3["m3_associate_vs_some_college"][key]
        assert s["method"] == "conventional_wls_approximation"
        t_val = float(s["wls_t"])
        df_r = int(s["df_resid"])
        assert df_r == 28487
        expected_r2 = (t_val ** 2) / (t_val ** 2 + df_r)
        expected_f = abs(t_val) / math.sqrt(df_r)
        expected_rv = 0.5 * (math.sqrt(expected_f ** 4 + 4 * expected_f ** 2) - expected_f ** 2)
        f_crit = abs(float(stats.t.ppf(0.025, df_r - 1))) / math.sqrt(df_r - 1)
        fqa = expected_f - f_crit
        expected_rv_a05 = 0.0 if fqa <= 0 else 0.5 * (math.sqrt(fqa ** 4 + 4 * fqa ** 2) - fqa ** 2)
        assert math.isclose(s["partial_r2"], expected_r2, abs_tol=1e-5)
        assert math.isclose(s["rv_q1"], expected_rv, abs_tol=1e-4)
        assert math.isclose(s["rv_q1_a05"], expected_rv_a05, abs_tol=1e-4)


def test_winsor99_zero_affected_disclosure():
    v3 = json.loads((PROC / "v3" / "platform_data_v3.json").read_text(encoding="utf-8"))
    tc = v3["topcoding_audit"]
    assert tc["max_real2024_wagp"] == 751285.0
    assert tc["p99_real2024_wagp"] == tc["max_real2024_wagp"]
    assert tc["p99_real2024_wagp_weighted"] == tc["max_real2024_wagp"]
    assert tc["n_winsorized_99"] == 0
    assert tc["n_winsorized_99_weighted"] == 0
    assert tc["winsor99_provides_additional_evidence"] is False
    assert tc["n_at_max"] == 371
    assert tc["n_excl_top"] == 28137
    assert "no additional robustness evidence" in tc["winsor99_disclosure"].lower()
    assert "1.113% weighted" in tc["winsor99_disclosure"]
    v4 = json.loads((PROC / "v4" / "platform_data_v4.json").read_text(encoding="utf-8"))
    assert v4["econometrics_lab"]["topcoding_audit"] == tc


def test_version_v525_metadata_synchronized():
    assert "version: 5.2.5" in (REPO / "CITATION.cff").read_text(encoding="utf-8")
    assert "date-released: 2026-12-31" in (REPO / "CITATION.cff").read_text(encoding="utf-8")
    assert 'version = "5.2.5"' in (REPO / "pyproject.toml").read_text(encoding="utf-8")
    pkg = json.loads((REPO / "web-react" / "package.json").read_text(encoding="utf-8"))
    assert pkg["version"] == "5.2.5"
    constants = (REPO / "web-react" / "src" / "constants.ts").read_text(encoding="utf-8")
    assert "PLATFORM_VERSION = '5.2.5'" in constants
    for name in ("executive_research_brief", "main_working_paper", "technical_appendix"):
        html = (REPO / "paper" / "publications" / f"{name}.html").read_text(encoding="utf-8")
        assert "Platform v5.2.5" in html


def test_chart_accessibility_distinguishes_adjusted_and_unadjusted():
    ui = (REPO / "web-react/src/components/ui.tsx").read_text()
    findings = (REPO / "web-react/src/pages/FindingsPage.tsx").read_text()
    assert "const statusText = !showThreeStateLegend" in ui
    assert "Unadjusted 95% CI excludes zero." in ui
    assert "Unadjusted 95% CI includes zero." in ui
    assert "Significant after BH-FDR correction (q < 0.05)." in ui
    assert findings.count("showThreeStateLegend") == 1


def test_export_schema_and_fdr_definition():
    explorer = (REPO / "web-react/src/pages/ExplorerPage.tsx").read_text()
    assert "median_hh_income_constant_2025_usd_before_rpp: median_hh_income_nom_2024" in explorer
    assert "median_hh_income_constant_2025_usd_rpp_adjusted: median_hh_income_rpp_2024" in explorer
    assert "hh_rank_before_rpp: hh_rank_nom" in explorer
    assert "simScenarios.map(({ id, label, yrsSchool, baseWage, npv, netVsHs, mcP10, mcP90, breakEven })" in explorer
    constants = (REPO / "web-react/src/constants.ts").read_text()
    assert "expected proportion of false discoveries among rejected hypotheses" in constants
    assert "independent or appropriately positively dependent" in constants


def test_documentation_and_author_disclosure_consistency():
    plan = (REPO / "docs/pre_analysis_plan.md").read_text()
    assert all(term in plan for term in ("WKHP > 0", "WKWN > 0", "zero observations", "not externally preregistered", "Holm"))
    summary = (REPO / "docs/executive_summary.md").read_text()
    assert "+9.94%" in summary and "[+5.35%, +14.74%]" in summary
    assert "not adjusted for regional prices" in summary
    for name in ("executive_research_brief", "main_working_paper", "technical_appendix"):
        html = (REPO / "paper/publications" / f"{name}.html").read_text()
        assert "AI-assisted tools contributed" in html
        assert "National Atlas uses published aggregate data" in html
        assert "sole author responsible" not in html
