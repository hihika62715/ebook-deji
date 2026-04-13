---
name: ebook-manga-auto-ss
description: 電子書籍＋漫画化を完全自動で一気通貫生成するスキル。テーマを入力するだけで、リサーチ→原稿25,000字→挿絵約30枚→漫画化（10〜20ページ）→最終DOCX統合まで確認なしで全自動実行。画像生成はGemini API（nanobanana-dejiスキル）を使用。Genspark・Chrome DevTools不要。漫画はストーリー→シナリオ→コマ割り→CSV→API生成の4ステップで制作。
---

# eBook + Manga Auto Creator - 完全自動一気通貫スキル

テーマ入力 → リサーチ → 原稿（25,000字）→ 挿絵（Gemini API）→ 漫画化 → 最終DOCX を**確認なし**で一気に生成。

## 最重要ルール: 完全自動進行

**Phase 0（初回セットアップ）でのみユーザー操作が必要。それ以降は一切の確認・許可なしで完走する。**

- 画像生成（Gemini API呼び出し）→ 自動
- 次の画像へ → 自動
- エラー時のリトライ → 自動
- 停止が必要なのは: **APIレート制限が解除されない場合** または **APIキーが無効な場合** のみ

## カラーモード設定（Phase 0で選択）

Phase 0でユーザーに「フルカラー」か「白黒（モノクロ）」かを選択してもらう。
選択に応じて、**すべての漫画プロンプトにカラー指示を必ず含める**。

| モード | プロンプトに追加する指示 |
|--------|----------------------|
| **フルカラー** | `IMPORTANT: This must be a FULL COLOR illustration. Use vibrant, rich colors throughout. Do NOT use grayscale, black-and-white, or monochrome. Every panel must have colorful backgrounds, colored clothing, colored hair, and colored skin tones. The final image must be fully colored like a modern digital manga/webtoon.` |
| **白黒** | `IMPORTANT: This must be a BLACK AND WHITE manga illustration. Use only grayscale tones, screen tones, and ink-style shading. No color at all. Traditional manga monochrome aesthetic.` |

**★ カラー指示は省略厳禁**: 指示がないとAIが勝手に白黒で出力することがあるため、**毎ページのプロンプトに必ず上記指示を含める**。バッチヘッダーにも、個別ページプロンプトにも両方に記載する。

## When to Use This Skill

- 「電子書籍と漫画を全部自動で作って」
- 「本と漫画を一気に作りたい」
- 「〇〇のテーマで本を作って」
- 「eBookから漫画まで一括で」

## 画像生成の仕組み

Gemini API（`gemini-3.1-flash-image-preview`）を使用。**Genspark・Chromeブラウザ不要。**

| 方法 | 用途 | 特徴 |
|------|------|------|
| **nanobanana-deji** `scripts/generate.py` | 挿絵生成（Phase 5b） | Gemini API直接呼び出し、landscape |
| **Pythonスクリプト直接呼び出し** | 漫画ページ生成（Phase 7e） | キャラ参照+テンプレ画像をmultimodalで送信 |

挿絵・漫画ともに `GEMINI_API_KEY`（`.env`）のみで動作。参照画像はAPIリクエストのpartsとして添付。

## 全体フロー（10フェーズ・Phase 0以降は確認なし全自動）

```
Phase 0: 初回セットアップ（★ ここだけユーザー操作）
   │  テーマ入力 + Gemini APIキー確認（.env）
   │  キャラ参照・コマ割りテンプレフォルダ確認
   ▼
Phase 1: 参考資料の受け取り
   │  テーマ・資料を整理
   │  → 確認なしで即Phase 2へ
   ▼
Phase 2: リサーチ
   │  5層リサーチ（YouTube/note/SNS/競合/読者の声）
   │  → 確認なしで即Phase 3へ
   ▼
Phase 3: 構成設計
   │  目次 + ビジュアルトーン設定
   │  → 確認なしで即Phase 4へ
   ▼
Phase 4: 原稿執筆
   │  25,000字 + 画像タグ挿入
   │  → 確認なしで即Phase 5へ
   ▼
Phase 5: 挿絵プロンプト生成
   │  manuscript_raw.md の画像タグ → Gemini API用プロンプトに変換
   │  image_prompts.md を生成
   │  → 確認なしで即Phase 5bへ
   ▼
Phase 5b: 挿絵画像生成（Gemini API / nanobanana-deji）
   │  画像1枚ずつ Gemini API で生成・保存
   │  → manuscript.md を生成し、確認なしで即Phase 6へ
   ▼
Phase 6: 中間DOCX変換
   │  Pandoc + 後処理
   │  → 確認なしで即Phase 7へ
   ▼
Phase 7: 漫画化
   │  7a: 漫画ストーリー作成（原稿から物語を構成）
   │  7b: 漫画シナリオ作成（コマ描写・セリフ・オノマトペを詳細化）
   │  7c: コマ割り割り当て（テンプレフォルダから最適テンプレを選択）
   │  7d: CSV作成（ページ番号・テンプレ名・プロンプトの3列CSV）
   │  7e: 画像生成（CSVを読み取り、Gemini APIで各ページを生成）
   │  → 確認なしで即Phase 8へ
   ▼
Phase 8: 最終DOCX統合 + 後処理
   │  原稿 + 挿絵 + 漫画 → final_book.docx
   ▼
完成！
```

## 生成物の仕様

| 項目 | 内容 |
|------|------|
| 総文字数 | 約25,000字 |
| 構成 | はじめに + 5章 + おわりに |
| 1章あたり | 約4,000〜5,000字 |
| 挿絵画像 | 約36枚（章ヘッダー + 本文中図解）1200x800px横長 |
| 漫画ページ | 15〜25ページ（各章3-5ページ）896x1200px縦長 |
| 最終出力 | final_book.docx（原稿+挿絵+漫画統合Word） |

## 出力先

