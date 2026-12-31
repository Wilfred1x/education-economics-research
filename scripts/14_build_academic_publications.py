"""
14_build_academic_publications.py
Builds the executive brief, main working paper, and technical appendix
from verified repository outputs. Does not re-estimate statistical models.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pandas as pd
import pypdf
import weasyprint

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper.publications.figures import (  # noqa: E402
    forest_main_specs,
    median_earnings_bars,
    new_england_forest,
    percentile_gaps,
    robustness_forest,
    subgroup_forest,
)
from paper.publications.html_docs import appendix_html, brief_html, paper_html  # noqa: E402
from paper.publications.html_to_docx import html_file_to_docx  # noqa: E402

OUT_DIR = REPO_ROOT / "paper" / "output"
SRC_DIR = REPO_ROOT / "paper" / "publications"
FIG_DIR = SRC_DIR / "figures"
ARCHIVE_DIR = REPO_ROOT / "paper" / "archive"
CSS_PATH = SRC_DIR / "academic.css"


def load_context() -> dict:
    v4 = json.loads((REPO_ROOT / "data/processed/v4/platform_data_v4.json").read_text(encoding="utf-8"))
    v3 = json.loads((REPO_ROOT / "data/processed/v3/platform_data_v3.json").read_text(encoding="utf-8"))
    desc = {r["edu_tier"]: r for r in v3["descriptive_2024_sdr"]}
    emp_by = {r["edu_tier"]: r for r in v3["employment_selection_2024"]["by_edu"]}
    robust = {r["spec_id"]: r for r in v4["econometrics_lab"]["robustness_matrix"]}
    m3_aa = [
        c
        for c in v4["econometrics_lab"]["models_sdr"]["M3"]["coefficients"]
        if "Associate Degree" in c["term"]
    ][0]
    headline = json.loads((REPO_ROOT / "data/processed/headline_summary.json").read_text(encoding="utf-8"))
    regions = pd.read_csv(REPO_ROOT / "data/processed/ma_region_analysis_2024.csv").to_dict("records")
    quantiles = pd.read_csv(REPO_ROOT / "data/processed/v3/ma_2024_quantile_5pct.csv").to_dict("records")
    return {
        "v4": v4,
        "v3": v3,
        "m3": v4["reconciliation_994_vs_952"]["m3_with_region_fe"],
        "rec": v4["reconciliation_994_vs_952"],
        "weeks": v4["weeks_worked_model"],
        "emp": v4["employment_model_verified"],
        "aasc": v3["m3_associate_vs_some_college"],
        "n_raw": v4["meta"]["sample_sizes"]["ma_2024_raw_rows"],
        "n_emp": v4["meta"]["sample_sizes"]["ma_2024_age_25_64_all"],
        "n_workers": v4["meta"]["sample_sizes"]["ma_2024_prime_workers_n"],
        "n_ftfy": v4["meta"]["sample_sizes"]["ma_2024_ftfy_n"],
        "n_pooled": v4["meta"]["sample_sizes"]["pooled_all_rows_2019_2024"],
        "n_pooled_workers": v3["multiyear_audit"]["pooled_prime_worker_rows"],
        "hourly_sc": robust["R6"]["aa_vs_sc_hp"],
        "hourly_sc_lo": robust["R6"]["aa_vs_sc_ci"][0],
        "hourly_sc_hi": robust["R6"]["aa_vs_sc_ci"][1],
        "ftfy_sc": robust["R5"]["aa_vs_sc_hp"],
        "ftfy_sc_lo": robust["R5"]["aa_vs_sc_ci"][0],
        "ftfy_sc_hi": robust["R5"]["aa_vs_sc_ci"][1],
        "unweighted_sc": robust["R3"]["aa_vs_sc_hp"],
        "hc3_sc_lo": robust["R2"]["aa_vs_sc_ci"][0],
        "hc3_sc_hi": robust["R2"]["aa_vs_sc_ci"][1],
        "aa_hs": m3_aa["hp_pct"],
        "aa_hs_lo": m3_aa["hp_ci95_lo"],
        "aa_hs_hi": m3_aa["hp_ci95_hi"],
        "aa_ftfy_med": desc["Associate Degree"]["ftfy_median"],
        "sc_ftfy_med": desc["Some College, No Degree"]["ftfy_median"],
        "hs_ftfy_med": desc["High School / GED"]["ftfy_median"],
        "ba_plus": headline["ba_plus_share_pct_2024"],
        "aa_share": headline["aa_share_pct_2024"],
        "emp_aa": emp_by["Associate Degree"]["emp_rate_pct"],
        "emp_sc": emp_by["Some College, No Degree"]["emp_rate_pct"],
        "emp_hs": emp_by["High School / GED"]["emp_rate_pct"],
        "emp_by_edu": v3["employment_selection_2024"]["by_edu"],
        "m3_coefs": v4["econometrics_lab"]["models_sdr"]["M3"]["coefficients"],
        "robust": v4["econometrics_lab"]["robustness_matrix"],
        "subgroups": v4["ma_sdr_subgroups"]["subgroups"],
        "wald_tests": v4["ma_sdr_subgroups"]["wald_difference_tests"],
        "ne": v4["ne_comparison"],
        "atlas": v4["national_atlas"],
        "regions": regions,
        "quantiles": quantiles,
        "percentiles": v4["weighted_percentile_gaps"],
        "scorecard": v4["scorecard_debt"],
        "desc": desc,
        "npv_base": 172916,
        "npv_cons": 89521,
        "npv_opt": 245741,
    }


def archive_superseded() -> None:
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    for name in (
        "ma_education_earnings_manuscript_v4.pdf",
        "MA_Research_Brief_1_AA_vs_Some_College.pdf",
    ):
        src = OUT_DIR / name
        if src.exists():
            dest = ARCHIVE_DIR / name
            if dest.exists():
                dest.unlink()
            shutil.move(str(src), str(dest))
    html_src = REPO_ROOT / "paper" / "manuscript_v4.html"
    if html_src.exists():
        dest = ARCHIVE_DIR / "manuscript_v4.html"
        if dest.exists():
            dest.unlink()
        shutil.move(str(html_src), str(dest))


def render_pdf(html_path: Path, pdf_path: Path, title: str) -> int:
    weasyprint.HTML(filename=str(html_path), base_url=str(html_path.parent)).write_pdf(str(pdf_path))
    reader = pypdf.PdfReader(str(pdf_path))
    writer = pypdf.PdfWriter()
    writer.append(reader)
    writer.add_metadata(
        {
            "/Title": title,
            "/Author": "Wilfred Assolloh, Bunker Hill Community College",
            "/Subject": "Bunker Hill Community College",
            "/Creator": "Wilfred Assolloh",
        }
    )
    with pdf_path.open("wb") as handle:
        writer.write(handle)
    return len(pypdf.PdfReader(str(pdf_path)).pages)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ctx = load_context()

    fig_forest = FIG_DIR / "fig_main_specs_forest.png"
    fig_medians = FIG_DIR / "fig_ftfy_medians.png"
    fig_sub = FIG_DIR / "fig_subgroups_forest.png"
    fig_robust = FIG_DIR / "fig_robustness_forest.png"
    fig_ne = FIG_DIR / "fig_new_england_forest.png"
    fig_pct = FIG_DIR / "fig_percentile_gaps.png"

    forest_main_specs(
        fig_forest,
        [
            {
                "label": "Annual earnings (M3)",
                "est": ctx["m3"]["aa_vs_sc_hp_pct"],
                "lo": ctx["m3"]["aa_vs_sc_ci95_lo"],
                "hi": ctx["m3"]["aa_vs_sc_ci95_hi"],
                "primary": True,
            },
            {
                "label": "M3 + ln(WKWN)",
                "est": ctx["weeks"]["aa_vs_sc_hp_pct"],
                "lo": ctx["weeks"]["aa_vs_sc_ci95_lo"],
                "hi": ctx["weeks"]["aa_vs_sc_ci95_hi"],
            },
            {
                "label": "Hourly earnings",
                "est": ctx["hourly_sc"],
                "lo": ctx["hourly_sc_lo"],
                "hi": ctx["hourly_sc_hi"],
            },
            {
                "label": "Full-time, full-year",
                "est": ctx["ftfy_sc"],
                "lo": ctx["ftfy_sc_lo"],
                "hi": ctx["ftfy_sc_hi"],
            },
        ],
    )
    order = [
        "Less than High School",
        "High School / GED",
        "Some College, No Degree",
        "Associate Degree",
        "Bachelor's Degree",
        "Graduate / Professional",
    ]
    median_earnings_bars(
        fig_medians,
        ["LTHS", "HS/GED", "Some college", "Associate", "Bachelor's", "Graduate"],
        [ctx["desc"][k]["ftfy_median"] for k in order],
    )
    subgroup_forest(fig_sub, ctx["subgroups"])
    robustness_forest(fig_robust, ctx["robust"])
    new_england_forest(fig_ne, ctx["ne"])
    percentile_gaps(fig_pct, ctx["percentiles"])

    css_href = CSS_PATH.relative_to(SRC_DIR).as_posix()
    brief_html_path = SRC_DIR / "executive_research_brief.html"
    paper_html_path = SRC_DIR / "main_working_paper.html"
    appendix_html_path = SRC_DIR / "technical_appendix.html"
    brief_html_path.write_text(
        brief_html(ctx, css_href, fig_forest.relative_to(SRC_DIR).as_posix(), fig_medians.relative_to(SRC_DIR).as_posix()),
        encoding="utf-8",
    )
    paper_html_path.write_text(
        paper_html(ctx, css_href, fig_forest.relative_to(SRC_DIR).as_posix()),
        encoding="utf-8",
    )
    appendix_html_path.write_text(
        appendix_html(
            ctx,
            css_href,
            {
                "robust": fig_robust.relative_to(SRC_DIR).as_posix(),
                "subgroups": fig_sub.relative_to(SRC_DIR).as_posix(),
                "ne": fig_ne.relative_to(SRC_DIR).as_posix(),
                "percentiles": fig_pct.relative_to(SRC_DIR).as_posix(),
                "medians": fig_medians.relative_to(SRC_DIR).as_posix(),
            },
        ),
        encoding="utf-8",
    )

    archive_superseded()

    pages = {
        "executive_research_brief.pdf": render_pdf(
            brief_html_path,
            OUT_DIR / "executive_research_brief.pdf",
            "The Economic Value of Completing an Associate Degree: Executive Research Brief",
        ),
        "main_working_paper.pdf": render_pdf(
            paper_html_path,
            OUT_DIR / "main_working_paper.pdf",
            "The Economic Value of Completing an Associate Degree: Academic Working Paper",
        ),
        "technical_appendix.pdf": render_pdf(
            appendix_html_path,
            OUT_DIR / "technical_appendix.pdf",
            "The Economic Value of Completing an Associate Degree: Technical Appendix",
        ),
    }

    html_file_to_docx(
        brief_html_path,
        OUT_DIR / "executive_research_brief.docx",
        "Executive Research Brief",
        "The Economic Value of Completing an Associate Degree: Executive Research Brief",
    )
    html_file_to_docx(
        paper_html_path,
        OUT_DIR / "main_working_paper.docx",
        "Academic Working Paper",
        "The Economic Value of Completing an Associate Degree: Academic Working Paper",
    )
    html_file_to_docx(
        appendix_html_path,
        OUT_DIR / "technical_appendix.docx",
        "Technical and Statistical Appendix",
        "The Economic Value of Completing an Associate Degree: Technical and Statistical Appendix",
    )

    for name, n_pages in pages.items():
        shutil.copyfile(OUT_DIR / name, REPO_ROOT / "web-react" / "public" / name)
        print(f"Wrote {OUT_DIR / name}: {n_pages} pages")
    for name in (
        "executive_research_brief.docx",
        "main_working_paper.docx",
        "technical_appendix.docx",
    ):
        print(f"Wrote {OUT_DIR / name}")


if __name__ == "__main__":
    main()
