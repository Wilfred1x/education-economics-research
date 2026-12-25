"""
01_acquire_data.py
Acquires authentic, publicly available U.S. Census Bureau ACS 1-Year PUMS microdata
for Massachusetts (2019, 2021, 2022, 2023, 2024) and Federal Reserve Economic Data
(FRED) public CSV series without requiring API keys.

Note: 2020 ACS 1-Year standard PUMS was not released by the U.S. Census Bureau due
to COVID-19 pandemic data collection disruptions (an experimental 1-Year product
was released separately and is intentionally excluded from standard trend panels).
"""

import hashlib
import io
import json
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

UA = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

PUMS_YEARS = [2019, 2021, 2022, 2023, 2024]
PUMS_KEEP_COLS = [
    "SERIALNO",
    "SPORDER",
    "PWGTP",
    "AGEP",
    "SEX",
    "SCHL",
    "WAGP",
    "PINCP",
    "WKHP",
    "WKWN",
    "WKW",
    "ESR",
    "COW",
    "INDP",
    "SOCP",
    "OCCP",
    "PUMA",
    "PUMA10",
    "PUMA20",
    "RAC1P",
    "HISP",
    "MAR",
    "NATIVITY",
    "FOD1P",
    "ADJINC",
]

FRED_SERIES = {
    "CPIAUCSL": "CPI for All Urban Consumers: All Items in U.S. City Average (Monthly)",
    "MAUR": "Unemployment Rate in Massachusetts (Monthly, Seasonally Adjusted)",
    "UNRATE": "U.S. Unemployment Rate (Monthly, Seasonally Adjusted)",
    "MEHOINUSMAA672N": "Real Median Household Income in Massachusetts (Annual, CPS ASEC, constant 2025 C-CPI-U dollars via FRED)",
    "MEHOINUSA672N": "Real Median Household Income in the United States (Annual, CPS ASEC, constant 2025 C-CPI-U dollars via FRED)",
    "GCT1502MA": "Bachelor's Degree or Higher in Massachusetts (Annual, %)",
    "GCT1502US": "Bachelor's Degree or Higher in the United States (Annual, %)",
    "MANA": "All Employees: Total Nonfarm in Massachusetts (Thousands, Monthly)",
    "PAYEMS": "All Employees: Total Nonfarm in the United States (Thousands, Monthly)",
    "LES1252881600Q": "US Employed full time: Median usual weekly real earnings (Quarterly)",
    "LNS14027659": "US Unemployment Rate - Less than a High School Diploma, 25 yrs. & over",
    "LNS14027660": "US Unemployment Rate - High School Graduates, No College, 25 yrs. & over",
    "LNS14027689": "US Unemployment Rate - Some College or Associate Degree, 25 yrs. & over",
    "LNS14027662": "US Unemployment Rate - Bachelor's Degree and Higher, 25 yrs. & over",
    "LEU0252916700Q": "US Median weekly earnings: Less than a high school diploma (Nominal, Q)",
    "LEU0252917300Q": "US Median weekly earnings: High school graduates, no college (Nominal, Q)",
    "LEU0252917900Q": "US Median weekly earnings: Some college or associate degree (Nominal, Q)",
    "LEU0252918500Q": "US Median weekly earnings: Bachelor's degree and higher (Nominal, Q)",
    "LEU0252919100Q": "US Median weekly earnings: Bachelor's degree only (Nominal, Q)",
    "LEU0252919700Q": "US Median weekly earnings: Advanced degree (Nominal, Q)",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download_bytes(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def acquire_fred(manifest: dict) -> None:
    fred_dir = RAW_DIR / "fred"
    fred_dir.mkdir(parents=True, exist_ok=True)
    for series_id, desc in FRED_SERIES.items():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
        try:
            raw = download_bytes(url, timeout=30)
            out_path = fred_dir / f"{series_id}.csv"
            out_path.write_bytes(raw)
            df = pd.read_csv(io.BytesIO(raw))
            manifest["fred"].append(
                {
                    "series_id": series_id,
                    "description": desc,
                    "url": url,
                    "file": str(out_path.relative_to(REPO_ROOT)),
                    "rows": int(len(df)),
                    "date_min": str(df.iloc[0, 0]) if len(df) else None,
                    "date_max": str(df.iloc[-1, 0]) if len(df) else None,
                    "sha256": sha256_bytes(raw),
                    "status": "ok",
                }
            )
            print(f"[FRED OK] {series_id}: {len(df)} rows ({df.iloc[0,0]} to {df.iloc[-1,0]})")
        except Exception as exc:
            manifest["fred"].append(
                {
                    "series_id": series_id,
                    "description": desc,
                    "url": url,
                    "status": f"error: {exc}",
                }
            )
            print(f"[FRED ERR] {series_id}: {exc}")


def acquire_pums(manifest: dict) -> None:
    pums_dir = RAW_DIR / "pums_ma"
    pums_dir.mkdir(parents=True, exist_ok=True)
    for year in PUMS_YEARS:
        url = f"https://www2.census.gov/programs-surveys/acs/data/pums/{year}/1-Year/csv_pma.zip"
        try:
            raw_zip = download_bytes(url, timeout=120)
            with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
                csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
                if not csv_names:
                    raise ValueError(f"No CSV inside {url}")
                csv_name = csv_names[0]
                with zf.open(csv_name) as f:
                    header_df = pd.read_csv(f, nrows=0)
                available = [c for c in PUMS_KEEP_COLS if c in header_df.columns]
                with zf.open(csv_name) as f:
                    df = pd.read_csv(f, usecols=available, low_memory=False)
            df["ACS_YEAR"] = year
            out_path = pums_dir / f"psam_p25_{year}_selected.csv.gz"
            df.to_csv(out_path, index=False, compression="gzip")
            manifest["pums_ma"].append(
                {
                    "year": year,
                    "url": url,
                    "source_csv_in_zip": csv_name,
                    "zip_bytes": len(raw_zip),
                    "zip_sha256": sha256_bytes(raw_zip),
                    "output_file": str(out_path.relative_to(REPO_ROOT)),
                    "rows": int(len(df)),
                    "weighted_pop_total": int(df["PWGTP"].sum()),
                    "columns_kept": available,
                    "status": "ok",
                }
            )
            print(
                f"[PUMS OK] {year}: {len(df):,} person rows | "
                f"weighted pop={int(df['PWGTP'].sum()):,} | cols={len(available)}"
            )
        except Exception as exc:
            manifest["pums_ma"].append({"year": year, "url": url, "status": f"error: {exc}"})
            print(f"[PUMS ERR] {year}: {exc}")


def main() -> None:
    manifest = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "fred": [],
        "pums_ma": [],
        "notes": [
            "U.S. Census Bureau ACS 1-Year PUMS person files for Massachusetts (FIPS 25) fetched directly from www2.census.gov without API key.",
            "2020 ACS 1-Year standard PUMS was omitted because the Census Bureau did not release a standard 2020 1-Year ACS product due to COVID-19.",
            "api.census.gov returned 'Missing Key' from the sandbox egress IP; direct public PUMS ZIPs and FRED CSVs were used instead.",
        ],
    }
    acquire_fred(manifest)
    acquire_pums(manifest)
    manifest_path = RAW_DIR / "acquisition_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nSaved acquisition manifest to {manifest_path}")


if __name__ == "__main__":
    main()
