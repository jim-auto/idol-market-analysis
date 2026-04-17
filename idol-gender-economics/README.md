# idol-gender-economics

Quantitative analysis of gender-based structural differences in the Japanese idol market.

The pipeline builds on **real, publicly available data only** — no synthetic or mocked
numbers are introduced. When a metric cannot be obtained from a public source it is
left out and documented as a limitation rather than fabricated.

## Sources

| Data                         | Source                                             | Kind              |
| ---------------------------- | -------------------------------------------------- | ----------------- |
| Group rosters (by gender)    | `ja.wikipedia.org` list pages                      | HTML scrape       |
| Popularity proxy (pageviews) | Wikimedia REST API `pageviews/per-article` (ja)    | Public JSON API   |

Both sources are consulted at a polite rate with a descriptive `User-Agent`.

## Quickstart

```bash
# 1. install deps (project uses pandas, numpy, matplotlib, requests, beautifulsoup4)
python -m pip install -r requirements.txt

# 2. pull real Wikipedia group lists
python -m src.scraping.wikipedia_lists      # -> data/raw/groups.csv

# 3. pull real pageview totals for every group's ja-Wikipedia page
python -m src.scraping.pageviews            # -> data/raw/pageviews.csv

# 4. join + run the notebooks
jupyter notebook notebooks/
```

## Layout

```
idol-gender-economics/
├── data/
│   ├── raw/            # scraped artefacts (groups.csv, pageviews.csv)
│   └── processed/      # joined / cleaned tables
├── notebooks/
│   ├── 01_supply_analysis.ipynb
│   ├── 02_popularity_distribution.ipynb
│   └── 03_fan_behavior.ipynb
├── src/
│   ├── scraping/
│   │   ├── wikipedia_lists.py    # scrape group directories
│   │   └── pageviews.py          # call Wikimedia pageview API
│   └── analysis/
│       ├── distribution.py       # Gini, Lorenz, top-k share
│       └── plots.py              # matplotlib helpers
└── docs/
    ├── hypothesis.md
    ├── methodology.md
    └── decisions.md
```

## Hypotheses under test

See `docs/hypothesis.md`. Each hypothesis is tested against data and may be
rejected, refined, or supported. Hypotheses are not load-bearing inputs —
they are outputs to be revised.
