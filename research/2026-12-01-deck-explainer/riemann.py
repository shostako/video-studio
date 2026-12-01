import sys
from lib import *

p = new_deck()
B = lambda t, lv=0, **k: {"p": t, "bullet": True, "level": lv, **k}

# 1 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), GOLD)
text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(1.2), "リーマン予想", size=54, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8),
     "何が予想され、何が証明され、何に使われているか", size=24, color=PALE)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5),
     "2026-11-30　数学以外の人向けの解説（Codex による事実確認を反映）", size=14, color=LIGHT)

# 2 一言で
s = blank(p)
header(s, "一言で言うと", "概要", 2)
rect(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(1.6), WHITE, line=LINE)
rect(s, Inches(0.6), Inches(1.9), Inches(0.1), Inches(1.6), GOLD)
text(s, Inches(0.95), Inches(2.0), Inches(11.6), Inches(1.4),
     [[("素数の並びは、デタラメに見えて実はこれ以上ないほど行儀がいい", {"bold": True, "color": NAVY, "size": 26})],
      "という予想。素数の数が予測から外れる幅は、理論上いちばん小さい大きさに収まる、と主張する。"],
     size=18, anchor=MSO_ANCHOR.MIDDLE)
card(s, Inches(0.6), Inches(3.9), Inches(5.9), Inches(2.7), "素数とは",
     ["1 と自分自身でしか割れない数。", "2, 3, 5, 7, 11, 13, 17, 19, 23, …",
      {"p": "並び方に規則は見えないが、全体の割合はおおよそ予測できる。", "gap": 8}], size=17)
card(s, Inches(6.8), Inches(3.9), Inches(5.9), Inches(2.7), "たとえると",
     ["サイコロを何万回も振ったとき、出た目の偏りが「普通の偶然」の範囲を超えない。",
      {"p": "素数も勝手気ままに見えて、ずれは「普通の偶然」の範囲に収まる。", "gap": 8}],
     accent=DGRAY, size=17)

