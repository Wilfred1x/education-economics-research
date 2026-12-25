#!/usr/bin/env python3
"""
Acquire authentic supplementary NCES/College Scorecard and Massachusetts
EOLWD/BLS QCEW (ES-202) datasets for 2024.

Outputs:
  data/raw/ma_college_scorecard_raw.json
  data/raw/ma_qcew_2024_state.csv
  data/raw/ma_qcew_2024_counties.json
  data/raw/acquisition_manifest_supplement.json
  data/processed/ma_college_scorecard_2024.csv
  data/processed/ma_college_scorecard_summary.json
  data/processed/ma_qcew_counties_2024.csv
  data/processed/ma_qcew_industries_2024.csv
"""
import csv
import hashlib
import io
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
PROC = REPO / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROC.mkdir(parents=True, exist_ok=True)

MA_COUNTIES = {
    "25001": "Barnstable County",
    "25003": "Berkshire County",
    "25005": "Bristol County",
    "25007": "Dukes County",
    "25009": "Essex County",
    "25011": "Franklin County",
    "25013": "Hampden County",
    "25015": "Hampshire County",
    "25017": "Middlesex County",
    "25019": "Nantucket County",
    "25021": "Norfolk County",
    "25023": "Plymouth County",
    "25025": "Suffolk County",
    "25027": "Worcester County",
}

OWNERSHIP_MAP = {1: "Public", 2: "Private Nonprofit", 3: "Private For-Profit"}
PREDDEG_MAP = {
    0: "Not Classified",
    1: "Certificate",
    2: "Associate",
    3: "Bachelor's",
    4: "Graduate",
}

SUPERSECTOR_LABELS = {
    "10": "Total, All Industries",
    "1011": "Natural Resources & Mining",
    "1012": "Construction",
    "1013": "Manufacturing",
    "1021": "Trade, Transportation & Utilities",
    "1022": "Information",
    "1023": "Financial Activities",
    "1024": "Professional & Business Services",
    "1025": "Education & Health Services",
    "1026": "Leisure & Hospitality",
    "1027": "Other Services",
    "1029": "Unclassified",
}


def fetch_bytes(url: str) -> bytes:
    import subprocess
    for attempt in range(3):
        res = subprocess.run(
            ["curl", "-sSL", "--retry", "2", "--max-time", "30", "-A", UA, url],
            capture_output=True,
        )
        if res.returncode == 0 and len(res.stdout) > 0:
            return res.stdout
        time.sleep(0.5)
    raise RuntimeError(f"Failed to fetch {url}: {res.stderr.decode(errors='ignore')}")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def acquire_scorecard() -> tuple[list[dict], dict]:
    fields = ",".join([
        "id",
        "school.name",
        "school.city",
        "school.ownership",
        "school.degrees_awarded.predominant",
        "school.degrees_awarded.highest",
        "school.carnegie_basic",
        "latest.student.size",
        "latest.aid.pell_grant_rate",
        "latest.completion.rate_suppressed.overall",
        "latest.completion.rate_suppressed.lt_four_year_150percent",
        "latest.cost.tuition.in_state",
        "latest.earnings.6_yrs_after_entry.median",
        "latest.earnings.10_yrs_after_entry.median",
        "latest.earnings.10_yrs_after_entry.working_not_enrolled.mean_earnings",
        "latest.earnings.10_yrs_after_entry.percent_greater_than_25000",
    ])
    all_rows = []
    page = 0
    total = None
    urls = []
    while True:
        url = (
            "https://api.data.gov/ed/collegescorecard/v1/schools.json"
            f"?api_key=DEMO_KEY&school.state=MA&per_page=50&page={page}&fields={fields}"
        )
        urls.append(url)
        raw = fetch_bytes(url)
        payload = json.loads(raw.decode("utf-8"))
        if total is None:
            total = payload["metadata"]["total"]
        batch = payload.get("results", [])
        all_rows.extend(batch)
        if len(all_rows) >= total or not batch:
            break
        page += 1
        time.sleep(0.3)

    out_raw = RAW / "ma_college_scorecard_raw.json"
    blob = json.dumps(
        {
            "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            "source": "U.S. Department of Education College Scorecard API (IPEDS/NCES)",
            "urls": urls,
            "total_records": len(all_rows),
            "results": all_rows,
        },
        indent=2,
    ).encode("utf-8")
    out_raw.write_bytes(blob)

    manifest_entry = {
        "file": "data/raw/ma_college_scorecard_raw.json",
        "source": "U.S. Dept. of Education College Scorecard API (IPEDS/NCES)",
        "url": "https://api.data.gov/ed/collegescorecard/v1/schools.json?school.state=MA",
        "records": len(all_rows),
        "bytes": len(blob),
        "sha256": sha256_bytes(blob),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
    }
    return all_rows, manifest_entry


