# Hypotheses

These are the **initial** hypotheses. They are not the conclusions of the project —
each is revisited once the data is in, and may be rejected or sharpened.

## H1 — Supply asymmetry

> **Women's idol groups are supplied in greater number than men's.**

- Operationalization: count of distinct groups on `ja.wikipedia.org` list pages,
  broken down by gender and by debut decade.
- Null: group counts by gender are within ±10 % of each other.
- Status: *tested in `01_supply_analysis.ipynb`*.

## H2 — Male-fan concentration

> **Male fans concentrate spending on a small number of idols.**

Because we cannot observe individual spending, this is tested **indirectly**
through the distribution of attention toward female idol groups (the audience
of which skews male):

- Gini coefficient of yearly ja-Wikipedia pageviews across female groups.
- Top-1 / top-10 / top-20 % pageview share.
- Shape of the right tail (log-histogram).

- Null: pageview distribution for female groups is no more concentrated than for
  male groups.
- Status: *tested in `02_popularity_distribution.ipynb`*.
- Known caveat: pageviews conflate casual-reader curiosity with fan attention.
  See `docs/methodology.md`.

## H3 — Female-fan dispersion

> **Female fans spread attention across several idols rather than concentrating
> on one.**

Indirect test, mirror of H2:

- Gini / top-k share on male-group pageviews should be *lower* than female-group
  pageviews if H3 holds (more even distribution = more disperse attention).

- Null: no gender difference in Gini.
- Status: *tested in `02_popularity_distribution.ipynb`*, with additional
  per-group fan-overlap proxies explored in `03_fan_behavior.ipynb`.

## H4 — Monetization structure differs by gender

> **Revenue per fan-unit differs by gender of the idol.**

- Not directly testable with open data. We document this in
  `docs/methodology.md` as a limitation and only discuss qualitatively — no
  synthetic revenue figures are fabricated.

## Findings (2026-04-17 run)

Pipeline: `groups.csv` (n=923, Wikipedia) + 2023 ja-Wikipedia pageviews
(n=879 groups with observable views; 44 pages unreachable on the API).

| Hypothesis                 | Verdict               | Evidence                                                              |
| -------------------------- | --------------------- | --------------------------------------------------------------------- |
| H1 supply asymmetry        | **Supported**         | 716 female vs 207 male groups (3.46 ×). Ratio grew from 1.29 × in 1980s to 7.73 × in 2010s. |
| H2 male-fan concentration  | **Directionally supported** | Gini of attention on female groups = 0.814 vs 0.753 for male. 95 % bootstrap CI on the difference = (0.004, 0.119), excludes 0. |
| H3 female-fan dispersion   | **Directionally supported** | Male-group Gini lower than female-group Gini (same bootstrap CI). Top-10 % share: 72.5 % (F) vs 60.0 % (M). |
| H4 monetization            | **Untestable here**   | No open ARPU data. No synthetic revenue used (see D5).                |

Secondary signals from `03_fan_behavior.ipynb`:

- **Dominance** (max ÷ median pageviews): 503 × (female) vs 80 × (male) —
  female-idol market has a far more dominant top group relative to the
  median group.
- **Decade trend**: Gini has risen within both genders since the 1980s,
  more steeply for women (0.61 → 0.85, 1980s → 2010s). Consistent with a
  "star system" forming in the female-idol market.

These are indirect signals. See `methodology.md` for why pageviews ≠ spending.

## Update log

| Date       | Change                                                                |
| ---------- | --------------------------------------------------------------------- |
| 2026-04-17 | Initial draft. Awaiting results from notebooks.                       |
| 2026-04-17 | First real-data run; H1, H2, H3 all directionally supported (above).  |
| 2026-04-17 | Added agency + 2018-2024 monthly PV layer. New findings: STARTO share of male PV dropped from 65% (2020 peak) to 49% (2024). Male market HHI fell from 0.46 to 0.30 in 4 years — the male-vs-female Gini gap is primarily explained by STARTO's dominance (68 % of male Gini is between-agency; only 58 % for female). |
