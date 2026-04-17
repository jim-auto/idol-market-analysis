"""Build agency-level analysis from infoboxes + monthly pageviews.

Outputs:
  - data/processed/agency_shares.csv         : (gender, agency, n_groups, total_2023_pv, share_2023)
  - data/processed/agency_year_share.csv     : (gender, agency, year, pv, share_within_gender)
  - data/processed/concentration_summary.csv : gender-level HHI and between/within Gini
  - ../../docs/assets/starto_share_trend.png
  - ../../docs/assets/agency_shares_bar.png
  - ../../docs/assets/hhi_trend.png
  - ../../docs/assets/between_within_gini.png

Real data only. No imputation.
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

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parent
ASSETS = REPO / "docs" / "assets"
PROC = PROJECT / "data" / "processed"
ASSETS.mkdir(parents=True, exist_ok=True)
PROC.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROJECT))

from src.analysis.agency import normalize_agency, hhi, agency_table, gini_decomposition  # noqa: E402
from src.analysis.distribution import gini  # noqa: E402

# ---- fonts
installed = {f.name for f in fm.fontManager.ttflist}
for name in ["Yu Gothic", "Meiryo", "MS Gothic", "Noto Sans CJK JP", "IPAexGothic"]:
    if name in installed:
        plt.rcParams["font.family"] = name; break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 120

F = "#e45756"; M = "#4c78a8"
COL = {"female": F, "male": M}

# ==========================================================
# Load
# ==========================================================
groups = pd.read_csv(PROJECT / "data" / "raw" / "groups.csv")
infoboxes = pd.read_csv(PROJECT / "data" / "raw" / "infoboxes.csv")
monthly = pd.read_csv(PROJECT / "data" / "raw" / "pageviews_monthly.csv")

# Normalize agencies
ib = infoboxes.copy()
ib["agency_raw"] = ib["agency"].fillna("")
norm = ib["agency_raw"].apply(normalize_agency)
ib["agency"] = norm.apply(lambda x: x[0])
ib["agency_side"] = norm.apply(lambda x: x[1])

# Join everything
df = groups.merge(ib[["page_title", "agency", "agency_side"]], on="page_title", how="left")
df["agency"] = df["agency"].fillna("不明")

# Aggregate monthly → yearly per group
yearly = monthly.groupby(["page_title", "year"])["views"].sum().reset_index()
yearly = yearly.merge(df[["page_title", "gender", "agency"]], on="page_title", how="left")
yearly = yearly.dropna(subset=["gender"])

# ==========================================================
# Table 1: agency totals for 2023 (comparable with earlier analysis)
# ==========================================================
y2023 = yearly[yearly["year"] == 2023]
t23 = (
    y2023.groupby(["gender", "agency"])
         .agg(n_groups=("page_title", "nunique"), total=("views", "sum"))
         .reset_index()
)
t23["share"] = t23.groupby("gender")["total"].transform(lambda s: s / s.sum())
t23 = t23.sort_values(["gender", "total"], ascending=[True, False])
t23.to_csv(PROC / "agency_shares.csv", index=False, encoding="utf-8")
print("top agencies 2023 (male):")
print(t23[t23["gender"] == "male"].head(10).to_string(index=False))
print("top agencies 2023 (female):")
print(t23[t23["gender"] == "female"].head(10).to_string(index=False))

# ==========================================================
# Table 2: agency share per year
# ==========================================================
ay = (
    yearly.groupby(["gender", "agency", "year"])
          .agg(pv=("views", "sum"), n_groups=("page_title", "nunique"))
          .reset_index()
)
ay["share"] = ay.groupby(["gender", "year"])["pv"].transform(lambda s: s / s.sum())
ay.to_csv(PROC / "agency_year_share.csv", index=False, encoding="utf-8")

# ==========================================================
# Fig A — STARTO share of male market over time
# ==========================================================
fig, ax = plt.subplots(figsize=(8, 4.5))
male_total = ay[ay["gender"] == "male"].groupby("year")["pv"].sum()
male_starto = ay[(ay["gender"] == "male") & (ay["agency"] == "STARTO")].groupby("year")["pv"].sum()
starto_share = (male_starto / male_total).reindex(sorted(male_total.index))

ax.plot(starto_share.index, starto_share.values * 100, marker="o", linewidth=2.5,
        color="#222222", label="STARTO（旧ジャニーズ）シェア")
ax.set_ylim(0, 100)
ax.axvline(2023, linestyle="--", color="#e45756", alpha=0.6)
ax.text(2023.1, 90, "2023 ジャニーズ廃止\n→ SMILE-UP. / STARTO\n+ タレント流出",
        fontsize=9, color="#e45756", va="top")
# annotate the specific drop
last_x = starto_share.index[-1]
last_y = starto_share.values[-1] * 100
peak_y = starto_share.values.max() * 100
ax.annotate(f"{last_y:.0f}%", xy=(last_x, last_y), xytext=(last_x - 0.3, last_y - 10),
            fontsize=10, color="#222222",
            arrowprops=dict(arrowstyle="->", color="#888"))
ax.set_ylabel("男性アイドル市場のPVシェア (%)")
ax.set_xlabel("年")
ax.set_title("STARTO（旧ジャニーズ）が男性アイドルPVに占めるシェアの推移")
ax.grid(alpha=0.3)
plt.tight_layout()
fig.savefig(ASSETS / "starto_share_trend.png")
plt.close(fig)
print(f"starto share by year:\n{starto_share}")

# ==========================================================
# Fig B — top agencies shares (2023) by gender
# ==========================================================
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, g in zip(axes, ["female", "male"]):
    sub = t23[t23["gender"] == g].head(8).copy()
    # append "その他" row
    rest = 1 - sub["share"].sum()
    if rest > 0:
        other = pd.DataFrame({"agency": ["その他"], "share": [rest]})
        sub = pd.concat([sub[["agency", "share"]], other], ignore_index=True)
    colors = [COL[g]] * (len(sub) - 1) + ["#bbbbbb"]
    ax.barh(sub["agency"][::-1], sub["share"][::-1] * 100, color=colors[::-1])
    ax.set_xlabel("2023 PV シェア (%)")
    ax.set_title(f"{g}：事務所別シェア上位 (2023)")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
plt.tight_layout()
fig.savefig(ASSETS / "agency_shares_bar.png")
plt.close(fig)

# ==========================================================
# Fig C — HHI time series by gender
# ==========================================================
hhi_rows = []
for (g, yr), sub in ay.groupby(["gender", "year"]):
    # compute HHI over agency PVs (shares)
    h = hhi(sub["pv"].values)
    hhi_rows.append({"gender": g, "year": yr, "hhi": h})
hhi_df = pd.DataFrame(hhi_rows).sort_values(["gender", "year"])

fig, ax = plt.subplots(figsize=(8, 4.5))
for g, sub in hhi_df.groupby("gender"):
    ax.plot(sub["year"], sub["hhi"], marker="o", linewidth=2, color=COL[g], label=g)
ax.axvline(2023, linestyle="--", color="#888", alpha=0.5)
ax.set_ylabel("HHI（事務所集中度 0-1）")
ax.set_xlabel("年")
ax.set_title("事務所集中度（HHI）の推移")
ax.legend()
ax.grid(alpha=0.3)
for spine in ("top", "right"): ax.spines[spine].set_visible(False)
plt.tight_layout()
fig.savefig(ASSETS / "hhi_trend.png")
plt.close(fig)
print(f"HHI by year × gender:\n{hhi_df}")

# ==========================================================
# Fig D — between-agency vs within-agency Gini (2023)
# ==========================================================
decomp_rows = []
for g, sub in yearly[yearly["year"] == 2023].groupby("gender"):
    d = gini_decomposition(sub, "views", "agency")
    d["gender"] = g
    decomp_rows.append(d)
decomp = pd.DataFrame(decomp_rows)
decomp.to_csv(PROC / "concentration_summary.csv", index=False, encoding="utf-8")

fig, ax = plt.subplots(figsize=(7, 4.5))
x = np.arange(len(decomp))
w = 0.38
ax.bar(x - w/2, decomp["gini_total"],   w, color=["#aaaaaa", "#666666"],
       label="全体のGini")
ax.bar(x + w/2, decomp["gini_between"], w, color=[F if r == "female" else M for r in decomp["gender"]],
       label="事務所間（between）Gini")
ax.set_xticks(x); ax.set_xticklabels(decomp["gender"])
ax.set_ylabel("Gini係数（PV, 2023）")
ax.set_title("不平等の構造分解：全体 vs 事務所間")
ax.legend()
for i, row in decomp.reset_index(drop=True).iterrows():
    ax.text(i, row["gini_total"] + 0.02, f"{row['gini_total']:.2f}", ha="center", fontsize=9)
    ax.text(i + w, row["gini_between"] + 0.02, f"{row['gini_between']:.2f}", ha="center", fontsize=9)
for spine in ("top", "right"): ax.spines[spine].set_visible(False)
plt.tight_layout()
fig.savefig(ASSETS / "between_within_gini.png")
plt.close(fig)
print(f"decomposition:\n{decomp}")

print("wrote figures & csvs.", file=sys.stderr)