def process_scorecard(rows: list[dict]) -> dict:
    recs = []
    for r in rows:
        own = OWNERSHIP_MAP.get(r.get("school.ownership"), "Unknown")
        pred = PREDDEG_MAP.get(r.get("school.degrees_awarded.predominant"), "Unknown")
        comp_4 = r.get("latest.completion.rate_suppressed.overall")
        comp_lt4 = r.get("latest.completion.rate_suppressed.lt_four_year_150percent")
        comp_rate = comp_4 if comp_4 is not None else comp_lt4
        recs.append({
            "unitid": r.get("id"),
            "name": r.get("school.name"),
            "city": r.get("school.city"),
            "ownership": own,
            "predominant_degree": pred,
            "sector_group": f"{own} — {pred}",
            "student_size": r.get("latest.student.size"),
            "pell_grant_rate": r.get("latest.aid.pell_grant_rate"),
            "completion_rate_150pct": comp_rate,
            "tuition_in_state": r.get("latest.cost.tuition.in_state"),
            "earnings_6yr_median": r.get("latest.earnings.6_yrs_after_entry.median"),
            "earnings_10yr_median": r.get("latest.earnings.10_yrs_after_entry.median"),
            "earnings_10yr_mean": r.get("latest.earnings.10_yrs_after_entry.working_not_enrolled.mean_earnings"),
            "pct_earning_gt_25k": r.get("latest.earnings.10_yrs_after_entry.percent_greater_than_25000"),
        })
    df = pd.DataFrame(recs)
    df.to_csv(PROC / "ma_college_scorecard_2024.csv", index=False)

    # Sector summaries for institutions with valid 10yr earnings
    valid = df.dropna(subset=["earnings_10yr_median"]).copy()
    sector_summary = []
    for grp in [
        "Public — Associate",
        "Public — Bachelor's",
        "Private Nonprofit — Bachelor's",
        "Private Nonprofit — Associate",
        "Private For-Profit — Certificate",
    ]:
        sub = valid[valid["sector_group"] == grp]
        if len(sub) == 0:
            continue
        sector_summary.append({
            "sector_group": grp,
            "n_institutions": int(len(sub)),
            "median_of_10yr_earnings": round(float(sub["earnings_10yr_median"].median()), 0),
            "mean_of_10yr_earnings": round(float(sub["earnings_10yr_median"].mean()), 0),
            "median_6yr_earnings": round(float(sub["earnings_6yr_median"].dropna().median()), 0)
            if sub["earnings_6yr_median"].notna().any()
            else None,
            "median_completion_pct": round(float(sub["completion_rate_150pct"].dropna().median() * 100), 1)
            if sub["completion_rate_150pct"].notna().any()
            else None,
            "median_pell_pct": round(float(sub["pell_grant_rate"].dropna().median() * 100), 1)
            if sub["pell_grant_rate"].notna().any()
            else None,
            "median_tuition_in_state": round(float(sub["tuition_in_state"].dropna().median()), 0)
            if sub["tuition_in_state"].notna().any()
            else None,
            "total_enrollment": int(sub["student_size"].dropna().sum()),
        })

    # Public community colleges detail
    cc = df[(df["ownership"] == "Public") & (df["predominant_degree"] == "Associate")].copy()
    cc = cc.sort_values("earnings_10yr_median", ascending=False)
    cc_list = cc[
        ["name", "city", "student_size", "pell_grant_rate", "completion_rate_150pct",
         "tuition_in_state", "earnings_6yr_median", "earnings_10yr_median"]
    ].to_dict(orient="records")

    summary = {
        "total_ma_institutions": int(len(df)),
        "institutions_with_10yr_earnings": int(len(valid)),
        "sector_summary": sector_summary,
        "public_community_colleges": cc_list,
    }
    (PROC / "ma_college_scorecard_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def acquire_qcew() -> tuple[list[dict], list[dict], list[dict]]:
    manifests = []
    # State file
    state_url = "https://data.bls.gov/cew/data/api/2024/a/area/25000.csv"
    state_bytes = fetch_bytes(state_url)
    (RAW / "ma_qcew_2024_state.csv").write_bytes(state_bytes)
    manifests.append({
        "file": "data/raw/ma_qcew_2024_state.csv",
        "source": "BLS / MA EOLWD QCEW (ES-202) 2024 Annual Averages — Massachusetts Statewide",
        "url": state_url,
        "bytes": len(state_bytes),
        "sha256": sha256_bytes(state_bytes),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
    })

    state_df = pd.read_csv(io.BytesIO(state_bytes), dtype={"area_fips": str, "industry_code": str, "own_code": str})
    # Supersectors (agglvl_code 52 = total? No: 50=state total, 53=supersector by ownership, 51=total by ownership)
    # Wait: let's inspect own_code == '5' (Private) supersectors at agglvl_code == 53 + Total Covered (own_code=='0', industry_code=='10')
    ind_rows = []
    tot = state_df[(state_df["own_code"] == "0") & (state_df["industry_code"] == "10")]
    if len(tot):
        r = tot.iloc[0]
        ind_rows.append({
            "industry_code": "10",
            "industry_name": "Total, All Industries (Covered)",
            "ownership": "Total Covered",
            "estabs": int(r["annual_avg_estabs"]),
            "employment": int(r["annual_avg_emplvl"]),
            "avg_weekly_wage": float(r["annual_avg_wkly_wage"]),
            "avg_annual_pay": float(r["avg_annual_pay"]),
            "oty_pay_pct": float(r["oty_avg_annual_pay_pct_chg"]),
            "oty_emp_pct": float(r["oty_annual_avg_emplvl_pct_chg"]),
        })
    priv_ss = state_df[(state_df["own_code"] == "5") & (state_df["agglvl_code"] == 53)].copy()
    for _, r in priv_ss.iterrows():
        code = str(r["industry_code"])
        ind_rows.append({
            "industry_code": code,
            "industry_name": SUPERSECTOR_LABELS.get(code, f"NAICS {code}"),
            "ownership": "Private",
            "estabs": int(r["annual_avg_estabs"]),
            "employment": int(r["annual_avg_emplvl"]),
            "avg_weekly_wage": float(r["annual_avg_wkly_wage"]),
            "avg_annual_pay": float(r["avg_annual_pay"]),
            "oty_pay_pct": float(r["oty_avg_annual_pay_pct_chg"]),
            "oty_emp_pct": float(r["oty_annual_avg_emplvl_pct_chg"]),
        })
    ind_df = pd.DataFrame(ind_rows).sort_values("avg_annual_pay", ascending=False)
    ind_df.to_csv(PROC / "ma_qcew_industries_2024.csv", index=False)

    # All 14 counties (total covered, own_code==0, industry_code==10)
    county_rows = []
    county_raw = {}
    for fips, cname in MA_COUNTIES.items():
        curl = f"https://data.bls.gov/cew/data/api/2024/a/area/{fips}.csv"
        cb = fetch_bytes(curl)
        cdf = pd.read_csv(io.BytesIO(cb), dtype={"area_fips": str, "industry_code": str, "own_code": str})
        ctot = cdf[(cdf["own_code"] == "0") & (cdf["industry_code"] == "10")]
        if len(ctot):
            r = ctot.iloc[0]
            rec = {
                "area_fips": fips,
                "county": cname,
                "estabs": int(r["annual_avg_estabs"]),
                "employment": int(r["annual_avg_emplvl"]),
                "total_annual_wages": int(r["total_annual_wages"]),
                "avg_weekly_wage": float(r["annual_avg_wkly_wage"]),
                "avg_annual_pay": float(r["avg_annual_pay"]),
                "lq_avg_annual_pay": float(r["lq_avg_annual_pay"]),
                "oty_emp_pct": float(r["oty_annual_avg_emplvl_pct_chg"]),
                "oty_pay_pct": float(r["oty_avg_annual_pay_pct_chg"]),
            }
            county_rows.append(rec)
            county_raw[fips] = rec
        time.sleep(0.15)

    cblob = json.dumps(
        {
            "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            "source": "BLS / MA EOLWD QCEW (ES-202) 2024 Annual Averages — All 14 MA Counties",
            "base_url": "https://data.bls.gov/cew/data/api/2024/a/area/{fips}.csv",
            "counties": county_raw,
        },
        indent=2,
    ).encode("utf-8")
    (RAW / "ma_qcew_2024_counties.json").write_bytes(cblob)
    manifests.append({
        "file": "data/raw/ma_qcew_2024_counties.json",
        "source": "BLS / MA EOLWD QCEW (ES-202) 2024 Annual Averages — 14 MA Counties",
        "url": "https://data.bls.gov/cew/data/api/2024/a/area/{25001..25027}.csv",
        "records": len(county_rows),
        "bytes": len(cblob),
        "sha256": sha256_bytes(cblob),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
    })

    cdf_out = pd.DataFrame(county_rows).sort_values("avg_annual_pay", ascending=False)
    cdf_out.to_csv(PROC / "ma_qcew_counties_2024.csv", index=False)
    return ind_rows, county_rows, manifests


def main():
    print("1. Acquiring U.S. Dept. of Education College Scorecard (IPEDS/NCES) for MA...")
    sc_rows, sc_manifest = acquire_scorecard()
    sc_summary = process_scorecard(sc_rows)
    print(f"   Retrieved {sc_summary['total_ma_institutions']} MA institutions ({sc_summary['institutions_with_10yr_earnings']} with 10-yr earnings).")
    for s in sc_summary["sector_summary"]:
        print(f"   - {s['sector_group']}: n={s['n_institutions']}, 10yr med=${s['median_of_10yr_earnings']:,.0f}, comp={s['median_completion_pct']}%, pell={s['median_pell_pct']}%")

    print("2. Acquiring BLS / MA EOLWD QCEW (ES-202) 2024 state & county administrative wage data...")
    ind_rows, county_rows, q_manifests = acquire_qcew()
    print(f"   Retrieved {len(ind_rows)} industry rows and {len(county_rows)} county rows.")
    for c in sorted(county_rows, key=lambda x: -x["avg_annual_pay"])[:5]:
        print(f"   - {c['county']}: emp={c['employment']:,}, avg_pay=${c['avg_annual_pay']:,.0f} (YoY {c['oty_pay_pct']:+.1f}%)")
    print("   Bottom 3 counties:")
    for c in sorted(county_rows, key=lambda x: x["avg_annual_pay"])[:3]:
        print(f"   - {c['county']}: emp={c['employment']:,}, avg_pay=${c['avg_annual_pay']:,.0f} (YoY {c['oty_pay_pct']:+.1f}%)")

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "datasets": [sc_manifest] + q_manifests,
    }
    (RAW / "acquisition_manifest_supplement.json").write_text(json.dumps(manifest, indent=2))
    print("Saved acquisition_manifest_supplement.json successfully.")


if __name__ == "__main__":
    main()
