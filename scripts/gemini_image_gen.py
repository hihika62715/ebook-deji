#!/usr/bin/env python3
"""
Gemini API 画像生成スクリプト（google-genai SDK版）
.envからAPIキーとモデルを読み込み、プロンプトから画像を生成する。

使用方法:
    python scripts/gemini_image_gen.py --prompt "プロンプト" --output output/image.png
    python scripts/gemini_image_gen.py --prompt "プロンプト" --output output/image.png --width 896 --height 1200
"""

import argparse
import os
import sys
import base64
from pathlib import Path


def load_env(env_path=None):
    if env_path is None:
        env_path = Path(__file__).parent.parent / ".env"
    if not env_path.exists():
        return
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())

load_env()


def install_sdk():
    import subprocess
    print("google-genai をインストール中...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "google-genai", "-q"])


def generate_image(prompt: str, output_path: str, width: int = 1200, height: int = 800) -> bool:
    api_key = os.environ.get("GEMINI_API_KEY", "")
    model_name = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image-preview")

    if not api_key or api_key == "your_api_key_here":
        print("ERROR: GEMINI_API_KEY が .env に設定されていません", file=sys.stderr)
        return False

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        install_sdk()
        from google import genai
        from google.genai import types

    client = genai.Client(api_key=api_key)

    size_hint = f" Image dimensions: {width}x{height} pixels."
    full_prompt = prompt + size_hint

    print(f"モデル: {model_name}")
    print(f"出力先: {output_path}")
    print(f"サイズ: {width}x{height}")
    print(f"プロンプト長: {len(full_prompt)}文字")

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=full_prompt,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            )
        )
    except Exception as e:
        print(f"ERROR: API呼び出し失敗: {e}", file=sys.stderr)
        return False

    # レスポンスから画像データを取得
    image_data = None
    if response.candidates:
        candidate = response.candidates[0]
        print(f"finish_reason: {candidate.finish_reason}", file=sys.stderr)
        if candidate.content is not None and candidate.content.parts:
            for part in candidate.content.parts:
                if hasattr(part, "inline_data") and part.inline_data is not None:
                    image_data = part.inline_data.data
                    break
        else:
            print(f"content: {candidate.content}", file=sys.stderr)
    else:
        print(f"full response: {response}", file=sys.stderr)

    if image_data is None:
        print("ERROR: レスポンスに画像データが含まれていません", file=sys.stderr)
        return False

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # base64の場合はデコード
    if isinstance(image_data, str):
        image_bytes = base64.b64decode(image_data)
    else:
        image_bytes = image_data

    with open(out_path, "wb") as f:
        f.write(image_bytes)

    print(f"OK: {out_path} ({len(image_bytes):,} bytes)")
    return True


def main():
    parser = argparse.ArgumentParser(description="Gemini APIで画像生成")
    parser.add_argument("--prompt", required=True, help="画像生成プロンプト")
    parser.add_argument("--output", required=True, help="出力ファイルパス (.png)")
    parser.add_argument("--width", type=int, default=1200, help="画像幅 (デフォルト: 1200)")
    parser.add_argument("--height", type=int, default=800, help="画像高さ (デフォルト: 800)")
    args = parser.parse_args()

    success = generate_image(args.prompt, args.output, args.width, args.height)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
