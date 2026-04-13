# 電子書籍+漫画 完全自動生成システム

テーマを入力するだけで、**リサーチ → 原稿25,000字 → 挿絵約30枚 → 漫画20ページ → 最終Word(DOCX)** を全自動で一気に生成するシステムです。

画像生成は **Gemini API**（`gemini-3.1-flash-image-preview`）を使用します。Chromeブラウザや外部サービスへのログインは不要です。

---

## 生成物の仕様

| 項目 | 内容 |
|------|------|
| 原稿 | 約25,000字（はじめに + 5章 + おわりに） |
| 挿絵 | 約28〜36枚（章ヘッダー + 本文中図解）1200x800px |
| 漫画 | 20ページ（各章4ページ）896x1200px |
| 最終出力 | `final_book.docx`（原稿+挿絵+漫画を統合したWord） |

---

## 必要な環境

### 1. Claude Code（必須）

Anthropicの公式CLI。このシステムの実行エンジンです。

```bash
# インストール（Node.js 18以上が必要）
npm install -g @anthropic-ai/claude-code
```

**Claude Proプラン以上**が必要です（APIトークンを大量に消費します）。

### 2. Gemini API キー（必須） ★ 最重要

画像生成に使用します。Chromeやブラウザ操作は一切不要です。

#### 取得手順

