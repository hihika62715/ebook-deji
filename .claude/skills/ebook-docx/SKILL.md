---
name: ebook-docx
description: 電子書籍の最終DOCX生成スキル。原稿・挿絵・漫画を統合してfinal_book.docxを生成する。A5・Meiryo・赤太字・句点改行・漫画最大幅・空白ページなし。（2026-04-10更新）
allowed-tools: Read, Write, Edit, Bash, Glob
---

# ebook-docx: 最終DOCX統合スキル

`manuscript.md` + `images/` + `panels/` を統合して `final_book.docx` を生成する。
Pandocは使用しない。python-docxで直接生成。

## 入力

- `output/{slug}/manuscript.md`（挿絵リンク付きMarkdown）
- `output/{slug}/images/*.png`（挿絵画像）
- `output/{slug}/panels/page_XX.png`（漫画ページ画像）

## 出力

- `output/{slug}/final_book.docx` — 完成した電子書籍（原稿+挿絵+漫画）

## 手順

### Step 1: 依存ツール確認

```bash
python -c "import docx; print('python-docx OK')" 2>/dev/null || pip install python-docx
```

### Step 2: build_final.py を生成して実行

以下のスクリプトを `output/{slug}/build_final.py` として保存し、実行する。
`slug` と `chapter_manga_pages` を実際のプロジェクトに合わせて更新すること。

```bash
python "output/{slug}/build_final.py"
```

---

## 確定仕様（★変更禁止）

| 項目 | 値 |
|------|-----|
| ページサイズ | A5（14.8×21.0cm） |
| 本文余白 | 2.0cm（全方向） |
| 漫画余白 | 0.5cm（全方向・sectPr切替） |
| フォント | Meiryo 10.5pt |
| **太字** | `**...**` → 赤太字 RGBColor(0xCC,0x22,0x00) |
| 数値+単位 | 自動赤太字（例: 70%、800円、3日） |
| 句点改行 | 2文以上の段落を「。」で分割 |
| 漫画幅 | ~5.15inch（高さ安全マージン2.5cm込み） |
| 漫画配置 | 各章末・空白ページなし |
| 挿絵幅 | 4.252inch（本文余白2cm時の印刷幅） |

### 太字括弧ルール（原稿執筆時に必ず守る）

```
❌ **「Claude Code」** → アスタリスクがそのまま残る
✅ **Claude Code** → 正しく赤太字になる
```

`**...**` の内側に `「」『』（）【】` を入れない。

---

## build_final.py 全文

