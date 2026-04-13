"""
Phase 5b & 7e: 画像生成（Gemini API）
挿絵と漫画ページを生成する
"""
import csv
import os
import re
import time
from pathlib import Path
from typing import Callable


def _generate_one_image(prompt: str, output_path: Path, gemini_api_key: str) -> bool:
    """Gemini APIで1枚画像を生成して保存"""
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print("[ERROR] google-genai が未インストールです")
        return False

    client = genai.Client(api_key=gemini_api_key)
    model = "gemini-3.1-flash-image-preview"

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE", "TEXT"],
            ),
        )
    except Exception as e:
        print(f"[ERROR] API呼び出し失敗: {e}")
        return False

    image_data = None
    for candidate in response.candidates:
        for part in candidate.content.parts:
            if part.inline_data and part.inline_data.mime_type.startswith("image/"):
                image_data = part.inline_data.data
                break
        if image_data:
            break

    if not image_data:
        print(f"[ERROR] 画像データなし: {output_path.name}")
        return False

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(image_data)
    print(f"[OK] {output_path.name} ({output_path.stat().st_size // 1024}KB)")
    return True


def generate_all_illustrations(
    image_prompts: str,
    gemini_api_key: str,
    out_dir: Path,
    progress_cb: Callable[[int, int], None] | None = None,
):
    """image_prompts.md を解析して挿絵を全枚生成"""
    images_dir = out_dir / "images"
    images_dir.mkdir(exist_ok=True)

    # === IMAGE N === セクションを解析
    sections = re.split(r"={3}\s*IMAGE\s+\d+\s*={3}", image_prompts)
    entries = []
    for section in sections[1:]:  # 最初は空
        filename_match = re.search(r"Output filename:\s*(.+\.png)", section)
        if filename_match:
            filename = filename_match.group(1).strip()
            prompt_body = re.sub(r"Output filename:.+\n", "", section).strip()
            entries.append({"filename": filename, "prompt": prompt_body})

    total = len(entries)
    for i, entry in enumerate(entries, 1):
        out_path = images_dir / entry["filename"]
        if out_path.exists():
            print(f"[SKIP] {entry['filename']} （既存）")
        else:
            _generate_one_image(entry["prompt"], out_path, gemini_api_key)
            time.sleep(2)  # レート制限対策

        if progress_cb:
            progress_cb(i, total)

    # manuscript_raw.md の画像タグを実パスに置換して manuscript.md を生成
    raw_path = out_dir / "manuscript_raw.md"
    if raw_path.exists():
        text = raw_path.read_text(encoding="utf-8")
        # HEADER_IMAGE タグ → 画像参照
        counter = [0]

        def replace_tag(m):
            counter[0] += 1
            tag_content = m.group(0)
            fn_match = re.search(r"Output filename:\s*(\S+\.png)", tag_content)
            # image_prompts から対応ファイル名を探せないのでインデックスで代替
            if counter[0] - 1 < len(entries):
                fn = entries[counter[0] - 1]["filename"]
                return f"![図解](images/{fn}){{ width=100% }}"
            return m.group(0)

        # タグをMarkdown画像参照に置換（簡易版）
        manuscript = re.sub(
            r"<!--\s*\[(HEADER_IMAGE|INLINE_IMAGE):[^\]]+\]\s*-->",
            lambda m, c={"n": 0}: (
                c.__setitem__("n", c["n"] + 1) or
                f"![図解](images/{entries[c['n']-1]['filename']}){{ width=100% }}"
                if c["n"] < len(entries) else m.group(0)
            ),
            text,
        )
        (out_dir / "manuscript.md").write_text(manuscript, encoding="utf-8")


def generate_all_manga_pages(
    csv_path: Path,
    gemini_api_key: str,
    out_dir: Path,
    progress_cb: Callable[[int, int], None] | None = None,
):
    """manga_pages.csv を読み取って漫画ページを全枚生成"""
    panels_dir = out_dir / "panels"
    panels_dir.mkdir(exist_ok=True)

    rows = []
    with open(csv_path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                continue  # ヘッダースキップ
            if len(row) >= 3:
                rows.append({"page": row[0], "template": row[1], "prompt": row[2]})

    total = len(rows)
    for i, row in enumerate(rows, 1):
        page_num = row["page"].zfill(2)
        out_path = panels_dir / f"page_{page_num}.png"

        if out_path.exists():
            print(f"[SKIP] page_{page_num}.png （既存）")
        else:
            _generate_one_image(row["prompt"], out_path, gemini_api_key)
            time.sleep(2)

        if progress_cb:
            progress_cb(i, total)
