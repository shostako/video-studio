import sys
from lib import *

p = new_deck()
B = lambda t, lv=0, **k: {"p": t, "bullet": True, "level": lv, **k}


def chip(s, label, kind):
    """kind: fact=史実（濃い地）、tale=逸話（白地に枠）、mix=半々"""
    x, y, h = Inches(10.3), Inches(0.42), Inches(0.42)
    w = Inches(2.4)
    if kind == "fact":
        rect(s, x, y, w, h, NAVY)
        c = WHITE
    elif kind == "tale":
        rect(s, x, y, w, h, WHITE, line=NAVY)
        c = NAVY
    else:
        rect(s, x, y, w, h, PALE, line=GRAY)
        c = NAVY
    text(s, x, y, w, h, label, size=13, color=c, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def story(n, title, label, kind, body, point, src):
    s = blank(p)
    header(s, title, f"その {n}", n + 2)
    chip(s, label, kind)
    text(s, Inches(0.6), Inches(1.85), Inches(12.1), Inches(3.6), body, size=21, spacing=1.3)
    rect(s, Inches(0.6), Inches(5.55), Inches(12.1), Inches(1.15), PALE)
    rect(s, Inches(0.6), Inches(5.55), Inches(0.1), Inches(1.15), NAVY)
    text(s, Inches(0.9), Inches(5.6), Inches(11.6), Inches(1.05),
         [[("ひとこと　", {"bold": True, "color": GRAY}), (point, {"bold": True, "color": NAVY})]],
         size=17, anchor=MSO_ANCHOR.MIDDLE)
    footnote(s, "出どころ：" + src)
    return s


# 1 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), LIGHT)
text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(1.2), "リーマン予想のヨモヤマ話", size=50, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8),
     "保険のはがき、燃やされた遺稿、お茶の時間の出会い", size=24, color=LIGHT)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5),
     "2026-11-30　雑談用の逸話集（Codex による事実確認を反映）", size=14, color=LIGHT)

# 2 読み方
s = blank(p)
header(s, "この資料の読み方", "はじめに", 2)
text(s, Inches(0.6), Inches(1.85), Inches(12.1), Inches(1.2), [
    "数学の逸話は、本ごとに細部が違ったり、伝聞が史実のように広まったりしやすい。",
    "そこで各話の右上に、どこまで確かかの札を付けた。"], size=19)
for i, (lab, kind, d) in enumerate([
        ("史実", "fact", "公式の記録・原論文・当時の刊行物で確かめられる"),
        ("逸話", "tale", "出どころの本や回想はあるが、伝聞の域を出ない"),
        ("史実＋逸話", "mix", "出来事は記録にあるが、様子や細部は伝記・証言による")]):
    y = Inches(3.3 + i * 1.1)
    x, w, h = Inches(0.9), Inches(2.4), Inches(0.5)
    if kind == "fact":
        rect(s, x, y, w, h, NAVY); c = WHITE
    elif kind == "tale":
        rect(s, x, y, w, h, WHITE, line=NAVY); c = NAVY
    else:
        rect(s, x, y, w, h, PALE, line=GRAY); c = NAVY
    text(s, x, y, w, h, lab, size=15, color=c, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, Inches(3.6), y, Inches(9), h, d, size=18, anchor=MSO_ANCHOR.MIDDLE)
footnote(s, "雑談で使うなら、1・2・7・8 がウケやすい。2 は記録が残っている本物。")

story(1, "ハーディの「保険のはがき」", "逸話", "tale", [
    "1930 年代、ハーディはコペンハーゲンにハラルト・ボーアを訪ねた。帰りは小さな船で北海を渡る。",
    {"p": [("乗る前にボーアへはがきを出した。「", {}), ("リーマン予想を証明した。G. H. ハーディ", {"bold": True}), ("」", {})], "gap": 10},
    {"p": "船が沈めば「証明した」という名誉が残ってしまう。神は自分を嫌っているから、そんな名誉はくれない。だから船は沈まない、という理屈。", "gap": 10}],
    "無神論者が、神の意地悪を保険に使った。",
    "ポリアの回想。Derbyshire『Prime Obsession』第 15 章。はがきの実物は確認されていない。")

