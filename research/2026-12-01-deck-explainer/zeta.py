import sys
from lib import *

p = new_deck()
B = lambda t, lv=0, **k: {"p": t, "bullet": True, "level": lv, **k}

# 1 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), GOLD)
text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(1.2), "ゼータ関数の歩み", size=54, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8),
     "足し算の遊びから、素数の秘密を握る関数へ（1650〜2026）", size=24, color=PALE)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5),
     "2026-11-30　数学以外の人向けの解説（Codex による事実確認を反映）", size=14, color=LIGHT)

# 2 全体の流れ
s = blank(p)
header(s, "全体の流れ：4 つの段階", "あらすじ", 2)
stg = [("1650〜1735", "和の値の当てっこ", "平方数の逆数の和はいくつか（メンゴリ、オイラー）"),
       ("1737", "素数とつながる", "全部の自然数の和が、素数だけの掛け算になる（オイラー積）"),
       ("1790年代〜1850", "素数を数える道具に", "素数の個数の予想（ガウス、ルジャンドル）と、その攻略（ディリクレ、チェビシェフ）"),
       ("1859", "複素数に広げる", "零点が素数の分布を決めると分かる（リーマン）")]
for i, (y, t, b) in enumerate(stg):
    x = Inches(0.6 + i * 3.1)
    rect(s, x, Inches(2.0), Inches(2.85), Inches(3.9), WHITE, line=LINE)
    rect(s, x, Inches(2.0), Inches(2.85), Inches(0.1), GOLD)
    text(s, x + Inches(0.2), Inches(2.25), Inches(2.5), Inches(0.5), y, size=16, color=GOLD, bold=True)
    text(s, x + Inches(0.2), Inches(2.75), Inches(2.5), Inches(0.9), t, size=22, color=NAVY, bold=True)
    text(s, x + Inches(0.2), Inches(3.75), Inches(2.5), Inches(2.0), b, size=16)
    if i < 3:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(2.88), Inches(3.75), Inches(0.2), Inches(0.35))
        a.fill.solid(); a.fill.fore_color.rgb = GOLD; a.line.fill.background()
text(s, Inches(0.6), Inches(6.2), Inches(12.1), Inches(0.6),
     "最初から素数の道具として作られたわけではない。約 200 年かけて、素数の秘密を握る関数になった。",
     size=18, color=NAVY, bold=True)

# 3 バーゼル問題
s = blank(p)
header(s, "始まりは足し算：バーゼル問題", "1650〜1735", 3)
rect(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(1.3), NAVY)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(1.3),
     [[("1 + 1/4 + 1/9 + 1/16 + …  ＝  ", {}), ("π² / 6", {"color": LIGHT})]],
     size=34, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
card(s, Inches(0.6), Inches(3.5), Inches(5.95), Inches(3.2), "問題が出る", [
    B("1650 年、イタリアのメンゴリが、平方数の逆数の和の値を問うた。"),
    B("1689 年にヤコブ・ベルヌーイが収束を論じた。ベルヌーイ家を含むバーゼルの数学者たちも値は出せなかった。", gap=6),
    B("「バーゼル問題」という名前は後の時代の呼び方。", gap=6)], size=15)
card(s, Inches(6.75), Inches(3.5), Inches(5.95), Inches(3.2), "オイラーが解く", [
    B("1735 年、28 歳ごろのオイラーが答え π²/6 を発表した（論文の印刷は 1740 年）。"),
    B("円と関係なさそうな整数の和に π が出たことは、大きな驚きを与え、オイラーの名声を高めた。", gap=6),
    B("最初の議論は今の基準では厳密でなく、オイラーは後に別の証明を出した。", gap=6)],
    accent=DGRAY, size=15)

