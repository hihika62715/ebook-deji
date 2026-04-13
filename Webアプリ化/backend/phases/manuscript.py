"""
Phase 3-5: 原稿執筆 & 挿絵プロンプト生成
Claude API を呼び出して manuscript_raw.md と image_prompts.md を生成する
"""
from pathlib import Path
import anthropic

MANUSCRIPT_SYSTEM = """あなたはプロのビジネス書ライターです。
読者を惹きつける電子書籍の原稿を執筆します。

## 執筆ルール
- 総文字数: 約25,000字
- 文体: です・ます調で統一
- 構成: はじめに + 第1〜5章（各4,000〜5,000字）+ おわりに
- 改ページ: 各章・節の前に \\newpage を挿入
- 太字: 重要な数値・キーワード・結論文を **太字** でマーク（括弧は太字の外に出す）
- 表・コードブロック・ASCII図は禁止（図解タグで代替）

## 画像タグの挿入
各章ヘッダーに1枚:
<!-- [HEADER_IMAGE: pattern=flow-horizontal | title=章タイトル | elements=要素1,要素2 | description=補足] -->

各節（###）ごとに1枚以上:
<!-- [INLINE_IMAGE: pattern=before-after | title=図解タイトル | elements=要素1,要素2 | description=補足] -->

使えるパターン: tree, pyramid, layers, flow-horizontal, flow-vertical, cycle, stairs,
before-after, matrix, comparison-table, radial, list-vertical, list-dense, illustration
"""

IMAGE_PROMPT_SYSTEM = """あなたはビジュアルデザイナーです。
電子書籍の原稿に含まれる画像タグを Gemini API 用のプロンプトに変換します。

## 変換ルール
- プロンプト本文は英語で書く
- 画像内のテキスト（elementsやtitle）は日本語のまま `text reads "日本語"` の形式で埋め込む
- 絶対に英語に翻訳しない
- 各プロンプトに「画像内のテキストは必ず日本語で表記してください。」を含める

## 共通スタイル
All images: clean flat design, soft pastel colors, rounded shapes, modern Japanese ebook aesthetic.
Background: white or very light gray. Landscape 3:2 ratio.

## 出力フォーマット
=== IMAGE {N} ===
Output filename: {ファイル名}.png

{英語プロンプト}
Japanese text elements: text reads "{日本語}" — must be legible.
STYLE: {パターン固有指示}. Landscape (3:2).
"""


def _call_claude(system: str, user: str, api_key: str, max_tokens: int = 8192) -> str:
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return response.content[0].text


def generate_manuscript(
    theme: str, subtitle: str, target_reader: str,
    research: str, api_key: str, out_dir: Path
) -> str:
    """原稿を生成して manuscript_raw.md に保存"""
    user_prompt = f"""以下のテーマと参考情報をもとに、電子書籍の原稿を執筆してください。

## テーマ
タイトル: {theme}
サブタイトル: {subtitle or '（なし）'}
想定読者: {target_reader or '副業・起業に興味があるビジネスパーソン'}

## リサーチ結果
{research[:3000]}

## 出力
約25,000字の完全な原稿を出力してください。
構成: はじめに → 第1〜5章（各4,000〜5,000字）→ おわりに
画像タグを各章・各節に適切に挿入してください。
"""
    manuscript = _call_claude(MANUSCRIPT_SYSTEM, user_prompt, api_key, max_tokens=16000)
    (out_dir / "manuscript_raw.md").write_text(manuscript, encoding="utf-8")
    return manuscript


def generate_image_prompts(manuscript_raw: str, api_key: str, out_dir: Path) -> str:
    """画像タグを抽出してGemini APIプロンプトに変換"""
    # 画像タグを含む行だけ抽出
    tags = [line for line in manuscript_raw.split("\n") if "[HEADER_IMAGE:" in line or "[INLINE_IMAGE:" in line]
    if not tags:
        return ""

    tags_text = "\n".join(tags)
    user_prompt = f"""以下の画像タグをすべて Gemini API 用プロンプトに変換してください。

{tags_text}

## ファイル名ルール
- はじめに用: hajimeni_header.png
- 第N章ヘッダー: chN_header.png
- 第N章N枚目インライン: chN_imgM.png
- おわりに用: owari_header.png
"""
    prompts = _call_claude(IMAGE_PROMPT_SYSTEM, user_prompt, api_key, max_tokens=8192)
    (out_dir / "image_prompts.md").write_text(prompts, encoding="utf-8")
    return prompts