s = blank(p)
header(s, "ハーディの新年の 6 つの願い", "その 2", 4)
chip(s, "史実", "fact")
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(0.6),
     "1920 年代に友人へ送ったはがきに書いた願い。1 番目が、なぜかクリケットと同じ棚に並んでいる。", size=18)
wishes = ["リーマン予想を証明する", "オーバルで行われる最後のテストマッチの第 4 イニングで、211 点ノットアウト",
          "神がいないことを、大衆が納得する形で論証する", "エベレストの初登頂者になる",
          "ソ連と英国とドイツの初代大統領に推される", "ムッソリーニを暗殺する"]
for i, w in enumerate(wishes):
    x = Inches(0.6 + (i % 2) * 6.1)
    y = Inches(2.6 + (i // 2) * 1.3)
    rect(s, x, y, Inches(5.9), Inches(1.1), WHITE, line=LINE)
    rect(s, x, y, Inches(0.8), Inches(1.1), NAVY if i == 0 else DGRAY)
    text(s, x, y, Inches(0.8), Inches(1.1), str(i + 1), size=26, color=WHITE, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.95), y, Inches(4.85), Inches(1.1), w, size=17, bold=(i == 0),
         anchor=MSO_ANCHOR.MIDDLE)
footnote(s, "出どころ：1948 年の Nature の追悼記事（LMS Newsletter No. 218 に再録）。du Sautoy『素数の音楽』にも同じ一覧。")

story(3, "ヒルベルト「1000 年眠って起きたら」", "逸話", "tale", [
    [("「もし 1000 年眠って目を覚ましたら、最初に聞くのは", {}),
     ("『リーマン予想は証明されたか』", {"bold": True}), ("だ」", {})],
    {"p": "ヒルベルトは 1900 年、20 世紀の数学の課題を挙げた講演で、リーマン予想を第 8 問題の一部に入れた人でもある。", "gap": 12},
    {"p": "「500 年」とする紹介もあるが、広く引用されるのは「1000 年」。", "gap": 12}],
    "リーマン予想の重さを伝えるときの定番の一言。",
    "MacTutor「Quotations by David Hilbert」。発言の日時と一次資料は示されていない。")

story(4, "燃やされた遺稿と、掘り出された計算", "史実＋逸話", "mix", [
    [("伝聞：", {"bold": True}), ("1866 年にリーマンが 39 歳で亡くなったあと、家政婦が未刊の紙の一部を燃やした、と伝記は伝えている。", {})],
    {"p": [("史実：", {"bold": True}), ("残った遺稿は、未亡人やデデキントらの手を経てゲッティンゲンに保存された。", {})], "gap": 10},
    {"p": "1932 年、ジーゲルがそれを解読し、論文に書かれなかった精密な計算法を組み立て直した（リーマン・ジーゲルの公式）。", "gap": 10}],
    "リーマンは「たぶん正しい」と書く前に、最初のいくつかの零点を実際に計算していた。",
    "du Sautoy『素数の音楽』（家政婦の話）、Siegel (1932) とその英訳 arXiv:1810.05198。")

story(5, "チューリングの歯車式の零点計算機", "史実", "fact", [
    "1939 年、チューリングは潮の満ち引きを予測する機械をまねて、零点を計算する歯車式の機械を設計した（McPhail と共同）。",
    {"p": "王立協会から 40 ポンドの助成を受け、一部は作ったが、開戦で放り出した。", "gap": 10},
    {"p": "戦後の 1950 年、マンチェスターの電子計算機 Mark I で、最初の 1,104 個の零点が線上にあることを確かめた（発表は 1953 年）。", "gap": 10}],
    "暗号解読の前に、リーマン予想の反例を探す機械を作っていた。",
    "turing.org.uk「Turing's zeta-function machine, 1939」、Odlyzko「Alan Turing and the Riemann Zeta Function」。")

story(6, "スキューズ数", "史実", "fact", [
    r"手で数えられる範囲では、素数の個数 $\pi(x)$ はいつも予測式 $\mathrm{Li}(x)$ より少ない。",
    {"p": "ところがリトルウッドは 1914 年に、大小が無限回入れ替わることを証明した。", "gap": 8},
    {"p": [("最初に入れ替わる場所の上限として、スキューズは 1933 年に ", {}), (r"$10^{10^{10^{34}}}$", {"bold": True}),
           (" を出した（リーマン予想を仮定した値）。", {})], "gap": 8},
    {"p": [(r"今では、$10^{316}$ あたりに逆転があることが間接的に証明されている（Bays–Hudson、2000 年）。", {})], "gap": 8}],
    "ハーディいわく「数学で何らかの明確な目的に使われた最大の数」。",
    "Skewes (1933)、Hardy『Ramanujan: Twelve Lectures』(1940)、Bays–Hudson, Math. Comp. (2000)。")

story(7, "お茶の時間の出会い", "逸話", "tale", [
    "1972 年 4 月、プリンストン高等研究所の午後のお茶の時間。チャウラが、若いモンゴメリーをダイソンに引き合わせた。",
    {"p": "モンゴメリーが、零点の間隔の統計の式を見せた。", "gap": 10},
    {"p": [("ダイソンはすぐ、", {}), ("「それはランダム行列の固有値の式だ」", {"bold": True}),
           ("という趣旨のことを言った。", {})], "gap": 10}],
    "数論と原子核物理が、紅茶の席でつながった。",
    "モンゴメリー本人の回想（AMS Notices 2021 年 8 月号）。ダイソンの正確な言葉は本人も覚えていない。")

story(8, "ナッシュの講演", "史実＋逸話", "mix", [
    [("史実：", {"bold": True}),
     ("1959 年 2 月 28 日、コロンビア大学で開かれたアメリカ数学会の会合で、ナッシュが「リーマン予想についての型破りな見方」という題で招待講演をした。", {})],
    {"p": [("伝記と証言：", {"bold": True}), ("話はつながらず、聞いていた同僚たちは異変に気づいた。", {})], "gap": 10},
    {"p": "この講演で発病したのではない。症状はそれ以前から出始めていて、入院と診断はその後。", "gap": 10}],
    "病気が周囲に知られるきっかけの一つになった。",
    "AMS Notices 1959 年 2 月号（講演の記録）、Nasar『ビューティフル・マインド』（様子）。")

story(9, "「証明した」と言った大物たち", "史実", "fact", [
    [("ド・ブランジュ：", {"bold": True}),
     ("1984 年にビーベルバッハ予想を証明した一流の数学者。リーマン予想については、証明と称する原稿を何度も自分のサイトに載せた（2004 年など）。認められていない。", {})],
    {"p": [("アティヤ：", {"bold": True}),
           ("フィールズ賞とアーベル賞の両方を取った大御所。2018 年 9 月、ハイデルベルク・ローリエイト・フォーラムで「簡単な証明」を発表した。自分で導入した関数を使い、微細構造定数の話も絡めたが、専門家には受け入れられなかった。", {})], "gap": 12}],
    "大物でも転ぶ。それだけ手ごわい問題だった。",
    "MacTutor「Louis de Branges」、Heidelberg Laureate Forum 2018 の講演動画。")

story(10, "「正しいとしても、ぎりぎり」", "史実", "fact", [
    r"ド・ブリュイン–ニューマン定数 $\Lambda$ を使うと、リーマン予想は「$\Lambda \leq 0$」と同じことになる。",
    {"p": r"2018 年、ロジャースとタオが「$\Lambda \geq 0$」を証明した（論文の掲載は 2020 年）。", "gap": 8},
    {"p": [(r"だから予想が正しいなら、$\Lambda$ はちょうど 0。ニューマンの言い方では", {}), ("「ぎりぎりで正しい」", {"bold": True}), ("。", {})], "gap": 8},
    {"p": "上からの押さえは、2019 年に Polymath（ネット上の共同研究）で 0.22、2021 年の計算結果を入れて 0.2 まで下がった。", "gap": 8}],
    "「ぎりぎり」は比喩。定理としての正式な意味ではない。",
    "Rodgers–Tao, Forum Math. Pi (2020)、Polymath15 arXiv:1904.12438、Platt–Trudgian (2021)。")

story(11, "どこまで確かめたか", "史実", "fact", [
    [("2021 年、プラットとトラジャンが、", {}), (r"虚部の高さ $3\times 10^{12}$ まで", {"bold": True}),
     ("にある非自明な零点が、全部 $1/2$ の線の上にあることを確かめた。", {})],
    {"p": [(r"$3\times 10^{12}$ は個数ではなく高さ。その高さまでの零点は、個数にすると約 12.4 兆個。", {})], "gap": 10},
    {"p": "丸め誤差まで管理した、計算機による厳密な証明。", "gap": 10}],
    "12 兆個並べても、反例は 1 つも出なかった。",
    "Platt–Trudgian, Bull. London Math. Soc. (2021)。")

story(12, "リーマンの最期", "史実", "fact", [
    "1866 年 7 月 20 日、イタリアのマッジョーレ湖畔セラスカ（今のヴェルバーニア市）で、結核のため 39 歳で亡くなった。",
    {"p": "リーマン予想を書いた 1859 年の論文は、生涯で公刊した唯一の数論の論文。", "gap": 10},
    {"p": "論文の言葉は「すべての根が実数であることは、たいへんありそう（sehr wahrscheinlich）」。", "gap": 10}],
    "たった 1 本の数論の論文の、脇道の一文が 167 年の宿題になった。",
    "Riemann (1859)、Dedekind によるリーマンの伝記（Derbyshire『Prime Obsession』で紹介）。")

# おまけ
s = blank(p)
header(s, "おまけ：あと 2 つ", "その 13・14", 15)
card(s, Inches(0.6), Inches(1.85), Inches(5.95), Inches(4.85), "レーマー現象", [
    "1930 年代、レーマーが、異常に近づいた零点の組を見つけた。",
    {"p": "線から外れそうに見えるほど近い。計算で零点を取りこぼしたように見える危うい現象として知られた。", "gap": 8},
    {"p": "その 10 の「ぎりぎり」とつながる話。", "gap": 8}], size=16)
card(s, Inches(6.75), Inches(1.85), Inches(5.95), Inches(4.85), "ハーディの本物の成果", [
    "はがきで遊んでいただけではない。",
    {"p": "1914 年に、「$1/2$ の線の上に非自明な零点が無限個ある」ことを本当に証明している。", "gap": 8},
    {"p": "全部が線の上にあるかまでは、届かなかった。", "gap": 8}], accent=DGRAY, size=16)
footnote(s, "Codex が足すよう勧めた 2 話。")

# 出典
s = blank(p)
header(s, "出典", None, 16)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5), [
    B("Derbyshire『Prime Obsession』(2003)、du Sautoy『素数の音楽』(2003)"),
    B("LMS Newsletter No. 218 (1994)（1948 年の Nature の追悼記事の再録）"),
    B("MacTutor History of Mathematics（Hilbert の言葉、Louis de Branges）"),
    B("Siegel (1932) の英訳 arXiv:1810.05198、turing.org.uk、Odlyzko「Alan Turing and the Riemann Zeta Function」"),
    B("Skewes (1933)、Hardy『Ramanujan: Twelve Lectures』(1940)、Bays–Hudson, Math. Comp. 69 (2000)"),
    B("Montgomery の回想（AMS Notices 2021 年 8 月号）、AMS Notices 1959 年 2 月号、Nasar『ビューティフル・マインド』"),
    B("Rodgers–Tao, Forum of Mathematics Pi (2020)、Polymath15 arXiv:1904.12438"),
    B("Platt–Trudgian, Bull. London Math. Soc. (2021)"),
    {"p": "事実確認：Codex（OpenAI）による逸話ごとの判定を反映した（2026-11-30）。", "gap": 12}], size=15)

p.save(sys.argv[1])