```
output/{slug}/
│
│  ── Phase 4-6: 原稿・挿絵 ──
├── manuscript.md             # Markdown版（挿絵画像リンク付き）
├── manuscript_raw.md         # 中間ファイル（画像タグ付き原稿）
├── manuscript.docx           # 原稿+挿絵のみのWord（中間成果物）
├── research.md               # リサーチ結果
├── image_prompts.md           # 挿絵プロンプト集
├── images/                   # 挿絵画像（Gemini APIで生成）
│   ├── ch1_header.png
│   ├── ch1_img1.png
│   └── ...
│
│  ── Phase 7: 漫画化 ──
├── story_structure.md        # 漫画ストーリー構成
├── manga_scenario.md         # 漫画シナリオ（コマ別詳細）
├── panel_templates.md        # テンプレート割り当て表
├── manga_pages.csv           # 画像生成用CSV（★メイン）
├── generate_manga.py         # 画像生成スクリプト（自動生成）
├── panels/                   # 漫画ページ画像（Gemini APIで生成）
│
│  ── Phase 8: 最終統合 ──
├── build_compiled.py
├── convert_to_docx.py
├── manga_compiled.md
└── final_book.docx           # ★ 最終成果物
```

---

## Phase 0: 初回セットアップ（★ ユーザー操作はここだけ）

### 目的

以降のフェーズで自動進行するために必要な**全ての認証・許可・接続**をこの段階で完了させる。

### チェックリスト

```
□ 1. テーマ・参考資料の入力
□ 2. Gemini APIキー確認（プロジェクトルートの .env）
□ 3. キャラ参照フォルダ確認（キャラ参照/）
□ 4. コマ割りテンプレフォルダ確認（コマ割りテンプレ (896 x 1200 px)/）
```

### 手順

#### 0-1. テーマ入力

ユーザーに以下を聞く:

```
以下を教えてください：
1. テーマ（書籍タイトル案）:
2. 参考資料（ファイル/URL/テキスト）:
3. 特に強調したいポイント（あれば）:
4. 想定読者（あれば）:
5. 漫画のカラーモード: フルカラー / 白黒（デフォルト: フルカラー）
6. コマ割りテンプレートフォルダ（任意）: フォルダパスを指定すると多様なコマ割りを使用
7. 漫画の配置位置: 章の最初 / 章末 / 両方 / 全体の最初のみ / 全体の最後のみ（デフォルト: 章末）
8. 各章の漫画ページ数: 数値で指定（デフォルト: 3〜5ページ／章、内容量に応じて自動調整）
```

#### 0-2. Chrome DevTools MCP 接続確認

```
mcp__chrome-devtools__list_pages()
```

**接続できない場合の案内:**
1. Chromeで `chrome://inspect/#remote-debugging` を開く
2. トグルをONにする
3. Claude Codeを再起動

#### 0-3. Gensparkログイン確認

```javascript
// Gensparkページを開いてログイン状態を確認
mcp__chrome-devtools__navigate_page(url="https://www.genspark.ai/")
// → ログイン済みならtextareaが表示される
// → 未ログインなら「ログインしてください」と案内
```

#### 0-4. ツール許可設定の案内

ユーザーに以下を伝える:

```
画像生成を完全自動で進めるため、以下のツールの許可設定をお願いします。
次回ツール許可が表示されたとき「4」（Always allow）を選んでください:
- mcp__chrome-devtools__evaluate_script
- mcp__chrome-devtools__take_screenshot
- mcp__chrome-devtools__list_pages

これにより、以降の画像生成・ダウンロードが完全自動で進行します。
```

### Phase 0 完了条件

- [x] テーマが入力された
- [x] Chrome DevTools MCP で `list_pages` が成功
- [x] Gensparkにログイン済み
- [x] ツール許可の案内完了

**全て確認できたら、以降は一切の確認なしで Phase 1 → Phase 8 まで自動進行する。**

---

## Phase 1: 参考資料の受け取り

Phase 0で受け取ったテーマ・資料を整理し、**確認なしで即Phase 2へ進む**。

| 形式 | 処理方法 |
|------|----------|
| ファイル | Read ツールで読み込み |
| URL | WebFetch で内容取得 |
| テキスト | そのまま使用 |

---

## Phase 2: 深層リサーチ

### 5層リサーチ（すべて実行）

| Layer | 対象 | 手法 |
|-------|------|------|
| 1 | YouTube専門家 | WebSearch → WebFetch |
| 2 | note専門家記事 | WebSearch → WebFetch |
| 3 | SNS/ショート動画トレンド | WebSearch |
| 4 | 市場・競合・書籍分析 | WebSearch → WebFetch |
| 5 | 読者の悩み・ニーズ | WebSearch → WebFetch |

結果を `output/{slug}/research.md` に保存 → **確認なしで即Phase 3へ**

---

## Phase 3: 構成設計（確認なし・自動進行）

1. 参考資料 + リサーチ結果から目次を自動生成
2. ビジュアルトーン設定（メインカラー、サブカラー、アクセントカラー）
3. **確認なしで即Phase 4へ**

### 目次構成

```
はじめに（1,200〜1,500字）
第1章〜第5章（各4,000〜5,000字）
おわりに（1,200〜1,500字）
```

---

## Phase 4: 原稿執筆

### 執筆ルール

- **総文字数**: 約25,000字
- **文体**: です・ます調で統一
- **画像タグ**: `<!-- [HEADER_IMAGE: ...] -->` / `<!-- [INLINE_IMAGE: ...] -->` を挿入
- **改ページ**: 各章・節の前に `\newpage`
- **表・コードブロック・ASCII図 禁止**（図解画像タグで表現）

### テキスト強調ルール（★必須・DOCXで赤太字に自動変換される）

以下のルールで `**...**` を積極的に使うこと。数値・キーワード・結論文は必ずマーク。

