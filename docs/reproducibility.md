# Reproducibility Guide (Platform v5.2.5)

This note records how to download the original Census microdata, which Python package versions were used for the 25 December 2026 regeneration, the commands that rebuild the statistical outputs, and the independent NumPy verification results from that run.

## 1. Download and prepare Census ACS 1-Year PUMS

Raw multi-MB `.csv.gz` files are omitted from git. Download the official person files from the U.S. Census Bureau:

| Year / geography | Census ZIP URL | Local prepared file |
|---|---|---|
| MA 2019 | https://www2.census.gov/programs-surveys/acs/data/pums/2019/1-Year/csv_pma.zip | `data/raw/pums_ma/psam_p25_2019_selected.csv.gz` |
| MA 2021 | https://www2.census.gov/programs-surveys/acs/data/pums/2021/1-Year/csv_pma.zip | `data/raw/pums_ma/psam_p25_2021_selected.csv.gz` |
| MA 2022 | https://www2.census.gov/programs-surveys/acs/data/pums/2022/1-Year/csv_pma.zip | `data/raw/pums_ma/psam_p25_2022_selected.csv.gz` |
| MA 2023 | https://www2.census.gov/programs-surveys/acs/data/pums/2023/1-Year/csv_pma.zip | `data/raw/pums_ma/psam_p25_2023_selected.csv.gz` |
| MA 2024 | https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pma.zip | `data/raw/pums_ma/psam_p25_2024_selected.csv.gz` and `data/raw/pums_v3/psam_p25_2024_with_reps.csv.gz` |
| CT 2024 | https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pct.zip | `data/raw/pums_v3/psam_p09_2024_ne_core.csv.gz` |
| ME 2024 | https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pme.zip | `data/raw/pums_v3/psam_p23_2024_ne_core.csv.gz` |
| NH 2024 | https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pnh.zip | `data/raw/pums_v3/psam_p33_2024_ne_core.csv.gz` |
| RI 2024 | https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pri.zip | `data/raw/pums_v3/psam_p44_2024_ne_core.csv.gz` |
| VT 2024 | https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pvt.zip | `data/raw/pums_v3/psam_p50_2024_ne_core.csv.gz` |

Preparation steps used for the 25 and 31 December 2026 regenerations:

1. Download each ZIP listed above.
2. Extract the person CSV (`psam_pXX.csv`).
3. For the five Massachusetts waves used by `scripts/02_clean_and_validate.py`, keep the selected columns already listed in `scripts/01_acquire_data.py` and write `data/raw/pums_ma/psam_p25_{year}_selected.csv.gz` (the cleaning script derives and validates ACS_YEAR from each filename). The 25 December 2026 download produced 70,579 / 73,108 / 73,077 / 73,126 / 74,617 rows for 2019 / 2021 / 2022 / 2023 / 2024, matching `data/raw/acquisition_manifest.json`.
4. For 2024 Massachusetts SDR estimation, keep the selected person columns plus `PWGTP1`–`PWGTP80` and write `data/raw/pums_v3/psam_p25_2024_with_reps.csv.gz`.
5. For the other New England states, keep `ADJINC`, `PWGTP`, `AGEP`, `SEX`, `RAC1P`, `HISP`, `SCHL`, `ESR`, `WKHP`, `WKWN`, `WAGP`, `MAR`, `NATIVITY`, `PUMA`, `SOCP`, and `INDP`.
6. Run `python3 scripts/02_clean_and_validate.py` to write `data/processed/ma_pums_clean_all_years.csv.gz`.

`make acquire` prints the required local filenames and the Census 2024 directory. FRED/BEA state series and the College Scorecard snapshot are already committed under `data/raw/v4/`.

## 2. Python dependency versions used

The 25 December 2026 regeneration used:

```
pandas==3.1.2
numpy==2.5.5
scipy==1.18.1
statsmodels==0.15.0
scikit-learn==1.10.0
matplotlib==3.11.2
seaborn==0.13.2
nbformat==5.11.1
pypdf==7.4.2
weasyprint==70.0
python-docx==1.2.0
duckdb==2.0.1
pyarrow==27.0.0
requests==2.34.2
pytest==9.2.0
ruff==0.17.8
```

These pins are also recorded in `requirements.txt`. `pyproject.toml` retains compatible lower bounds for CI.

## 3. Statistical regeneration commands