1. [Google AI Studio](https://aistudio.google.com/app/apikey) にアクセス
2. 「APIキーを作成」をクリック
3. 発行されたキーをコピー

#### `.env` ファイルに設定

このフォルダ（`電子書籍マンカ自動化-デジイナ式/`）直下に `.env` ファイルを作成して以下を記述：

```
GEMINI_API_KEY=AIzaSy...（取得したキー）
```

#### 動作確認

```bash
# APIキーが正しく設定されているか確認
python -c "
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path('.env'))
print('KEY:', os.getenv('GEMINI_API_KEY', '未設定')[:20] + '...')
"
```

### 3. Pandoc（必須）

Markdown → DOCX変換に使用します。

```bash
# Windows（winget）
winget install pandoc

# Mac（Homebrew）
brew install pandoc

# 確認
pandoc --version
```

### 4. Python パッケージ（必須）

```bash
pip install python-docx Pillow google-genai python-dotenv
```

---

## セットアップ手順（まとめ）

### Step 1: 事前準備（初回のみ）

```
1. Node.js 18以上をインストール
2. Claude Codeをインストール: npm install -g @anthropic-ai/claude-code
3. Pandocをインストール: winget install pandoc（Mac: brew install pandoc）
4. Pythonパッケージをインストール: pip install python-docx Pillow google-genai python-dotenv
5. Gemini APIキーを取得して .env ファイルに設定（上記参照）
```

### Step 2: 毎回の起動手順

```
1. ターミナルを開いてこのフォルダに移動：
   cd "配置した場所/電子書籍マンカ自動化-デジイナ式"
2. Claude Codeを起動：
   claude
```

Chrome・ブラウザ・外部サービスへのログインは不要です。

### Step 3: テーマを入力して実行

Claude Codeのプロンプトで以下のように入力：

```
「AIを使った副業の始め方」のテーマで電子書籍と漫画を自動生成してください
```

これだけでPhase 0〜8が自動実行されます。

---

## 実行フロー（全自動）

```
Phase 0: 初回セットアップ（★ ここだけユーザー操作）
   │  テーマ・参考資料の入力
   │  Gemini APIキー確認（.envを自動読み込み）
   ▼
Phase 1: 参考資料の受け取り → 自動
   ▼
Phase 2: 深層リサーチ（YouTube/note/SNS/競合/読者の声）→ 自動
   ▼
Phase 3: 構成設計（目次 + カラーパレット）→ 自動
   ▼
Phase 4: 原稿執筆（25,000字 + 画像タグ）→ 自動
   ▼
Phase 5: 挿絵プロンプト生成 → 自動
   ▼
Phase 5b: 挿絵画像生成（Gemini API で1枚ずつ生成・保存）→ 自動
   ▼
Phase 6: 中間DOCX変換（Pandoc + 後処理）→ 自動
   ▼
Phase 7: 漫画化（ストーリー → キャラ設定 → ページ別プロンプト → Gemini APIで生成）→ 自動
   ▼
Phase 8: 最終DOCX統合 → final_book.docx 完成！
```

### Phase 0 で行うこと

#### Claude Code起動前にやること（初回のみ）

1. `.env` ファイルに `GEMINI_API_KEY` を設定する

#### Claude Code起動後

2. テーマを入力する（例：「AIを使った副業の始め方」）
3. カラーモードを選択（フルカラー / 白黒。デフォルト: フルカラー）
4. コマ割りテンプレートフォルダを指定（任意）
5. 漫画の配置位置を選択（デフォルト: 章末）
6. 各章の漫画ページ数を指定（デフォルト: 3〜5ページ）

**上記を済ませれば、以降は一切の操作不要で全自動完走します。**

> **途中で止まった場合**: Claude Codeのチャット欄に「続けて」と入力してEnterを押してください。

---

## 出力ファイル構成

実行後、`output/{テーマslug}/` に以下が生成されます：

```
output/{slug}/
├── research.md                        # リサーチ結果
├── manuscript_raw.md                  # 原稿（画像タグ付き）
├── manuscript.md                      # 原稿（画像参照付き）
├── manuscript.docx                    # 中間Word
├── image_prompts.md                   # 挿絵プロンプト集
├── images/                            # 挿絵画像（28〜36枚）
├── story_structure.md                 # 漫画ストーリー構成
├── character_prompts.md               # キャラクター設定
├── page_prompts.md                    # 漫画ページ別プロンプト
├── characters/                        # キャラクターシート画像
├── panels/                            # 漫画ページ画像（20枚）
├── manga_compiled.md                  # 統合Markdown
└── final_book.docx                    # ★ 最終成果物
```

---

## サンプル出力

`sample/` フォルダに「AI×ゲームで収益を上げる方法」で実行した際の中間生成物を収録しています。

| ファイル | 内容 |
|---------|------|
| `research.md` | リサーチ結果 |
| `image_prompts.md` | 挿絵プロンプト（28枚分） |
| `page_prompts.md` | 漫画プロンプト（20ページ分） |
| `story_structure.md` | 漫画ストーリー構成 |
| `character_prompts.md` | キャラクター設定 |

---

## トラブルシューティング

### Gemini API 関連

| 問題 | 対処法 |
|------|--------|
| `GEMINI_API_KEY が設定されていません` | `.env` ファイルに `GEMINI_API_KEY=...` を記述したか確認 |
| `モデルが見つかりません（404）` | APIキーの権限または地域制限を確認。Google AI Studioで画像生成が有効か確認 |
| 画像データが返されない | プロンプトを短縮・シンプル化して再試行。「続けて」と入力で再実行 |
| `google-genai not installed` | `pip install google-genai` を実行 |
| APIキーの確認方法 | `echo $GEMINI_API_KEY`（Mac/Linux）または `echo %GEMINI_API_KEY%`（Windows） |

### 画像生成関連

| 問題 | 対処法 |
|------|--------|
| 画像が生成されない | Gemini APIの利用制限（レート制限）の可能性。しばらく待ってから「続けて」 |
| 漫画のキャラが毎ページ違う顔になる | キャラクター設定プロンプトを詳細化することで改善 |
| 画像のサイズが指定と異なる | Gemini APIはサイズを厳密に制御できない場合あり。Pillowで自動リサイズされます |

### 実行中に止まった場合

Claude Codeのチャット欄に **「続けて」** と入力してEnterを押してください。

#### 止まる主な原因と対策

| 原因 | 症状 | 対策 |
|------|------|------|
| Gemini APIのレート制限 | 画像生成中に応答が止まる | 「続けて」と入力。制限が解除されれば再開 |
| コンテキストウィンドウの圧迫 | 長時間動いた後に途切れる | 「続けて」で再開。改善しない場合はClaude Codeを再起動して「途中から再開して」 |
| Claude Proの使用制限 | 「レート制限に達しました」等のメッセージ | しばらく待ってから「続けて」と入力 |

### その他

| 問題 | 対処法 |
|------|--------|
| Pandocが見つからない | `pandoc --version` で確認。なければ `winget install pandoc`（Win）/ `brew install pandoc`（Mac） |
| python-docxがない | `pip install python-docx Pillow` を実行 |
| `.env` ファイルが読み込まれない | Claude Codeをこのフォルダ（`.env` があるフォルダ）から起動しているか確認 |

---

## フォルダ構成

```
電子書籍マンカ自動化-デジイナ式/
├── README.md                          # ← このファイル
├── .env                               # Gemini APIキー（要作成）
├── .claude/
│   ├── CLAUDE.md                      # プロジェクト設定
│   ├── settings.json                  # Claude Code設定
│   └── skills/
│       ├── ebook-manga-auto-ss/
│       │   └── SKILL.md               # ★ メインスキル（全フェーズ制御）
│       └── （その他サブスキル）
├── output/                            # 生成物の出力先
└── sample/                            # サンプル出力（参考用）
```

### スキル構成

| スキル | 役割 | 必須度 |
|--------|------|--------|
| `ebook-manga-auto-ss` | メイン制御（Phase 0〜8） | 必須 |
| `nanobanana-deji` | Gemini API画像生成（挿絵・漫画） | 必須（グローバルスキル） |

> **nanobanana-deji** はグローバルスキル（`~/.claude/skills/nanobanana-deji/`）として登録されています。
> 画像生成には `scripts/generate.py` が使用され、`GEMINI_API_KEY` のみで動作します。

---

## 注意事項

- **Claude Proプラン以上**が必要です（大量のトークンを消費します）
- **Gemini APIの無料枠**には1日あたりの画像生成数に制限があります（有料枠で制限緩和可能）
- 1回の実行で約 **48枚の画像**（挿絵28枚 + 漫画20枚）を生成します
- 最終DOCXは約 **40〜50MB** になります（画像埋め込みのため）
- 全工程の所要時間は約 **30〜60分** です（画像生成の処理時間を含む）
- ChromeブラウザやGensparkアカウントは不要です
