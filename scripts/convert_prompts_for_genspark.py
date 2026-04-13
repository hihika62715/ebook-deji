#!/usr/bin/env python3
"""
v1(Gemini互換) → v2(Genspark最適化) 漫画プロンプト変換スクリプト

Usage:
    python scripts/convert_prompts_for_genspark.py "output/{slug}/genspark_manga_prompts.md"

入力: genspark_manga_prompts.md (v1形式)
出力: genspark_manga_prompts_v2.md (v2形式、同じディレクトリに生成)

v2の特徴:
- 冒頭に "Generate a FULL COLOR MANGA PAGE with N PANELS" を明示
- PAGE LAYOUT セクションでパネル位置・サイズを指定
- PANEL CONTENTS セクションで各パネル内容を簡潔記述
- CRITICAL セクションで「マルチパネルのコマ割りページ」を強調
"""

import re
import sys
from pathlib import Path


def parse_v1_pages(content: str) -> list[dict]:
    """v1形式のプロンプトファイルをページ単位でパースする。

    v1形式:
        ### Page N / === PAGE NN: page_NN.png === のいずれか
        {プロンプトテキスト}
    """
    pages = []

    # === PAGE NN: page_NN.png === 形式（既にv2に近い場合）
    page_blocks = re.split(r'===\s*PAGE\s+(\d+)\s*:\s*(page_\d+\.png)\s*===', content)
    if len(page_blocks) > 1:
        # [prefix, page_num, filename, body, page_num, filename, body, ...]
        for i in range(1, len(page_blocks), 3):
            if i + 2 < len(page_blocks):
                page_num = int(page_blocks[i])
                filename = page_blocks[i + 1]
                body = page_blocks[i + 2].strip()
                pages.append({
                    "page_num": page_num,
                    "filename": filename,
                    "body": body,
                })
        if pages:
            return pages

    # ### Page N 形式（Gemini互換v1）
    page_blocks = re.split(r'###\s*Page\s+(\d+)', content)
    if len(page_blocks) > 1:
        for i in range(1, len(page_blocks), 2):
            page_num = int(page_blocks[i])
            body = page_blocks[i + 1].strip() if i + 1 < len(page_blocks) else ""
            filename = f"page_{page_num:02d}.png"
            pages.append({
                "page_num": page_num,
                "filename": filename,
                "body": body,
            })
        return pages

    return pages


def extract_panels(body: str) -> list[dict]:
    """プロンプト本文からパネル情報を抽出する。

    対応パターン:
    - Panel 1 (top): description...
    - Panel 1: description...
    - [Panel 1] description...
    """
    panels = []

    # "Panel N (位置): 説明" または "Panel N: 説明" パターン
    panel_matches = re.finditer(
        r'(?:Panel|パネル)\s+(\d+)\s*(?:\(([^)]+)\))?\s*[:\uff1a]\s*(.+?)(?=(?:Panel|パネル)\s+\d+|\Z)',
        body,
        re.DOTALL | re.IGNORECASE,
    )

    for m in panel_matches:
        panel_num = int(m.group(1))
        position = m.group(2) or ""
        description = m.group(3).strip()
        # 改行以降のゴミを除去（次のセクションとの境界）
        description = re.split(r'\n(?:STYLE|CRITICAL|Japanese text|All speech)', description)[0].strip()
        panels.append({
            "num": panel_num,
            "position": position.strip(),
            "description": description,
        })

    # [Panel N] パターン（v2寄り）
    if not panels:
        bracket_matches = re.finditer(
            r'\[Panel\s+(\d+)\]\s*(.+?)(?=\[Panel\s+\d+\]|\Z)',
            body,
            re.DOTALL,
        )
        for m in bracket_matches:
            panels.append({
                "num": int(m.group(1)),
                "position": "",
                "description": m.group(2).strip(),
            })

    return panels


def detect_panel_count(body: str, panels: list[dict]) -> int:
    """パネル数を検出する。"""
    if panels:
        return len(panels)

    # "N-panel layout" パターン
    m = re.search(r'(\d+)[- ]panel\s+layout', body, re.IGNORECASE)
    if m:
        return int(m.group(1))

    # "Single large panel" / "full page" パターン
    if re.search(r'single\s+(large\s+)?panel|full\s+page', body, re.IGNORECASE):
        return 1

    # デフォルト
    return 3


def generate_layout(panel_count: int) -> str:
    """パネル数に応じたレイアウト指示を生成する。"""
    layouts = {
        1: "Panel 1: full page, single dramatic illustration",
        2: (
            "Panel 1: top half, full width\n"
            "Panel 2: bottom half, full width"
        ),
        3: (
            "Panel 1: top third, full width\n"
            "Panel 2: middle third, full width\n"
            "Panel 3: bottom third, full width"
        ),
        4: (
            "Panel 1: top-left quarter\n"
            "Panel 2: top-right quarter\n"
            "Panel 3: bottom-left quarter\n"
            "Panel 4: bottom-right quarter"
        ),
        5: (
            "Panel 1: top half, full width\n"
            "Panel 2: middle-left\n"
            "Panel 3: middle-right\n"
            "Panel 4: bottom-left\n"
            "Panel 5: bottom-right"
        ),
        6: (
            "Panel 1: top-left\n"
            "Panel 2: top-right\n"
            "Panel 3: middle-left\n"
            "Panel 4: middle-right\n"
            "Panel 5: bottom-left\n"
            "Panel 6: bottom-right"
        ),
    }
    return layouts.get(panel_count, layouts[3])


