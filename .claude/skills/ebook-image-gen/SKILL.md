---
name: ebook-image-gen
description: 電子書籍の挿絵をGemini APIで生成するスキル。manuscript_raw.mdの画像タグをGemini APIプロンプトに変換し、images/フォルダに画像を生成する。
allowed-tools: Read, Write, Edit, Bash, Glob
---

# ebook-image-gen: 画像生成スキル（Gemini API）

`manuscript_raw.md` の画像タグを読み取り、Gemini APIで画像を生成して `output/{slug}/images/` に保存する。

## 入力

- `output/{slug}/manuscript_raw.md`
- `output/{slug}/meta.json`
- `.env`（GEMINI_API_KEY, GEMINI_IMAGE_MODEL）

## 出力

- `output/{slug}/images/*.png` — 生成した挿絵
- `output/{slug}/manuscript.md` — 画像リンクに置換した最終原稿
- `output/{slug}/image_prompts.md` — 生成に使ったプロンプト記録

## 手順

### Step 1: 画像タグ抽出

`manuscript_raw.md` から全画像タグを抽出してリスト化する。

### Step 2: プロンプト変換ルール

#### 共通スタイル指示（全画像に適用）
```
Clean flat design infographic, soft pastel colors, rounded shapes,
modern Japanese ebook illustration aesthetic.
Color palette: primary {meta.jsonのprimary}, accent {accent}, sub {sub}.
Background: white. {向き}.
All text in the image must be in Japanese (日本語).
```

#### HEADER_IMAGE → 章ヘッダー横長(3:2)
```
Chapter header illustration for Japanese ebook.
Large text reads "{章タイトル}" in bold Japanese.
VISUAL: {elements と description から構成}
STYLE: Flat design, chapter header, landscape (3:2 ratio, 1200x800px).
```

#### INLINE_IMAGE → パターン別変換（横長 3:2）

| パターン | プロンプト構造 |
|---------|--------------|
| before-after | Left panel "Before" with text reads "{要素1}", right panel "After" with text reads "{要素2}" |
| flow-horizontal | Horizontal flow diagram with arrows: text reads "{要素1}" → text reads "{要素2}" → ... |
| stairs | Step-by-step staircase diagram, each step text reads "{要素N}" |
| radial | Central circle text reads "{タイトル}", surrounding nodes each text reads "{要素N}" |
| comparison-table | Card comparison layout, headers text reads "{要素1}" vs text reads "{要素2}" |
| cycle | Circular cycle diagram with nodes text reads "{要素N}" |
| pyramid | Triangle pyramid, top text reads "{要素1}", middle "{要素2}", base "{要素3}" |
| list-vertical | Vertical checklist, each item text reads "{要素N}" |
| tree | Tree/hierarchy diagram, root text reads "{タイトル}", branches text reads "{要素N}" |
| layers | Layered stack diagram, each layer text reads "{要素N}" |
| その他 | パターン名に応じた構図 |

**★ 重要: 日本語テキストは絶対に英語に翻訳しない**
- `elements` 内の日本語 → `text reads "日本語のまま"` の形式で埋め込む
- title も `Title text reads "日本語タイトル"` で指定

### Step 3: Gemini APIで画像生成

```bash
python scripts/gemini_image_gen.py \
  --prompt "{プロンプト}" \
  --output "output/{slug}/images/{filename}.png" \
  --width 1200 \
  --height 800
```

漫画ページは縦長:
```bash
python scripts/gemini_image_gen.py \
  --prompt "{プロンプト}" \
  --output "output/{slug}/images/{filename}.png" \
  --width 896 \
  --height 1200
```

### Step 4: manuscript.md 生成

`manuscript_raw.md` の画像タグを実際の画像リンクに置換する:

```markdown
<!-- [INLINE_IMAGE: ...] --> → ![図解タイトル](images/ch1_img1.png)
```

## 完了条件

- `output/{slug}/images/` に全画像が生成された
- `output/{slug}/manuscript.md` が生成された（画像リンク付き）