```python
#!/usr/bin/env python3
"""
Phase 8: 最終DOCX統合
・漫画: セクション切替で余白0.5cm→最大サイズ
・テキスト: **太字**→赤太字、数値自動赤太字、句点改行
"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

project_root = Path("c:/Users/Tatsu/Desktop/ツール開発/電子書籍マンカ自動化-デジイナ式")
slug = "{slug}"  # ← 実際のslugに置き換える
base_dir = project_root / "output" / slug
md_path = base_dir / "manuscript.md"
panels_dir = base_dir / "panels"
out_path = base_dir / "final_book.docx"

# 章ごとの漫画ページ割り当て（manga_pages.csvのページ数に合わせて更新）
chapter_manga_pages = {
    1: [1, 2, 3, 4],
    2: [5, 6, 7, 8],
    3: [9, 10, 11, 12],
    4: [13, 14, 15, 16],
    5: [17, 18, 19, 20],
}

NORMAL_MARGIN_CM = 2.0
MANGA_MARGIN_CM  = 0.5
TWIPS_PER_CM     = 566.929

# 漫画幅計算（高さ安全マージン2.5cm確保）
_print_w = (14.8 - MANGA_MARGIN_CM * 2) / 2.54          # 5.433inch（幅上限）
_print_h = (21.0 - MANGA_MARGIN_CM * 2 - 2.5) / 2.54   # 6.89inch（高さ上限・安全マージン込み）
_ratio   = 896 / 1200                                    # 漫画アスペクト比（幅/高さ）
if _print_w / _ratio <= _print_h:
    MANGA_IMG_WIDTH = _print_w
else:
    MANGA_IMG_WIDTH = _print_h * _ratio  # ~5.15inch
print(f"[INFO] 漫画幅: {MANGA_IMG_WIDTH:.3f}inch ({MANGA_IMG_WIDTH*2.54:.1f}cm)")

CONTENT_IMG_WIDTH = (14.8 - NORMAL_MARGIN_CM * 2) / 2.54  # 4.252inch

RED_BOLD       = RGBColor(0xCC, 0x22, 0x00)
NUMBER_PATTERN = re.compile(
    r'\d+(?:[,，]\d+)*(?:\.\d+)?[%％円万千倍冊日件本時間分個人]+'
    r'|\d+(?:[,，]\d+)+'
)

# ----------------------------------------------------------------
# ドキュメント初期化
# ----------------------------------------------------------------
content = md_path.read_text(encoding="utf-8")
lines   = content.split("\n")

doc = Document()
sec = doc.sections[0]
sec.page_width    = Cm(14.8)
sec.page_height   = Cm(21.0)
sec.left_margin   = sec.right_margin  = Cm(NORMAL_MARGIN_CM)
sec.top_margin    = sec.bottom_margin = Cm(NORMAL_MARGIN_CM)

doc.styles['Normal'].font.name = 'Meiryo'
doc.styles['Normal'].font.size = Pt(10.5)

img_pattern = re.compile(r'!\[([^\]]*)\]\(images/([^)]+)\)(\{[^}]*\})?')
ch_pattern  = re.compile(r'^# 第(\d)章')


# ----------------------------------------------------------------
# セクション区切りヘルパー
# ----------------------------------------------------------------
def _make_sectPr(margin_cm):
    sectPr = OxmlElement('w:sectPr')
    pgSz = OxmlElement('w:pgSz')
    pgSz.set(qn('w:w'), str(round(14.8 * TWIPS_PER_CM)))
    pgSz.set(qn('w:h'), str(round(21.0 * TWIPS_PER_CM)))
    sectPr.append(pgSz)
    t = round(margin_cm * TWIPS_PER_CM)
    pgMar = OxmlElement('w:pgMar')
    for attr in ('w:top','w:right','w:bottom','w:left'):
        pgMar.set(qn(attr), str(t))
    pgMar.set(qn('w:header'), '0')
    pgMar.set(qn('w:footer'), '0')
    pgMar.set(qn('w:gutter'), '0')
    sectPr.append(pgMar)
    return sectPr

def attach_section_break(para, margin_cm):
    """★ 既存の段落にsectPrを付与（空白段落を追加しない → 空白ページ防止）"""
    pPr = para._element.get_or_add_pPr()
    for existing in pPr.findall(qn('w:sectPr')):
        pPr.remove(existing)
    pPr.append(_make_sectPr(margin_cm))


# ----------------------------------------------------------------
# 見出し追加
# ----------------------------------------------------------------
def add_heading(doc, text, level):
    p = doc.add_heading(text, level=level)
    if not p.runs: return p
    p.runs[0].font.name = 'Meiryo'
    colors = {1: RGBColor(0x4A,0x6C,0xF7), 2: RGBColor(0x33,0x33,0x33), 3: RGBColor(0x55,0x55,0x55)}
    sizes  = {1: Pt(16), 2: Pt(13), 3: Pt(11)}
    p.runs[0].font.color.rgb = colors.get(level, RGBColor(0,0,0))
    p.runs[0].font.size      = sizes.get(level, Pt(11))
    return p


# ----------------------------------------------------------------
# テキスト段落追加（赤太字対応）
# ----------------------------------------------------------------
def split_by_kuten(text):
    parts = [p.strip() for p in re.split(r'(?<=。)', text) if p.strip()]
    return parts if len(parts) > 1 else [text]

def add_text_paragraph(doc, text):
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
            sub_parts   = NUMBER_PATTERN.split(part)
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


# ----------------------------------------------------------------
# セクションの行を処理
# ----------------------------------------------------------------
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
                p.add_run().add_picture(str(img_path), width=Inches(CONTENT_IMG_WIDTH))
                cap = doc.add_paragraph(img_m.group(1))
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if cap.runs:
                    cap.runs[0].font.size = Pt(9)
                    cap.runs[0].font.color.rgb = RGBColor(0x88,0x88,0x88)
            i += 1; continue

        if   line.startswith('# '):   add_heading(doc, line[2:].strip(), 1)
        elif line.startswith('## '):  add_heading(doc, line[3:].strip(), 2)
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


# ----------------------------------------------------------------
# 章末漫画挿入（セクション切替で余白0.5cm・最大サイズ）
# ----------------------------------------------------------------
def add_manga_section(doc, chapter_num):
    pages = chapter_manga_pages.get(chapter_num, [])
    if not pages: return

    # ① 章の最後の段落にsectPr{2cm}を付与（空白ページを追加しない）
    attach_section_break(doc.paragraphs[-1], NORMAL_MARGIN_CM)

    # ② 漫画ページを配置（ページ間は通常の改ページ）
    for i, page_num in enumerate(pages):
        if i > 0:
            doc.add_page_break()
        img_path = panels_dir / f"page_{page_num:02d}.png"
        if img_path.exists():
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after  = Pt(0)
            p.add_run().add_picture(str(img_path), width=Inches(MANGA_IMG_WIDTH))
        else:
            doc.add_paragraph(f"[漫画ページ {page_num} なし]")

    # ③ 最後の漫画段落にsectPr{0.5cm}を付与（空白ページを追加しない）
    attach_section_break(doc.paragraphs[-1], MANGA_MARGIN_CM)

    print(f"[INFO] 第{chapter_num}章末: 漫画{pages} 幅{MANGA_IMG_WIDTH:.2f}inch ({MANGA_IMG_WIDTH*2.54:.1f}cm)")


# ----------------------------------------------------------------
# セクション分割（# 第X章 を境界に）
# ----------------------------------------------------------------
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


# ----------------------------------------------------------------
# 各セクション処理
# ----------------------------------------------------------------
last_was_manga = False
for idx, (chapter_num, section_lines) in enumerate(sections):
    if idx > 0 and not last_was_manga:
        doc.add_page_break()

    process_lines(doc, section_lines)

    if chapter_num in chapter_manga_pages:
        add_manga_section(doc, chapter_num)
        last_was_manga = True
    else:
        last_was_manga = False


# ----------------------------------------------------------------
# 保存
# ----------------------------------------------------------------
doc.save(str(out_path))
size_kb = out_path.stat().st_size // 1024
print(f"\n[OK] final_book.docx ({size_kb} KB) → {out_path}")
```

---

## 完了条件

- `output/{slug}/final_book.docx` が生成された
- 各章の末尾に漫画ページが1ページ1画像で配置されている
- `**太字**` が赤太字（#CC2200）で表示されている
- 数値+単位（70%、800円など）が赤太字になっている
- 漫画ページと本文の間に空白ページがない
- ファイルサイズが 5MB 以上（画像が含まれている確認）

## トラブルシューティング

| 問題 | 対処 |
|------|------|
| 漫画の下部が切れる | `_print_h` の計算に `-2.5` が入っているか確認 |
| 漫画の前後に空白ページが入る | `attach_section_break()` を使い、空段落を追加していないか確認 |
| 太字がアスタリスクのまま残る | 原稿の `**...**` 内側に括弧が入っていないか確認 |
| 漫画ページが見つからない | `panels/page_XX.png` のファイル名と `chapter_manga_pages` の番号が一致しているか確認 |
