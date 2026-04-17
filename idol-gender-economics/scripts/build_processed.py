"""Join raw scrapes into a single analysis-ready table at data/processed/groups_pageviews.csv."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    groups = pd.read_csv(ROOT / "data" / "raw" / "groups.csv")
    pv = pd.read_csv(ROOT / "data" / "raw" / "pageviews.csv")
    df = groups.merge(pv, on="page_title", how="left")
    out = ROOT / "data" / "processed" / "groups_pageviews.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, encoding="utf-8")
    print(f"wrote {len(df)} rows -> {out}", file=sys.stderr)
    print(df.groupby(["gender", "ok"]).size(), file=sys.stderr)


if __name__ == "__main__":
    main()
