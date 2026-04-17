# idol-market-analysis

日本のアイドル市場における男女差の定量分析。
**実データ（Wikipedia + Wikimedia Pageviews API）のみ**で構築。

- 分析結果サイト: https://jim-auto.github.io/idol-market-analysis/
- プロジェクト本体: [`idol-gender-economics/`](./idol-gender-economics/)

## 構成

- `idol-gender-economics/` — 分析パイプライン（scraping / analysis / notebooks / docs）
- `docs/` — GitHub Pages 用の静的サイト（トップページ + レンダリング済みノートブック）

## クイックスタート

```bash
cd idol-gender-economics
python -m pip install -r requirements.txt
python -m src.scraping.wikipedia_lists
python -m src.scraping.pageviews
python scripts/refetch_failed_pageviews.py
python scripts/build_processed.py
python scripts/execute_notebooks.py
```

詳細は [`idol-gender-economics/README.md`](./idol-gender-economics/README.md) を参照。
