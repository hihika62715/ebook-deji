"""
Phase 8: 最終DOCX生成
原稿 + 挿絵 + 漫画ページ を統合して final_book.docx を出力する
"""
import subprocess
import shutil
from pathlib import Path


def build_final_docx(out_dir: Path):
    """manuscript.md → DOCX + 漫画ページを末尾に追加"""
    manuscript_md = out_dir / "manuscript.md"
    manuscript_docx = out_dir / "manuscript.docx"
    final_docx = out_dir / "final_book.docx"

    # ── Step 1: Pandoc で原稿DOCX生成 ─────────────────────────
    if not manuscript_md.exists():
        # manuscript.md がなければ manuscript_raw.md を使用
        raw = out_dir / "manuscript_raw.md"
        if raw.exists():
            shutil.copy(raw, manuscript_md)

    if manuscript_md.exists():
        try:
            subprocess.run(
                ["pandoc", str(manuscript_md), "-o", str(manuscript_docx),
                 "--from", "markdown", "--to", "docx",
                 f"--resource-path={out_dir}",
                 "--standalone", "--dpi=150"],
                check=True, capture_output=True
            )
        except FileNotFoundError:
            # Pandocがない場合は python-docx でシンプルなDOCXを生成
            _build_simple_docx(out_dir, manuscript_md, manuscript_docx)
        except subprocess.CalledProcessError as e:
            print(f"[WARN] Pandoc エラー: {e.stderr.decode()}")
            _build_simple_docx(out_dir, manuscript_md, manuscript_docx)
    else:
        _build_simple_docx(out_dir, None, manuscript_docx)

    # ── Step 2: 漫画ページを末尾に追加 ───────────────────────
    panels_dir = out_dir / "panels"
    panel_images = sorted(panels_dir.glob("page_*.png")) if panels_dir.exists() else []

    if panel_images:
        _append_manga_to_docx(manuscript_docx, panel_images, final_docx)
    else:
        shutil.copy(manuscript_docx, final_docx)

    print(f"[完了] final_book.docx → {final_docx}")


def _build_simple_docx(out_dir: Path, manuscript_md: Path | None, output_path: Path):
    """python-docx でシンプルなDOCXを生成（Pandocなしのフォールバック）"""
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor
    except ImportError:
        print("[ERROR] python-docx が未インストールです")
        output_path.write_bytes(b"")
        return

    doc = Document()
    doc.core_properties.title = "電子書籍"

    if manuscript_md and manuscript_md.exists():
        text = manuscript_md.read_text(encoding="utf-8")
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                doc.add_paragraph("")
            elif line.startswith("# "):
                doc.add_heading(line[2:], level=1)
            elif line.startswith("## "):
                doc.add_heading(line[3:], level=2)
            elif line.startswith("### "):
                doc.add_heading(line[4:], level=3)
            elif line.startswith("<!-- "):
                continue  # 画像タグはスキップ
            elif line.startswith("\\newpage"):
                doc.add_page_break()
            else:
                # 太字処理（**text** → 赤太字）
                para = doc.add_paragraph()
                _add_styled_run(para, line)
    else:
        doc.add_paragraph("原稿の生成に失敗しました。")

    doc.save(str(output_path))


def _add_styled_run(para, text: str):
    """**太字** を赤太字に変換してパラグラフに追加"""
    try:
        from docx.shared import RGBColor
        import re
        parts = re.split(r"\*\*(.+?)\*\*", text)
        for i, part in enumerate(parts):
            run = para.add_run(part)
            if i % 2 == 1:  # 奇数インデックスは太字部分
                run.bold = True
                run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)
    except Exception:
        para.add_run(text)


def _append_manga_to_docx(source_docx: Path, panel_images: list, output_path: Path):
    """既存DOCXに漫画ページを追加"""
    try:
        from docx import Document
        from docx.shared import Inches
    except ImportError:
        shutil.copy(source_docx, output_path)
        return

    doc = Document(str(source_docx))
    doc.add_page_break()
    doc.add_heading("漫画: ストーリーで読む", level=1)

    for img_path in panel_images:
        try:
            para = doc.add_paragraph()
            run = para.add_run()
            run.add_picture(str(img_path), width=Inches(5.5))
            para.alignment = 1  # CENTER
            doc.add_paragraph("")  # 空行
        except Exception as e:
            print(f"[WARN] 画像追加失敗: {img_path.name} - {e}")

    doc.save(str(output_path))
