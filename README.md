# The Economic Value of Completing an Associate Degree (v5.1.0)

**Author:** Wilfred  
**Platform Version:** 5.1.0 (December 25, 2026) · **Data & Model Integrity:** v4.0.0 (unchanged) · **Status:** Unpublished Working Paper  
**License:** MIT (`Copyright (c) 2026 Wilfred`)  
**Live Platform:** https://wilfred1x.github.io/education-economics-research/  
**Final Manuscript v4.0 (PDF):** https://drive.google.com/file/d/1eGjchLYF5JC_AW270L4RI996EmBBjSH1/view?usp=drivesdk  
**Research Brief 1 (PDF):** https://drive.google.com/file/d/1_YEwv0_dkPTCvkrn8Nnvb2C3jKPF0WTm/view?usp=drivesdk

Reproducible applied economics research project, working paper, policy brief, and public-facing React/TypeScript/Vite static research platform deployed via GitHub Pages.

## What's New in v5.1.0

Version 5.1.0 preserves 100% of verified **v4.0** empirical data (`web-react/src/data/platform_data_v4.json` and `platform_data.json` untouched—zero new models or datasets) while finalizing statistical transparency, literature coverage, links, and the default academic dark-mode theme:

- **Statistical & Multiple-Testing Clarity:** Explicitly labels both Massachusetts `+9.52%` confidence intervals (`[+4.99%, +14.25%]` SDR-80 in Methodology & Model R4 vs. `[+4.27%, +15.03%]` in the harmonized New England table, `se_type` not stored in table JSON, implied `SE ≈ 0.02505`), and distinguishes `p_raw < 0.05` (15 of 27 subgroups) from Benjamini-Hochberg FDR `q_BH < 0.05` (12 of 27 subgroups).
- **Expanded Verified Literature Review:** Adds six verified citations (Scott-Clayton & Wen 2019; Minaya & Scott-Clayton 2022; Minaya, Scott-Clayton & Thomas 2026; Weiss et al. 2026; Minaya & Scott-Clayton 2016; Scott-Clayton et al. 2024) to `web-react/src/data/literature_v51.json` and `paper/references.bib`, with a comparative methodology note separating cross-sectional ACS PUMS associations from quasi-experimental, administrative panel, and RCT designs.
- **Distinct Publication Links & Version Clarity:** Separates Working Paper Manuscript v4.0 PDF and Research Brief 1 PDF links, clearly distinguishes Platform **v5.1.0** from Manuscript **v4.0.0** (both *Unpublished*), and notes Google Drive sign-in behavior.
- **National Atlas & Simulator Clarity:** Explicitly distinguishes **median household income** (descriptive 51-jurisdiction overview) from **individual worker earnings** (MA/NE regressions), and documents nominal-vs-real Fisher rates and 200-draw Monte Carlo settings (`N(0, 0.25 × volatility)`, P10–P90 range).
- **Academic Dark Mode Default:** Soft charcoal backgrounds (`#14181F` / `#1C222B` / `#252C38`), off-white text (`#E6E9EF` / `#A3B0C2`), subtle borders (`#2D3543`), serif headings, calm teal (`#2DA89E`) and amber (`#D99B26`) accents, dark charts/forest plots/U.S. choropleth map, and `color-scheme: dark`.


## Repository Layout

- `web-react/src/App.tsx` — Header, 6-item hash router, mobile menu, footer
- `web-react/src/constants.ts` — Routes, descriptive `R1`–`R9` metadata, glossary, v5.0 changelog
- `web-react/src/utils.ts` — Integer/USD/percentage/percentile formatters, CSV/BibTeX download, clipboard helper
- `web-react/src/components/` — `ui.tsx` (`TermTip`, `Callout`, `Collapsible`, `ForestPlot`) and `UsChoroplethMap.tsx`
- `web-react/src/pages/` — `OverviewPage.tsx`, `FindingsPage.tsx`, `ExplorerPage.tsx`, `MethodologyPage.tsx`, `PublicationsPage.tsx`, `AboutPage.tsx`
- `web-react/src/data/` — Verified v4.0 JSON datasets (`platform_data_v4.json`, `platform_data.json`, `literature_v51.json`)
- `scripts/`, `tests/`, `docs/`, `paper/` — Reproducible Python pipeline, tests, methodology docs, and manuscript sources


## Quickstart & Local Reproduction

```bash
git clone https://github.com/Wilfred1x/education-economics-research.git
cd education-economics-research
make all
cd web-react && npm install && npm run build
```

## Methodological Disclosure

All regression estimates reflect observational cross-sectional associations adjusted for observed covariates—not causal treatment effects or measures of intergenerational economic mobility.
