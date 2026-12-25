# Data Dictionary

## Cleaned Person-Level Microdata (`data/processed/ma_pums_clean_all_years.csv.gz`)

| Variable | Type | Source / Formula | Description |
|---|---|---|---|
| `ACS_YEAR` | int | Pipeline metadata | ACS 1-Year PUMS wave (`2019`, `2021`, `2022`, `2023`, `2024`) |
| `SERIALNO`, `SPORDER` | str/int | Census PUMS | Household serial number and person sequence (unique composite key) |
| `PWGTP` | int | Census PUMS | Person-level survey sampling weight |
| `AGEP` | int | Census PUMS | Age in years |
| `SEX`, `female` | int | Census PUMS | `female = 1` if `SEX == 2`, else `0` |
| `SCHL` | int | Census PUMS | Raw educational attainment code (1–24) |
| `edu_tier` | str | Derived from `SCHL` | 6-tier credential classification (LTHS, HS/GED, Some College, AA, BA, Grad/Prof) |
| `edu_years` | float | Derived from `SCHL` | Approximate canonical years of schooling (6–20) |
| `pot_exp` | float | `clip(AGEP - edu_years - 6, 0, 60)` | Mincer potential labor-market experience |
| `WAGP` | float | Census PUMS | Nominal wages/salary income, past 12 months |
| `wagp_real2024` | float | `WAGP * (ADJINC/1e6) * (CPI_2024/CPI_yr)` | Real annual wage earnings in constant 2024 USD |
| `PINCP`, `pincp_real2024` | float | Census PUMS / Derived | Total personal income (nominal and constant 2024 USD) |
| `hourly_wage_real2024` | float | `wagp_real2024 / (WKHP * WKWN)` | Implied real hourly wage (positive hours/weeks only) |
| `WKHP`, `WKWN` | float | Census PUMS | Usual hours worked per week; weeks worked in past 12 months |
| `ftfy` | int | `(WKHP >= 35) & (WKWN >= 50)` | Full-time, full-year worker indicator |
| `ESR`, `employed`, `in_labor_force` | int | Census PUMS / Derived | Employment status recode and binary flags |
| `race_eth` | str | `RAC1P`, `HISP` | Mutually exclusive 5-group race/ethnicity classification |
| `occ_major`, `industry_major` | str | `SOCP`, `INDP` | Broad SOC occupation and NAICS-style industry groups |
| `puma_str`, `puma_name`, `puma_vintage` | str | `PUMA` + 2020 PDF | 5-digit PUMA code, official name (2022–2024), boundary vintage |
| `ma_region` | str | Derived from `puma_name` | 6 Massachusetts economic regions (2022–2024) |
| `sample_prime_workers` | int | Analytic filter | `1` if `AGEP 25–64`, `wagp_real2024 >= 1000`, `employed == 1` |

## Supplementary Institutional & Administrative Tables

### `data/processed/ma_college_scorecard_2024.csv` (IPEDS/NCES, 140 MA Institutions)
- `unitid`, `name`, `city`, `ownership`, `predominant_degree`, `sector_group`
- `student_size`, `pell_grant_rate`, `completion_rate_150pct`, `tuition_in_state`
- `earnings_6yr_median`, `earnings_10yr_median`, `earnings_10yr_mean`, `pct_earning_gt_25k`

### `data/processed/ma_qcew_counties_2024.csv` & `ma_qcew_industries_2024.csv` (MA EOLWD/BLS QCEW ES-202)
- `area_fips`, `county` (all 14 MA counties) / `industry_code`, `industry_name` (12 NAICS supersectors)
- `estabs`, `employment`, `total_annual_wages`, `avg_weekly_wage`, `avg_annual_pay`, `lq_avg_annual_pay`, `oty_emp_pct`, `oty_pay_pct`

### Columnar Analytics Layer (`data/processed/parquet/`)
All 17 processed CSV files are exported as Snappy-compressed Apache Parquet files via `scripts/08_export_duckdb_parquet.py` for zero-server local SQL querying via DuckDB.

### U.S. BLS CPS 2024 Benchmark Table (Transcribed from Official Published HTML Pages)
- **Source 1 (Combined Advanced Degree & Sub-Tiers):** U.S. Bureau of Labor Statistics, *Household Data Annual Averages, Table 37b: Median weekly earnings of full-time wage and salary workers by detailed educational attainment (2024)* — `https://www.bls.gov/cps/cpsaat37b.htm` (last modified Feb 20, 2026; verified live Dec 24, 2026).
- **Source 2 (Unemployment Rates & Sub-Tier Weekly Medians):** U.S. Bureau of Labor Statistics, *Education pays, 2024: Career outlook data on display* — `https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm` (May 2025; verified live Dec 24, 2026).
- **Acquisition Method:** Values were **transcribed from the official published BLS HTML pages** rather than downloaded as a raw API/CSV file (BLS Table 37b provides the official combined *Advanced degree* weekly median of **$1,901/wk**, annualized × 52 = **$98,852/yr**, representing 19,911 thousand workers; comprising Master's **$1,840/wk**, Professional **$2,363/wk**, and Doctoral **$2,278/wk**).
- **Full 2024 Weekly Medians (× 52 Annualized):** LTHS `$738/wk` (`$38,376/yr`), HS/GED `$930/wk` (`$48,360/yr`), Some College No Degree `$1,020/wk` (`$53,040/yr`), Associate `$1,099/wk` (`$57,148/yr`), Bachelor's `$1,543/wk` (`$80,236/yr`), Advanced Degree (combined) `$1,901/wk` (`$98,852/yr`).
