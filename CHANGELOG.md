# Changelog

All notable changes to this applied economics research project are documented here.

## [5.2.5] - 2026-12-31
### Corrected
- Scoped BH-FDR accessibility text to the 27 subgroup tests; robustness and New England charts describe unadjusted confidence intervals.
- Reconciled retrospective sample restrictions, historical versus current multiple-testing methods, and zero-observation winsorization; updated executive summary with the +9.94% primary SDR estimate and benchmark comparability limitations.
- Distinguished the named author's project direction from AI-assisted implementation, cross-checking, drafting and publication preparation; National Atlas uses aggregate data, not microdata.
- Exported National Atlas income with constant-2025-dollar labels and simulator scenario results without internal functions or styling fields.
- Corrected the FDR definition and synchronized current version metadata, regenerated the three PDF/DOCX publications, preserved source hyperlinks in DOCX, and retained historical archives.
- No statistical estimates, model specifications, datasets, or website design changed.

## [5.2.4] - 2026-12-31

- **Cinelli–Hazlett sensitivity audit:** Corrected `scripts/09_replicate_weights_and_ne.py` to compute `RV_{q=1}` and `RV_{q=1,α=0.05}` from consistent conventional WLS `t`-statistics and residual degrees of freedom (`df = 28,487`) from the same M3 model, replacing the earlier mixed SDR-`t` / WLS-`df` calculation (AA vs. HS: `RV_{q=1} = 5.17%`, `RV_{q=1,α=0.05} = 4.06%`; AA vs. SC: `RV_{q=1} = 2.89%`, `RV_{q=1,α=0.05} = 1.75%`). Official 80-replicate Census SDR inference is preserved unchanged for all primary earnings estimates.
- **99th-percentile winsorization disclosure:** Verified against authentic 2024 MA ACS 1-Year PUMS data that both the unweighted and weighted 99th percentiles equal the maximum observed adjusted wage (`$751,285.00`, corresponding to the `$740,000` Census top-code replacement covering 371 records / `1.301%` unweighted). Winsorizing at the 99th percentile alters 0 observations and provides no additional robustness evidence; disclosed across JSON, website, docs, and publications while preserving the active top-code exclusion check (`N = 28,137`).
- **Methods disclosure:** States the positive hours/weeks sample restrictions and distinguishes the normal-approximation confidence intervals from the conservative t(80) coefficient p-values and normal-reference paired Wald tests.
- **Metadata, tests & publications:** Updated `CITATION.cff` (`version: 5.2.4`, `date-released: 2026-12-31`), `pyproject.toml`, `web-react/package.json`, `README.md` test counts, and `docs/reproducibility.md`; added targeted regression tests; regenerated all three PDF and DOCX academic publications.

## [5.2.3] - 2026-12-31

- Paired 80-replicate subgroup contrasts; independent NumPy QR verification.
- Corrected 2024 utility industry classification and official wage top-code threshold/replacement terminology.
- Reject unknown PUMAs rather than assigning them to Central & Western MA.
- Regenerated academic publications; PR CI includes a frontend build without deployment.

## [5.2.2] - 2026-12-27
### Changed
- Public contact email is now `wilfred.assolloh@bhcc.edu` on the website, citation metadata, and regenerated publications.

## [5.2.1] - 2026-12-26
### Changed
- Final review corrections: author attribution is Wilfred Assolloh, Bunker Hill Community College; the Learning Lab subgroup quiz matches the 12 / 3 / 12 Benjamini-Hochberg classification; Findings states that the full-time, full-year companion restricts the sample from 28,508 to 22,821; and the ACS some-college category is described without implying permanent college abandonment.
- Academic publication suite: current executive research brief, main working paper, and technical appendix remain available as PDF and DOCX in `paper/output/`, with clickable brief links, HC3 labeling for New England intervals, suppressed Scorecard fields shown as em dashes, and Cinelli–Hazlett interpretation.
- Pre-outreach website polish: mobile navigation overflow fix, Vite bundle split, employment and simulated NPV comparison groups labeled against high school or GED, favicon, and Open Graph / Twitter preview tags.
- One-click access: the README now links the live web app and the three publication PDFs at the top of the repository.

