import sys, os
from lib import *

FC = os.environ.get("FC_DIR", "fc")
C1, C2, C3, C4 = RGBColor(0xE2, 0x57, 0x2E), RGBColor(0x2D, 0x7F, 0xAE), RGBColor(0xF1, 0xBF, 0x35), RGBColor(0x3F, 0x9A, 0x6B)
p = new_deck()
B = lambda t, lv=0, **k: {"p": t, "bullet": True, "level": lv, **k}


def pic(s, path, x, y, w=None, h=None):
    if os.path.exists(path):
        return s.shapes.add_picture(path, x, y, w, h)
    rect(s, x, y, w or Inches(4), h or Inches(3), PALE)


def quote(s, y, h, en, ja, who, es=19):
    rect(s, Inches(0.6), y, Inches(12.1), h, NAVY)
    text(s, Inches(1.0), y + Inches(0.1), Inches(11.3), h - Inches(0.2), [
        [(en, {"color": WHITE, "bold": True, "size": es})],
        {"p": [(ja, {"color": LIGHT, "size": 16})], "gap": 6},
        *([{"p": [(who, {"color": LIGHT, "size": 12})], "gap": 4}] if who else [])], anchor=MSO_ANCHOR.MIDDLE)


# 1 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), LIGHT)
text(s, Inches(0.9), Inches(2.6), Inches(8.5), Inches(1.0), "「美しくない証明」の 50 年", size=42, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.7), Inches(8.5), Inches(0.8), "四色定理から、AI が解いたリーマン予想まで", size=24, color=LIGHT)
for i, c in enumerate([C1, C2, C3, C4]):
    rect(s, Inches(9.6 + (i % 2) * 1.35), Inches(2.4 + (i // 2) * 1.35), Inches(1.25), Inches(1.25), c)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5),
     "2026-11-30　Codex による事実確認を反映", size=14, color=LIGHT)

# 2 四色問題とは
s = blank(p)
header(s, "四色問題とは", "はじまり", 2)
pic(s, f"{FC}/map_static.png", Inches(6.9), Inches(1.85), Inches(5.8), Inches(3.26))
text(s, Inches(0.6), Inches(1.85), Inches(6.0), Inches(4.8), [
    "平面の地図を、隣り合う区画が同じ色にならないように塗る。",
    {"p": [("どんな地図でも、", {}), ("4 色あれば足りる", {"bold": True, "color": NAVY}), ("か。", {})], "gap": 8},
    {"p": "点で接するだけなら「隣り合う」に数えない。", "gap": 8},
    {"p": "1852 年、フランシス・ガスリーが気づいた。弟から師のド・モルガンに伝わり、ド・モルガンがハミルトンに書いた手紙が最初期の記録。", "gap": 14}],
    size=18)
text(s, Inches(6.9), Inches(5.2), Inches(5.8), Inches(0.5), "右：プログラムで作った架空の地図を、4 色で塗り分けた例", size=12, color=GRAY)

# 3 ケンプとヒーウッド
s = blank(p)
header(s, "読める短い証明でも、間違う", "1879〜1890", 3)
card(s, Inches(0.6), Inches(1.85), Inches(5.95), Inches(3.4), "1879 年　ケンプの「証明」", [
    "アルフレッド・ケンプが、四色定理の証明を発表した。",
    {"p": "人間が読める、短い証明だった。", "gap": 8}], size=17)
card(s, Inches(6.75), Inches(1.85), Inches(5.95), Inches(3.4), "1890 年　ヒーウッドの指摘", [
    "パーシー・ヒーウッドが、その証明の誤りを見つけた。",
    {"p": "同じ論文で、「5 色なら必ず足りる」ことは証明した。", "gap": 8}], accent=DGRAY, size=17)
rect(s, Inches(0.6), Inches(5.5), Inches(12.1), Inches(1.2), PALE)
text(s, Inches(0.9), Inches(5.5), Inches(11.6), Inches(1.2),
     [[("誤りは 11 年見逃された。", {"bold": True, "color": NAVY}), ("「読みやすい」ことと「正しい」ことは、別の話だ。", {})]],
     size=19, anchor=MSO_ANCHOR.MIDDLE)

# 4 1976 年の証明の作り
s = blank(p)
header(s, "1976 年：計算機を使った初めての大きな証明", "証明の作り", 4)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(0.8),
     "イリノイ大学のケネス・アッペルとヴォルフガング・ハーケンが証明した（論文は 1977 年。後半にはジョン・コッホも参加）。",
     size=17)
for i, (t, b) in enumerate([
        ("段 1　避けられない集合", "どんな地図にも、必ずどれかが含まれる「形の一覧」を作る。"),
        ("段 2　可約", "一覧のどの形も、「4 色で塗れない最小の地図」には現れないことを示す。"),
        ("結論", "両方が言えれば、4 色で塗れない地図は存在しない。")]):
    x = Inches(0.6 + i * 4.1)
    rect(s, x, Inches(2.75), Inches(3.9), Inches(2.6), WHITE, line=LINE)
    rect(s, x, Inches(2.75), Inches(3.9), Inches(0.6), NAVY if i < 2 else DGRAY)
    text(s, x + Inches(0.2), Inches(2.75), Inches(3.5), Inches(0.6), t, size=17, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.2), Inches(3.5), Inches(3.5), Inches(1.8), b, size=16)
