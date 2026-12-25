#!/usr/bin/env python3
"""
Automated Testing & Validation Suite for the Massachusetts Education & Earnings
Research Pipeline. Checks data integrity, duplicates, missingness, sample-count
reconciliation across CSVs, econometric replication, supplementary NCES/QCEW
checksums, and standalone HTML platform structure.
"""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
PROC = REPO / "data" / "processed"
OUT = REPO.parent.parent / "output"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_checks() -> dict:
    results = []

    def record(test_id: str, category: str, check: str, passed: bool, detail: str):
        results.append({
            "test_id": test_id,
            "category": category,
            "check": check,
            "status": "PASS" if passed else "FAIL",
            "detail": detail,
        })

    # 1. Load microdata
    df = pd.read_csv(PROC / "ma_pums_clean_all_years.csv.gz")
    record("T01", "Pipeline Integrity", "Pooled PUMS row count equals 364,507", len(df) == 364507, f"Observed rows: {len(df):,}")

    years = sorted(df["ACS_YEAR"].unique().tolist())
    record("T02", "Pipeline Integrity", "ACS waves match [2019, 2021, 2022, 2023, 2024] (2020 omitted)", years == [2019, 2021, 2022, 2023, 2024], f"Waves: {years}")

    # 2. Duplicate check
    dups = int(df.duplicated(subset=["ACS_YEAR", "SERIALNO", "SPORDER"]).sum())
    record("T03", "Data Quality", "Zero duplicate (ACS_YEAR, SERIALNO, SPORDER) keys", dups == 0, f"Duplicate rows: {dups}")

    # 3. Missingness check on core analytic sample
    p24 = df[(df["ACS_YEAR"] == 2024) & (df["sample_prime_workers"] == 1)]
    core_cols = ["PWGTP", "AGEP", "SEX", "edu_tier", "edu_years", "pot_exp", "wagp_real2024", "WKHP", "WKWN"]
    null_counts = {c: int(p24[c].isna().sum()) for c in core_cols}
    total_nulls = sum(null_counts.values())
    record("T04", "Data Quality", "Zero missing values in 2024 prime-age analytic core columns", total_nulls == 0, f"Null counts: {null_counts}")

    # 4. Sample totals reconciliation across CSVs
    edu = pd.read_csv(PROC / "education_earnings_2024_ma_vs_us.csv")
    reg = pd.read_csv(PROC / "ma_region_analysis_2024.csv")
    puma = pd.read_csv(PROC / "ma_puma_analysis_2024.csv")
    n_micro = len(p24)
    n_edu = int(edu["prime_n_unweighted"].sum())
    n_reg = int(reg["worker_n"].sum())
    ftfy_micro = int(p24["ftfy"].sum())
    ftfy_edu = int(edu["ftfy_n"].sum())
    record(
        "T05", "Cross-CSV Reconciliation",
        "2024 prime-age N reconciles across microdata, education CSV, and region CSV",
        n_micro == n_edu == n_reg == 28508,
        f"micro={n_micro:,}, edu_csv={n_edu:,}, region_csv={n_reg:,}",
    )
    record(
        "T06", "Cross-CSV Reconciliation",
        "2024 FTFY N reconciles across microdata and education CSV",
        ftfy_micro == ftfy_edu == 22821,
        f"micro_ftfy={ftfy_micro:,}, edu_ftfy={ftfy_edu:,}",
    )
    record(
        "T07", "Geographic Integrity",
        "Official 2020-vintage PUMA count equals 54",
        len(puma) == 54 and int(reg["n_pumas"].sum()) == 54,
        f"puma_csv={len(puma)}, sum(region.n_pumas)={int(reg['n_pumas'].sum())}",
    )

    # 5. Econometric replication check (M1 linear Mincer WLS + HC3)
    w = p24["PWGTP"] / p24["PWGTP"].mean()
    m1 = smf.wls("np.log(wagp_real2024) ~ edu_years + pot_exp + I(pot_exp**2)", data=p24, weights=w).fit(cov_type="HC3")
    comp = pd.read_csv(PROC / "econometric_model_comparison.csv")
    m1_r2_csv = float(comp.loc[comp["id"] == "M1", "r2"].iloc[0])
    diff_r2 = abs(m1.rsquared - m1_r2_csv)
    record(
        "T08", "Econometric Replication",
        "M1 WLS R² replicates stored model comparison CSV within 0.0005",
        diff_r2 < 0.0005,
        f"replicated_R2={m1.rsquared:.4f}, csv_R2={m1_r2_csv:.4f}, abs_diff={diff_r2:.6f}",
    )

    # 6. Supplementary NCES & QCEW checksum verification
    supp_manifest = json.loads((RAW / "acquisition_manifest_supplement.json").read_text())
    all_hash_ok = True
    hash_details = []
    for entry in supp_manifest["datasets"]:
        fp = REPO / entry["file"]
        ok = fp.exists() and sha256_file(fp) == entry["sha256"]
        all_hash_ok = all_hash_ok and ok
        hash_details.append(f"{fp.name}:{'OK' if ok else 'MISMATCH'}")
    record("T09", "Provenance & Checksums", "NCES Scorecard & MA QCEW raw files pass SHA-256 verification", all_hash_ok, ", ".join(hash_details))

    sc = pd.read_csv(PROC / "ma_college_scorecard_2024.csv")
    qc = pd.read_csv(PROC / "ma_qcew_counties_2024.csv")
    record("T10", "Supplementary Data", "MA College Scorecard has 140 institutions & QCEW has 14 counties", len(sc) == 140 and len(qc) == 14, f"scorecard={len(sc)}, qcew_counties={len(qc)}")

    # 7. Interactive HTML platform integrity check
    html_path = OUT / "ma_education_earnings_platform.html"
    if html_path.exists():
        html_txt = html_path.read_text(encoding="utf-8", errors="ignore")
        has_sections = all(k in html_txt.lower() for k in ["executive", "econometric", "methodology", "literature", "reproducibility"])
        has_edu = ("quiz" in html_txt.lower() or "practice" in html_txt.lower()) and "educational" in html_txt.lower()
        has_csv_dl = "csv" in html_txt.lower() and "download" in html_txt.lower()
        record("T11", "Web Platform", "Standalone HTML contains core sections, quiz/education component & CSV download", has_sections and has_edu and has_csv_dl, f"size={len(html_txt):,} bytes, sections={has_sections}, edu={has_edu}, dl={has_csv_dl}")
    else:
        record("T11", "Web Platform", "Standalone HTML exists", False, "Missing ma_education_earnings_platform.html")

    # 8. Manuscript figures check
    fig_dir = REPO / "paper" / "figures"
    figs = sorted(p.name for p in fig_dir.glob("fig*.png")) if fig_dir.exists() else []
    record("T12", "Academic Figures", "All 8 publication-grade figures generated in paper/figures/", len(figs) == 8, f"Found {len(figs)}: {', '.join(figs)}")

    passed = sum(1 for r in results if r["status"] == "PASS")
    report = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "total_checks": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "results": results,
    }
    (PROC / "testing_validation_report.json").write_text(json.dumps(report, indent=2))
    print(f"Validation Suite Complete: {passed}/{len(results)} PASSED")
    for r in results:
        print(f"  [{r['status']}] {r['test_id']} ({r['category']}): {r['check']} -> {r['detail']}")
    return report


if __name__ == "__main__":
    run_checks()