| 使う場面 | 例 |
|---------|-----|
| 重要な数値・パーセント | `**印税70%**`、`**3日間**`、`**800円**` |
| 章や節の核心キーワード | `**Claude Code**`、`**リスト集客**` |
| 結論・まとめの文末 | `**これが最大の強みです。**` |
| 読者への問いかけ・CTA | `**今すぐ始めてください。**` |

**目安**: 1段落に1〜2箇所。使いすぎると効果が薄れるため多くても3箇所まで。

#### ★ 太字の記号ルール（違反厳禁）

`**...**` の**内側**に `「」『』（）【】` などの括弧を含めてはならない。
括弧が内側にあると Markdown パーサーが太字と認識せず、アスタリスクがそのまま表示されてしまう。

```
❌ 悪い例（アスタリスクが残る）
**「Claude Code」**を使えば
**（印税70%）**という驚異的な

✅ 良い例（太字が正しく反映される）
**Claude Code**を使えば
**印税70%**という驚異的な
**リスト集客**が可能になります。
```

ルール:
- `**` の内側に括弧類（`「」『』（）【】`）を入れない
- 括弧ごと強調したい場合は、括弧を外に出して中のテキストだけを `**` で囲む
  - 例: `「**Claude Code**」` ではなく `**Claude Code**`（括弧自体は太字にしない）

### 画像タグの挿入ルール

#### 章ヘッダー図解（各章の冒頭）
```
<!-- [HEADER_IMAGE: pattern={パターン名} | title={章タイトル} | elements={主要トピック} | description={補足}] -->
```

#### 本文中図解（各 `###` ごとに最低1枚）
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

完成した原稿を `output/{slug}/manuscript_raw.md` に保存 → **確認なしで即Phase 5へ**

---

## Phase 5: 挿絵プロンプト生成

### 手順

1. `manuscript_raw.md` から全画像タグを抽出
2. 各タグを**Gemini API用プロンプト**に変換
3. `output/{slug}/image_prompts.md` に一括出力
4. **確認なしで即Phase 5bへ**

### 画像タグ → Gemini APIプロンプト変換ルール

#### 共通スタイルヘッダー（ファイル冒頭に記載）

```
共通スタイル: All images must use the SAME consistent visual style — clean flat design,
soft pastel colors, rounded shapes, modern Japanese ebook infographic aesthetic.
Color palette: primary {メインカラー}, accent {アクセントカラー}, supporting {サブカラー}.
Background: white or very light gray. Landscape orientation (3:2 ratio).
```

#### 変換形式

```markdown
=== IMAGE {N} ===
Output filename: {chX_header|chX_imgY}.png

{パターンに応じた英語プロンプト}
Japanese text elements: "{日本語テキスト}" — must be legible and well-integrated.
STYLE: {パターン固有のスタイル指示}. Landscape (3:2).
```

#### パターン別プロンプトテンプレート

**HEADER_IMAGE → 章ヘッダー**
```
Create a modern chapter header illustration for a Japanese ebook.
Text: "第{N}章" prominently with subtitle "{章タイトル}" below it.
VISUAL: {elementsとdescriptionから場面を構成}
STYLE: Flat design, ebook chapter header, soft gradients, landscape (3:2).
```

**INLINE_IMAGE → 本文中図解**

パターン別に変換:
- `before-after` → Before/After比較インフォグラフィック
- `flow-horizontal` → 横型フロー図
- `stairs` → 階段ステップ図
- `radial` → 放射図/マインドマップ
- `comparison-table` → カード型比較図
- `cycle` → サイクル図
- `pyramid` → ピラミッド図
- `list-vertical` → チェックリスト
- その他 → パターン名に応じた構図で変換

**日本語テキストの扱い（★最重要・違反厳禁）:**
- elements内の日本語は**絶対に英語に翻訳しない**
- プロンプト本体は英語で書いてよいが、表示テキストは日本語のまま `text reads "日本語"` の形式で埋め込む
- title も日本語のまま `Title text reads "日本語タイトル"` で指定
- 送信用プロンプトのヘッダーにも `画像内のテキストは必ず日本語で表記してください。` を追加する

**具体例（正しい変換）:**
```
元タグ: elements=従来の開発チーム,AI時代の個人開発,コスト,期間
✅ 正解: text reads "従来の開発チーム", text reads "AI時代の個人開発", text reads "コスト", text reads "期間"
❌ 間違い: "Traditional Team", "AI-era Solo Dev", "Cost", "Duration"
```

---

## Phase 5b: 挿絵画像生成（Gemini API / nanobanana-deji）

### 手順

1. `image_prompts.md` を読み込む
2. 各 `=== IMAGE N ===` セクションからプロンプトとファイル名を抽出
3. nanobanana-deji の `scripts/generate.py` を使用して1枚ずつ生成
4. `output/{slug}/images/` に保存
5. 全画像生成後、`manuscript_raw.md` の画像タグを画像参照に置換 → `manuscript.md` を生成

### Pythonから呼び出す（推奨）

```python
import subprocess, os, csv
from pathlib import Path
from dotenv import load_dotenv

project_root = Path.cwd()
load_dotenv(project_root / ".env")

nanobanana_dir = project_root / ".claude" / "skills" / "nanobanana-deji"

# image_prompts.mdからプロンプトとファイル名を抽出して順番に生成
images = [
    {"filename": "ch1_header.png", "prompt": "（プロンプト1）", "aspect": "landscape"},
    {"filename": "ch1_img1.png",   "prompt": "（プロンプト2）", "aspect": "landscape"},
    # ...
]

for img in images:
    out = (project_root / "output" / "{slug}" / "images" / img["filename"]).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["python", "scripts/generate.py",
         "--prompt", img["prompt"],
         "--output", str(out),
         "--aspect", img.get("aspect", "landscape")],
        cwd=str(nanobanana_dir),
        capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"[OK] {img['filename']}")
    else:
        print(f"[ERROR] {img['filename']}: {result.stderr}")
```

