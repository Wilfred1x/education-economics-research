# Retrospective Analysis Specification & Hypothesis Framework (v3.0 / v4.0)

> **Preregistration Disclosure:** This document is a **retrospective (post-hoc) analysis specification** prepared alongside the v3.0/v4.0 research releases on December 25, 2026 to organize the study's hypotheses, inclusion rules, covariate rationale, and multiple-testing criteria transparently. It was **not externally preregistered** prior to inspecting the 2019–2024 ACS 1-Year PUMS data, and no hypotheses should be interpreted as preregistered confirmatory predictions.

**Title:** Completing the Associate Degree: Earnings, Employment, and Regional Mobility in Massachusetts and New England (2019–2024)  
**Author:** Wilfred Assolloh  
**Affiliation:** Bunker Hill Community College  
**Date:** December 25, 2026  

## 1. Primary Research Question
Among prime-age (25–64) workers in Massachusetts and neighboring New England states, **how strongly is completing an Associate degree associated with annual wage earnings and employment probability relative to attending Some College without earning a degree (and relative to High School/GED completion)**—and how evenly does this completion premium vary across age groups, sex, race/ethnicity, and sub-state regions?

> **Framing Constraint:** All estimates represent observational, cross-sectional associations adjusted for demographic, human-capital, hours, and regional covariates. They are **not** causal effects and do **not** measure intergenerational economic mobility (which requires parent-child longitudinal or linked tax records).

## 2. Sample Definition & Inclusion Criteria
- **Primary 2024 MA analytic sample (`N = 28,508` unweighted; `FTFY = 22,821`):** U.S. Census 2024 ACS 1-Year PUMS for Massachusetts (`FIPS 25`), restricted to `AGEP` 25–64, employed (`ESR` in `{1, 2, 4, 5}`), real wage earnings `wagp_real2024 >= $1,000` (using `ADJINC / 1,000,000 = 1.015250`), and known educational attainment.
- **Employment/selection universe (`N = 37,349`):** All 2024 MA adults aged 25–64 with known educational attainment (including unemployed and not-in-labor-force adults).
- **Pooled repeated cross-section (`K = 5`, `2019, 2021–2024`):** `364,507` total person records; `139,569` prime-age workers. Multi-year population totals scale `PWGTP / K` to represent annual-average resident population.
- **New England comparative samples (2024 ACS 1-Year PUMS):** Identical inclusion rules applied to `CT`, `ME`, `MA`, `NH`, `RI`, and `VT`.

## 3. Testable Hypotheses
- **H1 (Associate Completion Step vs. Some College):** Holding demographics, potential experience, hours, and region constant, Associate degree holders in MA earn significantly more than workers with Some College, No Degree (`beta_AA - beta_SC > 0` under official 80-replicate SDR Wald test, `alpha = 0.05`).
- **H2 (Regional Consistency Across New England):** The positive conditional Associate vs. Some College earnings difference persists across neighboring New England states (`CT`, `ME`, `NH`, `RI`, `VT`), though smaller state sample sizes will yield wider 95% CIs.
- **H3 (Employment Margin):** Beyond wages conditional on working, Associate degree completion is positively associated with prime-age employment probability relative to both High School/GED and Some College, No Degree (LPM and Logit).
- **H4 (Heterogeneity & Multiple-Testing Discipline):** Conditional Associate vs. Some College gaps vary across age (`25–39` vs. `40–64`), sex, race/ethnicity, and MA regions; subgroup inferences will be evaluated using **Benjamini-Hochberg FDR (`q < 0.05`)** and **Holm-Bonferroni** corrections, explicitly reporting null and inconclusive subgroups.
- **H5 (Sensitivity to Top-Coding & Unobservables):** Headline Associate earnings differences remain stable when excluding or winsorizing top-coded earners (`WAGP = $740,000`) and exhibit non-trivial Cinelli-Hazlett robustness values (`RV_q`).

## 4. Control-Variable Justification (Model M3)
| Variable | Role | Economic / Econometric Rationale |
|---|---|---|
| `C(edu_cat)` | Focal predictors | Captures nonlinear credential (credential completion) steps across 6 attainment tiers (ref: High School / GED). |
| `pot_exp`, `pot_exp_sq` | Human capital | Standard Mincer quadratic experience profile (`AGEP - edu_years - 6`, clipped at 0). |
| `female` | Demographic | Adjusts for persistent gender differences in occupational sorting, hours, and pay. |
| `married` | Household | Accounts for household specialization and selection correlated with wages. |
| `native_born` | Nativity | Controls for earnings differences associated with immigrant labor-market assimilation and credential transferability. |
| `C(race_cat)` | Demographic | Captures baseline racial/ethnic wage disparities across 5 mutually exclusive groups (ref: White NH). |
| `ln_wkhp` | Labor intensity | Separates wage-rate differences from differences in usual weekly hours worked (checked against hourly-wage DV). |
| `ln_wkwn` | Weeks worked | Added to the existing M3 specification as a continuous weeks-worked control. Standard errors use all 80 Census replicate weights. |
| `C(reg_cat)` | Spatial / local price | Absorbs cross-region labor market and cost-of-living differences across 6 MA regions (ref: Suffolk / Boston Metro). |
