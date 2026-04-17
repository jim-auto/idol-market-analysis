"""Scrape Japanese Wikipedia list pages for male/female idol groups.

Source pages (public Wikipedia content, CC BY-SA):
- https://ja.wikipedia.org/wiki/日本の女性アイドルグループの一覧
- https://ja.wikipedia.org/wiki/日本の男性アイドルグループの一覧

Output: a list of dicts with {gender, decade, name, href, page_title}.
No synthetic data is generated — if a field is missing on Wikipedia it stays empty.
"""
from __future__ import annotations

import re
import time
import urllib.parse as up
from dataclasses import dataclass, asdict
from typing import Iterable

import requests
from bs4 import BeautifulSoup, Tag

UA = "idol-gender-economics/0.1 (research; contact via repository)"

FEMALE_URL = (
    "https://ja.wikipedia.org/wiki/"
    + up.quote("日本の女性アイドルグループの一覧")
)
MALE_URL = (
    "https://ja.wikipedia.org/wiki/"
    + up.quote("日本の男性アイドルグループの一覧")
)

# Sections that appear after the main lists and must not be scraped.
STOP_HEADINGS = {
    "関連項目", "脚注", "出典", "注釈", "参考文献", "外部リンク",
}

# Section headings we want to treat as the "top-level decade bucket".
DECADE_PATTERNS = [
    re.compile(r"^(\d{4}年代)"),
    re.compile(r"^(\d{4}年代\s*-\s*\d{4}年代)"),
]


@dataclass(frozen=True)
class GroupEntry:
    gender: str           # "female" | "male"
    decade: str           # e.g. "2010年代"
    name: str             # display text
    href: str             # Wikipedia href (may be protocol-relative)
    page_title: str       # decoded ja.wikipedia.org page title (or "")


def _is_group_link(href: str) -> bool:
    """True iff href points to a regular Wikipedia article (not anchor, not namespaced)."""
    if not href or "/wiki/" not in href:
        return False
    tail = href.split("/wiki/", 1)[1]
    if tail.startswith("#"):
        return False
    # Namespace pages like "Help:..." "Category:..." "File:..." — exclude.
    if ":" in tail.split("#", 1)[0].split("/", 1)[0]:
        return False
    return True


def _page_title(href: str) -> str:
    if "/wiki/" not in href:
        return ""
    tail = href.split("/wiki/", 1)[1].split("#", 1)[0]
    return up.unquote(tail)


def _normalize_decade(raw: str) -> str:
    """Collapse a heading into a decade bucket when possible."""
    raw = raw.strip()
    for pat in DECADE_PATTERNS:
        m = pat.match(raw)
        if m:
            return m.group(1).replace(" ", "")
    return raw


def _fetch(url: str) -> BeautifulSoup:
    resp = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")


def _iter_content_elements(soup: BeautifulSoup) -> Iterable[Tag]:
    content = soup.select_one("div.mw-parser-output")
    if content is None:
        return []
    return content.find_all(["h2", "h3", "ul", "table"])


def scrape_list(url: str, gender: str, sleep: float = 0.5) -> list[GroupEntry]:
    soup = _fetch(url)
    time.sleep(sleep)  # be polite

    current_decade: str | None = None
    seen: set[tuple[str, str]] = set()
    rows: list[GroupEntry] = []
    stopped = False

    for el in _iter_content_elements(soup):
        if stopped:
            break
        if el.name in ("h2", "h3"):
            text = el.get_text(" ", strip=True).replace("[編集]", "").strip()
            if text in STOP_HEADINGS:
                stopped = True
                continue
            current_decade = _normalize_decade(text)
        elif el.name == "ul":
            if el.find_parent("table") is not None:
                continue
            for li in el.find_all("li", recursive=False):
                a = li.find("a")
                if not a or not _is_group_link(a.get("href", "")):
                    continue
                name = a.get_text(strip=True)
                href = a["href"]
                key = (name, href)
                if key in seen:
                    continue
                seen.add(key)
                rows.append(GroupEntry(
                    gender=gender,
                    decade=current_decade or "",
                    name=name,
                    href=href,
                    page_title=_page_title(href),
                ))
        elif el.name == "table" and "wikitable" in (el.get("class") or []):
            for tr in el.find_all("tr"):
                tds = tr.find_all("td")
                if not tds:
                    continue
                a = tds[0].find("a")
                if not a or not _is_group_link(a.get("href", "")):
                    continue
                name = a.get_text(strip=True)
                href = a["href"]
                key = (name, href)
                if key in seen:
                    continue
                seen.add(key)
                rows.append(GroupEntry(
                    gender=gender,
                    decade=current_decade or "",
                    name=name,
                    href=href,
                    page_title=_page_title(href),
                ))
    return rows


def scrape_all() -> list[GroupEntry]:
    rows: list[GroupEntry] = []
    rows.extend(scrape_list(FEMALE_URL, "female"))
    rows.extend(scrape_list(MALE_URL, "male"))
    return rows


if __name__ == "__main__":
    import csv
    import sys
    from pathlib import Path

    out = Path(__file__).resolve().parents[2] / "data" / "raw" / "groups.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = scrape_all()
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["gender", "decade", "name", "href", "page_title"])
        w.writeheader()
        for r in rows:
            w.writerow(asdict(r))
    print(f"wrote {len(rows)} rows -> {out}", file=sys.stderr)