text(s, Inches(0.6), Inches(5.6), Inches(12.1), Inches(1.1), [
    B("一覧の形は、最初の版で 1,936 個、1977 年の論文で 1,482 個。"),
    B("その一つ一つの可約性を、計算機で確かめた。", gap=4)], size=16)

# 5 計算機の役割
s = blank(p)
header(s, "計算機は、確認だけでなく発見にも入っていた", "計算機の役割", 5)
pic(s, f"{FC}/img/computer_B_printout.png", Inches(7.3), Inches(1.85), Inches(5.4), Inches(3.04))
text(s, Inches(0.6), Inches(1.85), Inches(6.4), Inches(3.4), [
    B([("IBM 360/370 系を含む 3 台の計算機で、合計", {}), ("約 1,200 時間", {"bold": True, "color": NAVY}), ("。", {})]),
    B("形の探索や、放電と呼ばれる手続きの調整にも使った。", gap=8),
    B("ハーケンの回想では、最終的な放電の手続きは、最初の案から約 500 か所変わった。", gap=8),
    B("骨組みを設計したのは人間。計算機は発見の過程にも入っていた。", gap=8)], size=17)
text(s, Inches(0.6), Inches(5.45), Inches(6.4), Inches(1.2), [
    "イリノイ大学の数学科は、郵便料金計器の印影に「Four Colors Suffice（4 色で足りる）」と入れて、長く使った。"], size=13, color=GRAY)
pic(s, f"{FC}/img/ibm370_laval_mono.jpg", Inches(7.3), Inches(5.08), None, Inches(1.6))
text(s, Inches(9.9), Inches(5.0), Inches(2.85), Inches(1.75), [
    "上：計算機が出した形の一覧の模式図。",
    {"p": "左：同じ時代の IBM 370 の操作卓（1972 年、ラヴァル大学）。証明に使った機械そのものではない。", "gap": 4},
    {"p": "写真 Yves Tessier／Université Laval, CC BY-SA 4.0", "gap": 4, "size": 10}], size=11, color=GRAY)

# 6 美しくないと言われた理由
s = blank(p)
header(s, "なぜ「美しくない」と言われたか", "批判", 6)
pic(s, f"{FC}/img/phonebook_C_balance.png", Inches(7.3), Inches(1.85), Inches(5.4), Inches(3.04))
text(s, Inches(0.6), Inches(1.85), Inches(6.4), Inches(3.4), [
    [("理由 1　人間が全部を通して確かめられない", {"bold": True, "color": NAVY})],
    {"p": "哲学者ティモツコ（1979 年）：受け入れることは、計算機の計算を実験のように信頼することで、「証明」の意味を変える。", "gap": 4},
    {"p": [("理由 2　「なぜ 4 色で足りるか」が一言で言えない", {"bold": True, "color": NAVY})], "gap": 14},
    {"p": "大枠は分かる。でも、なぜ大量の形の一覧で 4 色が保証されるのかを、1 つの短い原理として見通しにくい。", "gap": 4}],
    size=16)
rect(s, Inches(0.6), Inches(5.45), Inches(12.1), Inches(1.25), PALE)
text(s, Inches(0.9), Inches(5.45), Inches(11.6), Inches(1.25), [
    [("「良い数学の証明は詩のようであるべきだ。これは電話帳だ。」", {"bold": True, "color": NAVY, "size": 19})],
    [("広く流布している評。ただし、誰が最初に言ったか、一次資料は確認できない。", {"color": GRAY, "size": 13})]],
    anchor=MSO_ANCHOR.MIDDLE)

# 7 数学者と美しさ
s = blank(p)
header(s, "数学者と「美しさ」", "背景", 7)
quote(s, Inches(1.85), Inches(1.75), "“Beauty is the first test: there is no permanent place in the world for ugly mathematics.”",
      "「美しさこそ第一の試金石である。醜い数学には、この世界に恒久的な居場所はない。」", "G. H. ハーディ『ある数学者の弁明』（1940 年）")
