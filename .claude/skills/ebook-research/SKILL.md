---
name: ebook-research
description: 電子書籍テーマのリサーチスキル。テーマ・参考資料を受け取り、5層リサーチを実行してresearch.mdを生成する。
allowed-tools: Read, Write, WebSearch, WebFetch, Bash, Glob
---

# ebook-research: リサーチスキル

テーマを受け取り、5層リサーチを実行して `output/{slug}/research.md` を出力する。

## 入力

- テーマ（必須）
- サブタイトル（任意）
- 参考資料（ファイル/URL/テキスト、任意）
- 想定読者（任意）
- 強調したいポイント（任意）

## 出力

- `output/{slug}/research.md` — リサーチ結果まとめ
- `output/{slug}/meta.json` — テーマメタ情報（slug, title, subtitle, target_reader, color_theme）

## 手順

### Step 0: slug生成 + ディレクトリ作成

テーマからslugを生成（例: 「言語化力」→ `gengo-ryoku`）。

```bash
mkdir -p output/{slug}
```

### Step 1: 参考資料の読み込み

| 形式 | 処理 |
|------|------|
| ファイルパス | Read ツールで読み込み |
| URL | WebFetch で取得 |
| テキスト | そのまま使用 |

### Step 2: 5層リサーチ（全層実行）

| Layer | 対象 | クエリ例 |
|-------|------|---------|
| 1 | YouTube専門家・解説動画 | `{テーマ} 解説 コツ site:youtube.com` |
| 2 | note専門家記事 | `{テーマ} note.com` |
| 3 | SNS/Xトレンド | `{テーマ} Twitter OR X 話題` |
| 4 | 市場・競合書籍 | `{テーマ} 本 おすすめ Amazon` |
| 5 | 読者の悩み・ニーズ | `{テーマ} できない 悩み 初心者` |

各層で WebSearch → 上位3件を WebFetch で詳細取得。

### Step 3: research.md 生成

```markdown
# リサーチ結果: {テーマ}

## メタ情報
- テーマ: {テーマ}
- サブタイトル: {サブタイトル}
- 想定読者: {想定読者}
- 生成日: {日付}

## Layer 1: YouTube専門家の知見
...

## Layer 2: note記事の知見
...

## Layer 3: SNSトレンド
...

## Layer 4: 市場・競合分析
...

## Layer 5: 読者の悩み・ニーズ
...

## 総合まとめ
### 読者が本当に求めていること
### 差別化ポイント
### 重要キーワード
```

### Step 4: meta.json 生成

```json
{
  "slug": "{slug}",
  "title": "{タイトル}",
  "subtitle": "{サブタイトル}",
  "target_reader": "{想定読者}",
  "key_points": ["{ポイント1}", "{ポイント2}"],
  "color_theme": {
    "primary": "#2D5BE3",
    "accent": "#FF8C42",
    "sub": "#00B4D8"
  }
}
```

カラーテーマはテーマの雰囲気に合わせて自動設定する。

## 完了条件

- `output/{slug}/research.md` が生成された
- `output/{slug}/meta.json` が生成された
- 次スキル `ebook-manuscript` に渡す準備ができた