def convert_page_to_v2(page: dict) -> str:
    """1ページ分のv1プロンプトをv2形式に変換する。"""
    body = page["body"]
    panels = extract_panels(body)
    panel_count = detect_panel_count(body, panels)

    # ヘッダー
    lines = [
        f'=== PAGE {page["page_num"]:02d}: {page["filename"]} ===',
        f'Generate a FULL COLOR MANGA PAGE with {panel_count} PANELS arranged in a comic book layout.',
        f'Japanese manga page, portrait 3:4 (896x1200px), anime style.',
        '',
    ]

    # PAGE LAYOUT
    lines.append('PAGE LAYOUT:')
    if panels and any(p["position"] for p in panels):
        for p in panels:
            pos = p["position"] if p["position"] else f"panel {p['num']}"
            lines.append(f'Panel {p["num"]}: {pos}')
    else:
        lines.append(generate_layout(panel_count))
    lines.append('')

    # PANEL CONTENTS
    lines.append('PANEL CONTENTS:')
    if panels:
        for p in panels:
            lines.append(f'[Panel {p["num"]}] {p["description"]}')
    else:
        # パネル抽出できなかった場合は元テキストをそのまま使用
        # ただし冒頭の共通ヘッダー行を除外
        clean_body = re.sub(
            r'^Japanese manga page.*?\.\s*',
            '',
            body,
            flags=re.IGNORECASE,
        )
        clean_body = re.sub(r'^\d+-panel layout\.\s*', '', clean_body, flags=re.IGNORECASE)
        lines.append(clean_body.strip())
    lines.append('')

    # セリフの縦書き指示
    lines.append('All speech bubbles: Japanese vertical text (縦書き). Keep Roman letters as-is (NISA, OK, etc.).')
    lines.append('')

    # CRITICAL
    if panel_count > 1:
        lines.append(
            f'CRITICAL: This must be a single manga PAGE with {panel_count} PANELS in a comic layout, '
            'NOT a single illustration. Each panel must be clearly separated with borders/gutters.'
        )
    else:
        lines.append(
            'CRITICAL: This is a single dramatic full-page illustration. '
            'Maximum visual impact with detailed scenery.'
        )

    return '\n'.join(lines)


def extract_header(content: str) -> str:
    """ファイル冒頭のヘッダー情報（タイトル・キャラ設定等）を抽出する。"""
    # 最初の === PAGE または ### Page の前までをヘッダーとする
    m = re.search(r'(===\s*PAGE|###\s*Page)', content)
    if m:
        header = content[:m.start()].strip()
        return header
    return ""


def extract_chapter_headings(content: str) -> dict[int, str]:
    """章見出しを抽出する。"""
    chapters = {}
    for m in re.finditer(r'##\s*第(\d+)章[^\n]*', content):
        chapters[int(m.group(1))] = m.group(0).strip()
    return chapters


def convert_file(input_path: str) -> str:
    """v1ファイルをv2に変換し、出力パスを返す。"""
    input_file = Path(input_path)
    if not input_file.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    content = input_file.read_text(encoding="utf-8")

    # ヘッダー抽出
    header = extract_header(content)
    chapters = extract_chapter_headings(content)

    # ページパース
    pages = parse_v1_pages(content)
    if not pages:
        print(f"Error: No pages found in {input_path}", file=sys.stderr)
        sys.exit(1)

    # v2変換
    output_lines = []

    # ヘッダーを出力
    if header:
        # タイトルを v2 に変更
        header = re.sub(
            r'#\s*.+プロンプト.*',
            f'# Genspark 漫画プロンプト v2 — {input_file.stem.replace("genspark_manga_prompts", "").strip("_")}',
            header,
            count=1,
        )
        output_lines.append(header)
        output_lines.append('')
        output_lines.append('---')
        output_lines.append('')

    # 章→ページのマッピングを推測
    current_chapter = 0
    for page in pages:
        # 章見出しの挿入
        page_num = page["page_num"]
        for ch_num, ch_heading in sorted(chapters.items()):
            # 各章の最初のページ番号を推測
            if ch_num > current_chapter:
                # この章に属するページの場合
                ch_pages = [p for p in pages if p["body"] and f"第{ch_num}章" in extract_header(content).split(f"第{ch_num}章")[0] if len(extract_header(content).split(f"第{ch_num}章")) > 1]
                if page_num == pages[0]["page_num"] or (current_chapter < ch_num):
                    pass  # 章の切り替えは元のヘッダーで管理

        output_lines.append(convert_page_to_v2(page))
        output_lines.append('')

    # 出力
    output_path = input_file.parent / input_file.name.replace(".md", "_v2.md").replace("_v2_v2", "_v2")
    output_content = '\n'.join(output_lines)
    output_path.write_text(output_content, encoding="utf-8")

    return str(output_path)


def main():
    if len(sys.argv) < 2:
        print("Usage: python convert_prompts_for_genspark.py <input_file.md>", file=sys.stderr)
        print("  Converts v1 (Gemini-compatible) manga prompts to v2 (Genspark-optimized) format.", file=sys.stderr)
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = convert_file(input_path)

    # 統計
    content = Path(output_path).read_text(encoding="utf-8")
    page_count = len(re.findall(r'=== PAGE', content))
    print(f"Converted: {input_path}")
    print(f"Output:    {output_path}")
    print(f"Pages:     {page_count}")


if __name__ == "__main__":
    main()
