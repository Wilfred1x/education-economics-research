# The Economic Value of Completing an Associate Degree (v5.2.5)

> **One-click access**
>
> - **Live Interactive Web App & Simulator:** [wilfred1x.github.io/education-economics-research](https://wilfred1x.github.io/education-economics-research/)
> - **Publications (PDF, open directly in the browser):** [Executive Research Brief](https://wilfred1x.github.io/education-economics-research/executive_research_brief.pdf) · [Main Working Paper](https://wilfred1x.github.io/education-economics-research/main_working_paper.pdf) · [Technical Appendix](https://wilfred1x.github.io/education-economics-research/technical_appendix.pdf)
> - **Release & PDF Downloads:** [Published releases on GitHub](https://github.com/Wilfred1x/education-economics-research/releases)

**Author:** Wilfred Assolloh  
**Affiliation:** Bunker Hill Community College  
**Contact:** wilfred.assolloh@bhcc.edu  
**Disclosure:** Wilfred Assolloh is the named author and directs the project’s research focus, requested revisions, and release decisions. AI-assisted tools contributed to programming, debugging, statistical implementation, numerical cross-checks, drafting, and publication preparation. Massachusetts and New England analyses use ACS PUMS microdata; the National Atlas uses published aggregate data, not individual microdata.
**Platform Version:** 5.2.5 (December 31, 2026) · **Working Paper / Model Version:** v4.0 (v5.2 Disclosures) · **Status:** Unpublished Working Paper
**License:** MIT (`Copyright (c) 2026 Wilfred Assolloh`)  
**Current publications (PDF + editable DOCX):** `paper/output/executive_research_brief.pdf`, `paper/output/main_working_paper.pdf`, and `paper/output/technical_appendix.pdf`  
**Archived prior PDFs:** `paper/archive/ma_education_earnings_manuscript_v4.pdf` and `paper/archive/MA_Research_Brief_1_AA_vs_Some_College.pdf`

Reproducible applied economics research project, working paper, policy brief, and public-facing React/TypeScript/Vite static research platform deployed via GitHub Pages.

## What's New in v5.2.5

Correction-only maintenance: chart accessibility, retrospective inclusion and inference disclosures, executive summary, author/AI attribution, CSV export labels and fields, FDR definition, and regenerated publication metadata. Verified statistical outputs are unchanged from v5.2.4.

## Historical changes in v5.2.0

Version 5.2.0 synchronizes all website disclosures, regenerated Google Drive PDFs, test invariants, and repository documentation without altering the underlying verified **v4.0** empirical estimates:

- **National Atlas & FRED Source Accuracy:** Clarifies that `MEHOINUS{ST}A672N` is U.S. Census **CPS ASEC** real median household income in **constant 2025 C-CPI-U dollars** via FRED (not nominal 2024 USD and not ACS), distinct from **individual worker earnings** in the MA/NE regressions.
- **Statistical & Model Disclosures:** Reconciles Massachusetts `+9.52%` (`[+4.99%, +14.25%]` SDR-80, `SE = 0.02157` vs. `[+4.27%, +15.03%]` HC3, implied `SE ≈ 0.02505`), documents that the employment Logit (`OR = 1.993`) is **unweighted MLE** (`smf.logit`, no `weights=`) while the LPM (`+11.11 pp`, SDR SE `0.96 pp`) uses `PWGTP` + 80-rep SDR, specifies the exact `wagp_real2024 >= $1,000` cutoff, and uses **3-state BH-FDR** subgroup labeling (`12` Significant, `3` Nominal only where `p < 0.05` and CI excludes zero but fails BH-FDR, `12` Inconclusive).
- **Wording & Retrospective Spec:** Replaces `"steadier employment"` / `"employment stability"` with `"higher probability of employment"`, updates `docs/pre_analysis_plan.md` to **Retrospective Analysis Specification** (explicitly not externally preregistered), and updates the Education Simulator to **exact Fisher real discounting**.
- **Expanded Tests & Restored Scripts:** Restores `scripts/09`–`13` and `scripts/verify_independent.py` on `main`, adds `data/raw/v4/` and `data/processed/v3/`–`v4/` outputs, and expands `tests/test_outputs.py` to **23 automated invariant & privacy checks**.
- **Academic Dark Mode Default:** Soft charcoal backgrounds (`#14181F` / `#1C222B` / `#252C38`), off-white text (`#E6E9EF` / `#A3B0C2`), subtle borders (`#2D3543`), serif headings, calm teal (`#2DA89E`) and amber (`#D99B26`) accents, and `color-scheme: dark`.

## Repository Layout

- `web-react/src/` — React/TypeScript/Vite platform (`App.tsx`, `constants.ts`, `utils.ts`, `components/`, `pages/`, `data/`)
- `scripts/` — Full pipeline scripts (`01`–`13`, `verify_independent.py`, `test_pipeline.py`)
- `tests/test_outputs.py` — 26 pytest invariant, statistical, missingness, sensitivity, winsorization, publication-sync, and privacy checks
- `docs/` — Methodology & Retrospective Analysis Specification (`docs/pre_analysis_plan.md`)
- `paper/` — Current academic publications in `paper/output/`, sources in `paper/publications/`, archive in `paper/archive/`, and bibliography (`references.bib`)
- `data/raw/v4/` — Committed FRED/BEA state series and College Scorecard debt/tuition JSON snapshot
- `data/processed/v3/`, `data/processed/v4/` — Committed verified regression, subgroup, robustness, and atlas outputs

## Quickstart & Reproducibility

**Verify saved outputs, lint, tests, and website build (works out of the box after cloning):**

```bash
git clone https://github.com/Wilfred1x/education-economics-research.git
cd education-economics-research
make all   # runs ruff lint, 26/26 pytest checks on saved outputs, and Vite production build
python3 scripts/14_build_academic_publications.py   # rebuilds the three current PDFs and DOCX files
```

**Full regeneration from raw Census ACS 1-Year PUMS microdata:**

Multi-MB raw Census PUMS `.csv.gz` files (including 80 replicate weights `PWGTP1`–`PWGTP80` for Massachusetts) are omitted from git due to file size limits. `make all` verifies the **committed saved outputs** rather than re-downloading or re-estimating from raw microdata. Download, preparation, pinned Python versions, regeneration commands, and the independent NumPy verification log are in [`docs/reproducibility.md`](docs/reproducibility.md). To regenerate from scratch:

```bash
make acquire    # lists exact required PUMS filenames, paths, and Census download URL
# download and prepare the files listed in docs/reproducibility.md
python3 scripts/02_clean_and_validate.py
python3 scripts/03_descriptive_stats.py
python3 scripts/04_econometric_models.py
make reproduce  # runs scripts 09 -> 12 -> verify_independent -> figures -> pytest
python3 scripts/14_build_academic_publications.py  # rebuilds PDFs + DOCX and syncs web-react/public/
```

## Methodological Disclosure

**Subgroup inference correction:** Age and sex subgroup estimates use a reduced model (potential experience, its square, usual weekly hours, and sex except in sex-specific models). The original between-group Wald tests used a zero-covariance approximation; corrected inference uses the difference within each paired Census replicate. The full regeneration from original Census files yields age p = 0.3727 and sex p = 0.7408; both contrasts remain statistically inconclusive. ACS does not observe degree-completion dates, so age differences cannot measure earnings trajectories since graduation.


All regression estimates reflect observational cross-sectional associations adjusted for observed covariates—not causal treatment effects, employment stability over time, or measures of intergenerational economic mobility.
