"""Generate the three analysis notebooks via nbformat.

Running this script (re)writes:
- notebooks/01_supply_analysis.ipynb
- notebooks/02_popularity_distribution.ipynb
- notebooks/03_fan_behavior.ipynb

The notebook cells are then executed with nbclient; their outputs are embedded.
"""
from __future__ import annotations

import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks"
OUT.mkdir(exist_ok=True)


def md(*lines: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell("\n".join(lines))


def code(*lines: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell("\n".join(lines))


SETUP = [
    code(
        "import sys, os",
        "from pathlib import Path",
        "# add repo root so `import src.analysis...` works from a notebook",
        "ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()",
        "if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))",
        "",
        "import numpy as np",
        "import pandas as pd",
        "import matplotlib.pyplot as plt",
        "",
        "from src.analysis.distribution import gini, lorenz_curve, top_k_share, summary",
        "from src.analysis import plots as iplot",
        "",
        "pd.set_option('display.max_rows', 30)",
        "plt.rcParams['figure.dpi'] = 110",
        "# Pick a Japanese-capable font if one is installed (Windows-common names tried first).",
        "import matplotlib.font_manager as fm",
        "_installed = {f.name for f in fm.fontManager.ttflist}",
        "for _f in ['Yu Gothic', 'Meiryo', 'MS Gothic', 'Noto Sans CJK JP', 'IPAexGothic']:",
        "    if _f in _installed:",
        "        plt.rcParams['font.family'] = _f; break",
        "plt.rcParams['axes.unicode_minus'] = False",
    ),
    code(
        "groups = pd.read_csv(ROOT / 'data' / 'raw' / 'groups.csv')",
        "pv     = pd.read_csv(ROOT / 'data' / 'raw' / 'pageviews.csv')",
        "df = groups.merge(pv, on='page_title', how='left')",
        "print(df.shape)",
        "df.head()",
    ),
]


def nb_supply() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.cells = [
        md(
            "# 01 — 供給量分析 (Supply analysis)",
            "",
            "**Question.** Is there a supply asymmetry between women's and men's",
            "idol groups in Japan, and how has it changed over time?",
            "",
            "Data: `data/raw/groups.csv` (scraped Wikipedia list pages — no synthetic rows).",
        ),
        *SETUP,
        md("## 1.1 Total count by gender"),
        code(
            "counts = df.groupby('gender').size().rename('n_groups').to_frame()",
            "counts['share'] = counts['n_groups'] / counts['n_groups'].sum()",
            "counts",
        ),
        md(
            "## 1.2 Decade distribution",
            "",
            "Wikipedia's list pages bucket each group into a decade. We keep that",
            "bucket as-is (see `docs/methodology.md` for caveats).",
        ),
        code(
            "tmp = df.copy()",
            "tmp['decade'] = tmp['decade'].astype(str)",
            "is_decade = tmp['decade'].str.fullmatch(r'\\d{4}年代').fillna(False)",
            "piv = tmp[is_decade].groupby(['decade','gender']).size().unstack(fill_value=0)",
            "piv = piv.sort_index()",
            "piv",
        ),
        code(
            "fig, ax = plt.subplots(figsize=(8, 4.5))",
            "piv.plot(kind='bar', ax=ax)",
            "ax.set_title('Idol groups by debut-decade bucket (Wikipedia)')",
            "ax.set_ylabel('number of groups')",
            "ax.set_xlabel('decade bucket')",
            "plt.tight_layout(); plt.show()",
        ),
        md(
            "## 1.3 Ratio of female-to-male groups per decade",
            "",
            "A value above 1 means more women's groups were listed for that decade.",
        ),
        code(
            "ratio = (piv['female'] / piv['male'].replace(0, np.nan)).rename('female_per_male')",
            "ratio.to_frame()",
        ),
        md(
            "## 1.4 Result vs. H1",
            "",
            "**H1 = women's idol groups are supplied in greater number.**",
            "",
            "The cell below prints the empirical verdict.",
        ),
        code(
            "n_f, n_m = counts.loc['female','n_groups'], counts.loc['male','n_groups']",
            "print(f'female: {n_f}')",
            "print(f'male:   {n_m}')",
            "print(f'female / male = {n_f/n_m:.2f}x')",
            "verdict = 'supported' if n_f > 1.1*n_m else 'rejected' if n_m > 1.1*n_f else 'roughly balanced'",
            "print(f'H1 is {verdict} at the aggregate level.')",
        ),
    ]
    return nb


def nb_popularity() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.cells = [
        md(
            "# 02 — 人気分布分析 (Popularity distribution)",
            "",
            "**Question.** How unequally is attention distributed across idol groups,",
            "and does the shape of that distribution differ by gender?",
            "",
            "Popularity proxy: 2023 full-year ja-Wikipedia pageviews (bot-filtered).",
            "See `docs/methodology.md` for why this is a proxy, not a measure of spending.",
        ),
        *SETUP,
        code(
            "data = df[df['ok'] == True].copy()",
            "data['total_views'] = data['total_views'].astype(float)",
            "print('groups with pageview data:', len(data), ' (dropped', (df['ok']!=True).sum(), ')')",
            "data.groupby('gender')['total_views'].describe()[['count','mean','50%','max']]",
        ),
        md("## 2.1 Headline inequality measures"),
        code(
            "rows = []",
            "for g, sub in data.groupby('gender'):",
            "    s = summary(sub['total_views'].values)",
            "    s = {'gender': g, **s}",
            "    rows.append(s)",
            "stat = pd.DataFrame(rows).set_index('gender')",
            "stat[['n','sum','mean','median','max','gini','top1_share','top10_share','top20_share']]",
        ),
        md(
            "## 2.2 Lorenz curve — how unequal *is* the attention?",
            "",
            "Gini = 0 is perfect equality (flat fan attention across groups).",
            "Gini → 1 means (almost) all attention goes to one group.",
        ),
        code(
            "series = {",
            "    g: sub['total_views'].values for g, sub in data.groupby('gender')",
            "}",
            "fig, ax = plt.subplots(figsize=(6,6))",
            "iplot.plot_lorenz(series, title='Lorenz curve — pageviews 2023', ax=ax)",
            "plt.tight_layout(); plt.show()",
        ),
        md("## 2.3 Log-histogram of pageviews"),
        code(
            "fig, ax = plt.subplots(figsize=(8, 4.5))",
            "iplot.plot_loghist(series, title='2023 ja-Wikipedia pageviews per group', ax=ax)",
            "plt.tight_layout(); plt.show()",
        ),
        md(
            "## 2.4 Bootstrap CI on each Gini coefficient",
            "",
            "1 000 resamples, 95 % percentile CI. We compare the *difference* between",
            "Gini(female) and Gini(male); the null of \"no difference\" is rejected if",
            "the CI on (Gini_f − Gini_m) excludes 0.",
        ),
        code(
            "rng = np.random.default_rng(0)",
            "B = 1000",
            "by = {g: sub['total_views'].values for g, sub in data.groupby('gender')}",
            "boots = {}",
            "for g, arr in by.items():",
            "    n = len(arr)",
            "    b = np.empty(B)",
            "    for k in range(B):",
            "        b[k] = gini(rng.choice(arr, size=n, replace=True))",
            "    boots[g] = b",
            "ci = {g: np.percentile(b, [2.5, 97.5]) for g, b in boots.items()}",
            "diff = boots['female'] - boots['male']",
            "diff_ci = np.percentile(diff, [2.5, 97.5])",
            "print('Gini CI by gender:', {g: (float(ci[g][0]), float(ci[g][1])) for g in ci})",
            "print('Gini(female) - Gini(male) 95% CI:', (float(diff_ci[0]), float(diff_ci[1])))",
        ),
        md(
            "## 2.5 Result vs. H2 / H3",
            "",
            "- **H2 (male-fan concentration).** Expect Gini to be *high* among",
            "  female-idol groups (their audience is majority male) and/or a large",
            "  top-10 % share.",
            "- **H3 (female-fan dispersion).** Expect Gini to be *lower* among",
            "  male-idol groups than among female groups.",
            "",
            "The cell below prints the directional verdict.",
        ),
        code(
            "gf = stat.loc['female','gini']; gm = stat.loc['male','gini']",
            "print(f'Gini(female groups) = {gf:.3f}')",
            "print(f'Gini(male   groups) = {gm:.3f}')",
            "print(f'top-10% share female = {stat.loc[\"female\",\"top10_share\"]:.3f}')",
            "print(f'top-10% share male   = {stat.loc[\"male\",\"top10_share\"]:.3f}')",
            "sign = np.sign(gf - gm)",
            "if diff_ci[0] > 0:",
            "    print('Female pageview distribution is MORE concentrated than male (CI excludes 0) — H2/H3 directionally supported.')",
            "elif diff_ci[1] < 0:",
            "    print('Female pageview distribution is LESS concentrated than male (CI excludes 0) — H2/H3 contradicted.')",
            "else:",
            "    print('No significant difference in Gini between genders at 95% — H2/H3 NOT supported by this proxy.')",
        ),
    ]
    return nb


def nb_fan_behavior() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.cells = [
        md(
            "# 03 — ファン行動 (Fan behavior, indirect)",
            "",
            "**Question.** Without individual-fan data, can aggregate attention shape",
            "tell us anything about 'concentration vs. dispersion'?",
            "",
            "Following `docs/decisions.md` D5 we refuse to fabricate a synthetic",
            "fan-follow matrix. Instead we examine three observable indirect signals:",
            "",
            "1. Tail index of pageviews (how heavy is the long tail?)",
            "2. Dominance ratio: top group ÷ median group",
            "3. Per-decade inequality trend (is concentration growing or dispersing?)",
        ),
        *SETUP,
        code(
            "data = df[df['ok'] == True].copy()",
            "data['total_views'] = data['total_views'].astype(float)",
        ),
        md("## 3.1 Dominance ratio"),
        code(
            "def dominance(x):",
            "    x = np.asarray(x, dtype=float)",
            "    x = x[x > 0]",
            "    if x.size == 0: return np.nan",
            "    return float(x.max() / np.median(x))",
            "",
            "dom = data.groupby('gender')['total_views'].apply(dominance).rename('top_over_median')",
            "dom.to_frame()",
        ),
        md(
            "## 3.2 Tail — how heavy?",
            "",
            "We fit a simple power-law-like line on the log-log rank plot to",
            "visually compare tail thickness between genders.",
        ),
        code(
            "fig, ax = plt.subplots(figsize=(7, 4.5))",
            "for g, sub in data.groupby('gender'):",
            "    v = np.sort(sub['total_views'].values)[::-1]",
            "    v = v[v > 0]",
            "    r = np.arange(1, v.size+1)",
            "    ax.loglog(r, v, label=g, marker='.', linestyle='none', alpha=0.6)",
            "ax.set_xlabel('rank'); ax.set_ylabel('pageviews (2023)')",
            "ax.set_title('Rank-size plot — log-log'); ax.legend()",
            "plt.tight_layout(); plt.show()",
        ),
        md(
            "## 3.3 Per-decade inequality trend",
            "",
            "Does Gini rise or fall within each gender as we move to more recent",
            "decades? A rising Gini with more debuts could indicate 'star-system'",
            "formation; falling Gini indicates a more fragmented market.",
        ),
        code(
            "rows = []",
            "for (g, dec), sub in data.groupby(['gender','decade']):",
            "    if not isinstance(dec, str) or not dec.endswith('年代'): continue",
            "    if len(sub) < 5: continue  # need some sample size",
            "    rows.append({'gender': g, 'decade': dec, 'n': len(sub), 'gini': gini(sub['total_views'].values)})",
            "tr = pd.DataFrame(rows).sort_values(['gender','decade'])",
            "tr",
        ),
        code(
            "fig, ax = plt.subplots(figsize=(7, 4))",
            "for g, sub in tr.groupby('gender'):",
            "    ax.plot(sub['decade'], sub['gini'], marker='o', label=g)",
            "ax.set_ylabel('Gini of pageviews'); ax.set_xlabel('decade bucket')",
            "ax.set_title('Concentration of attention by decade'); ax.legend()",
            "plt.tight_layout(); plt.show()",
        ),
        md(
            "## 3.4 Interpretation (qualitative)",
            "",
            "- Higher `top_over_median` for one gender ⇒ that market has a more",
            "  dominant \"star\" group relative to typical peers.",
            "- A Gini that rises with more recent decades ⇒ new entrants are not",
            "  eroding the leaders' attention share — consistent with a",
            "  *concentrating* fandom story (H2).",
            "- A Gini that falls with more recent decades ⇒ the market is",
            "  fragmenting — attention is being spread across more groups,",
            "  consistent with a *dispersing* fandom story (H3).",
            "",
            "These are observational signals only; individual-fan behavior is",
            "**not** directly measured here.",
        ),
    ]
    return nb


def main() -> None:
    nb_map = {
        "01_supply_analysis.ipynb": nb_supply(),
        "02_popularity_distribution.ipynb": nb_popularity(),
        "03_fan_behavior.ipynb": nb_fan_behavior(),
    }
    for name, nb in nb_map.items():
        path = OUT / name
        with path.open("w", encoding="utf-8") as f:
            nbf.write(nb, f)
        print(f"wrote {path}", file=sys.stderr)


if __name__ == "__main__":
    main()
