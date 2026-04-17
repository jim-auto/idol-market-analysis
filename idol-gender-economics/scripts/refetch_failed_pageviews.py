"""Re-fetch rows where the first pageviews pull failed (transient 429/5xx).

Reads data/raw/pageviews.csv, re-fetches only rows with ok==False, and writes
the result back in place. No synthetic fallback — if the retry also fails the
row stays ok=False.
"""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.scraping.pageviews import _fetch_monthly, UA  # noqa: E402


def main() -> None:
    path = ROOT / "data" / "raw" / "pageviews.csv"
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    to_retry = [r for r in rows if r["ok"].strip().lower() != "true"]
    print(f"retrying {len(to_retry)} / {len(rows)} titles", file=sys.stderr)
    sess = requests.Session()
    for i, r in enumerate(to_retry, 1):
        res = _fetch_monthly(r["page_title"], r["start"], r["end"], sess)
        r["total_views"] = res.total_views
        r["months_observed"] = res.months_observed
        r["ok"] = res.ok
        time.sleep(0.12)  # be gentler this time
        if i % 50 == 0:
            print(f"  {i}/{len(to_retry)}", file=sys.stderr)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader(); w.writerows(rows)
    ok = sum(1 for r in rows if str(r["ok"]).lower() == "true")
    print(f"done: {ok}/{len(rows)} ok", file=sys.stderr)


if __name__ == "__main__":
    main()