## [5.2.0] - 2026-12-25
### Changed & Fixed (Final Remaining Corrections)
- **Weeks-worked specification:** Added `ln(WKWN)` to the existing M3 regression with 80-replicate SDR standard errors. Reproduced `N = 28,508`, associate vs. some college `+9.79%` `[+5.59%, +14.17%]`, associate vs. high school `+16.98%` `[+11.94%, +22.24%]`, and `R² = 0.4906`. The earnings association remains positive and similar after controlling for weeks worked.
- **Legacy trimming:** `scripts/04_econometric_models.py` now computes 0.5th/99.5th percentile thresholds from the final 2024 regression sample. The trimmed model reproduces `N = 28,365` and `+17.63%` associate versus high school.
- **Interpretation, labeling, and transparency:** Results are described as conditional earnings associations; simulated NPV scenarios are kept separate from empirical findings and are not treated as confidence intervals; National Atlas income labels use real median household income in constant 2025 dollars, before regional price adjustment; the current manuscript and statistical release are identified; author contributions are disclosed.
- **Reproducibility:** Documented Census download/preparation, pinned Python versions, regeneration commands, and independent NumPy verification in `docs/reproducibility.md`.

### Changed & Fixed (Final Checklist Release)
- **Homepage Structure:** Centered Overview on the single research question and 3 headline findings (earnings, employment probability, simulated net economic value); labeled 27 subgroups as Appendix and secondary models/New England as Supplementary.
- **NPV Simulator Presets:** Added Conservative/Baseline/Optimistic presets with no debt double-counting.
- **Earnings Specifications & BLS Context:** Presented annual, hourly, and FTFY earnings side by side with contextual BLS labeling.
- **Terminology & Data Hygiene:** Replaced sheepskin phrasing with observed credential-completion premium terminology across active docs, scripts, tests, and processed outputs; fixed legacy `wage_outlier_high` flag scoping to `worker_mask` in `scripts/02_clean_and_validate.py`; updated MEHOINUS series labels in `scripts/01_acquire_data.py` to constant 2025 C-CPI-U dollars via FRED.
- **Archive & Version Sync:** Archived v1.0 `paper/manuscript.md` to `paper/archive/manuscript_v1.0.md` with updated `paper/README.md`, and synchronized version `5.2.0` across `web-react/package.json`, `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and `web-react/src/constants.ts`.

## [5.1.0] - 2026-12-25

### Fixed & Clarified (Final Corrections Release — No New Models or Datasets)
- **Statistical Accuracy:** Explicitly labeled the standard error basis for both Massachusetts `+9.52%` confidence intervals (`[+4.99%, +14.25%]` using 80-replicate Census SDR `SE = 0.021569` in Methodology & Model R4 vs. `[+4.27%, +15.03%]` in the harmonized New England comparison table, `se_type` not stored in table JSON, implied `SE ≈ 0.02505`).
- **Multiple-Testing Clarity:** Distinguished `p_raw < 0.05` (15 of 27 subgroups) from Benjamini-Hochberg FDR `q_BH < 0.05` (12 of 27 subgroups) in Findings, explicitly noting the three subgroups crossing from unadjusted significance to inconclusive (`Hispanic / Latino`, `Construction & Manufacturing`, `Trade, Transport & Utilities`).
- **National Atlas Scope:** Added an explicit note distinguishing **median household income** (descriptive 51-jurisdiction overview) from **individual worker earnings** (Massachusetts and New England regressions).
- **Literature Database & BibTeX:** Added six verified citations (Scott-Clayton & Wen 2019; Minaya & Scott-Clayton 2022; Minaya, Scott-Clayton & Thomas 2026; Weiss et al. 2026; Minaya & Scott-Clayton 2016; Scott-Clayton et al. 2024) to `web-react/src/data/literature_v51.json` and `paper/references.bib`, with a comparative methodology note separating cross-sectional ACS PUMS associations from quasi-experimental, administrative panel, and RCT designs.
- **Publication Links & Version Clarity:** Separated Working Paper Manuscript v4.0 PDF and Research Brief 1 PDF links in `web-react/src/constants.ts`, clearly distinguished Platform **v5.1.0** from Manuscript **v4.0.0** (both *Unpublished*), and noted Google Drive sign-in behavior.
- **Education Simulator Labeling:** Labeled **Nominal annual wage growth** and **Nominal discount rate**, documented the Fisher real-rate approximation (`real ≈ nominal − inflation`), and stated the 200-draw seeded Monte Carlo setup (`N(0, 0.25 × volatility)`, P10–P90 range).
- **Academic Dark Mode Default:** Switched the default theme across all 6 pages, charts, forest plots, U.S. choropleth map, tables, tooltips, sliders, and dropdowns to soft charcoal (`#14181F` / `#1C222B` / `#252C38`), off-white text (`#E6E9EF` / `#A3B0C2`), subtle borders (`#2D3543`), serif headings, calm teal (`#2DA89E`) and amber (`#D99B26`) accents, and `color-scheme: dark`.

