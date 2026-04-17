"""Fetch real monthly pageview totals for each group via the Wikimedia REST API.

API: https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/ja.wikipedia/all-access/user/{title}/monthly/{start}/{end}

Returns total views over the window — used as a popularity proxy.
This is real, public telemetry; no synthetic numbers are introduced.
"""
from __future__ import annotations

import time
import urllib.parse as up
from dataclasses import dataclass
from typing import Iterable

import requests

UA = "idol-gender-economics/0.1 (research; contact via repository)"
ENDPOINT = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
    "ja.wikipedia/all-access/user/{title}/monthly/{start}/{end}"
)


@dataclass(frozen=True)
class PageviewTotal:
    page_title: str
    start: str
    end: str
    total_views: int
    months_observed: int   # how many data points the API returned
    ok: bool               # False iff the API call failed / page missing


def _fetch_monthly(
    title: str,
    start: str,
    end: str,
    session: requests.Session,
    *,
    max_retries: int = 4,
    backoff: float = 1.5,
) -> PageviewTotal:
    enc = up.quote(title, safe="")
    url = ENDPOINT.format(title=enc, start=start, end=end)
    wait = 1.0
    for attempt in range(max_retries):
        try:
            r = session.get(url, headers={"User-Agent": UA}, timeout=30)
        except requests.RequestException:
            time.sleep(wait); wait *= backoff; continue
        if r.status_code == 200:
            items = r.json().get("items", [])
            total = sum(int(it.get("views", 0)) for it in items)
            return PageviewTotal(title, start, end, total, len(items), True)
        # 404 = the title doesn't exist on ja.wikipedia — genuine miss, don't retry
        if r.status_code == 404:
            return PageviewTotal(title, start, end, 0, 0, False)
        # 429 / 5xx / anything else — back off and try again
        time.sleep(wait); wait *= backoff
    return PageviewTotal(title, start, end, 0, 0, False)


def fetch_many(
    page_titles: Iterable[str],
    start: str = "20230101",
    end: str = "20231231",
    sleep: float = 0.05,
) -> list[PageviewTotal]:
    """Fetch totals for all titles over [start, end] in YYYYMMDD format.

    Default window = calendar year 2023 (stable, fully archived).
    """
    sess = requests.Session()
    out: list[PageviewTotal] = []
    for t in page_titles:
        out.append(_fetch_monthly(t, start, end, sess))
        time.sleep(sleep)
    return out


if __name__ == "__main__":
    import csv
    import sys
    from pathlib import Path
    from dataclasses import asdict

    root = Path(__file__).resolve().parents[2]
    src = root / "data" / "raw" / "groups.csv"
    dst = root / "data" / "raw" / "pageviews.csv"
    if not src.exists():
        print("missing groups.csv — run wikipedia_lists.py first", file=sys.stderr)
        sys.exit(1)
    with src.open(encoding="utf-8") as f:
        titles = [row["page_title"] for row in csv.DictReader(f) if row["page_title"]]
    # dedupe while preserving order
    seen = set()
    titles = [t for t in titles if not (t in seen or seen.add(t))]
    print(f"fetching pageviews for {len(titles)} titles...", file=sys.stderr)
    results = fetch_many(titles)
    with dst.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "page_title", "start", "end", "total_views", "months_observed", "ok"
        ])
        w.writeheader()
        for r in results:
            w.writerow(asdict(r))
    ok = sum(1 for r in results if r.ok)
    print(f"wrote {len(results)} rows ({ok} ok) -> {dst}", file=sys.stderr)
