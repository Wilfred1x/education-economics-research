# Completing the Associate Degree: Earnings, Employment, and Regional Mobility in Massachusetts and New England (v3.0)

**Author:** Wilfred  
**Version:** 3.0.0 (December 25, 2026)  
**License:** MIT (`Copyright (c) 2026 Wilfred`)  
**Live Platform:** https://wilfred1x.github.io/education-economics-research/  
**Final Manuscript v3.0 (PDF):** https://drive.google.com/file/d/1xQRUNZbRnVYHjl_bFmv7wQuvgezyWf0E/view?usp=drivesdk

Reproducible applied economics research project, full academic manuscript, and React/TypeScript/Vite static research platform deployed at $0/month via GitHub Pages.

## What's New in v3.0

- **Official 2024 MA ACS 1-Year PUMS 80 replicate weights (`PWGTP1`–`PWGTP80`):** Successive Difference Replication (SDR) standard errors for M3 Associate vs. HS/GED (`+17.69%`, 95% SDR CI `[+12.12%, +23.53%]`, `p = 4.37e-09`; SDR SE `0.02473` vs. HC3 `0.02276` vs. naive OLS `0.01819`), Associate vs. Some College (`+9.94%`, 95% SDR CI `[+5.35%, +14.74%]`, `p = 3.98e-05`), and experience turning point (`31.07` yrs `[29.65, 32.49]`).
- **6-state New England 2024 ACS 1-Year PUMS comparison:** Conditional Associate vs. Some College premiums with 95% HC3 CIs across CT, ME, MA, NH, RI, and VT.
- **Subgroup heterogeneity with Benjamini-Hochberg FDR control:** 15 Massachusetts subgroup tests (`8` significant at `q_BH < 0.05`, `7` null/inconclusive clearly highlighted).
- **Sensitivity & selection audits:** Top-coding audit (`$740,000` nominal max, `n = 371`, `1.30%`), employment-margin selection (`+11.11 pp` vs. HS/GED, `n = 37,349`), Cinelli-Hazlett robustness values (`RV_q=1 = 3.83%` and `2.54%`), and 5-fold cross-validation (`M1`–`M3`).
- **Independent verification:** Pure-NumPy QR decomposition script (`scripts/verify_independent.py`) reproduces M3 Associate coefficient within `|diff| = 3.74e-7`.
- **v3.0 repository metadata:** `LICENSE` (MIT), `CITATION.cff` (Zenodo-ready), `CHANGELOG.md`, `Makefile`, `docs/pre_analysis_plan.md`, and `web-react/src/data/platform_data_v3.json`.

## Data Sources (100% Authentic & SHA-256 Verified)

1. **U.S. Census Bureau ACS 1-Year PUMS (MA, FIPS 25):** 2019 & 2021–2024 pooled repeated cross-sectional model microdata (`364,507` rows; `139,569` prime-age workers; `28,508` in 2024; `22,821` FTFY). Standard 2020 1-Year ACS PUMS was not released due to COVID-19 disruptions.
2. **Neighboring New England 2024 ACS 1-Year PUMS:** CT, ME, NH, RI, and VT.
3. **U.S. Bureau of Labor Statistics (BLS) CPS (2024):** Official national weekly medians annualized (`× 52`) from BLS CPS Table 37b and BLS Education Pays (2024).
4. **FRED Public CSV Series (20 series):** `CPIAUCSL` inflation adjustment to constant 2024 USD plus labor-market benchmarks.
5. **U.S. Dept. of Education College Scorecard API (IPEDS/NCES):** 140 Massachusetts colleges & universities.
6. **MA EOLWD / BLS QCEW (ES-202, 2024):** Administrative UI payroll census (`3,644,805` covered jobs) across 12 NAICS supersectors and all 14 MA counties.

## Quickstart & Local Reproduction

```bash
git clone https://github.com/Wilfred1x/education-economics-research.git
cd education-economics-research
make all          # Run v3.0 SDR pipeline, independent verification, figures, tests, manuscript
cd web-react && npm install && npm run build
```

## Methodological Disclosure

All regression estimates reflect observational cross-sectional associations rather than causal treatment effects or measures of intergenerational economic mobility.
