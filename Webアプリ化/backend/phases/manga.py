"""
Phase 7a-d: 漫画化
ストーリー → シナリオ → CSV を生成する
"""
import csv
from pathlib import Path
import anthropic

STORY_SYSTEM = """あなたはマンガ原作者です。
電子書籍の原稿をもとに、ビジネス漫画のストーリー構成を設計します。

## ルール
- 登場キャラクター: 2〜3人（解説役＋学ぶ役が基本）
- 各章: 指定されたページ数のエピソードに凝縮
- 起承転結（問題提起→展開→クライマックス→解決）を意識
- キャラクターの外見・服装・年齢を詳細に設定する

## 出力フォーマット（Markdown）
# 漫画ストーリー構成

## 登場キャラクター
- **キャラ名**: 年齢・性別・外見（髪型・服装）・役割

## 第N章ストーリー（Nページ）
### 概要
{1〜2文}
### ページ別流れ
- Page N: {場面概要}
"""

SCENARIO_SYSTEM = """あなたはマンガ脚本家です。
ストーリー構成をもとに、各ページ・各コマの詳細シナリオを執筆します。

## 各コマの記述
- 情景: キャラの動き・表情・構図
- セリフ: キャラ名：「セリフ」
- ナレーション: ナレーション内容（あれば）
- オノマトペ: 効果音（ガーン・キラン等）
- 背景・効果: 背景と演出効果

## コマ数の目安
- 1コマ: クライマックス・決断シーン（全体の10%以内）
- 2〜3コマ: 場面転換・感情変化
- 4コマ: 会話・説明（最も多い）
"""

CSV_SYSTEM = """あなたは漫画コマ割り担当です。
シナリオとストーリーをもとに manga_pages.csv を生成します。

## CSVフォーマット（3列）
"ページ番号","使用するコマ割りテンプレ","漫画作成のプロンプト"

## テンプレート選択ルール
- テンプレ8（4コマ: 上横長＋中左右2＋下横長）: 標準的な会話・説明
- テンプレ9（4コマ: 上横長＋中左大＋右上下2小）: 説明者メイン
- テンプレ10（4コマ: 上横長＋中左上下2小＋右大）: 発見・気づきシーン
- テンプレ6（3コマ: 上大横長＋下左右2）: 大場面＋反応
- テンプレ7（3コマ: 上左右2＋下大横長）: 掛け合い→まとめ
- テンプレ5（3コマ: 横3段均等）: 感情変化の流れ
- 同じテンプレートを連続して使わないこと

## プロンプトの必須要素
1. ◆【絶対最優先】キャラクター外見: 外見の詳細説明
2. ◆【出力サイズ】2:3（896×1200px）
3. ◆【コマ構成】テンプレ名: レイアウト説明
4. ◆【作画】ビジネス漫画向け、清潔感重視
5. ◆【カラー】（color_modeに応じた指示）
6. ◆【ストーリー】コマごとの情景・セリフ・オノマトペ

## カラー指示
- full: IMPORTANT: This must be a FULL COLOR illustration. Use vibrant, rich colors throughout...
- mono: IMPORTANT: This must be a BLACK AND WHITE manga illustration. Use only grayscale tones...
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


def generate_story(manuscript_raw: str, pages_per_chapter: int, api_key: str, out_dir: Path) -> str:
    user_prompt = f"""以下の電子書籍原稿をもとに、漫画のストーリー構成を設計してください。

各章は{pages_per_chapter}ページのエピソードとして構成してください。
原稿には5章あるので、合計{pages_per_chapter * 5}ページになります。

## 原稿（冒頭部分）
{manuscript_raw[:4000]}
"""
    story = _call_claude(STORY_SYSTEM, user_prompt, api_key)
    (out_dir / "story_structure.md").write_text(story, encoding="utf-8")
    return story


def generate_scenario(story: str, api_key: str, out_dir: Path) -> str:
    user_prompt = f"""以下のストーリー構成をもとに、全ページ・全コマの詳細シナリオを執筆してください。

{story}
"""
    scenario = _call_claude(SCENARIO_SYSTEM, user_prompt, api_key, max_tokens=12000)
    (out_dir / "manga_scenario.md").write_text(scenario, encoding="utf-8")
    return scenario


def generate_csv(scenario: str, story: str, color_mode: str, out_dir: Path) -> Path:
    color_instruction = (
        "IMPORTANT: This must be a FULL COLOR illustration. Use vibrant, rich colors throughout. "
        "Do NOT use grayscale, black-and-white, or monochrome. Every panel must have colorful "
        "backgrounds, colored clothing, colored hair, and colored skin tones."
        if color_mode == "full"
        else "IMPORTANT: This must be a BLACK AND WHITE manga illustration. Use only grayscale "
             "tones, screen tones, and ink-style shading. No color at all."
    )

    # story_structure からキャラ情報を簡易抽出
    char_lines = [l for l in story.split("\n") if l.startswith("- **") and "歳" in l]
    char_desc = "\n".join(char_lines[:3]) if char_lines else "キャラクター詳細はストーリー構成を参照"

    client = anthropic.Anthropic()  # キーは環境変数から取得される想定ではなく、呼び出し元で設定済み
    # ※ここでは story と scenario を渡して CSV を生成させる
    # 実際にはキーが必要なため、呼び出し元から渡す設計に変更が必要（TODO）

    csv_path = out_dir / "manga_pages.csv"

    # Claude APIを使う場合の簡易版（キーなしの場合はスケルトンCSVを生成）
    rows = [["ページ番号", "使用するコマ割りテンプレ", "漫画作成のプロンプト"]]

    # シナリオからページを抽出
    pages = []
    current_page = []
    for line in scenario.split("\n"):
        if line.startswith("## Page "):
            if current_page:
                pages.append("\n".join(current_page))
            current_page = [line]
        elif current_page:
            current_page.append(line)
    if current_page:
        pages.append("\n".join(current_page))

    templates = ["テンプレ8", "テンプレ9", "テンプレ10", "テンプレ6",
                 "テンプレ8", "テンプレ9", "テンプレ10", "テンプレ7",
                 "テンプレ8", "テンプレ5", "テンプレ9", "テンプレ6",
                 "テンプレ10", "テンプレ7", "テンプレ8", "テンプレ5",
                 "テンプレ9", "テンプレ10", "テンプレ8", "テンプレ6"]

    for i, page_content in enumerate(pages, 1):
        tmpl = templates[i - 1] if i <= len(templates) else "テンプレ8"
        prompt = (
            f"◆【絶対最優先】キャラクター外見: {char_desc}\n"
            f"◆【出力サイズ】2:3（896×1200px）\n"
            f"◆【コマ構成】{tmpl}\n"
            f"◆【作画】ビジネス漫画向け、清潔感重視、整った線画\n"
            f"◆【カラー】{color_instruction}\n"
            f"◆【ストーリー】\n{page_content[:800]}"
        )
        rows.append([str(i), tmpl, prompt])

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerows(rows)

    return csv_path