# 4 オイラー積
s = blank(p)
header(s, "転機：オイラー積で素数とつながる", "1737", 4)
rect(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(1.5), WHITE, line=LINE)
text(s, Inches(0.6), Inches(1.95), Inches(12.1), Inches(0.75),
     [[("1 + 1/2", {}), ("s", {"sup": True}), (" + 1/3", {}), ("s", {"sup": True}), (" + 1/4", {}), ("s", {"sup": True}),
       (" + …  ＝  ", {}), ("（2 の項）×（3 の項）×（5 の項）× …", {"color": BLUE})]],
     size=24, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, Inches(0.6), Inches(2.7), Inches(12.1), Inches(0.6),
     [[("左：全部の自然数の和　　右：素数だけの掛け算（各項は 1 / (1 − 1/p", {}), ("s", {"sup": True}), ("）、p は素数）　　s > 1 で成り立つ", {})]],
     size=15, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
card(s, Inches(0.6), Inches(3.7), Inches(5.95), Inches(3.0), "なぜ成り立つか", [
    "どの自然数も、素数の掛け算でただ一通りに書ける（素因数分解の一意性）。",
    {"p": "右の掛け算を展開すると、どの自然数もちょうど 1 回ずつ出てくる。", "gap": 8}], size=16)
card(s, Inches(6.75), Inches(3.7), Inches(5.95), Inches(3.0), "何が起きたか", [
    B("自然数の情報と素数の情報が、1 本の式で行き来できるようになった。"),
    B("オイラーはこれで、素数の逆数の和 1/2 + 1/3 + 1/5 + … が無限大になることも示した。", gap=6),
    B("1737 年に書かれた論文（印刷は 1744 年）。s は実数として扱っていた。", gap=6)],
    accent=DGRAY, size=15)

# 5 素数の個数の予想
s = blank(p)
header(s, "素数はどのくらいの割合で出てくるか", "1792〜1798", 5)
card(s, Inches(0.6), Inches(1.9), Inches(5.95), Inches(3.2), "ガウス", [
    B("1849 年にエンケに宛てた手紙で、1792〜93 年ごろに素数表を調べたと振り返っている。"),
    B("そのとき考えた近似は、今の対数積分 Li(x) に当たる形。", gap=6)], size=16)
card(s, Inches(6.75), Inches(1.9), Inches(5.95), Inches(3.2), "ルジャンドル", [
    B("1798 年の著書で、素数の個数の近似式を公表した。"),
    B("式の形は x / (log x − A)。単純な x / log x そのものではない。", gap=6)], accent=DGRAY, size=16)
rect(s, Inches(0.6), Inches(5.4), Inches(12.1), Inches(1.3), PALE)
text(s, Inches(0.9), Inches(5.45), Inches(11.6), Inches(1.2), [
    [("2 人の予想から、今の素数定理が形づくられた：", {"bold": True, "color": NAVY})],
    "x 以下の素数の個数 π(x) は、x が大きいとき x / log x にほぼ等しい（比が 1 に近づく）。証明は 100 年後。"],
    size=17, anchor=MSO_ANCHOR.MIDDLE)

# 6 ディリクレとチェビシェフ
s = blank(p)
header(s, "素数を数える道具になる", "1837〜1852", 6)
card(s, Inches(0.6), Inches(1.9), Inches(5.95), Inches(4.8), "ディリクレ（1837 年）", [
    B("a と d が互いに素なら、a, a+d, a+2d, … の中に素数が無限にあることを証明した。"),
    B("例：4 で割って 1 余る数 5, 13, 17, 29, … にも素数は無限にある。", gap=6),
    B("オイラー積を改造した級数を使った。後に「ディリクレの L 関数」として整理され、一般化リーマン予想の最初の重要な対象になった。", gap=6)],
    size=15)
card(s, Inches(6.75), Inches(1.9), Inches(5.95), Inches(4.8), "チェビシェフ（1848〜1852 年）", [
    B("ゼータの級数を実数の範囲で使い、素数定理に迫った。"),
    B("1848 年：π(x) と x / log x の比に極限があるなら、それは 1 だと示した。", gap=6),
    B("1850 年前後の研究（1852 年ごろ印刷）：π(x) を x / log x の定数倍で上下から挟んだ。", gap=6),
    B("1850 年に「n と 2n の間に必ず素数がある」（ベルトランの仮説）も証明した。", gap=6)],
    accent=DGRAY, size=15)

# 7 リーマン 1859
s = blank(p)
header(s, "リーマンが複素数に持ち込んだ", "1859", 7)
text(s, Inches(0.6), Inches(1.8), Inches(5.6), Inches(4.9), [
    B("ベルリン科学アカデミーの通信会員に選ばれた礼として提出した。1859 年 11 月の月報に載った。"),
    B("題は「与えられた数より小さい素数の個数について」。自筆原稿で 6 ページの短い論文。", gap=8),
    B("リーマンが公刊した数論の論文はこれ 1 本だけ。", gap=8),
    B("いくつかの段階は証明が省かれていて、後にアダマールやフォン・マンゴルトが厳密にした。", gap=8)], size=16)
table(s, Inches(6.5), Inches(1.85), Inches(6.2), [
    ["やったこと", "中身"],
    ["複素数に広げた", "s を複素数にして、元の和が意味を持たない所まで関数を定義し直した（解析接続）"],
    ["ζ と名付けた", "ζ(s) という記号はここから"],
    ["関数等式", "s と 1 − s をつなぐ対称な関係を示した"],
    ["明示公式", "素数（と素数の累乗）を重みつきで数える関数を零点で書き、そこから素数の個数に戻した"],
], [1.8, 4.4], size=14, rowh=[0.5, 1.15, 0.7, 0.8, 1.15])

# 8 予想の一文
s = blank(p)
header(s, "脇道の一文：リーマン予想の誕生", "1859", 8)
rect(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(2.3), NAVY)
text(s, Inches(1.0), Inches(2.0), Inches(11.3), Inches(2.1), [
    [("「根がすべて実数であることは、たいへんありそうなこと（sehr wahrscheinlich）だ。", {"color": WHITE})],
    [("厳密な証明が望ましいが、何度か手短に試して実らなかったので、", {"color": LIGHT}),
     ("次の目的には不要に思えるため、ひとまず脇に置いた。」", {"color": LIGHT})]],
    size=20, bold=True, anchor=MSO_ANCHOR.MIDDLE)
card(s, Inches(0.6), Inches(4.5), Inches(5.95), Inches(2.2), "リーマン自身の書き方", [
    "s = 1/2 + it と置いて作った関数 ξ(t) の「根がすべて実数」と書いた。", ], size=16)
card(s, Inches(6.75), Inches(4.5), Inches(5.95), Inches(2.2), "今の言い方", [
    "ζ の非自明な零点は、すべて実部 1/2 の線の上にある。", {"p": "2 つは同じことを言っている。", "gap": 6}],
    accent=DGRAY, size=16)

# 9 その後
s = blank(p)
header(s, "その後の 167 年", "1896〜2026", 9)
table(s, Inches(0.6), Inches(1.8), Inches(12.1), [
    ["年", "出来事"],
    ["1896", "アダマールとド・ラ・ヴァレ・プーサンが独立に、実部 1 の線上に零点が無いことを使って素数定理を証明。リーマン予想は要らなかった"],
    ["1900", "ヒルベルトが 23 の問題の第 8 問題の一部として挙げた（第 8 問題は Goldbach 問題などとの組）"],
    ["1903", "グラムが零点を計算した。後の大規模な数値検証の始まり"],
    ["1914", "ハーディが、実部 1/2 の線の上にある非自明な零点が無限個あることを示した（全部ではない）"],
    ["1932", "ジーゲルがリーマンの遺稿を解読し、公表されなかった精密な計算法を組み立て直した（リーマン・ジーゲルの公式）。リーマンが零点を相当詳しく調べていたと分かった"],
    ["2000", "クレイ研究所が懸賞金 100 万ドルのミレニアム問題に入れた"],
    ["2026", "11 月、Alpöge が Claude と作った Lean の形式証明を発表。機械の検査は通った。数学界の確認とクレイの認定はまだ"],
], [1.1, 11.0], size=14, rowh=[0.45, 0.72, 0.62, 0.5, 0.62, 0.85, 0.5, 0.72])

# 10 まとめ
s = blank(p)
header(s, "まとめ", None, 10)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(3.4), [
    B("平方数の逆数の和という「当てっこ」から始まった。"),
    B("オイラー積で、自然数の和と素数の掛け算が 1 本の式になった。", gap=10),
    B("ディリクレとチェビシェフが、素数を数える道具として使い始めた。", gap=10),
    B("リーマンが複素数に広げ、零点が素数の分布を決めることを示した。予想はその論文の脇道の一文だった。", gap=10)],
    size=20)