## [5.0.0] - 2026-12-25
### Changed
- **Presentation & Usability Redesign (Zero Data/Model Changes):** Rebuilt the public-facing web platform while preserving 100% of verified v4.0 empirical data (`platform_data_v4.json` and `platform_data.json` untouched).
- **Design System & Navigation:** Applied academic navy (`#0F294A`), research teal (`#0F766E`), `#F8FAFC` background, amber limitation callouts (`#B45309`), `tabular-nums`, and updated browser tab `<title>`. Replaced crowded header with clean branding and 6 hash-routed tabs (`#overview`, `#findings`, `#explorer`, `#methodology`, `#publications`, `#about`) with Back/Forward support and a mobile hamburger menu.
- **Overview (`#overview`):** Rebuilt for 60-second clarity with headline `+9.94%` and `+17.69%` cards, plain-English callout, descriptive 2024 weighted median chart, integer scope strip (`364,507` / `28,508` / `51`), amber non-causal disclaimer, and link to Methodology for the `+9.94%` vs. `+9.52%` reconciliation.
- **Findings (`#findings`):** Added horizontal SVG forest plots with 95% CIs, zero-reference lines, sample sizes, and shape+text significance markers across the 27 SDR subgroups and `R1`–`R9` robustness matrix (with descriptive names and side-by-side 2-model comparator); organized Earnings & Employment and 6-state New England views.
- **Data Explorer (`#explorer`):** Added an interactive U.S. choropleth map (`us-atlas` + `topojson-client` + `d3-geo`) for all 50 states + D.C., side-by-side state comparison, and **Top 12 States** chart; upgraded Compare Education Pathways simulator with paired sliders + numeric inputs, cumulative earnings chart, and Reset to Defaults; restructured the 3-level Learning Lab with `localStorage` quiz tracking and searchable glossary.
- **Formatting & Modularity:** Split frontend into `web-react/src/components/` and `web-react/src/pages/`, fixed integer formatting (no `.00`), spelled out percentiles, and added copy-citation buttons and v5.0.0 revision history in Publications.


## [4.0.0] - 2026-12-25
### Added
- Reconciled **`+9.94%` vs. `+9.52%`** MA Associate vs. Some College gap (explaining the 0.42 pp difference arising solely from 6-region fixed effects `C(reg_cat)` in M3 vs. the harmonized New England specification).
- **National Atlas (50 States + D.C., 51 jurisdictions):** BEA 2024 Regional Price Parity (RPP) adjustment, nominal vs. RPP-adjusted median household income, unemployment, BA+ attainment, and state comparison picker.
- **27 MA 80-Replicate SDR Subgroups & BH-FDR:** Extended official Census SDR inference across 27 subgroup tests (`12` significant, `15` null/inconclusive) plus Wald interaction tests (age & sex).
- **Econometrics Lab (`R1`–`R9` robustness matrix):** Interactive specification selector across WLS+SDR, WLS+HC3, unweighted OLS, harmonized (no region FE), FTFY-only, hourly wage DV, top-coding excluded, winsorized 99th pct, and core age 25–54.
- **Education Simulator:** Interactive lifetime earnings / NPV / break-even / Monte Carlo scenario tool anchored to 2024 baseline inputs (explicitly labeled as simulated projections, not empirical findings).
- **Publication Center:** Unpublished Working Paper status, Research Brief 1 PDF link, searchable Literature DB with BibTeX `.bib` export, and full revision history.
- **Advanced Learning Lab:** Beginner, Intermediate, and Advanced modules with Python walkthroughs and interactive self-check quiz.
- Upgraded `web-react/src/App.tsx` with a wrapped, no-scroll institutional navigation bar and disabled bar-chart entry animations for instant tab rendering.

## [3.0.0] - 2026-12-25
### Added
- Official U.S. Census 2024 MA ACS 1-Year PUMS **80 replicate weights (`PWGTP1`–`PWGTP80`)** with SDR standard errors, 6-state New England comparison, pure-NumPy QR verification (`|diff| = 3.74e-7`), top-coding audit, employment margin, BH-FDR (15 tests), Cinelli-Hazlett sensitivity, and 5-fold cross-validation.
- Added `LICENSE` (MIT), `CITATION.cff`, `CHANGELOG.md`, `Makefile`, and `docs/pre_analysis_plan.md`.

## [2.1.0] - 2026-12-24
### Changed
- Verified BLS CPS Table 37b (`$1,901/wk` combined Advanced degree median); standardized 20 FRED series and FTFY counts.

## [2.0.0] - 2026-12-24
### Added
- Added College Scorecard (140 MA institutions) and MA EOLWD/BLS QCEW ES-202 administrative payroll data, DuckDB/Parquet export, `pytest`/`ruff`, and React scaffold.

## [1.0.0] - 2026-12-24
### Added
- Initial 5-wave MA ACS 1-Year PUMS (2019, 2021–2024) + FRED pipeline and standalone HTML platform.
