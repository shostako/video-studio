"""見本の資料（4 ページ）。deckkit の使い方と、数式・表・箇条書きの書き方の見本。
使い方: build.py <出力.pptx>   （pages.json も同じ所に書く）"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "scripts"))
from deckkit import *  # noqa: E402,F403

out = sys.argv[1] if len(sys.argv) > 1 else "example.pptx"
p = new_deck()
pages = []
B = lambda t, **k: {"p": t, "bullet": True, **k}          # 箇条書きの段落

# 1. 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), GOLD)
text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(1.2), r"円の面積はなぜ $\pi r^2$ か", size=54, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8), "切って並べ替える 3 つの段階", size=24, color=PALE)
pages.append("1")

# 2. 本文。数式は $...$（LaTeX と同じ書き方）。r"..." で書く（"\frac" の \f が化けるのを防ぐ）
s = blank(p)
header(s, r"答えは $S=\pi r^2$", "結論", 2)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(3.0), [
    B(r"半径 $r$ の円を、扇形に 16 等分する。"),
    B(r"互い違いに並べると、横が $\pi r$、縦が $r$ の長方形に近づく。", gap=12),
    B(r"分ける数を増やすほど、面積は $\pi r \times r$ に近づく。", gap=12)], size=24)
text(s, Inches(0.6), Inches(5.6), Inches(12.1), Inches(0.9), "数字と日本語の間の空白（「16 等分」）は、部品が取る。", size=18, color=GRAY)
pages.append("2")

# 3. 表。数式のあるセルは、組んだ画像をセルの位置に重ねる
s = blank(p)
header(s, "分ける数と、長方形からのずれ", "確かめ", 3)
table(s, Inches(0.6), Inches(1.9), Inches(12.1), [
    ["分ける数", "並べた形", r"面積（$r=1$）"],
    ["4", "でこぼこが大きい", r"$\approx 2.83$"],
    ["16", "長方形に近い", r"$\approx 3.06$"],
    ["∞", "長方形", r"$\pi \approx 3.14$"],
], colw=[3.0, 5.0, 4.1], rowh=0.75, size=20)
pages.append("3")

# 4. 出典
s = blank(p)
header(s, "出典", None, 4)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(2), [B("見本の資料（合成）。数値は手元で計算した。")], size=18)
pages.append("4")

p.save(out)
json.dump(pages, open(os.path.join(os.path.dirname(os.path.abspath(out)), "pages.json"), "w"))
print(len(pages), "pages →", out)
