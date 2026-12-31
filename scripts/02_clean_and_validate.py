"""
02_clean_and_validate.py
Cleans, validates, inflation-adjusts, and classifies 5 waves of U.S. Census
ACS 1-Year PUMS microdata for Massachusetts (2019, 2021, 2022, 2023, 2024).
Outputs:
  - data/processed/ma_pums_clean_all_years.csv.gz
  - data/processed/data_quality_report.json
  - data/processed/fred_annual_summary.csv
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"
PROC_DIR = REPO_ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def load_cpi_deflators() -> dict[int, float]:
    cpi = pd.read_csv(RAW_DIR / "fred" / "CPIAUCSL.csv")
    cpi.columns = ["date", "cpi"]
    cpi["cpi"] = pd.to_numeric(cpi["cpi"], errors="coerce")
    cpi["year"] = pd.to_datetime(cpi["date"]).dt.year
    annual = cpi.groupby("year")["cpi"].mean()
    base_2024 = float(annual.loc[2024])
    deflators = {int(yr): base_2024 / float(val) for yr, val in annual.items() if 2018 <= yr <= 2026}
    return deflators, annual


def map_education(schl_series: pd.Series):
    s = pd.to_numeric(schl_series, errors="coerce")
    tier = np.select(
        [
            s.between(1, 15),
            s.isin([16, 17]),
            s.isin([18, 19]),
            s == 20,
            s == 21,
            s.between(22, 24),
        ],
        [
            "Less than High School",
            "High School / GED",
            "Some College, No Degree",
            "Associate Degree",
            "Bachelor's Degree",
            "Graduate / Professional",
        ],
        default="Unknown",
    )
    years = np.select(
        [
            s.between(1, 11),
            s == 12,
            s == 13,
            s == 14,
            s == 15,
            s.isin([16, 17]),
            s == 18,
            s == 19,
            s == 20,
            s == 21,
            s == 22,
            s == 23,
            s == 24,
        ],
        [6, 9, 10, 11, 11.5, 12, 13, 13.5, 14, 16, 18, 19, 20],
        default=np.nan,
    )
    return tier, years


def map_industry(indp_series: pd.Series) -> np.ndarray:
    ind = pd.to_numeric(indp_series, errors="coerce")
    return np.select(
        [
            ind.between(170, 490),
            ind.between(570, 770),
            ind.between(1070, 3990),
            ind.between(4070, 5790),
            ind.between(6070, 6390),
            ind.between(6470, 6780),
            ind.between(6870, 7190),
            ind.between(7270, 7790),
            ind.between(7860, 7890),
            ind.between(7970, 8470),
            ind.between(8561, 8690),
            ind.between(8770, 9290),
            ind.between(9370, 9590),
        ],
        [
            "Agriculture & Utilities",
            "Construction",
            "Manufacturing",
            "Wholesale & Retail Trade",
            "Transportation & Warehousing",
            "Information & Tech",
            "Finance & Real Estate",
            "Professional & Business Svcs",
            "Educational Services",
            "Healthcare & Social Asst.",
            "Arts, Hospitality & Food",
            "Other Services",
            "Public Administration",
        ],
        default="Other / Not Reported",
    )


def map_occupation(socp_series: pd.Series) -> np.ndarray:
    s = socp_series.astype(str).str[:2]
    return np.select(
        [
            s.isin(["11", "13"]),
            s.isin(["15", "17", "19"]),
            s.isin(["21", "23", "25", "27"]),
            s.isin(["29", "31"]),
            s.isin(["33", "35", "37", "39"]),
            s.isin(["41", "43"]),
            s.isin(["45", "47", "49"]),
            s.isin(["51", "53"]),
        ],
        [
            "Management & Business",
            "STEM & Computing",
            "Education, Legal & Community",
            "Healthcare Practitioners/Tech",
            "Service Occupations",
            "Sales & Office Admin",
            "Construction & Maintenance",
            "Production & Transportation",
        ],
        default="Other / Not Reported",
    )


def map_ma_region_2020(puma_name: str) -> str:
    n = puma_name.lower()
    if "boston" in n or "suffolk" in n or "revere" in n or "chelsea" in n or "winthrop" in n:
        return "Suffolk / Boston Metro"
    if "middlesex" in n or "cambridge" in n or "somerville" in n or "lowell" in n or "newton" in n or "framingham" in n or "waltham" in n:
        return "Middlesex / MetroWest"
    if "essex" in n or "lynn" in n or "salem" in n or "lawrence" in n or "haverhill" in n or "peabody" in n:
        return "Essex / North Shore"
    if "norfolk" in n or "plymouth" in n or "quincy" in n or "brockton" in n or "weymouth" in n or "braintree" in n or "dedham" in n:
        return "Norfolk & Plymouth / South Shore"
    if "bristol" in n or "barnstable" in n or "dukes" in n or "nantucket" in n or "new bedford" in n or "fall river" in n or "cape" in n:
        return "Bristol & Cape/Islands"
    if any(x in n for x in ("berkshire", "franklin", "hampshire", "hampden", "worcester")):
        return "Central & Western MA"
    raise ValueError(f"Unrecognized 2020 Massachusetts PUMA name: {puma_name}")


def map_race_eth(rac1p: pd.Series, hisp: pd.Series) -> np.ndarray:
    r = pd.to_numeric(rac1p, errors="coerce")
    h = pd.to_numeric(hisp, errors="coerce")
    return np.select(
        [
            h > 1,
            r == 1,
            r == 2,
            r == 6,
            r.isin([3, 4, 5, 7, 8, 9]),
        ],
        [
            "Hispanic / Latino",
            "White (Non-Hispanic)",
            "Black (Non-Hispanic)",
            "Asian (Non-Hispanic)",
            "Other / Multiracial (NH)",
        ],
        default="Unknown",
    )


def build_fred_annual_summary(annual_cpi: pd.Series) -> None:
    def load_fred(sid: str):
        p = RAW_DIR / "fred" / f"{sid}.csv"
        if not p.exists():
            return pd.Series(dtype=float)
        df = pd.read_csv(p)
        df.columns = ["date", sid]
        df[sid] = pd.to_numeric(df[sid], errors="coerce")
        df["year"] = pd.to_datetime(df["date"]).dt.year
        return df.groupby("year")[sid].mean()

    years = list(range(2000, 2027))
    out = pd.DataFrame({"year": years})
    out["cpi_u"] = out["year"].map(annual_cpi)
    for sid in [
        "MAUR",
        "UNRATE",
        "MEHOINUSMAA672N",
        "MEHOINUSA672N",
        "GCT1502MA",
        "GCT1502US",
        "MANA",
        "PAYEMS",
        "LES1252881600Q",
        "LNS14027659",
        "LNS14027660",
        "LNS14027689",
        "LNS14027662",
        "LEU0252916700Q",
        "LEU0252917300Q",
        "LEU0252887700Q",
        "LEU0252918500Q",
        "LEU0252919100Q",
        "LEU0252919700Q",
    ]:
        out[sid] = out["year"].map(load_fred(sid))
    # Adjust nominal US weekly earnings to 2024 real dollars using CPI-U
    cpi_2024 = float(annual_cpi.loc[2024])
    for sid in [
        "LEU0252916700Q",
        "LEU0252917300Q",
        "LEU0252887700Q",
        "LEU0252918500Q",
        "LEU0252919100Q",
        "LEU0252919700Q",
    ]:
        out[f"{sid}_real2024"] = out[sid] * (cpi_2024 / out["cpi_u"])
    out.to_csv(PROC_DIR / "fred_annual_summary.csv", index=False)
    print(f"Saved FRED annual summary: {len(out)} years (2000-2026)")


def main() -> None:
    deflators, annual_cpi = load_cpi_deflators()
    build_fred_annual_summary(annual_cpi)

    puma_names = json.loads((RAW_DIR / "ma_2020_puma_names.json").read_text(encoding="utf-8"))
    frames = []
    quality = {"waves": [], "totals": {}, "cpi_deflators_to_2024": deflators}

    for year in [2019, 2021, 2022, 2023, 2024]:
        p = RAW_DIR / "pums_ma" / f"psam_p25_{year}_selected.csv.gz"
        df = pd.read_csv(p, low_memory=False)
        if "ACS_YEAR" in df and not df["ACS_YEAR"].eq(year).all():
            raise ValueError(f"Unexpected survey year in {p.name}")
        df["ACS_YEAR"] = year
        raw_n = len(df)
        dups = int(df.duplicated(subset=["SERIALNO", "SPORDER"]).sum())
        if dups > 0:
            df = df.drop_duplicates(subset=["SERIALNO", "SPORDER"]).copy()

        # Numeric coercions
        for col in ["PWGTP", "AGEP", "SEX", "SCHL", "WAGP", "PINCP", "WKHP", "WKWN", "ESR", "COW", "MAR", "NATIVITY", "ADJINC"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        missing_counts = {
            c: int(df[c].isna().sum())
            for c in ["AGEP", "SEX", "SCHL", "WAGP", "PINCP", "WKHP", "WKWN", "ESR", "PWGTP"]
        }

        # Inflation adjustment: ADJINC puts dollars into ACS-year constant dollars; CPI deflates to 2024 USD
        adj_factor = (df["ADJINC"] / 1_000_000.0) * deflators[year]
        df["wagp_real2024"] = df["WAGP"] * adj_factor
        df["pincp_real2024"] = df["PINCP"] * adj_factor
        df["hourly_wage_real2024"] = np.where(
            (df["wagp_real2024"] > 0) & (df["WKHP"] > 0) & (df["WKWN"] > 0),
            df["wagp_real2024"] / (df["WKHP"] * df["WKWN"]),
            np.nan,
        )

        # Classifications
        tier, edu_yrs = map_education(df["SCHL"])
        df["edu_tier"] = tier
        df["edu_years"] = edu_yrs
        df["pot_exp"] = np.clip(df["AGEP"] - df["edu_years"] - 6, 0, 60)
        df["age_group"] = np.select(
            [
                df["AGEP"] < 25,
                df["AGEP"].between(25, 34),
                df["AGEP"].between(35, 44),
                df["AGEP"].between(45, 54),
                df["AGEP"].between(55, 64),
                df["AGEP"] >= 65,
            ],
            ["Under 25", "25-34", "35-44", "45-54", "55-64", "65+"],
            default="Unknown",
        )
        df["female"] = (df["SEX"] == 2).astype(int)
        df["married"] = (df["MAR"] == 1).astype(int)
        df["native_born"] = (df["NATIVITY"] == 1).astype(int)
        df["race_eth"] = map_race_eth(df["RAC1P"], df["HISP"])
        df["industry_major"] = map_industry(df["INDP"])
        df["occ_major"] = map_occupation(df["SOCP"])
        df["ftfy"] = ((df["WKHP"] >= 35) & (df["WKWN"] >= 50)).astype(int)
        df["employed"] = df["ESR"].isin([1, 2, 4, 5]).astype(int)
        df["in_labor_force"] = df["ESR"].isin([1, 2, 3, 4, 5]).astype(int)

        # PUMA standardization (2022-2024 use 2020 Census PUMAs)
        df["puma_str"] = df["PUMA"].astype(int).astype(str).str.zfill(5)
        if year >= 2022:
            df["puma_vintage"] = "2020"
            df["puma_name"] = df["puma_str"].map(puma_names).fillna("PUMA " + df["puma_str"])
            df["ma_region"] = df["puma_name"].map(map_ma_region_2020)
        else:
            df["puma_vintage"] = "2010"
            df["puma_name"] = "2010-vintage PUMA " + df["puma_str"]
            df["ma_region"] = "Pre-2022 Vintage"

        # Outlier flags on positive wage earners aged 25-64
        worker_mask = (df["AGEP"].between(25, 64)) & (df["wagp_real2024"] > 0)
        p995 = float(df.loc[worker_mask, "wagp_real2024"].quantile(0.995))
        p005 = float(df.loc[worker_mask, "wagp_real2024"].quantile(0.005))
        df["wage_outlier_high"] = (worker_mask & (df["wagp_real2024"] > p995)).astype(int)
        df["wage_outlier_low"] = (worker_mask & (df["wagp_real2024"] < p005)).astype(int)

        # Analytic sample flag: prime-age (25-64) employed with positive wage earnings
        df["sample_prime_workers"] = (
            df["AGEP"].between(25, 64)
            & (df["wagp_real2024"] >= 1000)
            & (df["employed"] == 1)
            & (df["edu_tier"] != "Unknown")
        ).astype(int)

        quality["waves"].append(
            {
                "year": year,
                "raw_rows": raw_n,
                "duplicates_removed": dups,
                "weighted_population": int(df["PWGTP"].sum()),
                "adults_25_plus_unweighted": int((df["AGEP"] >= 25).sum()),
                "prime_workers_unweighted": int(df["sample_prime_workers"].sum()),
                "prime_workers_weighted": int(df.loc[df["sample_prime_workers"] == 1, "PWGTP"].sum()),
                "ftfy_workers_unweighted": int(((df["sample_prime_workers"] == 1) & (df["ftfy"] == 1)).sum()),
                "missing_counts": missing_counts,
                "wage_p005_real2024": round(p005, 2),
                "wage_p995_real2024": round(p995, 2),
                "outlier_high_count": int(df["wage_outlier_high"].sum()),
                "cpi_deflator_to_2024": round(deflators[year], 5),
                "puma_vintage": "2020" if year >= 2022 else "2010",
            }
        )
        frames.append(df)
        print(
            f"[CLEAN OK] {year}: raw={raw_n:,} | prime_workers={int(df['sample_prime_workers'].sum()):,} | "
            f"ftfy={int(((df['sample_prime_workers']==1)&(df['ftfy']==1)).sum()):,} | p99.5=${p995:,.0f}"
        )

    full = pd.concat(frames, ignore_index=True)
    out_csv = PROC_DIR / "ma_pums_clean_all_years.csv.gz"
    full.to_csv(out_csv, index=False, compression="gzip")

    quality["totals"] = {
        "total_person_rows": int(len(full)),
        "total_prime_workers": int(full["sample_prime_workers"].sum()),
        "years_covered": [2019, 2021, 2022, 2023, 2024],
        "missing_year_note": "2020 omitted due to non-release of standard ACS 1-Year PUMS (COVID-19).",
    }
    (PROC_DIR / "data_quality_report.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")
    print(f"\nSaved cleaned panel: {out_csv} ({len(full):,} total rows)")


if __name__ == "__main__":
    main()