card(s, Inches(0.6), Inches(3.9), Inches(12.1), Inches(2.8), "エルデシュの「The Book」", [
    "エルデシュは、神は最も美しい証明を集めた「本（The Book）」を持っている、と好んで語った。",
    {"p": "1976 年の四色定理の証明は、その本に載る種類の証明ではない。多くの人がそう感じた。", "gap": 10}], size=17)

# 8 その後の 50 年
s = blank(p)
header(s, "その後の 50 年：まだ計算機なしの証明は無い", "年表", 8)
table(s, Inches(0.6), Inches(1.75), Inches(12.1), [
    ["年", "出来事"],
    ["1913", "バーコフが、可約な形という考えの先駆けを出す。のちにヘーシュが、1976 年の方法の下地を構想した"],
    ["1976", "アッペル、ハーケン、コッホの証明。計算機で約 1,200 時間"],
    ["1996", "ロバートソン、サンダース、シーモア、トーマスが独立した新しい証明（論文は 1997 年）。形は 633 個。計算機は必要"],
    ["2005", "ゴンティエを中心とするチームが、Coq（証明支援系）で完全な形式証明。定理の書き方から最後まで、機械が検査できる形に"],
    ["2026 年 3 月", "井上、河原林、宮下、モハール、トマセン、トルップが新しい証明（FOCS 2026 に採択）。ほぼ線形時間で 4 色に塗る方法を得た。可約な形は 8,200 個超で、確認はやはり計算機"],
    ["2026 年", "ゴンティエの証明を Lean 4 に移したものを、AI（Claude）がほぼ全部を書いた形で公開。人間は数学の中身をまだ確かめていない、と作者自身が書いている"],
], [1.7, 10.4], size=14, rowh=[0.45, 0.75, 0.55, 0.75, 0.75, 1.0, 1.0])

# 9 リーマン予想と比べると
s = blank(p)
header(s, "2026 年のリーマン予想と比べると", "比較", 9)
table(s, Inches(0.6), Inches(1.75), Inches(12.1), [
    ["", "四色定理 1976", "四色定理 2005", "リーマン予想 2026"],
    ["人間の主な役割", "問題の分解、放電法、形とプログラムの設計", "既にある証明を、全部の手順まで書き下す", "問題の見方、類推、方向づけ、AI との対話"],
    ["機械の主な役割", "形の探索と、大量の有限の計算", "証明全体の検査", "着想の提案、補題の山の構築、Lean のコード"],
    ["難しかったこと", "巨大な計算とプログラムを、人間が見渡せない", "形式化そのものの手間", "人間向けの意味づけと説明が無い"],
    ["正しさの保証", "普通のプログラム", "Coq の小さな核", "Lean と複数の独立した検査器"],
], [2.3, 3.2, 3.2, 3.4], size=14, rowh=[0.5, 0.95, 0.85, 0.85, 0.6])
rect(s, Inches(0.6), Inches(5.75), Inches(12.1), Inches(0.95), PALE)
text(s, Inches(0.9), Inches(5.75), Inches(11.6), Inches(0.95),
     [[("機械の役割は、「確認」から「発見と構築」へ広がった。", {"bold": True, "color": NAVY}),
       ("決め手の一部（theta lift を $\\sqrt{X}$ 段つなぐ）は Claude の提案だった。", {})]], size=16, anchor=MSO_ANCHOR.MIDDLE)

