#!/usr/bin/env python3
"""
漫画15ページをGemini APIで一括生成するスクリプト
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gemini_image_gen import load_env, generate_image

load_env()

SLUG = "gengo-ryoku"
BASE = Path(__file__).parent.parent
PANELS_DIR = BASE / "output" / SLUG / "panels"
PANELS_DIR.mkdir(parents=True, exist_ok=True)

# キャラクター定義
KOTOHA = "young Japanese woman, black short bob haircut, small round glasses, white collared shirt, navy cardigan, 25 years old, expressive eyes"
RYOU = "young Japanese man, brown short hair, gray hoodie, tall slim build, 27 years old, casual confident pose"
GEN = "small cute robot character, light blue color, large round friendly eyes, G letter mark on chest, floating slightly, soft rounded design"

COLOR = (
    "IMPORTANT: FULL COLOR manga illustration. "
    "Vibrant rich colors throughout. Colored backgrounds, colored clothing, colored hair, colored skin tones. "
    "Modern digital manga/webtoon style. Clean line art with flat color fills. "
    "All speech bubble text must be written in Japanese (日本語). "
    "Portrait orientation 896x1200px."
)

def page(panels_desc: str) -> str:
    return f"{COLOR}\n\n{panels_desc}"

PAGES = [
    # === 第1章 ===
    # P1: ことはがChatGPTに「資料をまとめて」と入力 → 困惑
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}\n\n"
        "[Panel 1 - Top full width]\n"
        "Office scene. Kotoha sits at desk, typing on laptop. Hopeful expression.\n"
        'Speech bubble text reads: "ChatGPTで資料をまとめてみよう！"\n\n'
        "[Panel 2 - Middle left]\n"
        "Close-up of laptop screen showing a long generic text output. Many words, no structure.\n"
        'Screen text reads: "資料まとめ：本文は以下の通りです..."\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha's face, confused and disappointed.\n"
        'Speech bubble text reads: "…なんか違う"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha slumping forward on desk, sweat drop, thinking.\n"
        'Thought bubble text reads: "なんで思った通りにならないんだろう…"'
    ),

    # P2: 田中が同じAIで完璧な資料を一瞬で作る → ショック
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Ryou: {RYOU}, CHARACTER Kotoha: {KOTOHA}\n\n"
        "[Panel 1 - Top left]\n"
        "Ryou typing confidently at his desk nearby.\n"
        'Speech bubble text reads: "ちょっとAIに頼むか"\n\n'
        "[Panel 2 - Top right]\n"
        "Ryou's screen showing a perfectly structured document with headers and bullet points.\n"
        'Screen text reads: "完成！"\n\n'
        "[Panel 3 - Middle full width]\n"
        "Kotoha stares at Ryou's screen with wide shocked eyes.\n"
        'Speech bubble text reads: "え…5分で!?"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Ryou shrugs casually. Kotoha looks deflated in background.\n"
        'Ryou speech bubble text reads: "プロンプトの書き方次第だよ"\n'
        'Kotoha speech bubble text reads: "プロンプト…？"'
    ),

    # P3: ゲンと出会う「違いは言語化力だよ」
    page(
        "MANGA PAGE with 5 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width]\n"
        "Evening street. Kotoha walking home looking down, sad.\n"
        'Thought bubble text reads: "理系じゃないと無理なのかな…"\n\n'
        "[Panel 2 - Middle left]\n"
        "A small blue robot Gen appears floating beside her, glowing softly.\n"
        'Gen speech bubble text reads: "悩んでるね"\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha startled, looking at Gen with wide eyes.\n"
        'Kotoha speech bubble text reads: "え！？ロボット！？"\n\n'
        "[Panel 4 - Bottom left]\n"
        "Gen smiling warmly.\n"
        'Gen speech bubble text reads: "田中くんとの差、わかる？"\n\n'
        "[Panel 5 - Bottom right]\n"
        "Gen floating, looking wise.\n"
        'Gen speech bubble text reads: "それは「言語化力」の差だよ"'
    ),

    # === 第2章 ===
    # P4: 文系スキル=プロンプト力という解説
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width]\n"
        "Park bench. Kotoha and Gen sitting together, Gen explaining.\n"
        'Gen speech bubble text reads: "文系スキルって実はプロンプト力そのものなんだ"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha confused, tilting head.\n"
        'Kotoha speech bubble text reads: "え、どういうこと？"\n\n'
        "[Panel 3 - Middle right]\n"
        "Gen shows a glowing holographic diagram: 語彙力、論理構成力、共感力 → プロンプト力\n"
        'Gen speech bubble text reads: "読む・書く・伝える力がそのまま武器になる"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha's eyes light up with realization.\n"
        'Kotoha speech bubble text reads: "それって…私がずっとやってきたことじゃん！"'
    ),

    # P5: 文系の強みに気づく
    page(
        "MANGA PAGE with 5 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width]\n"
        "Kotoha remembering: flashback panel showing her reading books, writing reports, giving presentations.\n"
        'Narration box text reads: "ことはがずっと磨いてきたもの"\n\n'
        "[Panel 2 - Middle left]\n"
        "Gen nodding enthusiastically.\n"
        'Gen speech bubble text reads: "語彙力は「正確に名づける力」"\n\n'
        "[Panel 3 - Middle right]\n"
        "Gen pointing upward.\n"
        'Gen speech bubble text reads: "論理構成はプロンプトの構造そのもの"\n\n'
        "[Panel 4 - Bottom left]\n"
        "Kotoha standing up energetically, fist raised.\n"
        'Kotoha speech bubble text reads: "私、ずっと武器を持ってたんだ！"\n\n'
        "[Panel 5 - Bottom right]\n"
        "Gen smiling warmly.\n"
        'Gen speech bubble text reads: "そう。あとは使い方を知るだけ"'
    ),

    # P6: 田中「要件定義が苦手」
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Ryou: {RYOU}\n\n"
        "[Panel 1 - Top full width]\n"
        "Next day at office. Ryou looking troubled at whiteboard with messy diagrams.\n"
        'Ryou speech bubble text reads: "うーん…要件定義うまく説明できないな"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha approaches, curious.\n"
        'Kotoha speech bubble text reads: "何に困ってるの？"\n\n'
        "[Panel 3 - Middle right]\n"
        "Ryou embarrassed, scratching head.\n"
        'Ryou speech bubble text reads: "コードは書けるけど…言葉で説明するのが苦手で"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha surprised realization. Small Gen floating near her shoulder, winking.\n"
        'Kotoha thought bubble text reads: "理系でも苦手なことがある…！"\n'
        'Gen whisper bubble text reads: "それが文系の出番だよ"'
    ),

    # === 第3章 ===
    # P7: 「なぜ？」3回トレーニング
    page(
        "MANGA PAGE with 5 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width]\n"
        "Kotoha at laptop. Gen floating beside her.\n"
        'Gen speech bubble text reads: "まず「なぜ？」を3回繰り返してみて"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha typing, thinking.\n"
        'Kotoha speech bubble text reads: "AIの回答がなんか違う…なぜ？"\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha thinking harder.\n"
        'Kotoha speech bubble text reads: "期待した視点がない…なぜ？"\n\n'
        "[Panel 4 - Bottom left]\n"
        "Kotoha's eureka moment, lightbulb effect.\n"
        'Kotoha speech bubble text reads: "読む人を指定してなかった！"\n\n'
        "[Panel 5 - Bottom right]\n"
        "Gen clapping happily.\n"
        'Gen speech bubble text reads: "それが言語化！原因が見えた！"'
    ),

    # P8: 「具体的には？」練習
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width]\n"
        "Gen showing two speech bubbles side by side on a floating screen.\n"
        'Left bubble text reads: "わかりやすくして"\n'
        'Right bubble text reads: "中学生向け・専門用語なし・箇条書き3点"\n'
        'Gen speech bubble text reads: "抽象→具体に変換するんだ"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha practicing, talking to herself.\n"
        'Kotoha speech bubble text reads: "詳しく説明して…具体的には？"\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha typing improved prompt, focused.\n"
        'Kotoha speech bubble text reads: "背景・理由・例・メリットデメリットを含めて"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha's screen shows perfect structured AI response. She pumps fist.\n"
        'Kotoha speech bubble text reads: "これだ！！"'
    ),

    # P9: PREP法でプロンプトを組み立て
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width]\n"
        "Gen shows holographic PREP pyramid: Point, Reason, Example, Point.\n"
        'Gen speech bubble text reads: "PREP法でプロンプトを組み立てよう"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha writing structured prompt step by step, tongue out concentrating.\n"
        'Kotoha speech bubble text reads: "目的→理由→条件→形式…"\n\n'
        "[Panel 3 - Middle right]\n"
        "AI chat screen showing a perfectly formatted result.\n"
        'Screen text reads: "完璧な回答が返ってきた！"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha and Gen high-fiving (robot hand touch).\n"
        'Kotoha speech bubble text reads: "言語化力ってこういうことか！"\n'
        'Gen speech bubble text reads: "STEP3クリア！"'
    ),

    # === 第4章 ===
    # P10: 6要素プロンプトで営業メール作成
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Ryou: {RYOU}\n\n"
        "[Panel 1 - Top full width]\n"
        "Kotoha at desk, confidently typing a detailed prompt. Focused.\n"
        'Narration box text reads: "役割・目的・背景・条件・形式・例示"\n\n'
        "[Panel 2 - Middle left]\n"
        "Screen shows 3 variations of a beautifully written business email.\n"
        'Screen text reads: "3パターン生成完了"\n\n'
        "[Panel 3 - Middle right]\n"
        "Ryou walking by, stops to look at Kotoha's screen with wide eyes.\n"
        'Ryou speech bubble text reads: "え…これAIが書いたの？"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha smiles confidently, arms crossed.\n"
        'Kotoha speech bubble text reads: "プロンプトの書き方次第だよ"\n'
        'Small Ryou expression: shocked speechless'
    ),

    # P11: プロンプトライブラリを作り始める
    page(
        "MANGA PAGE with 5 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top left]\n"
        "Kotoha organizing prompts in a notebook/folder on screen.\n"
        'Kotoha speech bubble text reads: "いいプロンプトはとっておこう"\n\n'
        "[Panel 2 - Top right]\n"
        "Screen showing categorized prompt library: 文章作成、分析、アイデア出し\n"
        'Screen header text reads: "ことはのプロンプトライブラリ"\n\n'
        "[Panel 3 - Middle full width]\n"
        "Gen floating, looking proud.\n"
        'Gen speech bubble text reads: "それが君だけの「言語化の型」になる"\n\n'
        "[Panel 4 - Bottom left]\n"
        "Kotoha saving prompts with satisfaction.\n"
        'Kotoha speech bubble text reads: "積み上げていくと財産になるんだ"\n\n'
        "[Panel 5 - Bottom right]\n"
        "Close up of screen showing growing library.\n"
        'Screen text reads: "文章作成 12件、分析 8件、アイデア出し 6件"'
    ),

    # P12: 上司に評価される
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}\n\n"
        "[Panel 1 - Top full width]\n"
        "Conference room. Boss (middle-aged man, suit) looking at Kotoha's presentation on screen.\n"
        'Boss speech bubble text reads: "このAI活用の仕組み、どうやったんだ？"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha standing, explaining confidently.\n"
        'Kotoha speech bubble text reads: "プロンプトの言語化を徹底的に設計しました"\n\n'
        "[Panel 3 - Middle right]\n"
        "Boss nodding approvingly, impressed.\n"
        'Boss speech bubble text reads: "なるほど、これは素晴らしい"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Kotoha walking out of meeting room, small smile. Gen floating beside her.\n"
        'Gen whisper text reads: "言語化力が評価された瞬間だね"\n'
        'Kotoha thought bubble text reads: "文系で良かった"'
    ),

    # === 第5章 ===
    # P13: 要件定義の会議で場を動かす
    page(
        "MANGA PAGE with 4 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Ryou: {RYOU}\n\n"
        "[Panel 1 - Top full width]\n"
        "Meeting room. Team members arguing over vague whiteboard diagrams. Chaos.\n"
        'Team member speech bubble text reads: "大量のデータを処理できること"\n'
        'Another member text reads: "大量って何件？"\n\n'
        "[Panel 2 - Middle left]\n"
        "Kotoha raises hand calmly.\n"
        'Kotoha speech bubble text reads: "具体的にどれくらいのデータ量ですか？"\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha at whiteboard, writing clear structured requirements.\n"
        'Whiteboard text reads: "1日あたり10万件・応答1秒以内・エラー率0.1%以下"\n\n'
        "[Panel 4 - Bottom full width]\n"
        "Team members all nodding. Ryou looking at Kotoha with respect.\n"
        'Ryou speech bubble text reads: "ことは、すごい…場が整理された"\n'
        'Kotoha speech bubble text reads: "言語化するだけで解決することもある"'
    ),

    # P14: チームから評価される
    page(
        "MANGA PAGE with 5 PANELS in comic book layout.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Ryou: {RYOU}\n\n"
        "[Panel 1 - Top full width]\n"
        "After meeting. Team members chatting happily. Energy is positive.\n"
        'Team member speech bubble text reads: "ことはさんの説明、めちゃくちゃわかりやすい！"\n\n'
        "[Panel 2 - Middle left]\n"
        "Another colleague approaching Kotoha.\n"
        'Colleague speech bubble text reads: "AIへの指示の書き方、教えてもらえる？"\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha smiling warmly, nodding.\n"
        'Kotoha speech bubble text reads: "もちろん！一緒にやろう"\n\n'
        "[Panel 4 - Bottom left]\n"
        "Ryou approaches Kotoha quietly.\n"
        'Ryou speech bubble text reads: "正直、最初は文系だからって思ってた"\n\n'
        "[Panel 5 - Bottom right]\n"
        "Ryou smiling genuinely.\n"
        'Ryou speech bubble text reads: "ごめん。言語化力、尊敬する"'
    ),

    # P15: ラストページ：あなたの言葉がAIを動かす武器になる
    page(
        "MANGA PAGE with 4 PANELS in comic book layout. Final chapter, emotional and uplifting.\n"
        f"CHARACTER Kotoha: {KOTOHA}, CHARACTER Gen (robot): {GEN}\n\n"
        "[Panel 1 - Top full width - wide establishing shot]\n"
        "Rooftop at sunset. Kotoha and Gen side by side, looking at city skyline. Beautiful orange sky.\n"
        'Narration box text reads: "言語化力を手に入れた、ことは"\n\n'
        "[Panel 2 - Middle left]\n"
        "Gen looking up at Kotoha.\n"
        'Gen speech bubble text reads: "ことは、最初と全然違うね"\n\n'
        "[Panel 3 - Middle right]\n"
        "Kotoha smiling confidently, glasses glinting.\n"
        'Kotoha speech bubble text reads: "言葉が、武器になるって気づいたから"\n\n'
        "[Panel 4 - Bottom full width - large emotional panel]\n"
        "Kotoha facing reader directly, warm smile, hand outstretched toward viewer.\n"
        'Large speech bubble text reads: "あなたの言葉が、AIを動かす武器になる"\n'
        'Small caption text reads: "― 完 ―"'
    ),
]

def main():
    print(f"漫画ページ数: {len(PAGES)}ページ")

    compiled_lines = ["# 漫画：漫画でわかる言語化力\n"]
    chapter_labels = {1:"第1章", 4:"第2章", 7:"第3章", 10:"第4章", 13:"第5章"}

    for i, prompt in enumerate(PAGES, 1):
        filename = f"page_{i:02d}.png"
        out_path = PANELS_DIR / filename

        if i in chapter_labels:
            compiled_lines.append(f"\n## {chapter_labels[i]}\n")

        if out_path.exists():
            print(f"[{i:02d}/{len(PAGES)}] スキップ（既存）: {filename}")
            compiled_lines.append(f"![Page {i}](panels/{filename})\n")
            continue

        print(f"\n[{i:02d}/{len(PAGES)}] {filename}")
        success = generate_image(prompt, str(out_path), 896, 1200)

        if success:
            compiled_lines.append(f"![Page {i}](panels/{filename})\n")
        else:
            print(f"  → 失敗、スキップ")
            compiled_lines.append(f"<!-- 生成失敗: {filename} -->\n")

        if i < len(PAGES):
            time.sleep(2)

    # manga_compiled.md を保存
    out_md = BASE / "output" / SLUG / "manga_compiled.md"
    out_md.write_text("\n".join(compiled_lines), encoding="utf-8")
    print(f"\nmanga_compiled.md 生成完了: {out_md}")
    print(f"完了: {len(PAGES)}ページ処理")

if __name__ == "__main__":
    main()