# 3 ゼータ関数と零点
s = blank(p)
header(s, "ゼータ関数と「零点」", "予想の正確な中身", 3)
text(s, Inches(0.6), Inches(1.8), Inches(6.3), Inches(4.9), [
    [(r"$\zeta(s) = 1 + \frac{1}{2^s} + \frac{1}{3^s} + \frac{1}{4^s} + \cdots$", {})],
    {"p": "$s$ を複素数まで広げて定義し直せる（解析接続）。", "gap": 6},
    {"p": [("零点", {"bold": True}), (r"＝ $\zeta(s) = 0$ になる点。2 種類ある。", {})], "gap": 14},
    B([("自明な零点：", {"bold": True}), (r"$-2,\,-4,\,-6,\,\ldots$　場所が分かっている", {})], 1),
    B([("非自明な零点：", {"bold": True}), ("実部が 0 と 1 の間の帯にある本命", {})], 1),
    {"p": [("予想：", {"bold": True, "color": RED}),
           ("非自明な零点は全部、実部 $1/2$ の縦線の上に並ぶ。", {"bold": True, "color": NAVY})], "gap": 14},
    {"p": "1859 年にリーマンが出した。計算機で何兆個も確かめられていたが、160 年以上証明できなかった。", "gap": 6, },
], size=18)
# 図：複素平面の帯
ox, oy, gw, gh = Inches(7.4), Inches(1.9), Inches(5.3), Inches(4.7)
rect(s, ox, oy, gw, gh, WHITE, line=LINE)
x0 = ox + Inches(1.6)           # 実部 0
unit = Inches(2.2)              # 実部 1 の幅
rect(s, x0, oy + Inches(0.15), unit, gh - Inches(0.6), PALE)                      # 帯 0<Re<1
rect(s, x0 + unit // 2 - Inches(0.02), oy + Inches(0.15), Inches(0.04), gh - Inches(0.6), RED)  # Re=1/2
ax = oy + gh - Inches(1.1)
rect(s, ox + Inches(0.2), ax, gw - Inches(0.4), Inches(0.02), GRAY)                # 実軸
for k, yy in enumerate([0.55, 1.15, 1.6, 2.25, 2.7]):
    d = rect(s, x0 + unit // 2 - Inches(0.08), oy + Inches(yy), Inches(0.16), Inches(0.16), NAVY, shape=MSO_SHAPE.OVAL)
for k, xx in enumerate([0.35, 0.8, 1.25]):
    rect(s, x0 - Inches(xx) - Inches(0.07), ax - Inches(0.06), Inches(0.14), Inches(0.14), GRAY, shape=MSO_SHAPE.OVAL)
text(s, x0 - Inches(0.25), ax + Inches(0.08), Inches(0.5), Inches(0.3), "0", size=12, color=GRAY, align=PP_ALIGN.CENTER)
text(s, x0 + unit // 2 - Inches(0.3), ax + Inches(0.08), Inches(0.6), Inches(0.3), "$1/2$", size=12, color=RED, align=PP_ALIGN.CENTER, bold=True)
text(s, x0 + unit - Inches(0.25), ax + Inches(0.08), Inches(0.5), Inches(0.3), "1", size=12, color=GRAY, align=PP_ALIGN.CENTER)
text(s, ox + Inches(0.15), ax + Inches(0.4), Inches(1.6), Inches(0.5), ["自明な零点", r"$-2,\,-4,\,-6,\,\ldots$"], size=11, color=GRAY)
text(s, x0 + unit + Inches(0.15), oy + Inches(0.4), Inches(1.4), Inches(1.6),
     ["非自明な零点", "（●）は全部", "赤い線の上？"], size=12, color=NAVY, bold=True)
text(s, x0, oy + Inches(0.15), unit, Inches(0.3), "$0<$ 実部 $<1$ の帯", size=11, color=GRAY, align=PP_ALIGN.CENTER)
footnote(s, "横軸＝実部、縦軸＝虚部。図は模式図で、点の位置は実際の値ではない。")

# 4 なぜ大事か
s = blank(p)
header(s, "なぜ大事か：零点が素数の分布を決める", "意味", 4)
text(s, Inches(0.6), Inches(1.8), Inches(12), Inches(1.2), [
    r"リーマンは、素数の個数を $\zeta$ の零点で正確に書く式（明示公式）を作った。",
    "零点の場所が分かれば、素数の数え方の誤差が分かる。零点は素数の並びを決める「周波数」のようなもの。"], size=18)
table(s, Inches(0.6), Inches(3.2), Inches(12.1), [
    ["量", "意味"],
    [r"$\pi(x)$", "$x$ 以下の素数の個数（実際の数）"],
    [r"$\mathrm{Li}(x)$", "素数の個数の予測式（対数積分）"],
    ["リーマン予想と同値", r"$\pi(x) - \mathrm{Li}(x)$ は上から $O(\sqrt{x}\,\log x)$ で押さえられる（von Koch, 1901）"],
], [3.2, 8.9], size=17, rowh=0.6, fills={(3, 0): PALE, (3, 1): PALE})
text(s, Inches(0.6), Inches(5.85), Inches(12), Inches(0.9), [
    r"$O(\sqrt{x}\,\log x)$ は「ずれの大きさは、だいたい $\sqrt{x}\times\log x$ 以下」という意味。$\sqrt{x}$ は偶然のばらつきの典型的な大きさで、これより小さくは押さえられない。"],
    size=16, color=GRAY)
footnote(s, "「最大でこれだけずれる」という最大値ではなく、上からの押さえの大きさ（オーダー）。明示的な定数つきの形は Schoenfeld (1976)。")

# 5 2026-11 の発表
s = blank(p)
header(s, "2026 年 11 月：形式証明の発表", "ニュース", 5)
table(s, Inches(0.6), Inches(1.85), Inches(7.2), [
    ["項目", "内容"],
    ["発表", "2026-11-20、Levent Alpöge（Anthropic の数学者）"],
    ["道具", "社内の研究版 Claude（10/6〜11/16 に開発）"],
    ["形", "Lean（機械が証明を 1 行ずつ検査する言語）のコード"],
    ["規模", "最初の版 約 1,700 万行\n11/25 の短縮版（Sernau）コード 約 7.6 万行"],
    ["範囲", "リーマン予想と、Dirichlet の L 関数の一般化リーマン予想"],
], [1.3, 5.9], size=15, rowh=0.68)
card(s, Inches(8.1), Inches(1.85), Inches(4.6), Inches(4.5), "人と AI の分担", [
    "Claude が勝手に解いたのではない（WSJ の報道）。",
    {"p": "Alpöge が方向を決め、Claude が小さな模型で試した着想を、完全な証明に仕上げた。", "gap": 8},
    {"p": "作者いわく「Lean の中身はゴミみたいだが、コンパイルは通る」。", "gap": 8}], size=16)
footnote(s, "出典：Wikipedia「Alpöge's proof of the Riemann hypothesis」、Lean コミュニティのブログ（2026-11-21）、報道各社。")

# 6 証明の道筋
s = blank(p)
header(s, "証明の道筋（読解の手引きによる骨組み）", "中身", 6)
steps = [("1", "Landau の技", "1905 年の定理。負でない重みを付けた素数の和を、片側から十分小さく押さえれば、「実部 $1/2$ より右に零点は無い」と言える。"),
         ("2", "上から押さえる", "保型形式を theta lift という操作で約 $\\sqrt{x}$ 個つなぎ、上界を出す。"),
         ("3", "下から押さえる", "算術幾何の道具（高さの積公式、Galois 表現、Selmer 群）で素数ごとに処理する。"),
         ("4", "打ち消し", "主要な項は上と下の両方に出て消え、残りが目的の評価になる。")]
for i, (n, t, b) in enumerate(steps):
    x = Inches(0.6 + i * 3.1)
    rect(s, x, Inches(1.9), Inches(2.9), Inches(3.3), WHITE, line=LINE)
    rect(s, x, Inches(1.9), Inches(2.9), Inches(0.75), NAVY)
    text(s, x + Inches(0.15), Inches(1.95), Inches(2.6), Inches(0.65), [[(n + "　", {"color": LIGHT, "size": 22}), (t, {})]],
         size=18, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.2), Inches(2.8), Inches(2.55), Inches(2.3), b, size=15)
rect(s, Inches(0.6), Inches(5.45), Inches(12.1), Inches(1.25), PALE)
text(s, Inches(0.85), Inches(5.5), Inches(11.7), Inches(1.15), [
    [("中心の発想：", {"bold": True, "color": NAVY}),
     ("有限体の上の曲線では、リーマン予想の仲間は 1940 年代に Weil が証明済み。その方法を普通の整数に持ち込む（Wikipedia の記述）。", {})],
    "Tao：「現代の Langlands 計画と算術幾何の力を全部使っている」"], size=16, anchor=MSO_ANCHOR.MIDDLE)
footnote(s, "骨組みは第三者の読解資料（GitHub: nasqret/riemann-rev）による。人間向けの論文はまだ無い。")

# 7 どこまで確かか
s = blank(p)
header(s, "どこまで確かなのか", "検証の状況", 7)
OK, NG = RGBColor(0xE6, 0xEF, 0xE4), RGBColor(0xF6, 0xE3, 0xDE)
table(s, Inches(0.6), Inches(1.85), Inches(12.1), [
    ["確かめたこと", "状況"],
    ["機械の検査に通るか", "通った。独立した 2 つの検査器（Lean、NanoDA）が受け入れ、複数の人が再現"],
    ["証明した主張が本当にリーマン予想か", "Mathlib に前からある RiemannHypothesis の定義と一致（比較ツール 2 つ）"],
    ["前提にした公理", "標準の 3 つだけ（propext、Classical.choice、Quot.sound）"],
    ["人間が読める論文", "まだ無い。作者の 4 ページの覚え書きと、AI が書いた解説だけ"],
    ["Clay 研究所の懸賞", "認定はまだ。「証明の主張あり」の扱い"],
], [4.4, 7.7], size=16, rowh=0.72,
    fills={(1, 1): OK, (2, 1): OK, (3, 1): OK, (4, 1): NG, (5, 1): NG})
rect(s, Inches(0.6), Inches(6.35), Inches(0.1), Inches(0.5), GOLD)
text(s, Inches(0.85), Inches(6.3), Inches(11.8), Inches(0.6),
     "正しいことはほぼ確実。ただし、なぜ正しいのかを人間がまだ理解しきっていない、珍しい状態。",
     size=18, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)

# 8 前提として使う仕組み
s = blank(p)
header(s, "「正しい前提」で使う仕組み：条件つきの定理", "組み込み方", 8)
rect(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(1.15), NAVY)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(1.15),
     [[("「リーマン予想（または一般化リーマン予想）を仮定すると、", {}), ("P が成り立つ", {"color": LIGHT}), ("」", {})]],
     size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, Inches(0.6), Inches(3.3), Inches(6.0), Inches(3.4), [
    B("証明の途中で「零点は全部 $1/2$ の線の上」を道具として使い、先の結論を出す。"),
    B("こういう定理が非常に多くある（正確な数を数えた統計は無い）。", gap=8),
    B("仮説が証明されれば、その仮説だけに頼る定理は無条件の定理になる。", gap=8)], size=17)
card(s, Inches(6.9), Inches(3.3), Inches(5.8), Inches(3.4), "注意：仮説には「版」がある", [
    B([("リーマン予想（RH）", {"bold": True}), (r"：$\zeta$ 関数", {})]),
    B([("Dirichlet L 関数の GRH", {"bold": True}), ("：素数判定、等差数列の素数", {})], gap=4),
    B([("Dedekind ゼータの GRH", {"bold": True}), ("：数体の類群の計算", {})], gap=4),
    {"p": "RH が解けても、GRH が要る定理まで自動で無条件にはならない。必要な版が個別に証明される必要がある。", "gap": 10}],
    accent=DGRAY, size=15)

# 9 具体例
s = blank(p)
header(s, "具体例：どこで使われてきたか", "使われ方", 9)
table(s, Inches(0.6), Inches(1.75), Inches(12.1), [
    ["分野", "仮定の使い方（ERH・GRH ＝ 一般化リーマン予想）"],
    ["素数判定\n（Miller, 1976）", "ERH を仮定すると、運に頼らない多項式時間の判定法になる。\n合成数を見破る「証人」が $2(\\log n)^2$ 以下に必ず見つかる（Bach、$n \\geq 1000$）。\n実務は Miller–Rabin。2002 年に仮定なしの AKS が出た"],
    ["数体の類群の計算\n（PARI/GP）", "bnfinit の結果は既定で GRH 条件つき。\n仮定を外すには bnfcertify という重い検査が要る。\nMagma は既定で無条件。指定したときだけ GRH を使う"],
    ["弱い Goldbach 予想", "「5 より大きい奇数は 3 つの素数の和」。1997 年に GRH の下で証明。\n2013 年に Helfgott が仮定なしで完成\n（有限範囲の零点を計算機で厳密に確かめた結果を使う）"],
    ["ほかの代表例", "等差数列の最初の素数、最小の二次非剰余、有効 Chebotarev 密度定理。\nGRH の下で「条件に合う小さい素数が必ずある」上限がぐっと良くなる"],
], [2.8, 9.3], size=14, rowh=[0.5, 1.2, 1.2, 1.2, 1.0])

# 10 よくある誤解
s = blank(p)
header(s, "よくある誤解", "暗号と物理", 10)
card(s, Inches(0.6), Inches(1.85), Inches(5.95), Inches(4.85), "暗号は RH に頼っていない", [
    B("RSA の仕様も、通常の安全性の評価も、RH を前提にしていない。"),
    B("RH の真偽から RSA が破れる、という既知の結果は無い。", gap=6),
    B("ただし、RSA の安全性は「素因数分解が難しい」だけではない。RSA を破るのが素因数分解と同じ難しさかは未証明で、パディングや鍵の作り方も関係する。", gap=6)],
    accent=DGRAY, size=15)
card(s, Inches(6.75), Inches(1.85), Inches(5.95), Inches(4.85), "物理は前提ではなく「似ている」", [
    B("1972〜73 年、Montgomery が示した零点の 2 つ組の相関（範囲を限った定理）を、Dyson が GUE（ランダム行列）と同じ形だと気づいた。"),
    B("強い数値の証拠は、のちに Odlyzko の大規模計算が出した。", gap=6),
    B("零点を作用素の固有値とみる Hilbert–Pólya の発想は 20 世紀初めからある。この発見はそれに追い風を与えた。", gap=6),
    B("物理が RH を前提にしているのではない。物理が証明の手がかりになるかもしれない、という方向。", gap=6)],
    accent=DGRAY, size=15)

# 11 今回の証明で何が変わるか
s = blank(p)
header(s, "今回の証明で何が変わるか", "まとめ", 11)
table(s, Inches(0.6), Inches(1.85), Inches(12.1), [
    ["必要な仮説", "例", "今回の範囲（報道どおりなら）"],
    [r"RH（$\zeta$ 関数）", r"素数の個数の誤差 $O(\sqrt{x}\,\log x)$", ("含まれる", {"bold": True, "color": BLUE})],
    ["Dirichlet L 関数の GRH", "Miller の判定法、1997 年の Goldbach の条件つき証明", ("含まれる", {"bold": True, "color": BLUE})],
    ["Dedekind ゼータの GRH", "PARI の類群の計算", ("未確認（記事から読み取れない）", {"bold": True, "color": RED})],
], [3.4, 5.2, 3.5], size=16, rowh=0.75)
rect(s, Inches(0.6), Inches(5.1), Inches(12.1), Inches(1.5), PALE)
text(s, Inches(0.9), Inches(5.15), Inches(11.6), Inches(1.4), [
    [("機械の検査は人間の査読よりずっと厳しい。", {"bold": True, "color": NAVY}),
     ("「証明されたか」にはほぼ Yes と言える。", {})],
    "ただし数学者にとって証明は「分かる」ためのもの。人間が理解できる説明を作る仕事は、これから何年もかかる。"],
    size=17, anchor=MSO_ANCHOR.MIDDLE)
footnote(s, "「含まれる」は発表の範囲から当てはめた見立て。個々の定理が無条件になるかは、その定理が使う仮説の版による。")

# 12 出典
s = blank(p)
header(s, "出典", None, 12)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5), [
    B("Wikipedia「Alpöge's proof of the Riemann hypothesis」（2026-11 閲覧）"),
    B("nasqret/riemann-rev（GitHub、証明の読解の手引き）"),
    B("Lean コミュニティのブログ「Lean verification of the Riemann Hypothesis」（2026-11-21）"),
    B("GIGAZINE（2026-11-22）、Yahoo!ニュース エキスパート記事"),
    B("von Koch (1901)、Schoenfeld, Math. Comp. 30 (1976)"),
    B("Miller, J. Comput. Syst. Sci. 13 (1976)、Agrawal–Kayal–Saxena, Annals of Math. 160 (2004)"),
    B("PARI/GP の FAQ と説明書（bnfinit、bnfcertify）、Magma Handbook「Class Group Bounds」"),
    B("Deshouillers–Effinger–te Riele–Zinoviev (1997)、Helfgott, arXiv:1312.7748"),
    B("Institute for Advanced Study「From Prime Numbers to Nuclear Physics and Beyond」"),
    {"p": "事実確認：Codex（OpenAI）による項目ごとの判定を反映した（2026-11-30）。", "gap": 12}], size=15)

p.save(sys.argv[1])
