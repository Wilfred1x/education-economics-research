# Testing & Validation Report

**Validation Date:** December 24, 2026  
**Scope:** Data pipeline integrity, duplicate/missing audits, CPI deflation verification, econometric model convergence, and interactive web platform validation.

## 1. Data Integrity Checks (Passed)

- **Raw File Provenance:** All 5 ACS 1-Year PUMS Massachusetts ZIPs (2019, 2021–2024) and 20 FRED CSV series downloaded with SHA-256 checksums recorded in `data/raw/acquisition_manifest.json`.
- **Duplicate Check:** 0 duplicate `(ACS_YEAR, SERIALNO, SPORDER)` records across 364,507 rows.
- **Population Weight Totals:** Weighted MA population reconciles smoothly with Census totals: 6,892,503 (2019), 6,984,723 (2021), 6,981,974 (2022), 7,001,399 (2023), 7,136,171 (2024).
- **Missing-Year Audit:** 2020 standard ACS 1-Year PUMS verified absent from Census standard releases due to COVID-19 and explicitly excluded.
- **PUMA Boundary Check:** 2019–2021 tagged as `2010` vintage; 2022–2024 tagged as `2020` vintage and matched against all 54 official 2020 Massachusetts PUMA names.
- **Trimmed Robustness Bug Fixed:** Initial script checked pre-computed `wage_outlier_high` flag which returned 0 rows inside the filtered 2024 sample; fixed to explicitly compute 0.5th ($2,287.87) and 99.5th ($751,285.00) quantiles inside the prime-age worker sample (`n = 28,365`).

## 2. Econometric Verification (Passed)

- All 6 WLS models (M1–M6) converged cleanly with `HC3` robust covariance matrices.
- All 3 Quantile Regressions (`q = 0.25, 0.50, 0.75`) converged within `max_iter = 2000`.
- Diagnostic tests executed cleanly: Breusch–Pagan LM = 721.90 (`p = 5.13e-140`), Jarque–Bera = 19,462.45 (`p = 0.0`), max non-polynomial VIF = 2.55.
- Non-causal language verified across manuscript, slides, poster, and web interface.

## 3. Stray File Hygiene (Passed)

- Two FRED employment-count CSVs (`LEU0252918200Q.csv` and `LEU0254466800Q.csv`) tested during series discovery were removed so only earnings/macro series remain in `data/raw/fred/`.