# 10 美しさはあとから
s = blank(p)
header(s, "美しさは、あとからやってくる？", "簡単にする", 10)
for i, (n, a, b) in enumerate([("1,936 → 633", "個", "四色定理の形の数（1976 → 1996、別の新しい証明として）"),
                               ("1,700 万 → 7.6 万", "行", "リーマン予想の Lean のコード（発表の 5 日後、Sernau の短縮版）")]):
    x = Inches(0.6 + i * 6.15)
    rect(s, x, Inches(1.85), Inches(5.95), Inches(1.8), WHITE, line=LINE)
    text(s, x, Inches(1.95), Inches(5.95), Inches(0.9), [[(n, {"size": 34, "bold": True, "color": NAVY}), (" " + a, {"size": 16, "color": GRAY})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.2), Inches(2.85), Inches(5.55), Inches(0.7), b, size=14, color=GRAY, align=PP_ALIGN.CENTER)
quote(s, Inches(3.85), Inches(1.3), "“My intuition insists it will be massively simplified, likely immediately.”",
      "「私の直感は、これは大幅に簡単になる、それもおそらくすぐに、と言って譲らない。」（アルポゲの覚え書き）", "", es=18)
text(s, Inches(0.6), Inches(5.35), Inches(12.1), Inches(1.4), [
    B("ただし、行数が減ることと美しくなることは同じではない。ライブラリに寄せたのか、本当に新しい道を見つけたのかで意味が違う。"),
    B("ゴンティエは、形式化で全部を書き下すうちに、対称性や一般化が見つかったと書いている。", gap=6)], size=15)

# 11 4 つの物差し
s = blank(p)
header(s, "美しさは 1 つの物差しではない", "整理", 11)
for i, (t, b, c) in enumerate([
        ("発見の美しさ", "意外な着想で問題を開く。1976 年の証明は大胆な発見。2026 年は「$\\sqrt{X}$ 段」のような着想が先に立つ。", C1),
        ("説明の美しさ", "なぜ成り立つかを見通せる。四色定理はここが弱く、リーマン予想はまだ追いついていない。", C2),
        ("形の美しさ", "少ない原理から整然と導ける。短さだけでなく、一般性や必然性、意外なつながりも含む。", C3),
        ("検証の美しさ", "信頼の土台が小さく、誰でも再現できる。2005 年の Coq と 2026 年の Lean が強い所。", C4)]):
    x = Inches(0.6 + (i % 2) * 6.15)
    y = Inches(1.85 + (i // 2) * 2.45)
    rect(s, x, y, Inches(5.95), Inches(2.25), WHITE, line=LINE)
    rect(s, x, y, Inches(0.5), Inches(2.25), c)
    text(s, x + Inches(0.75), y + Inches(0.15), Inches(5.0), Inches(0.5), t, size=19, color=NAVY, bold=True)
    text(s, x + Inches(0.75), y + Inches(0.75), Inches(5.0), Inches(1.4), b, size=16)

# 12 まとめ
s = blank(p)
header(s, "まとめ", "Monday の見方", 12)
text(s, Inches(0.6), Inches(1.85), Inches(12.1), Inches(3.3), [
    B("美しい証明とは、なぜ成り立つかを、少ない考え方と自然な流れで見せる証明。そう考える数学者は多い。"),
    B("四色定理の 50 年は、そういう証明がまだ見つかっていない問題があることを示した。存在しない、とは誰も言えない。", gap=10),
    B("AI の証明は、最初は電話帳よりずっと分厚い。縮める作業は進むが、「なるほど」と言えるまでには、まだ距離がある。", gap=10)],
    size=18)
rect(s, Inches(0.6), Inches(5.3), Inches(12.1), Inches(1.4), NAVY)
text(s, Inches(0.9), Inches(5.3), Inches(11.5), Inches(1.4), [
    [("その距離を埋める仕事が、これからの数学者と AI の共同作業になる。", {})],
    [("そして、ケンプの短い「証明」が 11 年だまし続けたことも忘れない。読みやすさと正しさも、別の物差しだ。", {"color": LIGHT, "size": 16})]],
    size=19, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)

# 13 出典
s = blank(p)
header(s, "出典", None, 13)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5), [
    B("G. Gonthier「Formal Proof—The Four-Color Theorem」Notices of the AMS 55 (2008)"),
    B("T. Tymoczko「The Four-Color Problem and Its Philosophical Significance」J. Philosophy 76 (1979)"),
    B("N. Robertson, D. Sanders, P. Seymour, R. Thomas「The Four-Colour Theorem」J. Combin. Theory B 70 (1997)"),
    B("W. Haken の回想（celebratio.org）、G. H. Hardy『A Mathematician’s Apology』(1940)"),
    B("Y. Inoue, K. Kawarabayashi, A. Miyashita, B. Mohar, C. Thomassen, M. Thorup, arXiv:2603.24880 (2026)"),
    B("GitHub: RBarish-UTokyo/FourColorTheorem-Lean4"),
    B("写真：Yves Tessier「Ordinateurs centraux 347-5-004」(1972) Université Laval, Wikimedia Commons, CC BY-SA 4.0（白黒に調整）"),
    B("Levent Alpöge の覚え書き（alpo.ge/remark.pdf）、Wikipedia「Alpöge's proof of the Riemann hypothesis」"),
    {"p": "事実確認：Codex（OpenAI）が一次資料と照らして判定し、その結果を反映した（2026-11-30）。図は資料に合わせて描いた模式図。", "gap": 12}],
    size=15)

p.save(sys.argv[1])
