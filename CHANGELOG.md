# Changelog

All notable changes to this applied economics research project are documented here.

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
