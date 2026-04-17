"""Distribution analysis utilities — Gini, Lorenz curve, top-k share.

All functions accept any real-valued, non-negative 1D sequence (list, np.array,
or pd.Series). No synthetic data is generated here.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np


def _to_sorted_nonneg(x: Sequence[float]) -> np.ndarray:
    a = np.asarray(list(x), dtype=float)
    if a.ndim != 1:
        raise ValueError("expected 1D sequence")
    if np.any(a < 0):
        raise ValueError("Gini is undefined for negative values")
    a = a[~np.isnan(a)]
    a.sort()
    return a


def gini(x: Sequence[float]) -> float:
    """Gini coefficient for a non-negative 1D distribution.

    Uses the sorted-index formula:
        G = (2 * sum(i * x_i) - (n+1) * sum(x_i)) / (n * sum(x_i))
    where x is sorted ascending and i runs from 1..n.

    Returns 0.0 when the sum is zero (perfect equality of all-zeros).
    """
    a = _to_sorted_nonneg(x)
    n = a.size
    if n == 0:
        return float("nan")
    s = a.sum()
    if s == 0:
        return 0.0
    idx = np.arange(1, n + 1)
    return float((2.0 * (idx * a).sum() - (n + 1) * s) / (n * s))


def lorenz_curve(x: Sequence[float]) -> tuple[np.ndarray, np.ndarray]:
    """Return (population_share, cumulative_value_share) with a leading (0, 0)."""
    a = _to_sorted_nonneg(x)
    n = a.size
    if n == 0:
        return np.array([0.0]), np.array([0.0])
    s = a.sum()
    if s == 0:
        return np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)
    pop = np.concatenate([[0.0], np.arange(1, n + 1) / n])
    cum = np.concatenate([[0.0], np.cumsum(a) / s])
    return pop, cum


def top_k_share(x: Sequence[float], k_fraction: float = 0.1) -> float:
    """Share of total value held by the top ``k_fraction`` of items."""
    if not 0 < k_fraction <= 1:
        raise ValueError("k_fraction must be in (0, 1]")
    a = _to_sorted_nonneg(x)[::-1]  # descending
    n = a.size
    if n == 0:
        return float("nan")
    s = a.sum()
    if s == 0:
        return 0.0
    k = max(1, int(np.ceil(n * k_fraction)))
    return float(a[:k].sum() / s)


def summary(x: Sequence[float]) -> dict[str, float]:
    a = np.asarray(list(x), dtype=float)
    return {
        "n": int(a.size),
        "sum": float(np.nansum(a)),
        "mean": float(np.nanmean(a)) if a.size else float("nan"),
        "median": float(np.nanmedian(a)) if a.size else float("nan"),
        "max": float(np.nanmax(a)) if a.size else float("nan"),
        "gini": gini(a),
        "top1_share": top_k_share(a, 0.01),
        "top10_share": top_k_share(a, 0.10),
        "top20_share": top_k_share(a, 0.20),
    }
