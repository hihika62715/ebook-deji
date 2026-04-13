---
name: ebook-manuscript
description: 電子書籍の構成設計と原稿執筆スキル。research.mdとmeta.jsonを読み込み、25,000字の原稿（画像タグ付き）を生成する。
allowed-tools: Read, Write, Bash, Glob
---

# ebook-manuscript: 原稿作成スキル

`research.md` と `meta.json` を読み込み、目次設計 → 25,000字原稿執筆 → `manuscript_raw.md` を出力する。

## 入力

- `output/{slug}/research.md`
- `output/{slug}/meta.json`

## 出力

- `output/{slug}/manuscript_raw.md` — 画像タグ付き原稿（Markdown）

## 手順

### Step 1: 構成設計

リサーチ結果から以下の目次を自動生成する。

```
はじめに（1,200〜1,500字）
第1章〜第5章（各4,000〜5,000字）
おわりに（1,200〜1,500字）
合計: 約25,000字
```

### Step 2: 原稿執筆ルール

- **文体**: です・ます調で統一
- **1セクション（###）ごとに最低1枚**の画像タグを挿入
- **章冒頭**には必ずHEADER_IMAGE画像タグを挿入
- **表・コードブロック・ASCII図 禁止**（画像タグで表現）
- 各章・節の前に `\newpage` を挿入

### Step 3: 画像タグの挿入形式

#### 章ヘッダー（各章冒頭）
```
<!-- [HEADER_IMAGE: pattern=illustration | title={章タイトル} | elements={主要トピック} | description={補足}] -->
```

#### 本文中図解（###ごと）
```
<!-- [INLINE_IMAGE: pattern={パターン名} | title={図解タイトル} | elements={要素1,要素2,...} | description={補足}] -->
```

### 図解パターン（26種類）

| カテゴリ | パターン |
|---------|---------|
| 構造・分類 | tree, pyramid, layers, honeycomb, group |
| 流れ・変化 | flow-horizontal, flow-vertical, cycle, stairs, gantt |
| 比較・分析 | before-after, matrix, comparison-table, scale-circles, concentric, venn |
| 関係・論理 | network, radial, triangle, formula, map |
| 簡易・リスト | list-vertical, list-horizontal, list-dense |
| 特別 | illustration |

### Step 4: manuscript_raw.md の出力

章ごとに分割して執筆し、最後に結合して保存する。

## 完了条件

- `output/{slug}/manuscript_raw.md` が生成された
- 画像タグが合計30枚以上挿入されている
- 総文字数が約25,000字