rect(s, Inches(0.6), Inches(5.4), Inches(12.1), Inches(1.3), PALE)
text(s, Inches(0.9), Inches(5.45), Inches(11.6), Inches(1.2), [
    [("2026 年 11 月 30 日の時点：", {"bold": True, "color": NAVY}),
     ("形式証明は機械の検査に通った。ただし数学界による確認とクレイ研究所の認定はまだで、解決が確立したとは言えない。", {})]],
    size=17, anchor=MSO_ANCHOR.MIDDLE)

# 11 出典
s = blank(p)
header(s, "出典", None, 11)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5), [
    B("Euler Archive（E41 De summis serierum reciprocarum、E72 Variae observationes circa series infinitas）"),
    B("MAA Convergence：オイラーの和の計算、ガウスとルジャンドルの一次資料の解説"),
    B("Historia Mathematica のバーゼル問題の歴史研究、メンゴリ『Novae quadraturae arithmeticae』(1650)"),
    B("Encyclopedia of Mathematics「Dirichlet L-function」、MacTutor「Chebyshev」"),
    B("Riemann (1859) の英訳（Williams College 公開版）、Clay Mathematics Institute「Riemann's 1859 Manuscript」"),
    B("NIST DLMF 第 25 章（ゼータ関数）"),
    B("Siegel (1932) の英訳（arXiv:1810.05198）、Clay「Millennium Problems」"),
    B("Wikipedia「Alpöge's proof of the Riemann hypothesis」（2026-11 閲覧）"),
    {"p": "事実確認：Codex（OpenAI）による項目ごとの判定を反映した（2026-11-30）。", "gap": 12}], size=15)

p.save(sys.argv[1])
