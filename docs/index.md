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

## 図表

### 1. 供給量の非対称性（H1）

![年代別グループ数](assets/supply_by_decade.png)

1980年代は女性1.29× だった比率が、2010年代には **7.73×** まで拡大しています。
総数は女性716 / 男性207（**3.46×**）。

### 2. 集中度指標のサマリー（H2 / H3）

![集中度サマリー](assets/headline_stats.png)

Gini・Top10%シェア・Top1%シェアのいずれでも、**女性アイドルへの注目の方が
男性アイドルよりも集中**しています。

### 3. ローレンツ曲線（PV 2023）

![ローレンツ曲線](assets/lorenz.png)

女性グループ（赤）の曲線の方が完全平等線から遠く、不平等が大きい。
95%ブートストラップCIで両者のGini差は0を含まず（`(0.004, 0.119)`）。

### 4. 人気分布（log10ヒストグラム）

![log10ヒストグラム](assets/loghist.png)

どちらも右に重い裾を持つ対数正規〜べき分布状の形状。母集団サイズの差（女性682
vs 男性197）に注意。

### 5. ランクサイズ分布（log-log）

![ランクサイズ](assets/rank_size.png)

両性とも直線的に近い下降 — べき乗的な裾。女性側の方が上位グループの突出が
大きく、中位以降の厚みも男性より大きい。

### 6. 年代別のGini推移

![Gini推移](assets/gini_by_decade.png)

両性でGiniは1980s→2010sに上昇傾向（= 新規参入があっても上位集中は解消されていない）。
特に女性側は 0.61 → 0.85 と急伸し、「スター・システム」が強化されている兆候。

---

## 事務所構造の分析（2018-2024）

923グループのWikipediaインフォボックスから「事務所」情報を抽出し、
正規化して集計。Wikimedia Pageviews APIから 2018-01〜2024-12 の月次PVを取得。

### 7. STARTO（旧ジャニーズ）の市場シェア推移

![STARTOシェア推移](assets/starto_share_trend.png)

**2020年ピーク65%から、2024年 49% へ急落**。
2023年のジャニーズ事務所廃止→SMILE-UP.→STARTO ENTERTAINMENTへのリブランディング、
滝沢秀明のTOBE設立、LAPONE/BE:FIRST系の台頭を定量的に捉えている。

### 8. 事務所集中度（HHI）の推移

![HHI推移](assets/hhi_trend.png)

HHI（0〜1、1が完全独占）：

- **男性市場**: 0.36(2018) → 0.46(2020) → **0.30(2024)**。2024年に急速に開放
- **女性市場**: 0.15〜0.20 で安定（元から分散市場）

男性アイドル市場はSTARTO寡占体制の崩壊フェーズ。**2024年時点で女性市場の集中度に
近づきつつある**のが興味深い。

### 9. 事務所別PVシェア（2023年）

![事務所別シェア](assets/agency_shares_bar.png)

- 男性: STARTO **60%**、他は断片的（LAPONE 7%、独立系 18%…）
- 女性: 最大でも「テレビ朝日ミュージック 13%（＝新しい学校のリーダーズ1組で占有）」、
  「ハロプロ 11%」「Sony坂道 10%」… **明確な支配者なし**

### 10. 不平等の構造分解（between vs total Gini, 2023）

![between/withinGini](assets/between_within_gini.png)

- **男性**: 全体Gini 0.75 のうち、事務所間Giniが 0.51 → **68% の不平等が事務所間差で説明**
- **女性**: 全体Gini 0.81 のうち、事務所間Giniが 0.47 → **58% が事務所間差**

つまり**男性市場の「注目の集中」は主にSTARTOという1事務所の強さで説明される**一方、
女性市場の「集中」は**事務所内（つまりグループ間）の人気差**によるところが大きい。

## 再評価された仮説

| 主張 | データからの判定 |
| --- | --- |
| 女性アイドルの方が供給量が多い | ✅ 3.46× |
| 男性市場はSTARTO寡占が本質 | ✅ 2020年65%。ただし2024年49%まで低下 |
| 女性市場は多極分散構造 | ✅ 最大事務所でも13%程度 |
| STARTOの影響力は弱まっている | ✅ 2020→2024でシェア-16pt、HHI -0.16 |
| 「男は分散、女は集中」 | ❌ PV分布からは支持されない（むしろ逆） |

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
