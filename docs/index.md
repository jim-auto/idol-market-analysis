---
title: Idol Gender Economics
---

# 日本アイドル市場の男女差分析

**実データ（Wikipedia + Wikimedia Pageviews API）のみ**で、
女性/男性アイドルグループの供給量・人気分布・集中度を定量比較したリポジトリです。
仮想データは一切使用していません。

- **母集団**: 923グループ（女性716 / 男性207, ja.wikipedia の一覧ページ）
- **人気プロキシ**: 2023年1月〜12月の ja-Wikipedia 月次ページビュー（bot除外）
- **分析**: Gini係数・ローレンツ曲線・上位k%シェア・ブートストラップCI

## 主要な検証結果（2026-04-17 実行）

| 仮説 | 判定 | 根拠 |
| --- | --- | --- |
| **H1** 女性アイドルの方が供給量が多い | **支持** | 女性716 / 男性207 = 3.46×。1980年代の1.29×から2010年代の7.73×へ拡大 |
| **H2** 男性ファンは特定アイドルに集中 | **方向性一致** | Gini(女性グループ) = 0.814 vs Gini(男性グループ) = 0.753。ブートストラップ95%CI = (0.004, 0.119) は0を含まない |
| **H3** 女性ファンは複数に分散 | **方向性一致** | 上位10%シェア: 72.5% (F) vs 60.0% (M)。ドミナンス比（top÷median）: 503× (F) vs 80× (M) |
| **H4** 課金構造の男女差 | **検証不能** | 公開ARPUデータなし。仮想データで代替しない方針（D5）ため定性的議論のみ |

## ノートブック（HTML版）

- [01 — 供給量分析](notebooks/01_supply_analysis.html)
- [02 — 人気分布分析（Gini・ローレンツ）](notebooks/02_popularity_distribution.html)
- [03 — ファン行動（間接指標）](notebooks/03_fan_behavior.html)

## ドキュメント

- [仮説（hypothesis）](hypothesis.html)
- [手法・バイアス（methodology）](methodology.html)
- [設計判断（decisions）](decisions.html)

## 再現手順

```bash
git clone https://github.com/jim-auto/idol-market-analysis.git
cd idol-market-analysis/idol-gender-economics
python -m pip install -r requirements.txt
python -m src.scraping.wikipedia_lists
python -m src.scraping.pageviews
python scripts/refetch_failed_pageviews.py
python scripts/build_processed.py
python scripts/execute_notebooks.py
```

## ソース

- [リポジトリ](https://github.com/jim-auto/idol-market-analysis)
- コードは `idol-gender-economics/src/` 配下
- 生データ: `idol-gender-economics/data/raw/`
