# Decisions

Recorded design decisions and the alternatives that were considered and rejected.

## D1 — Popularity proxy: Wikimedia pageviews (chosen)

**Alternatives considered:**

| Option                              | Why rejected                                            |
| ----------------------------------- | ------------------------------------------------------- |
| Twitter / X follower counts         | API gated; would require synthetic fill → violates the  |
|                                     | project's "no synthetic data" rule.                     |
| Instagram follower counts           | Same as above; additionally difficult to attribute to   |
|                                     | a group vs. individual account.                         |
| YouTube subscriber counts           | Attribution to group is inconsistent (official channel  |
|                                     | vs. label vs. member vs. sub-unit).                     |
| Oricon rank / single sales          | Paywalled, and covers only charting releases.           |
| Google Trends                       | Index numbers are not comparable across keywords in an  |
|                                     | absolute sense and are capped at 100.                   |
| **Wikimedia pageviews** (chosen)    | Real, public, globally comparable, bot-filtered via     |
|                                     | the `user` granularity. Widely used in attention        |
|                                     | economics research.                                     |

Trade-off: pageviews are a *popularity* proxy, not a *spending* proxy. We are
explicit about this in `methodology.md` and in H4.

## D2 — Unit of analysis: group, not member (chosen)

- Individual-member follower data is inconsistent across Johnny's / STARTO,
  Hello! Project and 46/48-series (agencies differ in individual-SNS policy).
- Group-level analysis is the directly-comparable unit across the market.
- Future extension (`notebooks/03_fan_behavior.ipynb`) explores member-count
  as a per-group attribute instead.

## D3 — Scope: groups only (chosen)

- Solo idols are excluded for the first iteration. The two Wikipedia list
  pages we use are explicitly *group* directories.
- Impact: underestimates the tail of the male market (which has a higher
  solo-idol share via Johnny's tradition). Noted as a bias in methodology.

## D4 — Time window for pageviews: calendar year 2023 (chosen)

- Fully archived, 12 complete months.
- Avoids 2024 partial-year skew at the time of writing.
- Avoids 2020–2021 COVID anomaly.

## D5 — No synthetic "fan-follow" matrix

The brief originally allowed a pseudo-follow matrix to test H2/H3. We
declined: the user's directive ("仮想データはNG") rules out any fabricated
distribution. Fan-behavior tests therefore rely only on **observed**
aggregate signals (pageview distribution shape, Gini, tail) and are
labelled as indirect in the hypothesis doc.

## D6 — Statistical tests: Mann–Whitney + bootstrap CI on Gini

- We do **not** run a two-sample t-test on pageviews — the distribution is
  heavy-tailed and Gaussian assumptions are invalid.
- Mann–Whitney U is used for a location comparison between male vs. female
  pageview distributions.
- A bootstrap (1 000 resamples) gives a 95 % CI on each gender's Gini, so the
  difference between Gini(female) and Gini(male) is reported with
  uncertainty instead of a single point estimate.
