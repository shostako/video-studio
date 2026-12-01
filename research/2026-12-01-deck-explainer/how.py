import sys
from lib import *

p = new_deck()
B = lambda t, lv=0, **k: {"p": t, "bullet": True, "level": lv, **k}


def act(title, sub, num):
    s = blank(p, NAVY)
    rect(s, Inches(0.9), Inches(3.0), Inches(1.0), Inches(0.06), LIGHT)
    text(s, Inches(0.9), Inches(3.2), Inches(11.5), Inches(1.0), title, size=40, color=WHITE, bold=True)
    text(s, Inches(0.9), Inches(4.2), Inches(11.5), Inches(0.8), sub, size=20, color=LIGHT)
    text(s, Inches(12.3), Inches(7.0), Inches(0.8), Inches(0.35), str(num), size=11, color=LIGHT, align=PP_ALIGN.RIGHT)


def quote(s, y, h, en, ja, who, es=19):
    rect(s, Inches(0.6), y, Inches(12.1), h, NAVY)
    text(s, Inches(1.0), y + Inches(0.1), Inches(11.3), h - Inches(0.2), [
        [(en, {"color": WHITE, "bold": True, "size": es})],
        {"p": [(ja, {"color": LIGHT, "size": 16})], "gap": 6},
        *([{"p": [(who, {"color": LIGHT, "size": 12})], "gap": 4}] if who else [])], anchor=MSO_ANCHOR.MIDDLE)


# 1 表紙
s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), LIGHT)
text(s, Inches(0.9), Inches(2.6), Inches(11.8), Inches(1.2), "AI に丸投げで解けたわけじゃない", size=46, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.7), Inches(11.5), Inches(0.8),
     "リーマン予想の証明ができるまでの、ほんとうの話", size=24, color=LIGHT)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5),
     "2026-11-30　作者本人の覚え書きをもとに、Codex の事実確認を反映", size=14, color=LIGHT)

# 2 誤解
s = blank(p)
header(s, "よく聞く 3 つの話、どれも違う", "よくある誤解", 2)
for i, (t, b) in enumerate([
        ("「AI に『解いて』と\n頼んだら解けた」", "その形に近い実験は、8 月に本当にやっている。でも、リーマン予想は解けなかった。"),
        ("「人間が全部考えて、\nAI は清書しただけ」", "これも違う。Claude は重要な着想を出し、終盤には作者本人が「追い越された」と書いている。"),
        ("「AI が人間抜きで、\n自分で証明した」", "公開された資料は、そうは言っていない。作者の問題の見方と方向づけが欠かせなかった。")]):
    x = Inches(0.6 + i * 4.1)
    rect(s, x, Inches(1.9), Inches(3.9), Inches(1.6), WHITE, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + Inches(0.2), Inches(1.9), Inches(3.5), Inches(1.6), t, size=19, color=NAVY, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(1.6), Inches(3.55), Inches(0.7), Inches(0.6), "×", size=34, color=RED, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + Inches(0.1), Inches(4.25), Inches(3.7), Inches(2.4), b, size=16)
footnote(s, "では実際は？　8 月の「丸投げ」と、10〜11 月の「二人三脚」の 2 幕で見ていく。")

act("第 1 幕　とりあえず丸投げしてみた", "2026 年 8 月、「リーマン予想に本気で挑んでみて」", 3)

# 4 8 月の実験
s = blank(p)
header(s, "頼んだのは、数学者ではない社員", "第 1 幕　8 月の実験", 4)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(1.3), [
    [("Anthropic の社員 Jarred Sumner（数学者ではない）が、未公開の研究版 Claude に頼んだ。", {})],
    [("「リーマン予想に、本気で挑んでみて（take a real stab）」", {"bold": True, "color": NAVY, "size": 22})]], size=18)
