# Technical Architecture Document

## System Overview

The platform separates reproducible empirical computation (Python batch pipeline) from interactive client-side exploration (single-file HTML/CSS/JS bundle compatible with offline/sandboxed preview).

```text
www2.census.gov (ACS 1-Year PUMS ZIPs) + fred.stlouisfed.org (FRED CSVs)
        │
        ▼
[01_acquire_data.py] → data/raw/ + acquisition_manifest.json (SHA-256)
        │
        ▼
[02_clean_and_validate.py] → CPI/ADJINC Deflation, Classifications, Outlier Flags
        │                     → data/processed/ma_pums_clean_all_years.csv.gz
        ▼
[03_descriptive_stats.py] + [04_econometric_models.py]
        │                     → data/processed/*.csv, *.json
        ▼
[build_web_app.py] → Embeds verified JSON payload into web/index.html
```

## Key Design Decisions

1. **Zero Fabrication Guarantee**: Every KPI, chart, table, and coefficient inside the web app is serialized directly from `data/processed/` outputs—no hardcoded mock arrays.
2. **Survey-Weighted Inference**: Person-level weights (`PWGTP`) are normalized to mean 1 in WLS regressions (`w_norm`) so AIC/BIC remain scale-comparable while preserving weighted point estimates.
3. **Client-Side Portability**: No backend server, no CORS-blocked fetches, and inline CSV/PNG export using Blob APIs and `chart.toBase64Image()`.
