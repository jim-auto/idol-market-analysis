"""Scrape each group's Wikipedia page and extract agency / label fields.

Writes data/raw/infoboxes.csv with columns:
  page_title, 事務所_raw, レコード会社_raw, レーベル_raw, members_raw, debut_raw

Only real text from the infobox is stored. Normalization to canonical agency
names happens downstream (src/analysis/agency.py) so the raw audit trail is
preserved.
"""
from __future__ import annotations

import csv
import re
import sys
import time
import urllib.parse as up
from pathlib import Path

import requests
from bs4 import BeautifulSoup

UA = "idol-gender-economics/0.1 (research; contact via repository)"

LABEL_KEYS = {
    "agency":  {"事務所", "所属事務所", "所属"},
    "label":   {"レコード会社", "所属レーベル"},
    "brand":   {"レーベル"},
    "members": {"メンバー", "メンバー数"},
    "debut":   {"デビュー", "デビュー日", "デビュー作", "活動開始", "活動期間"},
}


def _extract_cell(tr):
    """Return (label, value) from an infobox row, or (None, None)."""
    th = tr.find("th")
    td = tr.find("td")
    if not th or not td:
        return None, None
    # Use '\n' as separator so multi-line content (多くの事務所は複数行) stays splittable
    return th.get_text(" ", strip=True), td.get_text("\n", strip=True)


def parse_infobox(html: str) -> dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    ib = soup.select_one("table.infobox")
    out = {k: "" for k in LABEL_KEYS}
    if ib is None:
        return out
    for tr in ib.find_all("tr"):
        label, value = _extract_cell(tr)
        if label is None:
            continue
        for bucket, keys in LABEL_KEYS.items():
            if label in keys and not out[bucket]:
                out[bucket] = value
                break
    return out


def fetch_title(title: str, session: requests.Session, *, max_retries: int = 3) -> dict[str, str]:
    url = f"https://ja.wikipedia.org/wiki/{up.quote(title)}"
    wait = 1.0
    for _ in range(max_retries):
        try:
            r = session.get(url, headers={"User-Agent": UA}, timeout=30)
        except requests.RequestException:
            time.sleep(wait); wait *= 1.8; continue
        if r.status_code == 200:
            return parse_infobox(r.text)
        if r.status_code == 404:
            return {k: "" for k in LABEL_KEYS}
        time.sleep(wait); wait *= 1.8
    return {k: "" for k in LABEL_KEYS}


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    src_csv = root / "data" / "raw" / "groups.csv"
    dst_csv = root / "data" / "raw" / "infoboxes.csv"
    with src_csv.open(encoding="utf-8") as f:
        titles = [row["page_title"] for row in csv.DictReader(f) if row["page_title"]]
    # dedupe preserving order
    seen = set()
    titles = [t for t in titles if not (t in seen or seen.add(t))]
    print(f"scraping {len(titles)} infoboxes...", file=sys.stderr)

    sess = requests.Session()
    fields = ["page_title", "agency", "label", "brand", "members", "debut"]
    with dst_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for i, t in enumerate(titles, 1):
            d = fetch_title(t, sess)
            w.writerow({"page_title": t, **d})
            if i % 50 == 0:
                print(f"  {i}/{len(titles)}", file=sys.stderr)
            time.sleep(0.6)  # ~1.6 req/s, polite
    print(f"wrote -> {dst_csv}", file=sys.stderr)


if __name__ == "__main__":
    main()
