# Completing the Associate Degree: Earnings, Employment, and Regional Purchasing Power in Massachusetts and the United States (v4.0)

**Author:** Wilfred  
**Version:** 4.0.0 (December 25, 2026) · **Status:** Unpublished Working Paper  
**License:** MIT (`Copyright (c) 2026 Wilfred`)  
**Live Platform:** https://wilfred1x.github.io/education-economics-research/  
**Final Manuscript v4.0 (PDF):** https://drive.google.com/file/d/1eGjchLYF5JC_AW270L4RI996EmBBjSH1/view?usp=drivesdk  
**Research Brief 1 (PDF):** https://drive.google.com/file/d/1_YEwv0_dkPTCvkrn8Nnvb2C3jKPF0WTm/view?usp=drivesdk

Reproducible applied economics research project, working paper, policy brief, and React/TypeScript/Vite static research platform deployed at $0/month via GitHub Pages.

## What's New in v4.0

- **Headline Reconciliation (`+9.94%` vs. `+9.52%`):** Documents that the 0.42 pp difference in MA Associate vs. Some College arises solely from including MA 6-region fixed effects (`C(reg_cat)`) in M3 (`R² = 0.4285`) versus omitting MA-specific region dummies in the harmonized New England specification (`R² = 0.4218`).
- **National Atlas (50 States + D.C.):** Interactive ranking, state comparison picker, and toggle between nominal and **BEA 2024 RPP-adjusted** median household income, unemployment, and BA+ attainment.
- **27 MA 80-Replicate SDR Subgroups & BH-FDR:** Extends official Census SDR inference to 27 subgroup tests (`12` significant at `q_BH < 0.05`, `15` null/inconclusive) plus Wald interaction tests.
- **Econometrics Lab (`R1`–`R9` robustness matrix):** Interactive explorer across WLS+SDR, WLS+HC3, unweighted OLS, harmonized spec, FTFY-only, hourly wage DV, top-coding excluded, winsorized 99th pct, and core age 25–54.
- **Education Simulator:** Browser-side NPV, break-even, and Monte Carlo scenario tool anchored to 2024 baseline inputs (explicitly labeled as simulated projections, not empirical findings).
- **Publication Center & Advanced Learning Lab:** Unpublished Working Paper framing, Research Brief 1 PDF, searchable Literature DB with `.bib` export, public revision history (`v1.0.0` → `v4.0.0`), and Beginner/Intermediate/Advanced Python walkthroughs.

## Quickstart & Local Reproduction

```bash
git clone https://github.com/Wilfred1x/education-economics-research.git
cd education-economics-research
make all
cd web-react && npm install && npm run build
```

## Methodological Disclosure

All regression estimates reflect observational cross-sectional associations adjusted for observed covariates—not causal treatment effects or measures of intergenerational economic mobility.