# images/ ディレクトリにもコピー（manuscript.md互換）
cp -r "$DEST"/* "output/{slug}/images/"
```

**安全設計（DLフォルダ削除）:**
- コピー成功 + サイズ一致のファイルのみ削除（完全一致のファイル名、.png固定）
- Downloadsフォルダ内の無関係なファイルには一切触れない

### 最終原稿の組み立て

タグを画像参照に置換し `manuscript.md` として保存:

```
変換前: <!-- [HEADER_IMAGE: 説明] -->
変換後: ![第1章ヘッダー](images/ch1_header.png){ width=100% }

変換前: <!-- [INLINE_IMAGE: 説明] -->
変換後: ![図解: 説明の要約](images/ch1_img1.png){ width=100% }
```

**★ エスケープ禁止（致命的バグ防止）:**
- 画像参照は `![` で始めること。`\![` にしてはならない
- `\![` だとPandocが画像として認識せず、DOCXに画像が埋め込まれない
- Pythonスクリプトで置換する場合、バックスラッシュが混入しないよう注意する
- 変換後に `grep '\\!' manuscript.md` でエスケープが混入していないか検証すること

---

## Phase 6: 中間DOCX変換

### 実行コマンド

```bash
cd "output/{slug}"
pandoc manuscript.md -o manuscript.docx --from markdown --to docx --resource-path=. --standalone --dpi=150
```

### DOCX後処理（句点改行 + 段落間空行 + 画像前後空行）

```python
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from copy import deepcopy

doc = Document('manuscript.docx')
paras = list(doc.paragraphs)
for para in paras:
    style_name = para.style.name if para.style else ''
    text = para.text.strip()
    if style_name.startswith('Heading'):
        continue
    has_drawing = bool(
        para._element.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}inline') or
        para._element.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}anchor')
    )
    if has_drawing:
        p_element = para._element
        parent = p_element.getparent()
        idx = list(parent).index(p_element)
        if idx > 0:
            prev = parent[idx - 1]
            prev_runs = prev.findall(qn('w:r'))
            prev_is_empty = (len(prev_runs) == 0 and not any(child.tag.endswith('}drawing') for child in prev.iter()))
            if not prev_is_empty:
                empty_before = OxmlElement('w:p')
                parent.insert(idx, empty_before)
                idx += 1
        empty_after = OxmlElement('w:p')
        parent.insert(idx + 1, empty_after)
        continue
    if not text:
        continue
    if style_name == 'Image Caption':
        continue
    if '。' not in text:
        p_element = para._element
        parent = p_element.getparent()
        idx = list(parent).index(p_element)
        empty_p = OxmlElement('w:p')
        parent.insert(idx + 1, empty_p)
        continue
    sentences = [s for s in text.split('。') if s.strip()]
    if len(sentences) <= 1:
        p_element = para._element
        parent = p_element.getparent()
        idx = list(parent).index(p_element)
        empty_p = OxmlElement('w:p')
        parent.insert(idx + 1, empty_p)
        continue
    p_element = para._element
    parent = p_element.getparent()
    idx = list(parent).index(p_element)
    new_elements = []
    for i, sentence in enumerate(sentences):
        st = sentence.strip()
        if not st:
            continue
        if i < len(sentences) - 1 or text.rstrip().endswith('。'):
            st += '。'
        new_p = deepcopy(p_element)
        for r in new_p.findall(qn('w:r')):
            new_p.remove(r)
        new_r = OxmlElement('w:r')
        if para.runs:
            rPr = para.runs[0]._element.find(qn('w:rPr'))
            if rPr is not None:
                new_r.append(deepcopy(rPr))
        new_t = OxmlElement('w:t')
        new_t.set(qn('xml:space'), 'preserve')
        new_t.text = st
        new_r.append(new_t)
        new_p.append(new_r)
        new_elements.append(new_p)
    empty_p = OxmlElement('w:p')
    new_elements.append(empty_p)
    for j, new_el in enumerate(new_elements):
        parent.insert(idx + j, new_el)
    parent.remove(p_element)

doc.save('manuscript.docx')
```

→ **確認なしで即Phase 7へ**

---

## コマ割りテンプレートシステム（Phase 7で使用）

### テンプレートフォルダの指定（Phase 0で設定）

コマ割りテンプレートはユーザーが任意のフォルダに用意する。
Phase 0でフォルダパスを入力してもらい、中の画像を自動スキャンしてカタログ化する。

**テンプレートが未指定・フォルダが空の場合**: テンプレートなしで従来通り生成する（コマ割り指示はテキストのみ）。

### Phase 0でのテンプレートスキャン手順

```
1. ユーザーからテンプレートフォルダのパスを受け取る（任意）
2. フォルダ内の画像ファイル（jpg/png）を一覧取得
3. 各画像をReadツールで読み込み、コマ数とレイアウトを分析
4. テンプレートカタログを自動生成し、output/{slug}/panel_templates.md に保存
```

#### カタログ生成フォーマット

```markdown
# コマ割りテンプレートカタログ

テンプレートフォルダ: {ユーザー指定パス}

| ID | ファイル名 | コマ数 | レイアウト概要 | 推奨場面 |
|----|-----------|-------|-------------|---------|
| T1 | {ファイル名} | {N} | {分析結果} | {用途} |
| T2 | {ファイル名} | {N} | {分析結果} | {用途} |
| ... | ... | ... | ... | ... |
```

各テンプレートを分析する際の分類基準:
- **コマ数**: 画像内のパネル枠線から判定（1〜6コマ）
- **レイアウト概要**: 「上下均等」「上大＋下2列」「斜め分割」等
- **推奨場面**: コマ数とレイアウトから自動判定
  - 1コマ → 見開き・インパクト・章の始まり
  - 2コマ均等 → 対比・時間経過
  - 2コマ大小 → 導入→メイン or メイン→補足
  - 3コマ横段 → テンポの良い会話・説明
  - 3コマ混合 → メイン＋展開
  - 4コマ以上 → 複雑な場面転換・展開
  - 斜め分割あり → ダイナミック・アクション・クライマックス

### コマ数調整ルール（★重要・場面に応じたコマ数選択）

| コマ数 | 使う場面 | 頻度 |
|-------|---------|------|
| **1コマ** | 印象的な決断・驚き・クライマックス・途中で大きく見せたい場面 | **少なめ（各章0〜2回）** |
| **2コマ** | 状況説明＋行動 | 中程度 |
| **3〜4コマ** | 会話、日常、感情変化 | **最も多い** |

### コマ割り選択ルール（★重要・単調さ回避）

**同じテンプレートが2ページ連続で使われてはならない。** さらに以下を守る:

1. **場面に合ったコマ数を選ぶ**: 上記の「コマ数調整ルール」に従い、場面の内容でコマ数を決定する
2. **1コマは厳選して使う**: クライマックスだけでなく、途中で大きく見せたい印象的な場面にも使う。ただし乱用すると効果が薄れる
3. **3〜4コマが基本**: 漫画の大半は会話・説明なので、3〜4コマテンプレートが中心になる
4. **直線と斜めを交互に**: 同じ分割タイプが連続しないよう、直線分割と斜め分割を混ぜる
5. **同じテンプレートの再使用は最低3ページ空ける**: 連続禁止に加え、間隔を確保して多様性を出す

### テンプレート画像の添付方法

Step 7dの漫画生成時、**各ページのプロンプトと一緒に対応するテンプレート画像を参照画像として添付する**。

```
添付する画像:
1. キャラクターシート画像（キャラ統一用）
2. 当該ページのコマ割りテンプレート画像（レイアウト参照用）

プロンプトに追加する指示:
「添付したコマ割りテンプレート画像のレイアウトを正確に再現してください。
 パネルの配置・サイズ比・分割線の角度をテンプレートに合わせてください。」
```

### テンプレート添付の実装（Step 7dで使用）

バッチ送信時、キャラ画像に加えてテンプレート画像も添付する。
**1バッチ内の各ページで異なるテンプレートを使う場合、バッチ内の全テンプレート画像をまとめて添付し、プロンプト内で「PAGE XX はテンプレートYYを参照」と明記する。**

```
添付画像はキャラクターシート（参照画像）とコマ割りテンプレート画像です。
全ページでキャラクターの外見を正確に再現してください。
各ページは指定されたコマ割りテンプレートのレイアウトを正確に再現してください。

=== PAGE 01: page_01.png（テンプレート: {ファイル名}）===
このページは添付テンプレート「{ファイル名}」のコマ割りレイアウトを使用してください。
パネルの配置・サイズ比・分割線の角度をテンプレートに合わせてください。
{カラーモード指示}
...
```

---

## Phase 7: 漫画化（確認なし全自動）

漫画制作は **ストーリー → シナリオ → コマ割り → CSV → 画像生成** の4ステップで進める。全て確認なしで自動進行。

---

### Step 7a: 漫画ストーリー作成

`manuscript.md` を読み込み、各章の内容をもとに漫画の物語を構成する。

**構成ルール:**
- 各章の核心テーマを1つのエピソードに凝縮
- 登場キャラクター: 2〜4人（解説役＋学ぶ役が基本）
- 1エピソード = Phase 0で指定されたページ数（デフォルト: 各章3〜5ページ）
- 起承転結（問題提起→展開→クライマックス→解決）を意識する

```markdown
# 漫画ストーリー構成

## 登場キャラクター
- {キャラ名A}: {役割}、{外見メモ（髪型・服装・年齢感）}
- {キャラ名B}: {役割}、{外見メモ}

## 第1章ストーリー（{N}ページ）
### 概要
{章テーマを1〜2文で}

### ページ別流れ
- Page 1: {場面概要}
- Page 2: {場面概要}
...
```

`output/{slug}/story_structure.md` に保存 → **確認なしで即Step 7bへ**

---

### Step 7b: 漫画シナリオ作成

`story_structure.md` をもとに、各ページ・各コマの詳細シナリオを作成する。

**各ページの記述フォーマット:**

```markdown
# 漫画シナリオ

## Page 1（暫定：3〜4コマ）

### コマ1
- 情景: {場面・キャラの動き・表情・構図}
- セリフ: {キャラ名}：「{セリフ内容}」
- ナレーション: {ナレーション内容（あれば）}
- オノマトペ: {効果音・擬態語}（例: ガーン、ニヤリ、ドサッ、パァァ）
- 背景・効果: {背景の雰囲気・演出効果}（例: フラッシュ、集中線、ドット模様）

### コマ2
...

## Page 2（暫定：4コマ）
...
```

**シナリオ作成のルール:**
- セリフは自然な日本語で感情移入できるように
- 1コマのセリフは3行以内（長い場合は次コマに分割）
- キャラの心の声・ナレーション・オノマトペを積極的に使う
- 各ページは独立して読めるよう完結させる

`output/{slug}/manga_scenario.md` に保存 → **確認なしで即Step 7cへ**

---

### Step 7c: コマ割り割り当て

**コマ割りテンプレフォルダ** をスキャンし、各ページに最適なテンプレートを割り当てる。

#### テンプレートスキャン

```bash
ls "コマ割りテンプレ (896 x 1200 px)/"
```

各テンプレ画像をReadツールで読み込み、コマ数とレイアウトを分析してカタログ化する。

#### テンプレート選択ルール

| コマ数 | 使う場面 | 頻度 |
|-------|---------|------|
| **1コマ** | クライマックス・印象的な場面 | 少なめ（全体の10%以内） |
| **2〜3コマ** | 場面転換・感情変化 | 中程度 |
| **4コマ** | 会話・日常・説明シーン | 最も多い（60%以上） |

**バリエーションルール:**
- 同じテンプレートが2ページ連続してはならない（最低3ページ間隔）
- テンプレが見つからない場合はテキスト描写でレイアウト指示する

割り当て結果を `output/{slug}/panel_templates.md` に保存 → **確認なしで即Step 7dへ**

---

### Step 7d: CSV作成

Step 7b（シナリオ）と Step 7c（テンプレート割り当て）をもとに、画像生成用のCSVを作成する。

**ファイル名**: `output/{slug}/manga_pages.csv`

#### CSVフォーマット（3列固定）

```csv
"ページ番号","使用するコマ割りテンプレ","漫画作成のプロンプト"
"1","テンプレ8","（プロンプト全文）"
"2","テンプレ11","（プロンプト全文）"
```

#### 各ページのプロンプト構造

```
◆【絶対最優先】キャラクター外見: {キャラ名A}は添付の{キャラ名A}.jpg、{キャラ名B}は添付の{キャラ名B}.jpgと100%同一の外見で描画
◆【出力サイズ】2:3
◆【コマ構成】{テンプレ名}: {レイアウト説明（例: 上段横長・中段左右2コマ・下段横長）}
◆【作画】ビジネス漫画向け、清潔感重視、整った線画、カラー
◆【ストーリー】
1コマ目 ({位置}): 情景: {情景} セリフ: {キャラ名}：「{セリフ}」 オノマトペ: {オノマトペ} 背景・効果: {背景効果}
2コマ目 ({位置}): 情景: {情景} セリフ: {セリフ} オノマトペ: {オノマトペ} 背景・効果: {背景効果}
...
```

**★ プロンプト作成ルール:**
- `◆【絶対最優先】キャラクター外見` は必ず全ページに含める
- キャラ参照フォルダ（`キャラ参照/`）に画像がある場合はファイル名（拡張子含む）を正確に記載
- キャラ参照フォルダが空の場合は「添付の〜.jpg」部分を省略し、テキスト描写で外見を詳細に指定
- テンプレ名は `コマ割りテンプレ (896 x 1200 px)/` 内の実際のファイル名（拡張子なし）を使用
- テンプレが存在しない番号（例: テンプレ11, 12）の場合はレイアウトをテキストで指示する

CSV生成後、内容を確認して `output/{slug}/manga_pages.csv` に保存 → **確認なしで即Step 7eへ**

---

### Step 7e: 画像生成（Gemini API）

`manga_pages.csv` を読み取り、各ページをGemini APIで生成する。

#### 生成スクリプト（generate_manga.py として保存して実行）

```python
#!/usr/bin/env python3
"""漫画ページ生成: manga_pages.csv → panels/page_XX.png"""
import csv, os, sys
from pathlib import Path
from dotenv import load_dotenv

# プロジェクトルートの .env を読み込む
project_root = Path.cwd()
load_dotenv(project_root / ".env")

from google import genai
from google.genai import types

CHAR_DIR  = project_root / "キャラ参照"
TMPL_DIR  = project_root / "コマ割りテンプレ (896 x 1200 px)"
MODEL     = "gemini-3.1-flash-image-preview"

def generate_page(prompt: str, output_path: str, ref_images: list) -> bool:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[ERROR] GEMINI_API_KEY が設定されていません")
        return False
    client = genai.Client(api_key=api_key)
    parts = []
    for img_path in ref_images:
        p = Path(img_path)
        if not p.exists():
            print(f"[SKIP] {p.name} が見つかりません")
            continue
        data = p.read_bytes()
        mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        parts.append(types.Part(inline_data=types.Blob(mime_type=mime, data=data)))
    parts.append(types.Part(text=prompt))
    try:
        resp = client.models.generate_content(
            model=MODEL, contents=parts,
            config=types.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"]),
        )
    except Exception as e:
        print(f"[ERROR] API失敗: {e}")
        return False
    for cand in resp.candidates:
        for part in cand.content.parts:
            if part.inline_data and part.inline_data.mime_type.startswith("image/"):
                out = Path(output_path)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(part.inline_data.data)
                print(f"[OK] {out.name} ({out.stat().st_size // 1024} KB)")
                return True
    print(f"[ERROR] 画像データなし: {output_path}")
    return False

def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else input("slugを入力: ")
    csv_path = project_root / "output" / slug / "manga_pages.csv"
    if not csv_path.exists():
        print(f"[ERROR] CSVが見つかりません: {csv_path}")
        sys.exit(1)

    # キャラ参照画像（フォルダ内の全画像）
    char_images = sorted(list(CHAR_DIR.glob("*.jpg")) + list(CHAR_DIR.glob("*.png")))
    print(f"[INFO] キャラ参照: {[p.name for p in char_images] or '（なし）'}")

    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            page_num = int(row["ページ番号"])
            tmpl_name = row["使用するコマ割りテンプレ"]
            prompt    = row["漫画作成のプロンプト"]
            out_path  = project_root / "output" / slug / "panels" / f"page_{page_num:02d}.png"
            print(f"\n[Page {page_num}] テンプレ: {tmpl_name}")

            ref = [str(p) for p in char_images]
            tmpl_file = TMPL_DIR / f"{tmpl_name}.jpg"
            if tmpl_file.exists():
                ref.append(str(tmpl_file))
            else:
                print(f"[WARN] テンプレ画像なし: {tmpl_file.name}（テキスト指示のみで生成）")

            generate_page(prompt, str(out_path), ref)

    print("\n[完了] 全ページの画像生成が終わりました")

if __name__ == "__main__":
    main()
```

#### 実行方法

スクリプトを `output/{slug}/generate_manga.py` として保存し、Bashツールで実行:

```bash
python "output/{slug}/generate_manga.py" {slug}
```

#### エラー時の対処

| 問題 | 対処 |
|------|------|
| `GEMINI_API_KEY が設定されていません` | `.env` ファイルを確認 |
| `API失敗: 404` | モデル名とAPIキーの権限を確認 |
| `画像データなし` | プロンプトを短縮・シンプル化して再実行 |
| 特定ページだけ失敗 | そのページのCSV行を修正して単体再実行 |

#### 漫画配置ルール（Phase 0の項目7で選択）

| 配置位置 | 動作 |
|---------|------|
| **章末**（デフォルト） | 各章のテキスト本文の後に漫画ページを配置 |
| **章の最初** | 各章のテキスト本文の前に漫画ページを配置（導入として機能） |
| **両方** | 章の最初に1〜2ページ（導入）、章末に残りページ（まとめ）を配置 |
| **全体の最初のみ** | 書籍冒頭にプロローグ漫画として一括配置（各章には漫画なし） |
| **全体の最後のみ** | 書籍末尾にエピローグ漫画として一括配置（各章には漫画なし） |

#### その他ルール
- 章ベースで構成（各章独立したシーン）
- 対話形式（解説役 + 学ぶ役）
- コマ分割: 会話1往復でページ分割、3行以上の長ゼリフは分割

→ **確認なしで即Phase 8へ**

---

## Phase 8: 最終DOCX統合（python-docx・確認なし自動）

Pandocは使用しない。python-docxで直接 `final_book.docx` を生成する。

### 仕様（★固定ルール）

| 項目 | 仕様 |
|------|------|
| ページサイズ | A5（14.8×21.0cm）、余白2cm |
| フォント | Meiryo 10.5pt |
| **太字** | 赤太字（#CC2200）に自動変換 |
| 数値+単位 | 赤太字に自動変換（例: 70%、800円、3日、5万円） |
| 句点改行 | 2文以上の段落は「。」で分割して1文1段落 |
| 漫画配置 | **1ページ1画像・セクション切替で余白0.5cm・最大幅5.43inch（13.8cm）** |
| 漫画挿入位置 | デフォルト: 各章末（Phase 0の項目7で変更可） |

### build_final.py（自動生成するスクリプト）

`output/{slug}/build_final.py` として保存して実行する。

```python
#!/usr/bin/env python3
"""Phase 8: 最終DOCX統合 — manuscript.md + images/ + panels/ → final_book.docx"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

project_root = Path.cwd()
slug = "{slug}"  # ← 実際のslugに置き換える
base_dir = project_root / "output" / slug
md_path = base_dir / "manuscript.md"
panels_dir = base_dir / "panels"
out_path = base_dir / "final_book.docx"

# 章ごとの漫画ページ割り当て（Phase 7dのCSVに合わせて更新）
chapter_manga_pages = {1:[1,2,3,4], 2:[5,6,7,8], 3:[9,10,11,12], 4:[13,14,15,16], 5:[17,18,19,20]}

PAGE_WIDTH_INCH = 4.2  # A5印刷幅最大（10.8cm）
RED_BOLD = RGBColor(0xCC, 0x22, 0x00)
NUMBER_PATTERN = re.compile(
    r'\d+(?:[,，]\d+)*(?:\.\d+)?[%％円万千倍冊日件本時間分個人]+'
    r'|\d+(?:[,，]\d+)+'
)

content = md_path.read_text(encoding="utf-8")
lines = content.split("\n")
doc = Document()

sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(14.8), Cm(21.0)
sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.0)

doc.styles['Normal'].font.name = 'Meiryo'
doc.styles['Normal'].font.size = Pt(10.5)

img_pattern = re.compile(r'!\[([^\]]*)\]\(images/([^)]+)\)(\{[^}]*\})?')
ch_pattern = re.compile(r'^# 第(\d)章')


def add_heading(doc, text, level):
    p = doc.add_heading(text, level=level)
    if not p.runs: return p
    p.runs[0].font.name = 'Meiryo'
    colors = {1: RGBColor(0x4A,0x6C,0xF7), 2: RGBColor(0x33,0x33,0x33), 3: RGBColor(0x55,0x55,0x55)}
    sizes  = {1: Pt(16), 2: Pt(13), 3: Pt(11)}
    p.runs[0].font.color.rgb = colors.get(level, RGBColor(0,0,0))
    p.runs[0].font.size = sizes.get(level, Pt(11))
    return p


def split_by_kuten(text):
    """句点で分割（2文以上のとき）"""
    parts = [p.strip() for p in re.split(r'(?<=。)', text) if p.strip()]
    return parts if len(parts) > 1 else [text]


def add_text_paragraph(doc, text):
    """**太字** → 赤太字、数値+単位 → 赤太字"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    bold_parts = re.split(r'\*\*(.+?)\*\*', text)
    for j, part in enumerate(bold_parts):
        if not part: continue
        if j % 2 == 1:
            run = p.add_run(part)
            run.font.name = 'Meiryo'; run.font.size = Pt(10.5)
            run.bold = True; run.font.color.rgb = RED_BOLD
        else:
            sub_parts = NUMBER_PATTERN.split(part)
            num_matches = NUMBER_PATTERN.findall(part)
            for k, sub in enumerate(sub_parts):
                if sub:
                    run = p.add_run(sub)
                    run.font.name = 'Meiryo'; run.font.size = Pt(10.5)
                if k < len(num_matches):
                    run = p.add_run(num_matches[k])
                    run.font.name = 'Meiryo'; run.font.size = Pt(10.5)
                    run.bold = True; run.font.color.rgb = RED_BOLD
    return p


def process_lines(doc, lines_list):
    i = 0
    while i < len(lines_list):
        line = lines_list[i]
        if line.strip() == '\\newpage':
            doc.add_page_break(); i += 1; continue
        img_m = img_pattern.match(line.strip())
        if img_m:
            img_path = base_dir / "images" / img_m.group(2)
            if img_path.exists():
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(8)
                p.add_run().add_picture(str(img_path), width=Inches(PAGE_WIDTH_INCH))
                cap = doc.add_paragraph(img_m.group(1))
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if cap.runs:
                    cap.runs[0].font.size = Pt(9)
                    cap.runs[0].font.color.rgb = RGBColor(0x88,0x88,0x88)
            i += 1; continue
        if line.startswith('# '): add_heading(doc, line[2:].strip(), 1)
        elif line.startswith('## '): add_heading(doc, line[3:].strip(), 2)
        elif line.startswith('### '): add_heading(doc, line[4:].strip(), 3)
        elif line.strip().startswith('```'):
            i += 1
            while i < len(lines_list) and not lines_list[i].strip().startswith('```'): i += 1
        elif line.strip() not in ('---', ''):
            text = line.strip()
            if text:
                for sentence in split_by_kuten(text):
                    add_text_paragraph(doc, sentence)
        i += 1


TWIPS_PER_CM = 566.929
MANGA_MARGIN_CM  = 0.5
NORMAL_MARGIN_CM = 2.0
_pw = (14.8 - MANGA_MARGIN_CM*2)/2.54
_ph = (21.0 - MANGA_MARGIN_CM*2)/2.54
_r  = 896/1200
MANGA_IMG_WIDTH = _pw if _pw/_r <= _ph else _ph*_r  # ~5.43inch

def _make_sectPr(margin_cm):
    sectPr = OxmlElement('w:sectPr')
    pgSz = OxmlElement('w:pgSz')
    pgSz.set(qn('w:w'), str(round(14.8*TWIPS_PER_CM)))
    pgSz.set(qn('w:h'), str(round(21.0*TWIPS_PER_CM)))
    sectPr.append(pgSz)
    t = round(margin_cm*TWIPS_PER_CM)
    pgMar = OxmlElement('w:pgMar')
    for attr in ('w:top','w:right','w:bottom','w:left'):
        pgMar.set(qn(attr), str(t))
    pgMar.set(qn('w:header'),'0'); pgMar.set(qn('w:footer'),'0'); pgMar.set(qn('w:gutter'),'0')
    sectPr.append(pgMar)
    return sectPr

def attach_section_break(para, margin_cm):
    """★ 既存段落にsectPrを付与（空白段落を追加しない → 空白ページ防止）"""
    pPr = para._element.get_or_add_pPr()
    for ex in pPr.findall(qn('w:sectPr')): pPr.remove(ex)
    pPr.append(_make_sectPr(margin_cm))

def add_manga_section(doc, chapter_num):
    """章末に漫画挿入（セクション切替で余白0.5cm・最大サイズ・空白ページなし）"""
    pages = chapter_manga_pages.get(chapter_num, [])
    if not pages: return
    # ① 章の最後の段落にsectPr{2cm}付与 → 空白ページなしで漫画セクション開始
    attach_section_break(doc.paragraphs[-1], NORMAL_MARGIN_CM)
    # ② 漫画ページ配置
    for i, page_num in enumerate(pages):
        if i > 0: doc.add_page_break()
        img_path = panels_dir / f"page_{page_num:02d}.png"
        if img_path.exists():
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after  = Pt(0)
            p.add_run().add_picture(str(img_path), width=Inches(MANGA_IMG_WIDTH))
        else:
            doc.add_paragraph(f"[漫画ページ {page_num} なし]")
    # ③ 最後の漫画段落にsectPr{0.5cm}付与 → 空白ページなしで次章セクション開始
    attach_section_break(doc.paragraphs[-1], MANGA_MARGIN_CM)
    print(f"[INFO] 第{chapter_num}章末: 漫画{pages} 幅{MANGA_IMG_WIDTH:.2f}inch")


# セクション分割（# 第X章 を境界に）
sections, current_lines, current_chapter = [], [], 0
for line in lines:
    m = ch_pattern.match(line)
    if m:
        while current_lines and current_lines[-1].strip() in ('\\newpage','','---'): current_lines.pop()
        sections.append((current_chapter, list(current_lines)))
        current_chapter = int(m.group(1)); current_lines = [line]
    else:
        current_lines.append(line)
while current_lines and current_lines[-1].strip() in ('\\newpage','','---'): current_lines.pop()
sections.append((current_chapter, list(current_lines)))

# 各セクション処理
last_was_manga = False
for idx, (chapter_num, section_lines) in enumerate(sections):
    if idx > 0 and not last_was_manga: doc.add_page_break()
    process_lines(doc, section_lines)
    if chapter_num in chapter_manga_pages:
        add_manga_section(doc, chapter_num)
        last_was_manga = True
    else:
        last_was_manga = False

doc.save(str(out_path))
size_kb = out_path.stat().st_size // 1024
print(f"\n[OK] final_book.docx ({size_kb} KB) → {out_path}")
```

### 完成

`output/{slug}/final_book.docx` が最終成果物。

---

## 画像仕様

| 項目 | 挿絵 | 漫画 |
|------|------|------|
| モデル | gemini-3.1-flash-image-preview | gemini-3.1-flash-image-preview |
| サイズ | 1200x800px | 896x1200px |
| 向き | ランドスケープ (3:2) | ポートレート (3:4) |
| 生成方法 | nanobanana-deji `generate.py` | `generate_manga.py`（キャラ参照+テンプレ添付） |

## トラブルシューティング

| 問題 | 対処 |
|------|------|
| `GEMINI_API_KEY が設定されていません` | `.env` ファイルに `GEMINI_API_KEY=...` を記述 |
| `モデルが見つかりません（404）` | APIキーの権限または地域制限を確認 |
| 画像データが返されない | プロンプトを短縮・シンプル化して再試行。「続けて」で再開 |
| 漫画が横長で生成される | プロンプトに「2:3縦長」「portrait orientation 896x1200px」を明示 |
| キャラ参照フォルダが空 | `キャラ参照/` に 896×1200px のキャラ画像(カタカナ名.jpg)を配置 |
| テンプレ画像が見つからない | `コマ割りテンプレ (896 x 1200 px)/` にテンプレ1〜10.jpg を配置 |
| APIレート制限 | しばらく待ってから「続けて」と入力 |
