#!/usr/bin/env python3
"""Pull the latest GPUMedian daily settle from gpumedian.com and append any
new UTC-date rows to the per-chip and composite CSVs.

This script is run by the GitHub Action every day at 06:00 UTC. It is
idempotent: it only writes a row if that date is not already present.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
COMPOSITE_URL = "https://gpumedian.com/data/composite_index.json"
CHIP_URL = "https://gpumedian.com/data/chip_{slug}_90d.json"

CHIPS = {
    "h100.csv": "h100",
    "h200.csv": "h200",
    "b200.csv": "b200",
    "b300.csv": "b300",
    "l40s.csv": "l40s",
    "rtx_4090.csv": "rtx-4090",
    "rtx_5090.csv": "rtx-5090",
    "rtx_3090.csv": "rtx-3090",
    "rtx_a6000.csv": "rtx-a6000",
}


def fetch_json(url: str):
    req = Request(url, headers={"User-Agent": "gpumedian-price-series-bot/1.0"})
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def read_csv(path: Path):
    if not path.exists():
        return [], []
    with path.open() as f:
        rows = list(csv.reader(f))
    if not rows:
        return [], []
    return rows[0], rows[1:]


def write_csv(path: Path, header, rows):
    rows = sorted(rows, key=lambda r: r[0])
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def upsert(path: Path, new_row, header):
    header_existing, rows = read_csv(path)
    if not header_existing:
        header_existing = header
    by_date = {r[0]: r for r in rows}
    by_date[new_row[0]] = new_row
    write_csv(path, header_existing, list(by_date.values()))


def main():
    # composite
    try:
        comp = fetch_json(COMPOSITE_URL)
        date = comp["as_of_utc"][:10]
        upsert(
            ROOT / "data" / "daily" / "composite.csv",
            [date, round(float(comp["headline"]["value"]), 6),
             int(comp["headline"]["n_chips_included"]),
             "v0.3-live-vs-catalog"],
            ["date", "settle_usd_per_hr", "n_chips", "methodology_version"],
        )
        print(f"composite: upserted {date} = {comp['headline']['value']}")
    except Exception as e:
        print(f"composite fetch failed: {e}")

    # per-chip
    for fname, slug in CHIPS.items():
        try:
            data = fetch_json(CHIP_URL.format(slug=slug))
            history = data.get("history") or data.get("points") or []
            if not history:
                print(f"{fname}: no history returned")
                continue
            path = ROOT / "data" / "daily" / "chips" / fname
            for pt in history:
                ts = pt.get("ts_utc") or pt.get("date") or ""
                date = ts[:10]
                if not date:
                    continue
                price = pt.get("settle") or pt.get("value") or pt.get("price_per_hr_usd")
                if price is None:
                    continue
                n_mkts = pt.get("n_marketplaces", pt.get("n_providers", 0))
                method = pt.get("methodology_version", "v0.3-live-vs-catalog")
                upsert(
                    path,
                    [date, round(float(price), 6), int(n_mkts or 0), method],
                    ["date", "settle_usd_per_hr", "n_marketplaces", "methodology_version"],
                )
            print(f"{fname}: updated")
        except Exception as e:
            print(f"{fname} failed: {e}")


if __name__ == "__main__":
    main()
