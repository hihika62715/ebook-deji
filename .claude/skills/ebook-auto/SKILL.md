---
name: ebook-auto
description: 電子書籍+漫画の完全自動生成オーケストレーター。テーマを入力するだけでリサーチ→原稿→画像→漫画→DOCXを一気通貫で全自動実行する（Gemini API版）。
allowed-tools: Read, Write, Edit, Bash, Glob, WebSearch, WebFetch
---

# ebook-auto: 完全自動オーケストレーター（Gemini API版）

テーマ入力 → **ebook-research** → **ebook-manuscript** → **ebook-image-gen** → **ebook-manga** → **ebook-docx** → `final_book.docx`

## 最重要ルール: 全自動進行

**ユーザー確認は一切なし。Phase 1 → Phase 5 まで全自動で完走する。**

停止が必要なのは以下の場合のみ:
- Gemini APIエラー（APIキー無効・クォータ超過）
- ファイルの読み書きエラー

## When to Use

- 「〇〇のテーマで電子書籍を作って」
- 「本と漫画を一気に作りたい」
- 「ebook-autoで作って」

## 実行フロー

```
Step 1: テーマ受け取り
   ↓
Step 2: ebook-research スキル実行
   → output/{slug}/research.md
   → output/{slug}/meta.json
   ↓
Step 3: ebook-manuscript スキル実行
   → output/{slug}/manuscript_raw.md
   ↓
Step 4: ebook-image-gen スキル実行
   → output/{slug}/images/*.png
   → output/{slug}/manuscript.md
   ↓
Step 5: ebook-manga スキル実行
   → output/{slug}/panels/*.png
   → output/{slug}/manga_compiled.md
   ↓
Step 6: ebook-docx スキル実行
   → output/{slug}/final_book.docx
   ↓
完成！
```

## Step 1: テーマ受け取り

ユーザーから以下を受け取る（未指定はデフォルト値を使用）:

| 項目 | デフォルト |
|------|-----------|
| テーマ | （必須） |
| サブタイトル | 任意 |
| 想定読者 | 一般社会人 |
| 参考資料 | なし |
| カラーモード | フルカラー |

受け取り後、**確認なしで即Step 2へ**。

## 各Stepの実行方法

各スキルのSKILL.mdを参照し、そのスキルの手順通りに実行する。
スキルは独立して動作するが、出力ファイルを次スキルの入力として渡す。

## .env の読み込み

```bash
# .envからAPIキー読み込み
export $(cat .env | grep -v '^#' | xargs)
echo "GEMINI_API_KEY: ${GEMINI_API_KEY:0:8}..."
echo "GEMINI_IMAGE_MODEL: $GEMINI_IMAGE_MODEL"
```

## エラー時の対処

| エラー | 対処 |
|-------|------|
| APIキーエラー | `.env` の `GEMINI_API_KEY` を確認するようユーザーに通知 |
| 画像生成失敗 | 同じプロンプトで1回リトライ → それでも失敗ならスキップして続行 |
| pandocなし | python-docxフォールバックで続行 |
