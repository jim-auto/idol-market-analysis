"""Render standalone PNG figures for the GitHub Pages landing page.

Outputs go to ../../docs/assets/ at the repo root so they're served by Pages.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]          # idol-gender-economics/
REPO = PROJECT.parent                                  # repo root
ASSETS = REPO / "docs" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT))
from src.analysis.distribution import gini, lorenz_curve, top_k_share  # noqa: E402

# --- font: pick a Japanese-capable face if available
installed = {f.name for f in fm.fontManager.ttflist}
for name in ["Yu Gothic", "Meiryo", "MS Gothic", "Noto Sans CJK JP", "IPAexGothic"]:
    if name in installed:
        plt.rcParams["font.family"] = name
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 120

F = "#e45756"   # female
M = "#4c78a8"   # male
COL = {"female": F, "male": M}

# --- load
groups = pd.read_csv(PROJECT / "data" / "raw" / "groups.csv")
pv = pd.read_csv(PROJECT / "data" / "raw" / "pageviews.csv")
df = groups.merge(pv, on="page_title", how="left")
data = df[df["ok"] == True].copy()
data["total_views"] = data["total_views"].astype(float)

# ============================================================
# Fig 1 — Supply by decade (stacked bar)
# ============================================================
tmp = df.copy()
tmp["decade"] = tmp["decade"].astype(str)
mask = tmp["decade"].str.fullmatch(r"\d{4}年代").fillna(False)
piv = tmp[mask].groupby(["decade", "gender"]).size().unstack(fill_value=0).sort_index()

fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(piv.index))
w = 0.38
ax.bar(x - w/2, piv["female"], w, label=f"女性 (n={piv['female'].sum()})", color=F)
ax.bar(x + w/2, piv["male"],   w, label=f"男性 (n={piv['male'].sum()})",   color=M)
ax.set_xticks(x); ax.set_xticklabels(piv.index, rotation=0)
ax.set_ylabel("グループ数")
ax.set_title("年代バケット別アイドルグループ数 (Wikipedia)")
ax.legend()
for spine in ("top", "right"): ax.spines[spine].set_visible(False)
plt.tight_layout()
fig.savefig(ASSETS / "supply_by_decade.png")
plt.close(fig)

# ============================================================
# Fig 2 — Lorenz curves (pageviews 2023)
# ============================================================
fig, ax = plt.subplots(figsize=(6, 6))
ax.plot([0, 1], [0, 1], "--", color="grey", label="完全平等")
for g, sub in data.groupby("gender"):
    pop, cum = lorenz_curve(sub["total_views"].values)
    gi = gini(sub["total_views"].values)
    ax.plot(pop, cum, color=COL[g], linewidth=2, label=f"{g} (Gini={gi:.3f})")
ax.set_xlabel("グループ数の累積シェア")
ax.set_ylabel("ページビューの累積シェア")
ax.set_title("ローレンツ曲線 — 2023年 ja.Wikipedia PV")
ax.set_aspect("equal"); ax.legend()
plt.tight_layout()
fig.savefig(ASSETS / "lorenz.png")
plt.close(fig)

# ============================================================
# Fig 3 — Log-histogram of pageviews
# ============================================================
fig, ax = plt.subplots(figsize=(8, 4.5))
for g, sub in data.groupby("gender"):
    arr = sub["total_views"].values.astype(float)
    arr = arr[arr > 0]
    ax.hist(np.log10(arr), bins=40, alpha=0.55, color=COL[g], label=f"{g} (n={arr.size})")
ax.set_xlabel("log10(年間PV)")
ax.set_ylabel("グループ数")
ax.set_title("人気分布（log10ヒストグラム）")
ax.legend()
for spine in ("top", "right"): ax.spines[spine].set_visible(False)
plt.tight_layout()
fig.savefig(ASSETS / "loghist.png")
plt.close(fig)

# ============================================================
# Fig 4 — Rank-size (log-log)
# ============================================================
fig, ax = plt.subplots(figsize=(7, 4.5))
for g, sub in data.groupby("gender"):
    v = np.sort(sub["total_views"].values)[::-1]
    v = v[v > 0]
    r = np.arange(1, v.size + 1)
    ax.loglog(r, v, marker=".", linestyle="none", alpha=0.55, color=COL[g], label=g)
ax.set_xlabel("順位 (rank)")
ax.set_ylabel("ページビュー (2023)")
ax.set_title("ランクサイズ分布（log-log）")
ax.legend()
plt.tight_layout()
fig.savefig(ASSETS / "rank_size.png")
plt.close(fig)

# ============================================================
# Fig 5 — Gini by decade
# ============================================================
rows = []
for (g, dec), sub in data.groupby(["gender", "decade"]):
    if not isinstance(dec, str) or not dec.endswith("年代"):
        continue
    if len(sub) < 5:
        continue
    rows.append({"gender": g, "decade": dec, "n": len(sub),
                 "gini": gini(sub["total_views"].values)})
tr = pd.DataFrame(rows).sort_values(["gender", "decade"])

fig, ax = plt.subplots(figsize=(7, 4.5))
for g, sub in tr.groupby("gender"):
    ax.plot(sub["decade"], sub["gini"], marker="o", linewidth=2,
            color=COL[g], label=g)
ax.set_ylabel("Gini係数（PV）"); ax.set_xlabel("年代バケット")
ax.set_title("年代別の注目の集中度")
ax.legend()
for spine in ("top", "right"): ax.spines[spine].set_visible(False)
plt.tight_layout()
fig.savefig(ASSETS / "gini_by_decade.png")
plt.close(fig)

# ============================================================
# Fig 6 — Headline stats card (bar chart)
# ============================================================
stats = []
for g, sub in data.groupby("gender"):
    vals = sub["total_views"].values
    stats.append({
        "gender": g,
        "Gini": gini(vals),
        "top10_share": top_k_share(vals, 0.10),
        "top1_share":  top_k_share(vals, 0.01),
    })
stat = pd.DataFrame(stats).set_index("gender")

fig, ax = plt.subplots(figsize=(7, 4))
x = np.arange(len(stat.columns))
w = 0.38
ax.bar(x - w/2, stat.loc["female"], w, color=F, label="女性")
ax.bar(x + w/2, stat.loc["male"],   w, color=M, label="男性")
ax.set_xticks(x); ax.set_xticklabels(["Gini", "Top 10% シェア", "Top 1% シェア"])
ax.set_ylabel("値"); ax.set_ylim(0, 1)
ax.set_title("集中度指標の男女比較（2023 PV）")
ax.legend()
for spine in ("top", "right"): ax.spines[spine].set_visible(False)
for i, col in enumerate(stat.columns):
    ax.text(i - w/2, stat.loc["female", col] + 0.02, f"{stat.loc['female', col]:.2f}",
            ha="center", fontsize=9)
    ax.text(i + w/2, stat.loc["male", col] + 0.02, f"{stat.loc['male', col]:.2f}",
            ha="center", fontsize=9)
plt.tight_layout()
fig.savefig(ASSETS / "headline_stats.png")
plt.close(fig)

print("wrote PNGs to", ASSETS, file=sys.stderr)
for p in sorted(ASSETS.glob("*.png")):
    print(" -", p.name, f"({p.stat().st_size // 1024} KB)", file=sys.stderr)
