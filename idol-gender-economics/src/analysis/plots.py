"""Matplotlib helpers for popularity-distribution figures."""
from __future__ import annotations

from typing import Sequence

import matplotlib.pyplot as plt
import numpy as np

from .distribution import lorenz_curve, gini


def plot_lorenz(
    series_by_label: dict[str, Sequence[float]],
    title: str = "Lorenz curve",
    ax: plt.Axes | None = None,
) -> plt.Axes:
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 6))
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey", label="equality")
    for label, values in series_by_label.items():
        pop, cum = lorenz_curve(values)
        g = gini(values)
        ax.plot(pop, cum, label=f"{label} (Gini={g:.3f})")
    ax.set_xlabel("cumulative share of groups")
    ax.set_ylabel("cumulative share of pageviews")
    ax.set_title(title)
    ax.legend()
    ax.set_aspect("equal")
    return ax


def plot_loghist(
    series_by_label: dict[str, Sequence[float]],
    title: str = "Popularity distribution (log10)",
    bins: int = 40,
    ax: plt.Axes | None = None,
) -> plt.Axes:
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 4.5))
    for label, values in series_by_label.items():
        arr = np.asarray(list(values), dtype=float)
        arr = arr[arr > 0]
        if arr.size == 0:
            continue
        ax.hist(np.log10(arr), bins=bins, alpha=0.5, label=f"{label} (n={arr.size})")
    ax.set_xlabel("log10(pageviews, 1 year)")
    ax.set_ylabel("groups")
    ax.set_title(title)
    ax.legend()
    return ax
