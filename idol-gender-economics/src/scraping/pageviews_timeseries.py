"""Fetch monthly pageview time series (2018-01 → 2024-12) per group.

Output (long-form): data/raw/pageviews_monthly.csv with columns
  page_title, year, month, views
"""
from __future__ import annotations

import csv
import sys
import time
import urllib.parse as up
from pathlib import Path

import requests

UA = "idol-gender-economics/0.1 (research; contact via repository)"
ENDPOINT = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
    "ja.wikipedia/all-access/user/{title}/monthly/{start}/{end}"
)
START = "20180101"
END = "20241231"


def fetch(title: str, session: requests.Session, *, max_retries: int = 4) -> list[tuple[str, int, int, int]]:
    enc = up.quote(title, safe="")
    url = ENDPOINT.format(title=enc, start=START, end=END)
    wait = 1.0
    for _ in range(max_retries):
        try:
            r = session.get(url, headers={"User-Agent": UA}, timeout=30)
        except requests.RequestException:
            time.sleep(wait); wait *= 1.7; continue
        if r.status_code == 200:
            items = r.json().get("items", [])
            rows = []
            for it in items:
                ts = it.get("timestamp", "")  # e.g. 2018010100
                if len(ts) < 6:
                    continue
                y, m = int(ts[:4]), int(ts[4:6])
                rows.append((title, y, m, int(it.get("views", 0))))
            return rows
        if r.status_code == 404:
            return []
        time.sleep(wait); wait *= 1.7
    return []


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    src = root / "data" / "raw" / "groups.csv"
    dst = root / "data" / "raw" / "pageviews_monthly.csv"
    with src.open(encoding="utf-8") as f:
        titles = [row["page_title"] for row in csv.DictReader(f) if row["page_title"]]
    seen = set()
    titles = [t for t in titles if not (t in seen or seen.add(t))]
    print(f"fetching monthly series for {len(titles)} titles (2018-01 → 2024-12)...",
          file=sys.stderr)
    sess = requests.Session()
    with dst.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["page_title", "year", "month", "views"])
        for i, t in enumerate(titles, 1):
            for row in fetch(t, sess):
                w.writerow(row)
            if i % 100 == 0:
                print(f"  {i}/{len(titles)}", file=sys.stderr)
            time.sleep(0.1)
    print(f"wrote -> {dst}", file=sys.stderr)


if __name__ == "__main__":
    main()