for i, (n, u, c) in enumerate([("650", "個", "試したアイデア（1 回目）"), ("約 60", "体", "動かしたサブエージェント（2 回目、約 1 日半）"),
                               ("約 3,100万", "トークン", "2 回分の出力の合計")]):
    x = Inches(0.6 + i * 4.1)
    rect(s, x, Inches(3.3), Inches(3.9), Inches(2.1), WHITE, line=LINE)
    text(s, x, Inches(3.4), Inches(3.9), Inches(1.0), [[(n, {"size": 30, "bold": True, "color": NAVY}), (" " + u, {"size": 15, "color": GRAY})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.2), Inches(4.45), Inches(3.5), Inches(0.8), c, size=15, color=GRAY, align=PP_ALIGN.CENTER)
rect(s, Inches(0.6), Inches(5.65), Inches(12.1), Inches(1.0), PALE)
text(s, Inches(0.9), Inches(5.65), Inches(11.6), Inches(1.0),
     [[("人間の入力：", {"bold": True, "color": NAVY}), ("ほぼ「続けて（keep going）」「自分を信じて（believe in yourself）」の励ましだけ。", {})]],
     size=17, anchor=MSO_ANCHOR.MIDDLE)
footnote(s, "出どころ：Anthropic の研究ノート（2026-08-10）。")

# 5 8 月の結末
s = blank(p)
header(s, "結果：本丸は落ちず、でもすごい部分点", "第 1 幕の結末", 5)
text(s, Inches(0.6), Inches(1.8), Inches(5.6), Inches(0.6), [[("リーマン予想そのもの", {"bold": True}), ("：証明できなかった", {"bold": True, "color": RED})]], size=20)
text(s, Inches(0.6), Inches(2.5), Inches(5.6), Inches(3.2), [
    "代わりに出てきたのが、零点の「割合」の新記録。",
    {"p": "非自明な零点のうち、「単純で、しかも $1/2$ の線の上にある」ものの割合の下限を、約 41.6% から 67.25% 超に引き上げた。", "gap": 10},
    {"p": "Anthropic の数学者 Levent Alpöge と Ralph Furman が確かめた。", "gap": 10}], size=16)
# 棒グラフ
gx, gw = Inches(6.7), Inches(5.6)
for i, (lab, v, col) in enumerate([("それまで", 41.6, GRAY), ("8 月の Claude", 67.25, NAVY), ("リーマン予想", 100.0, LIGHT)]):
    y = Inches(2.0 + i * 1.15)
    text(s, gx, y, Inches(1.7), Inches(0.7), lab, size=14, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    bw = int((gw - Inches(3.4)) * v / 100)
    rect(s, gx + Inches(1.8), y + Inches(0.1), bw, Inches(0.5), col)
    text(s, gx + Inches(1.85) + bw, y, Inches(1.9), Inches(0.7), ("100%（全部）" if v == 100 else f"{v}%"),
         size=14, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
text(s, gx, Inches(5.0), gw, Inches(0.5), "割合が 99% になっても、「全部」の証明にはならない。", size=13, color=GRAY)
quote(s, Inches(5.4), Inches(1.45), "“We don’t expect that the techniques Claude used will lead to proving the Riemann hypothesis.”",
      "「Claude が使った技法がリーマン予想の証明につながるとは考えていない」（8 月の技法についての限定した見通し）", "", es=17)

act("第 2 幕　準備してきた人と Claude", "2026 年 10 月 6 日〜11 月 16 日の 6 週間", 6)

# 7 主人公
s = blank(p)
header(s, "学生時代からの「秘密の計画」", "第 2 幕　登場人物", 7)
quote(s, Inches(1.85), Inches(1.75), "“It was my secret in my student days that my plans were for this problem in decades …”",
      "「学生のころ、何十年か先にこの問題に挑むつもりでいたのは秘密だった。だから、使えそうな道具は全部身につけようとした」", "Levent Alpöge の覚え書き", es=18)
card(s, Inches(0.6), Inches(3.85), Inches(5.95), Inches(2.85), "Levent Alpöge", [
    "Anthropic の数学者（数論）。8 月の部分点を確かめた 2 人のうちの 1 人。",
    {"p": "「数十年かけて準備してきた」のではなく、「数十年先を見据えて道具を集めてきた」人。", "gap": 8}], size=16)
card(s, Inches(6.75), Inches(3.85), Inches(5.95), Inches(2.85), "Claude", [
    "Anthropic 社内の研究版。",
    {"p": "8 月の「丸投げ」では本丸に届かなかったのと同じ系統の相手と、今度は専門家が組んだ。", "gap": 8}], accent=DGRAY, size=16)

# 8 分担
s = blank(p)
header(s, "二人三脚の分担", "第 2 幕　どう進めたか", 8)
card(s, Inches(0.6), Inches(1.85), Inches(5.95), Inches(4.4), "Alpöge が持ち込んだもの", [
    B("問題の見方と、強力な類推"),
    B("2 つの違う発想を、簡単な模型（toy setting）で組み合わせる路線", gap=8),
    B("模型に似た「本番の状況」への道案内", gap=8),
    B("数学としての判断", gap=8)], size=17)
card(s, Inches(6.75), Inches(1.85), Inches(5.95), Inches(4.4), "Claude が担ったもの", [
    B("作者の専門の外にある高度な技術（高い階数の群の保型形式など）"),
    B(r"重要な着想の提案（次のページの「$\sqrt{X}$ 段」）", gap=8),
    B("終盤の詰めで、作者を追い越す働き", gap=8),
    B("Lean の形式証明づくり（作者いわく「Claude と私で」）", gap=8)], accent=DGRAY, size=17)
text(s, Inches(0.6), Inches(6.35), Inches(12.1), Inches(0.5), [
    [("“I guided us to the right situation … and then Claude began to leave me in awe.”", {"bold": True, "color": NAVY}),
     ("　（本番の状況へ導いたのは私。そこから Claude が私を驚かせ始めた）", {"color": GRAY, "size": 13})]], size=15)

# 9 作業記録
s = blank(p)
header(s, "6 週間の作業記録：最後の 2 日で 9 個", "第 2 幕　節目の数", 9)
days = [("10/6", 4), ("10/8", 1), ("10/9", 1), ("10/14", 2), ("10/19", 2), ("10/20", 1), ("11/15", 8), ("11/16", 1)]
bx, by, bh = Inches(1.0), Inches(5.3), Inches(3.0)
colw = Inches(1.35)
for i, (d, n) in enumerate(days):
    x = bx + colw * i
    h = int(bh * n / 8)
    rect(s, x + Inches(0.25), by - h, Inches(0.85), h, NAVY if d in ("11/15", "11/16") else GRAY)
    text(s, x, by - h - Inches(0.45), colw, Inches(0.4), str(n), size=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    text(s, x, by + Inches(0.08), colw, Inches(0.4), d, size=14, color=INK, align=PP_ALIGN.CENTER)
rect(s, bx, by, colw * len(days), Inches(0.02), GRAY)
text(s, Inches(0.6), Inches(5.95), Inches(12.1), Inches(0.9), [
    "覚え書きの 20 の節目を日付ごとに数えた。10/6 は「Stepanov の行列式」から始まり、11/16 の項目は 1 語だけ「GRH」（一般化リーマン予想）。",
    "この記録は、Claude が探して作った粗い作業記録で、日付の順には並んでいない。"], size=14, color=GRAY)

# 10 決め手の一行
s = blank(p)
header(s, "数学者が椅子から転げ落ちる一行", "第 2 幕　Claude の一手", 10)
rect(s, Inches(0.6), Inches(1.85), Inches(12.1), Inches(1.6), WHITE, line=LINE)
text(s, Inches(0.9), Inches(1.85), Inches(11.5), Inches(1.6), [
    [("長さ $X$ の素数の和（von Mangoldt の和）に対して、theta lift を何段つなぐか。", {})],
    [("Claude の答え：", {"bold": True}), (r"$\sqrt{X}$ 段", {"bold": True, "color": NAVY, "size": 30}),
     ("　（作者いわく「ほかに何があり得る？」）", {"color": GRAY, "size": 15})]],
    size=18, anchor=MSO_ANCHOR.MIDDLE)
text(s, Inches(0.6), Inches(3.6), Inches(12.1), Inches(1.0),
     "作者は、この一行だけで「同業の数学者を椅子から転げ落ちさせるのに十分」と書いた。こういう場面が「数十回」あったという。証明はこの一手だけで完成したわけではないが、象徴的な着想の 1 つ。",
     size=16)
quote(s, Inches(4.75), Inches(1.95), "“Claude far outpaced me near the finish line. No, Claude flew, and danced, and sparkled near that finish line.”",
      "「ゴール手前で、Claude は私をはるかに追い越した。いや、Claude は飛び、踊り、輝いていた」", "Levent Alpöge の覚え書き")

# 11 完成と公開
s = blank(p)
header(s, "完成、そして「Lean だけ」公開", "第 2 幕の結末", 11)
table(s, Inches(0.6), Inches(1.85), Inches(6.6), [
    ["日付", "出来事"],
    ["11/16", "作業記録の最後の項目「GRH」に到達\n（報道では未明に完成）"],
    ["11/19", "Anthropic の上場。発表はその後に"],
    ["11/20", "Alpöge が発表"],
    ["11/21", "Lean FRO と Mathlib が「正しい」と声明"],
], [1.2, 5.4], size=15, rowh=[0.5, 0.9, 0.65, 0.55, 0.65])
card(s, Inches(7.5), Inches(1.85), Inches(5.2), Inches(4.85), "なぜ Lean だけ？", [
    "人間向けの文章を自動で作ると、巨大で読めない「slop」になる。それを出すのは不適切だと判断した。",
    {"p": [("脚注：", {"bold": True}), ("「もちろん自分で面白がって作ってみたら、25 万ページを超えた」", {})], "gap": 10},
    {"p": "本人は、これから理解して、伝えて、きちんと書くつもりだと書いている。", "gap": 10}], accent=DGRAY, size=15)
footnote(s, "Lean で正しいと確かめられたことと、人間が中身を理解して説明できることは、別の段階。")

# 12 評価
s = blank(p)
header(s, "周りはどう見たか", "報道と専門家", 12)
card(s, Inches(0.6), Inches(1.85), Inches(5.95), Inches(4.85), "WSJ の報道", [
    "Claude は自律的に動いていたのではない。Alpöge の長年の準備と深い理解が、モデルを正しい方向へ導いた、という趣旨。",
    {"p": "人と機械が組んで、どちらか単独ではできなかった発見をする「ケンタウロス型の科学（centaur science）」の例として紹介した。", "gap": 10}],
    size=16)
card(s, Inches(6.75), Inches(1.85), Inches(5.95), Inches(4.85), "慎重な声", [
    "Peter Sarnak は別の報道で、人間が説明できる形になるまでは「証明」より「検証」と呼びたい、という見方を示した。",
    {"p": "Granville と Radziwiłł は、文書の分かりやすさと、人間の理解の不足を批判した。", "gap": 10}],
    accent=DGRAY, size=16)

# 13 まとめ
s = blank(p)
header(s, "まとめ：丸投げでも、清書係でもない", "まとめ", 13)
table(s, Inches(0.6), Inches(1.8), Inches(12.1), [
    ["よく聞く話", "実際"],
    ["AI に一言「解いて」と頼んだら解けた", ("近い実験は 8 月にあったが、リーマン予想は解けなかった（大きな部分点は出た）", {"color": RED})],
    ["人間が全部考え、AI は計算や清書だけ", ("Claude は専門外の技術を担い、重要な着想を出し、終盤は作者を追い越した", {"color": RED})],
    ["AI が人間抜きで自分で証明した", ("作者の問題の見方、類推、方向づけ、数学の判断が欠かせなかった", {"color": RED})],
], [4.6, 7.5], size=15, rowh=[0.5, 0.8, 0.8, 0.8])
rect(s, Inches(0.6), Inches(5.2), Inches(12.1), Inches(1.5), NAVY)
text(s, Inches(0.9), Inches(5.2), Inches(11.5), Inches(1.5), [
    [("数十年先を見据えて準備してきた専門家が方角と類推を持ち込み、2 人で混乱の中を探った。", {})],
    [("終盤は、AI が人間の専門の外にある技術の山を越えた。約 6 週間の二人三脚。", {"color": LIGHT})]],
    size=18, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)

# 14 審査
s = blank(p)
header(s, "下書きと審査で変わった所", "Claude と Codex", 14)
table(s, Inches(0.6), Inches(1.8), Inches(12.1), [
    ["項目", "Claude の下書き", "Codex の審査を受けて"],
    ["67.25%", "線上にある零点の割合", "「単純で、しかも線上にある」零点の割合の下限"],
    ["8 月の規模", "650 のアイデア、60 のエージェント（1 回の実験のように）", "1 回目に 650 のアイデア、2 回目に約 60 体。トークンは 2 回の合計"],
    ["準備", "何十年も準備してきた専門家", "数十年先を見据えて準備してきた専門家（本人は 34 歳）"],
    ["方向づけ", "専門家が地図と方向を決めた", "「地図」は言い過ぎ。方角と類推を持ち込み、2 人で混乱の中を探った"],
    ["作業記録", "日付つきの年表", "Claude が作った粗い作業記録。日付の順ではない"],
    ["Sarnak", "「人と AI の協働の勝利」と呼んだ", "誤り。Sarnak はむしろ慎重。WSJ の「centaur science」と混同していた"],
    ["11/16 未明", "覚え書きの記述として", "覚え書きに時刻は無い。報道による"],
], [2.0, 4.6, 5.5], size=12, rowh=[0.45, 0.55, 0.65, 0.55, 0.65, 0.55, 0.65, 0.5])

# 15 出典
s = blank(p)
header(s, "出典", None, 15)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5), [
    B("Levent Alpöge の覚え書き（alpo.ge/remark.pdf、4 ページ）"),
    B("Anthropic の研究ノート（anthropic.com/research/riemann-zeta、2026-08-10）"),
    B("Lamzouri, arXiv:2609.02882（67.25% の結果の紹介）"),
    B("Wikipedia「Alpöge's proof of the Riemann hypothesis」（2026-11 閲覧）"),
    B("The Wall Street Journal の報道（2026-11）"),
    {"p": "作り方：Claude が下書きを書き、Codex（OpenAI）が一次資料と照らして事実確認し、その結果を合わせて作り直した（2026-11-30）。", "gap": 12}], size=15)

p.save(sys.argv[1])
