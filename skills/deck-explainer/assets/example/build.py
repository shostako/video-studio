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
mark_title(text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(1.2), r"円の面積はなぜ $\pi r^2$ か", size=54, color=WHITE,
                bold=True))                                 # 表紙は header() を使わないので、タイトルに印を付ける
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8), "扇形に切って、並べ替える", size=24, color=PALE)
pages.append("1")

# 2. 本文。数式は $...$（LaTeX と同じ書き方）。r"..." で書く（"\frac" の \f が化けるのを防ぐ）
s = blank(p)
header(s, r"答えは $S=\pi r^2$", "結論", 2)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(3.0), [
    B(r"半径 $r$ の円を扇形に 16 等分し、互い違いに並べる。"),
    B(r"分ける数を増やすほど、横が円周の半分の $\pi r$、縦が $r$ の長方形に近づく。", gap=12),
    B(r"並べ替えても面積は変わらないので、$S=\pi r \times r$。", gap=12)], size=24)
text(s, Inches(0.6), Inches(5.6), Inches(12.1), Inches(0.9), "数字と日本語の間の空白（「16 等分」）は、部品が取る。", size=18, color=GRAY)
pages.append("2")

# 3. 表。数式のあるセルは、組んだ画像をセルの位置に重ねる
s = blank(p)
header(s, "分ける数を増やすと、でこぼこが消える", "確かめ", 3)
table(s, Inches(0.6), Inches(1.9), Inches(12.1), [
    ["分ける数", "並べた形", r"でこぼこの高さ（$r=1$）"],
    ["4", "でこぼこが大きい", r"$\approx 0.29$"],
    ["16", "長方形に近い", r"$\approx 0.019$"],
    ["増やし続ける", "長方形に近づく", r"$\to 0$"],
], colw=[3.0, 5.0, 4.1], rowh=0.75, size=20)
pages.append("3")

# 4. 出典
s = blank(p)
header(s, "出典", None, 4)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(2), [
    B("並べ替え: 文部科学省「小学校6年生算数・指導資料集」の円の面積の時間（教科書 p.108）。"),
    B(r"でこぼこの高さ: 扇形 1 つの弧のふくらみ $1-\cos(\pi/n)$ を、$n=4$、$16$ で計算した。", gap=10)], size=18)
pages.append("4")

p.save(out)
json.dump(pages, open(os.path.join(os.path.dirname(os.path.abspath(out)), "pages.json"), "w"))
print(len(pages), "pages →", out)
