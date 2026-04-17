# Methodology

## Data acquisition

### 1. Group rosters — Wikipedia list pages

We scrape two Japanese Wikipedia list pages:

- `日本の女性アイドルグループの一覧`
- `日本の男性アイドルグループの一覧`

Implementation: `src/scraping/wikipedia_lists.py`.

- Traversal walks `h2 / h3 / ul / table` nodes in document order and assigns
  each group link to the nearest preceding heading (its "decade bucket").
- Entries are kept only if the `<a>` target is a real article (`/wiki/<title>`
  with no namespace prefix).
- Scraping halts at `関連項目 / 脚注 / 出典 / …` so we never collect links
  from the reference / external-link trailing sections.
- Output: `data/raw/groups.csv` with columns
  `gender, decade, name, href, page_title`.

### 2. Popularity — Wikimedia Pageviews REST API

For every `page_title` we call

```
GET https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/
    ja.wikipedia/all-access/user/{title}/monthly/{start}/{end}
```

The `user` granularity filter excludes bot and spider hits. We sum monthly
views over the window (default **2023-01-01 → 2023-12-31**, a fully archived
calendar year).

Output: `data/raw/pageviews.csv` with `total_views, months_observed, ok`.

## Why pageviews as a popularity proxy?

Pageviews are not fandom. But they are:

- **Real** — public telemetry archived by Wikimedia.
- **Comparable across groups and time** — same denominator (ja.wikipedia.org
  readers, bots filtered).
- **Well-correlated with cultural salience** — widely used in social-science
  research as an attention proxy.

What they are **not**:

- A measure of spending.
- A clean fandom signal — curiosity ("who is X?") and fandom ("what did X do
  last week?") both drive views.
- Comparable *in absolute level* to other platforms (YouTube, Twitter). We
  only compare pageviews to pageviews.

## Known limitations / biases

| Limitation                                               | Effect on analysis                                          |
| -------------------------------------------------------- | ----------------------------------------------------------- |
| Wikipedia coverage skews toward active / notable groups  | Undercounts short-lived local-idol groups on both sides.    |
| Pageviews conflate fans + curious non-fans               | Popular groups may be inflated relative to fandom strength. |
| Some groups share a name with non-idol topics            | Title disambiguation is partial (we use the page Wikipedia links to). |
| No individual-fan data                                   | "Fan concentration" is only measurable via aggregate tails. |
| Revenue / ARPU not publicly available at group level     | H4 cannot be tested. We do **not** fabricate proxy revenue. |
| `decade` is "list-position decade" not "debut year"      | For some groups the decade bucket reflects editor choice.   |

## Reproducibility

- All artefacts derive from two public sources, both polled with a descriptive
  `User-Agent`.
- Both scrapers are pure functions of the upstream HTML/JSON and the chosen
  date window — re-running regenerates `data/raw/` deterministically modulo
  Wikipedia edits.
- No RNG. No synthetic fill. If a field is missing upstream it stays empty.
