# Educational Attainment, Earnings, and Economic Mobility: An Empirical Analysis of Massachusetts

Reproducible applied economics research project, full academic manuscript, and dual-mode interactive platform (zero-setup standalone HTML + React/TypeScript/Vite static site for $0/month GitHub Pages).

## Data Sources (100% Authentic & SHA-256 Verified)
1. **U.S. Census Bureau ACS 1-Year PUMS (Massachusetts, FIPS 25):** 2019 & 2021–2024 person microdata (`364,507` rows; `139,569` prime-age workers; `28,508` in 2024; `22,821` FTFY). Standard 2020 1-Year ACS PUMS was not released due to COVID-19 disruptions.
2. **U.S. Bureau of Labor Statistics (BLS) CPS (2024):** Official national weekly medians by education annualized (`× 52`).
3. **FRED Public CSV Series (20 series):** `CPIAUCSL` inflation adjustment to constant 2024 USD plus labor-market benchmarks.
4. **U.S. Dept. of Education College Scorecard API (IPEDS/NCES):** All `140` Massachusetts colleges & universities (`126` with 10-year median earnings, completion rates, Pell shares, tuition).
5. **MA EOLWD / BLS QCEW (ES-202, 2024):** Administrative UI payroll census (`3,644,805` covered jobs, `$96,109` avg annual pay) across 12 NAICS supersectors and all 14 MA counties.

## Repository Structure
- `pyproject.toml` — `uv` dependency manifest (`pandas`, `numpy`, `scipy`, `statsmodels`, `scikit-learn`, `matplotlib`, `duckdb`, `pyarrow`, `requests`, `pytest`, `ruff`)
- `scripts/` — Acquisition, cleaning, descriptive stats, econometrics, NCES/QCEW supplement, 300-DPI figure generation, DuckDB/Parquet export, and validation suite
- `data/raw/` — Raw SHA-256 verified manifests & supplementary API payloads
- `data/processed/` — Processed CSVs, JSON summaries, and `parquet/` (17 Snappy-compressed Apache Parquet tables)
- `tests/test_outputs.py` — Lightweight `pytest` verification suite
- `paper/` — Full manuscript source (`manuscript.md`, `manuscript.tex`, `references.bib`) + 8 publication-grade figures (`paper/figures/`)
- `web/index.html` — Standalone zero-setup interactive HTML platform (runs directly in any browser)
- `web-react/` — React + TypeScript + Vite + Tailwind + Recharts static frontend (no backend required)
- `.github/workflows/ci-deploy.yml` — Automated `ruff`, `pytest`, Vite build, and GitHub Pages deploy

## 5-Step Quickstart: Clone, Push to GitHub & Enable $0/Month GitHub Pages

1. **Install Python dependencies via `uv` and run tests + lint:**
   ```bash
   uv sync --dev
   uv run ruff check scripts tests
   uv run pytest
   ```
2. **Query processed Parquet tables locally with zero-server DuckDB:**
   ```bash
   uv run python scripts/08_export_duckdb_parquet.py
   ```
3. **Preview the React/TypeScript frontend locally:**
   ```bash
   cd web-react && npm install && npm run dev
   ```
4. **Initialize Git and push to a new public GitHub repository:**
   ```bash
   git init && git add . && git commit -m "Initial reproducible research release v2.0"
   git branch -M main
   git remote add origin https://github.com/<your-username>/ma-education-earnings.git
   git push -u origin main
   ```
5. **Enable GitHub Pages ($0/month):**
   In GitHub, go to **Settings → Pages → Build and deployment → Source: GitHub Actions**. Every push to `main` automatically runs `ruff`, `pytest`, builds `web-react/dist`, and deploys the live site.

> **Methodological Disclosure:** Observational survey estimates reflect conditional labor-market associations rather than causal effects. Note that React/TypeScript/Vite deploys statically with zero backend server cost; `ma_education_earnings_platform.html` remains available as an instant zero-setup offline file.
