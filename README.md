# The Economic Value of Completing an Associate Degree (v5.0.0)

**Author:** Wilfred  
**Platform Version:** 5.0.0 (December 25, 2026) · **Data & Model Integrity:** v4.0.0 (unchanged) · **Status:** Unpublished Working Paper  
**License:** MIT (`Copyright (c) 2026 Wilfred`)  
**Live Platform:** https://wilfred1x.github.io/education-economics-research/  
**Final Manuscript v4.0 (PDF):** https://drive.google.com/file/d/1eGjchLYF5JC_AW270L4RI996EmBBjSH1/view?usp=drivesdk  
**Research Brief 1 (PDF):** https://drive.google.com/file/d/1_YEwv0_dkPTCvkrn8Nnvb2C3jKPF0WTm/view?usp=drivesdk

Reproducible applied economics research project, working paper, policy brief, and public-facing React/TypeScript/Vite static research platform deployed via GitHub Pages.

## What's New in v5.0.0 (Presentation & Usability Redesign)

Version 5.0.0 preserves 100% of verified **v4.0** empirical data (`web-react/src/data/platform_data_v4.json` and `platform_data.json` untouched—zero new models or datasets) while rebuilding the presentation layer as a clear, accessible academic publication:

- **Design System & Clean Navigation:** Academic navy (`#0F294A`), research teal (`#0F766E`), `#F8FAFC` background, amber limitation callouts (`#B45309`), `tabular-nums` alignment, and **6 shareable hash-routed tabs** (`#overview`, `#findings`, `#explorer`, `#methodology`, `#publications`, `#about`) with browser Back/Forward support and a responsive mobile hamburger menu.
- **60-Second Overview (`#overview`):** Leads with the headline adjusted earnings differences (**+9.94%** vs. some college, no degree; **+17.69%** vs. high school diploma/GED), a plain-English callout, a descriptive 2024 weighted median earnings chart (`$53,808` vs. `$60,915`, clearly distinguished from adjusted regression estimates), an integer-formatted research scope strip (`364,507` pooled raw observations · `28,508` main regression sample · `51` jurisdictions), and an amber observational/non-causal disclaimer.
- **Empirical Findings (`#findings`):** Four focused sub-views—**Earnings & Employment** (`10th–90th percentile` labels, `%` vs. `percentage points`), **Population Groups** (27-subgroup horizontal SVG forest plot with 95% CIs, zero-reference line, sample sizes, shape+text significance markers, age-group takeaway, and expandable `q_BH`/Wald Advanced View), **Model Stability** (forest plot with descriptive names for `R1`–`R9`, side-by-side 2-model comparator, SDR vs. HC3 labels, and explicit *Precomputed model explorer* label), and **New England Comparison** (6-state harmonized results).
- **Data Explorer (`#explorer`):** True **interactive U.S. choropleth map** (`us-atlas` + `topojson-client` + `d3-geo`) covering all 50 states + D.C. with clickable D.C. button, metric selector, side-by-side state comparison (default MA vs. TX), **Top 12 States** bar chart, and searchable 51-row table; **Compare Education Pathways** simulator with paired sliders + numeric inputs, Reset to Defaults, cumulative earnings line chart with break-even markers, and amber hypothetical disclaimer; and a 3-level **Learning Lab** (Beginner, Intermediate, Advanced) with intuition-first explanations, `localStorage` quiz tracking, searchable glossary, and Advanced Python walkthroughs.
- **Methodology, Publications & About (`#methodology`, `#publications`, `#about`):** Houses the **`+9.94%` vs. `+9.52%` reconciliation** (moved off the homepage hero), sample/top-coding/CV-5 tables, individual publication cards with abstracts and copy-citation buttons, searchable Literature DB with `.bib` export, public revision history (`v1.0.0` → `v5.0.0`), and sole-author About page for Wilfred (Bunker Hill Community College student, GitHub `Wilfred1x`).
- **Formatting & Accessibility:** Integers formatted without `.00` (`28,508`), percentiles spelled out (`10th percentile`), disabled chart entry animations (`isAnimationActive={false}`), keyboard focus rings, and non-hover accessible readouts.

## Repository Layout

- `web-react/src/App.tsx` — Header, 6-item hash router, mobile menu, footer
- `web-react/src/constants.ts` — Routes, descriptive `R1`–`R9` metadata, glossary, v5.0 changelog
- `web-react/src/utils.ts` — Integer/USD/percentage/percentile formatters, CSV/BibTeX download, clipboard helper
- `web-react/src/components/` — `ui.tsx` (`TermTip`, `Callout`, `Collapsible`, `ForestPlot`) and `UsChoroplethMap.tsx`
- `web-react/src/pages/` — `OverviewPage.tsx`, `FindingsPage.tsx`, `ExplorerPage.tsx`, `MethodologyPage.tsx`, `PublicationsPage.tsx`, `AboutPage.tsx`
- `web-react/src/data/` — Verified v4.0 JSON datasets (`platform_data_v4.json`, `platform_data.json`)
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
