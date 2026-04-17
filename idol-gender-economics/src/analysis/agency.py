"""Normalize the raw 事務所 text into canonical agency families,
and compute market-concentration statistics (HHI, Gini decomposition).

Canonical families were chosen from the agency-mapping research — each pattern
is a regex matched against the full 事務所 string. The LAST match in the text
wins, because Wikipedia infoboxes list 事務所 history chronologically (older →
newer with an arrow '→').
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd

from .distribution import gini


# --- canonical agency patterns (order does not matter; see tie-breaking below)
# Each entry: (canonical_name, regex_pattern, implied_gender_side or None)
AGENCY_PATTERNS: list[tuple[str, str, str | None]] = [
    # ---- male-leaning umbrellas
    ("STARTO",          r"STARTO|SMILE[- ]?UP|ジャニーズ事務所|ジャニーズ", "male"),
    ("LDH",             r"LDH",                                              "male"),
    ("TOBE",            r"TOBE",                                             "male"),
    ("LAPONE",          r"LAPONE",                                           None),   # LAPONE has both
    ("Amuse",           r"アミューズ|Amuse",                                   None),
    ("Stardust",        r"スターダスト|Stardust|EBiDAN|STAR PLANET",            None),
    ("avex",            r"avex|エイベックス",                                   None),
    ("Sony (坂道)",     r"乃木坂46合同会社|櫻坂46合同会社|日向坂46合同会社|Seed & Flower|Sony Music", "female"),
    ("AKB系",           r"AKS|Vernalossom|DH|Not yet|office48",              "female"),
    ("ハロプロ",         r"アップフロント|UP-FRONT|アップ ?フロント|ハロー!?プロジェクト", "female"),
    ("WACK",            r"WACK",                                             "female"),
    ("アソビシステム",    r"アソビシステム|KAWAII ?LAB",                         "female"),
    ("吉本",             r"吉本興業|ヨシモト",                                  None),
    ("Watanabe",        r"ワタナベ|WATANABE",                                  None),
    ("ポニーキャニオン",  r"ポニーキャニオン|Pony ?Canyon",                       None),
    ("T-Palette",       r"T[- ]?Palette|タワーレコード",                         "female"),
    ("ビクター",          r"ビクター|Victor",                                    None),
    ("テレビ朝日ミュージック", r"テレビ朝日ミュージック",                            None),
    ("TWIN PLANET",     r"TWIN ?PLANET",                                     None),
]

# Pre-compile for speed
_COMPILED = [(name, re.compile(pat, re.IGNORECASE), side)
             for name, pat, side in AGENCY_PATTERNS]


def normalize_agency(text: str) -> tuple[str, str | None]:
    """Return (canonical_name, implied_side).

    The LAST matching pattern in the text wins, which picks the most recent
    agency when the Wikipedia infobox lists a chronological agency history.
    """
    if not isinstance(text, str) or not text.strip():
        return ("不明", None)
    best_pos = -1
    best = ("その他・独立", None)
    for name, pat, side in _COMPILED:
        # find last match position
        positions = [m.start() for m in pat.finditer(text)]
        if positions and positions[-1] > best_pos:
            best_pos = positions[-1]
            best = (name, side)
    return best


def hhi(shares: Iterable[float]) -> float:
    """Herfindahl-Hirschman Index (0-1 when shares are fractions)."""
    s = np.asarray(list(shares), dtype=float)
    if s.sum() == 0:
        return float("nan")
    s = s / s.sum()
    return float(np.sum(s ** 2))


def gini_decomposition(df: pd.DataFrame, value_col: str, group_col: str) -> dict[str, float]:
    """Rough between/within Gini decomposition.

    Exact decomposition is only additive under special ordering; the common
    'Bhattacharya' / 'Dagum' split is used here.  For interpretability we
    report:
      - gini_total:    Gini over all observations
      - gini_between:  Gini over the group means (weighted by group size)
      - ratio:         gini_between / gini_total
    """
    vals = df[value_col].values.astype(float)
    groups = df[group_col].values
    total = gini(vals)

    # Between-group component: replace each observation by its group mean
    means = df.groupby(group_col)[value_col].mean().to_dict()
    rep = np.array([means[g] for g in groups], dtype=float)
    between = gini(rep)

    return {
        "gini_total": total,
        "gini_between": between,
        "between_ratio": between / total if total > 0 else float("nan"),
    }


def agency_table(df: pd.DataFrame, value_col: str = "total_views") -> pd.DataFrame:
    """One row per (gender, agency) with counts, totals, mean, share."""
    d = df.copy()
    grp = d.groupby(["gender", "agency"])
    out = grp.agg(
        n_groups=(value_col, "size"),
        total=(value_col, "sum"),
        mean=(value_col, "mean"),
    ).reset_index()
    out["share"] = out.groupby("gender")["total"].transform(lambda s: s / s.sum())
    return out.sort_values(["gender", "total"], ascending=[True, False])
