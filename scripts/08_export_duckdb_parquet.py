#!/usr/bin/env python3
"""
Convert processed CSV datasets into columnar Apache Parquet files and
demonstrate zero-server analytical SQL queries using embedded DuckDB.
"""
import json
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
PROC = REPO / "data" / "processed"
PARQ = PROC / "parquet"
PARQ.mkdir(parents=True, exist_ok=True)


def export_parquet() -> list[dict]:
    exported = []
    csv_files = sorted(PROC.glob("*.csv"))
    for cf in csv_files:
        df = pd.read_csv(cf)
        out_p = PARQ / f"{cf.stem}.parquet"
        df.to_parquet(out_p, index=False, compression="snappy")
        exported.append({
            "source_csv": cf.name,
            "parquet_file": f"parquet/{out_p.name}",
            "rows": int(len(df)),
            "cols": int(len(df.columns)),
            "csv_bytes": cf.stat().st_size,
            "parquet_bytes": out_p.stat().st_size,
        })
    manifest = {
        "layer": "Apache Parquet (Snappy) + Embedded DuckDB SQL",
        "files": exported,
        "example_duckdb_query": (
            "SELECT edu_tier, ftfy_median, us_bls_annualized_2024, ma_vs_us_ftfy_pct_diff "
            "FROM 'data/processed/parquet/education_earnings_2024_ma_vs_us.parquet' "
            "ORDER BY ftfy_median DESC;"
        ),
    }
    (PARQ / "parquet_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"Exported {len(exported)} Parquet files to data/processed/parquet/")
    # Run DuckDB verification query if duckdb is installed locally
    try:
        import duckdb
        con = duckdb.connect(":memory:")
        res = con.execute(manifest["example_duckdb_query"]).fetchdf()
        print("DuckDB verification query succeeded:\n", res.to_string(index=False))
    except ImportError:
        print("duckdb not installed in this sandbox; Parquet files generated via pyarrow and ready for `uv run`.")
    return exported


if __name__ == "__main__":
    export_parquet()
