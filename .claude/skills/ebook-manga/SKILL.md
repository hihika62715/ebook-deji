---
name: ebook-manga
description: 電子書籍を漫画化するスキル。原稿からストーリー構成→キャラ設定→漫画ページをGemini APIで生成する。
allowed-tools: Read, Write, Edit, Bash, Glob
---

# ebook-manga: 漫画化スキル（Gemini API）

`manuscript.md` を元に、漫画のストーリー構成 → キャラクター設定 → 漫画ページ画像生成 → `panels/` に保存する。

## 入力

- `output/{slug}/manuscript.md`
- `output/{slug}/meta.json`
- `.env`（GEMINI_API_KEY, GEMINI_IMAGE_MODEL）

## 出力

- `output/{slug}/story_structure.md` — 漫画ストーリー構成
- `output/{slug}/character_prompts.md` — キャラクター外見定義
- `output/{slug}/page_prompts.md` — 全ページプロンプト
- `output/{slug}/panels/page_XX.png` — 漫画ページ画像
- `output/{slug}/manga_compiled.md` — 漫画ページをまとめたMarkdown

## カラーモード

デフォルト: **フルカラー**。全プロンプトに以下を追加:
```
IMPORTANT: FULL COLOR manga illustration. Vibrant rich colors, colored backgrounds,
colored clothing, colored hair, colored skin tones. Modern digital manga/webtoon style.
```

## 手順

### Step 1: ストーリー構成設計

原稿の各章を漫画エピソードに変換する。

```markdown
# 漫画ストーリー構成

## 全体テーマ
{原稿のメインメッセージを漫画的ドラマに変換}

## キャラクター設定
- 主人公: {名前・職業・特徴}
- 脇役: {名前・役割}

## 章別エピソード
### 第1章漫画 (3〜5ページ)
- 導入シーン: {内容}
- 核心場面: {内容}
- 締めセリフ: {内容}
...
```

### Step 2: キャラクター外見定義

```markdown
# キャラクタープロンプトDB

## 主人公: {名前}
- 外見: {髪色・服装・特徴を英語で詳細記述}
- Prompt: "{hair_color} hair, {style} outfit, {features}, manga style, consistent character"
```

### Step 3: ページ別プロンプト生成

各ページは4〜6コマのコマ割りで構成:

```markdown
### Page 1
MANGA PAGE with 4 PANELS in comic book layout.
CHARACTER: {キャラクタープロンプトDB参照}

[Panel 1 - Top full width]
Scene: {シーン説明}
Dialogue bubble text reads: "日本語セリフ"

[Panel 2 - Middle left]
Scene: {シーン説明}
Dialogue bubble text reads: "日本語セリフ"

[Panel 3 - Middle right]
Scene: {シーン説明}
Dialogue bubble text reads: "日本語セリフ"

[Panel 4 - Bottom full width]
Scene: {シーン説明}
Dialogue bubble text reads: "日本語セリフ"

CRITICAL: Multi-panel manga page layout. Japanese text in all bubbles.
FULL COLOR. Portrait orientation (896x1200px).
```

### Step 4: Gemini APIで漫画ページ生成

```bash
python scripts/gemini_image_gen.py \
  --prompt "{page_prompt}" \
  --output "output/{slug}/panels/page_{N:02d}.png" \
  --width 896 \
  --height 1200
```

### Step 5: manga_compiled.md 生成

```markdown
# 漫画: {タイトル}

## 第1章

![Page 1](panels/page_01.png)
![Page 2](panels/page_02.png)
...
```

## 完了条件

- `output/{slug}/panels/` に全漫画ページが生成された
- `output/{slug}/manga_compiled.md` が生成された
