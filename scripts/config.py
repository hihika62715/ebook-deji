"""
電子書籍+漫画 完全自動生成システム - 設定ファイル

パス・タイムアウト・バッチサイズ等の共通設定。
"""

import os
from pathlib import Path

# === パス設定 ===
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "output"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"

# ダウンロードフォルダ（Windows / Mac 自動判定）
if os.name == "nt":
    DOWNLOADS_DIR = Path(os.environ.get("USERPROFILE", "")) / "Downloads"
else:
    DOWNLOADS_DIR = Path.home() / "Downloads"

# === 画像サイズ ===
ILLUSTRATION_SIZE = (1200, 800)   # 挿絵: 横長 3:2
MANGA_SIZE = (896, 1200)          # 漫画: 縦長 3:4
CHARACTER_SHEET_SIZE = (896, 1200) # キャラシート: 縦長 3:4

# === バッチ設定 ===
ILLUSTRATION_BATCH_SIZE = 8   # 挿絵: 1バッチあたりの枚数
MANGA_BATCH_SIZE = 10         # 漫画: 1バッチあたりのページ数

# === 待機時間（秒） ===
# 送信直後チェックまでの待機
POST_SEND_WAIT = 15

# 本待機（確認ボタン対応後）
BATCH_WAIT = {
    6: 75,
    8: 105,
    10: 135,
}

# 追加待機（未完了時）
EXTRA_WAIT = 30
MAX_EXTRA_RETRIES = 3

# ダウンロード間の待機
DOWNLOAD_INTERVAL = 0.3

# 画像添付間の待機
UPLOAD_INTERVAL = 2

# === 原稿設定 ===
TARGET_WORD_COUNT = 25000
CHAPTER_COUNT = 5
WORDS_PER_CHAPTER = (4000, 5000)
INTRO_OUTRO_WORDS = (1200, 1500)

# === Gensparkセレクタ ===
SELECTORS = {
    "textarea": "textarea",
    "send_button": ".enter-icon-wrapper",
    "add_entry_button": ".add-entry-btn",
    "local_file_text": "ローカルファイルを参照",
}

# === 確認ボタンテキスト ===
CONFIRM_TEXTS = [
    "生成開始",
    "OK、生成して",
    "はい、生成して",
    "生成してください",
    "はい",
    "開始",
]


def get_output_dir(slug: str) -> Path:
    """テーマslugに対応する出力ディレクトリを返す。存在しなければ作成する。"""
    d = OUTPUT_DIR / slug
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_batch_wait(batch_size: int) -> int:
    """バッチサイズに応じた本待機時間を返す。"""
    if batch_size <= 6:
        return BATCH_WAIT[6]
    elif batch_size <= 8:
        return BATCH_WAIT[8]
    else:
        return BATCH_WAIT[10]
