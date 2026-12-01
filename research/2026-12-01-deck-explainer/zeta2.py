"""ゼータ関数の歩み（動画版の資料）。図は zfig.py の最後の形（figs/fig_<場面>.png）を貼る。
使い方: zeta2.py <出力.pptx> <図の置き場>"""
import sys, os, json
from lib import *

out, figs = sys.argv[1], sys.argv[2]
PXI = 1920 / 13.333
FIGBOX = (86 / PXI, 252 / PXI, 1742 / PXI, 684 / PXI)    # 動画で図を重ねる場所と同じ（画素で決めて、インチに直す）
ONE = (Inches(0.6), Inches(6.6), Inches(12.1), Inches(0.5))

# (場面, 小見出し, 見出し, 下の一言)
PAGES = [
    ("2", "あらすじ", "4 つの段階で進む", "最初から素数の道具として作られたわけではない。"),
    ("3", "1650〜1735", "始まりは足し算：平方数の逆数の和", "1650 年にメンゴリが問い、バーゼルの数学者たちも値を出せなかった（後の名前で「バーゼル問題」）。"),
    ("3b", "1735", r"答えは $\pi^2/6$", "1 万項でも小数第 4 位がそろわない。オイラーが答えを出した（論文の印刷は 1740 年）。"),
    ("4", "1737", "オイラー積：自然数の和 ＝ 素数の掛け算", r"図は $s=2$ の場合。$s>1$ なら同じ形が成り立つ（1737年に書いた論文、印刷は1744年）。"),
    ("4b", "1737", "素数の逆数の和は、限りなく大きくなる", r"100万までの素数で約2.887。増え方は $\log\log x$ 程度で、とても遅い。"),
    ("5", "1792〜1798", "素数はどのくらいの割合で出てくるか", "先へ進むほど、素数はまばらになる。"),
    ("5b", "素数定理の形", r"$x$ までの素数の数 $\approx x/\log x$", r"長い目で見ると比が1に向かう（1896年に証明）。対数積分 $\mathrm{li}(x)$ の方がずっと近い。"),
    ("6", "1837", "ディリクレ：等差数列の中の素数", "4 で割って 1 余る素数も 3 余る素数も無限にある。競争の先頭は何度も入れ替わる。"),
    ("6b", "1848〜1852", "チェビシェフ：素数の数を幅で挟む", r"十分大きい $x$ で、比を定数の幅に挟んだ。素数定理まで、あと一歩。"),
    ("7", "1859", "リーマンが複素数に広げた", r"元の和は実部 $>1$ でだけ意味を持つ。別の式で、$s=1$ を除く平面全体へ続きを定めた（解析接続）。"),
    ("8", "1859", "脇道の一文：リーマン予想の誕生", r"今の言い方：非自明な零点は、すべて実部 $1/2$ の線の上にある（これが予想）。"),
    ("9", "明示公式", "零点が素数の階段を描く", r"零点が全部 $1/2$ の線の上なら、平均からのずれはほぼ $\sqrt{x}$ の程度に収まる。"),
    ("10", "1896〜1914", "その後の 167 年（1）", "素数定理は、リーマン予想が無くても証明できた。"),
    ("10b", "1903〜2021", "その後の 167 年（2）：計算で確かめた零点", "2021 年の数は、高さ 3 兆までの厳密な検証を個数に直したもの。"),
    ("11", "2026 年 12 月 1 日の時点", "形式証明は出た。確立はまだ", "解決が確立したとは、まだ言えない。"),
]

p = new_deck()
pages = []

# 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), GOLD)
text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(1.2), "ゼータ関数の歩み", size=54, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8), "足し算の遊びから、素数の秘密を握る関数へ（1650〜2026）", size=24, color=PALE)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5), "2026-12-01　動画版（Codex による事実確認と図の確認を反映）", size=14, color=LIGHT)
pages.append("1")

for i, (key, kicker, title, one) in enumerate(PAGES):
    s = blank(p)
    header(s, title, kicker, len(pages) + 1)
    x, y, w, h = FIGBOX
    s.shapes.add_picture(os.path.join(figs, f"fig_{key}.png"), Inches(x), Inches(y), Inches(w), Inches(h))
    text(s, *ONE, one, size=18, color=NAVY, bold=True)
    pages.append(key)

# まとめ
s = blank(p)
header(s, "まとめ", None, len(pages) + 1)
B = lambda t, **k: {"p": t, "bullet": True, **k}
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(4.2), [
    B("始まりは、平方数の逆数の和という「当てっこ」だった。"),
    B("オイラー積で、自然数の和と素数の掛け算が 1 本の式になった。ディリクレとチェビシェフが、素数を数える道具にした。", gap=14),
    B("リーマンが複素数に広げ、零点が素数の乱れを描くことを示した。予想は、その論文の脇道の一文だった。", gap=14),
    B("167 年後の今、その一文に、人と機械が挑んでいる。", gap=14)], size=22)
pages.append("12")

# 出典
s = blank(p)
header(s, "出典", None, len(pages) + 1)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5), [
    B("Euler Archive（E41、E72）、MAA Convergence（オイラーの和、ガウスとルジャンドルの一次資料）"),
    B("Historia Mathematica のバーゼル問題の歴史研究、メンゴリ『Novae quadraturae arithmeticae』(1650)"),
    B("Encyclopedia of Mathematics「Dirichlet L-function」、MacTutor「Chebyshev」、Rubinstein–Sarnak「Chebyshev's bias」"),
    B("Riemann (1859) 原文（Wikisource）と英訳、Clay「Riemann's 1859 Manuscript」「Millennium Problems」の規則"),
    B("NIST DLMF 第 25 章、明示公式の解説（J. Baez）"),
    B("零点の検証：Gram (1903)、Turing (1953)、Gourdon (2004)、Platt–Trudgian (2021, Bull. LMS)"),
    B("Wikipedia「Alpöge's proof of the Riemann hypothesis」、AP の報道（2026-11）"),
    {"p": r"数値（部分和、$\pi(x)$、$\mathrm{li}(x)$、零点、素数の競争）は手元で計算して確かめた。事実と図の確認：Codex（OpenAI）、2026-12-01。", "gap": 12}], size=15)
pages.append("13")

p.save(out)
json.dump(pages, open(os.path.splitext(out)[0] + ".pages.json", "w"))
print(len(pages), "pages")