```bash
python3 scripts/02_clean_and_validate.py
python3 scripts/03_descriptive_stats.py
python3 scripts/04_econometric_models.py
python3 scripts/09_replicate_weights_and_ne.py
python3 scripts/12_build_v4_pipeline.py
python3 scripts/verify_independent.py
python3 scripts/10_generate_v3_figures.py
python3 scripts/13_generate_v4_figures_and_pdfs.py
python3 scripts/14_build_academic_publications.py
pytest
```

The current academic publications are `paper/output/executive_research_brief.pdf`, `paper/output/main_working_paper.pdf`, and `paper/output/technical_appendix.pdf`, with matching `.docx` files.

Or, after the prepared PUMS files are in place:

```bash
make reproduce
```

`scripts/04_econometric_models.py` computes the 0.5th and 99.5th percentile trimming thresholds from the final 2024 regression sample. `scripts/12_build_v4_pipeline.py` estimates M3 + `ln(WKWN)` with all 80 Census replicate weights.

## 4. Independent NumPy verification (25 December 2026)

`scripts/verify_independent.py` completed with:

```
[PASS] M3 AA vs HS:   beta=0.162881 (SDR SE=0.024730, HP=+17.69%)
[PASS] M3 AA vs SC:   diff=0.094781 (SDR SE=0.021788, HP=+9.94%)
[PASS] M3+ln(WKWN) AA vs HS: beta=0.156802 (SDR SE=0.022449, HP=+16.98%)
[PASS] M3+ln(WKWN) AA vs SC: diff=0.093420 (SDR SE=0.019933, HP=+9.79%)
[PASS] Emp LPM AA/HS: +11.11 pp (SDR SE=0.96 pp, N=37,349)
ALL v4.0 INDEPENDENT PURE-NUMPY CHECKS PASSED (< 1e-6).
```

The weeks-worked specification reproduced `N = 28,508`, associate vs. some college `+9.79%` (95% CI `+5.59%` to `+14.17%`), associate vs. high school `+16.98%` (95% CI `+11.94%` to `+22.24%`), and `R² = 0.4906`.

The trimmed legacy specification reproduced `N = 28,365` and `+17.63%` associate versus high school.

## 5. Final academic audit (31 December 2026)

The ten original Census ZIP files above were downloaded again and the complete statistical pipeline rerun. An independent NumPy weighted QR check reproduced the primary estimates listed above and the corrected paired-replicate subgroup contrasts:

| Contrast | Difference in log coefficients | SDR SE | Two-sided p |
|---|---:|---:|---:|
| Age 25–39 minus 40–64 | 0.053371 | 0.059866 | 0.372658 |
| Male minus female | 0.014449 | 0.043681 | 0.740801 |

The corrected industry classification includes utility codes 0570, 0580, 0590, 0670, 0680, and 0690 in trade/transport/utilities; the estimate is +10.15% (p = 0.0345, BH q = 0.0666). Across 27 subgroup tests, 12 meet FDR q < 0.05, three are nominal only, and 12 are inconclusive. Neither between-age nor between-sex contrast is significant. The headline completion association is unchanged.

Official documentation: [2024 PUMS data dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.pdf), [2024 top and bottom coded values](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/top_coded_values/2024_pums_top_and_bottom_coded_values.csv), and [2020 PUMA names](https://www2.census.gov/geo/pdfs/reference/puma2020/2020_PUMA_Names.pdf). The WAGP top-code threshold is $485,000, with replacement value $740,000; the exclusion sensitivity removes the 371 records at the replacement value. The worker sample requires positive weekly hours and weeks worked.

## 6. Release readiness

v5.2.4 was the academic maintenance release following v5.2.3. It corrects the Cinelli–Hazlett (2020) robustness-value calculation to use consistent conventional WLS `t`-statistics and residual degrees of freedom (`df = 28,487`) from the same M3 model (clearly distinguished from official 80-replicate SDR primary inference), and explicitly discloses that 99th-percentile winsorization alters 0 observations because 371 records (`1.301%` unweighted; `1.113%` weighted) sit at the Census top-code replacement (`$740,000` nominal / `$751,285` real 2024 USD).  Current publication PDFs and DOCX files are in `paper/output/`. If the Google Drive publication PDFs are updated, re-upload the regenerated files in `paper/output/`.

**Inference conventions:** Reported 95% intervals use the large-sample normal multiplier 1.96; primary and subgroup coefficient p-values use a conservative t reference with 80 degrees of freedom. Between-subgroup paired Wald tests use the normal reference. No subgroup in the published family changes its nominal significance classification between the reported intervals and p-values.


v5.2.5 is a correction-only maintenance version: the statistical data and estimates are unchanged from v5.2.4. Updated documentation, export schemas, accessible labels and author/AI disclosures are reflected in the regenerated publications.
