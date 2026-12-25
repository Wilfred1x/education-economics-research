# Changelog

All notable changes to this applied economics research project are documented here.

## [3.0.0] - 2026-12-25
### Added
- Official U.S. Census 2024 MA ACS 1-Year PUMS **80 replicate weights (`PWGTP1`–`PWGTP80`)** with Successive Difference Replication (SDR) standard errors (`SE_SDR = sqrt((4/80) * sum((theta_r - theta_0)^2))`) for medians, means, Associate vs. Some College contrasts, and M1–M3 regression coefficients.
- Side-by-side comparison table of Naive OLS SE vs. HC3 SE vs. Official SDR SE (confirming Naive OLS understates uncertainty while HC3 aligns within 1–18% of SDR).
- Authentic 2024 ACS 1-Year PUMS data for all **6 New England states** (`CT`, `ME`, `MA`, `NH`, `RI`, `VT`) comparing Associate vs. Some College and BA+ conditional premiums.
- Standalone pure-NumPy linear algebra verification script (`scripts/verify_independent.py`) reproducing `M3` Associate `beta = 0.162881` (`+17.69%`) and SDR SE (`0.024730`) within `< 1e-6` without `statsmodels`.
- Income top-coding audit (`$740,000` nominal max in 2024 MA PUMS, `n=371`, `1.30%`) with winsorized 99th-percentile and top-code-excluded sensitivity checks.
- Multi-year `PWGTP / K` scaling audit (`K = 5`, annual-average MA population `6,999,354`).
- Cinelli-Hazlett partial R² robustness values (`RV_q`) for omitted-variable sensitivity (`AA vs. HS: 3.83%`, `AA vs. Some College: 2.54%`).
- Employment probability / selection check (LPM & Logit on all 37,349 MA adults aged 25–64 including non-employed).
- Benjamini-Hochberg FDR and Holm-Bonferroni corrections across 15 subgroup heterogeneity tests (documenting 8 significant vs. 7 null/inconclusive results).
- Quantile regressions across 5 quantiles (`q = 0.10, 0.25, 0.50, 0.75, 0.90`) and 5-fold cross-validation (`RMSE`, `MAE`, `R²`) for M1–M3.
- Prospective analysis plan (`docs/pre_analysis_plan.md`), MIT `LICENSE`, `CITATION.cff`, `Makefile`, `platform_data_v3.json`, and 5 new v3.0 publication figures.
- Privacy cleanup: first-name-only attribution (`Wilfred`).

### Changed
- Renamed "pooled repeated cross-sectional model" to **"pooled repeated cross-sectional model"** everywhere.
- Enforced exact Halvorsen-Palmquist `(exp(beta) - 1) * 100%` transformation with monotonic 95% SDR CIs and quadratic experience turning point `-beta_1 / (2 * beta_2)` (`31.07` years in M3).
- Formatted tiny p-values scientifically (`< 1e-10` or scientific notation); never `p = 0.000`.

## [2.1.0] - 2026-12-24
### Fixed
- Verified U.S. BLS 2024 combined Advanced degree weekly median (`$1,901/wk` = `$98,852/yr`) verbatim on BLS CPS Table 37b and added sub-tier breakdown (Master's `$1,840/wk`, Professional `$2,363/wk`, Doctoral `$2,278/wk`).
- Standardized FRED series count (`20 public CSV series`) and Table 1 FTFY sample counts (`LTHS n=805`, `Some College n=2,459`) across all artifacts.
- Documented HTML-table transcription provenance for BLS benchmarks in `docs/data_dictionary.md`.

## [2.0.0] - 2026-12-24
### Added
- Integrated U.S. Dept. of Education College Scorecard (140 MA institutions) and MA EOLWD/BLS QCEW ES-202 (2024 statewide and 14 counties).
- Added DuckDB/Parquet export layer, `pyproject.toml`, `web-react/` scaffold, CI workflow, and 12/12 pipeline validation suite.

## [1.0.0] - 2026-12-24
### Added
- Initial reproducible pipeline acquiring 5 waves of MA ACS 1-Year PUMS (2019, 2021–2024), 20 FRED CSV series, M1–M6 econometric models, interactive HTML platform, poster, slides, and manuscript.
