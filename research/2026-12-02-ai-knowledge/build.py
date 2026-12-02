"""「AI は知の世界をどこまで変えるのか」の資料（動画版、図解を作り直した版）。使い方: build.py <出力.pptx> <図の置き場>"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser(os.environ.get("DECK_SCRIPTS") or "~/.claude/skills/deck-explainer/scripts"))
from deckkit import *  # noqa: F401,F403

out, figs = sys.argv[1], sys.argv[2]
PXI = 1920 / 13.333
FIG = (Inches(86 / PXI), Inches(252 / PXI), Inches(1742 / PXI), Inches(640 / PXI))
B = lambda t, **k: {"p": t, "bullet": True, **k}
p = new_deck()
pages = []

# (場面, 小見出し, 見出し, 下の一言)
PAGES = [
    ("2", "いまの将棋中継", "観客が、AI の答えを先に知っている", "AI の最善の手に、棋士がたどり着けるか。観客はそれを見守っている。"),
    ("2b", "先に言っておく", "この動画の主張", "AI は答えの値段を下げる。数学では、問題を自分で解くことが、人を育て、学びを評価する方法の一つだった。"),
    ("3", "1997〜2019", "盤上で、AI が人間の頂点を越えるまで", "チェスの世界王者、囲碁の世界トップ級の棋士、将棋の名人が、順に AI に敗れた。"),
    ("4", "盤上で起きたこと", "負けたあと、ゲームは終わらなかった", "AI が人間を越えたあとも、人間どうしの対局は続き、将棋の中継では、評価値を手がかりに見る楽しみ方も広がった。"),
    ("5", "評価値の無い世界", "数学は違う、と思われていた", "2026年に入ると、探し当てるだけでなく、新しい結果を出し始めた。"),
    ("6", "ミレニアム問題（懸賞金 100万ドル）", "ナビエ–ストークス方程式：流れはいつか壊れるか", "問い：滑らかに始まった流れが、有限の時間で滑らかでいられなくなることはあるか。"),
    ("6b", "9月〜11月", "2026年秋、AI がミレニアム問題に手をかけた", "先を越される恐れが、整理しきれない成果を早く出させている。"),
    ("7", "2026年11月", "リーマン予想：検査は通った。人間はまだ読み通していない", "機械による正しさの確認と、人間による理解の隔たりが、かつてなく大きく表れた。"),
    ("8", "アンケートと声", "数学者たちの不安", "Sarnak：誰かが新しいアイデアをすばやく持ち去って論文にできるので、誰も共有したがらない。"),
    ("9", "比べてみる", "将棋と数学の違い：審判は誰か", "数学では、AI は審判ではなく、選手として入ってきた。"),
    ("10", "Terence Tao の見方", "証明が足りない時代から、余る時代へ", "数学者の役は、理解し、説明し、問いを選ぶ方へ移るのかもしれない。"),
    ("11", "数学の外で（1）", "物理：道具としては深く入った", "自然界の新しい基本法則を AI が見つけ、広く確かめられた例は、まだはっきりしない。"),
    ("12", "数学の外で（2）", "化学・生物：変化はもっと大きい", "数字の大きい発表ほど、「予測」か「確かめた物」かを分けて読む。"),
    ("13", "数学の外で（3）", "仮説・実験の計画・結果の読み取りを、AI に回させる", "どの例でも、問題を選び、実験し、確かめ、責任を持つのは、まだ人間。"),
    ("14", "整理してみる", "この動画の見立て：道具 → 相棒 → 先を走る", "進み方は分野ごとに違う。ただ、ここで見た例では、確かめやすい所から先に動いている。"),
    ("14b", "主張に戻る", "梯子の下の段を、AI が代わりに登る", "学問でも、人が理解を競い、示す場を、意図して作り直す必要がある。"),
    ("15", "問題提起", "3つの問い", "答えを知る機械の隣で、答えにたどり着こうとする人間の姿に、人は価値を見ているのではないか。"),
]

s = blank(p, NAVY)
rect(s, Inches(0.9), Inches(2.35), Inches(1.4), Inches(0.08), GOLD)
text(s, Inches(0.9), Inches(2.6), Inches(11.8), Inches(1.2), "AI は知の世界をどこまで変えるのか", size=50, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.75), Inches(11.5), Inches(0.8), "チェス・将棋・囲碁から、数学、そして科学へ", size=26, color=PALE)
text(s, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5), "2026-12-02　事実は一次資料と報道で確認（Codex による確認を反映）", size=14, color=LIGHT)
pages.append("1")

for key, kicker, title, one in PAGES:
    s = blank(p)
    header(s, title, kicker, len(pages) + 1)
    s.shapes.add_picture(os.path.join(figs, f"fig_{key}.png"), *FIG)
    text(s, Inches(0.6), Inches(6.55), Inches(11.6), Inches(0.55), one, size=19, color=NAVY, bold=True)
    pages.append(key)

s = blank(p)
header(s, "まとめ", None, len(pages) + 1)
text(s, Inches(0.6), Inches(1.9), Inches(12.1), Inches(4.4), [
    B("AI は答えの値段を下げ、正しさを確かめやすい所から先に進む。"),
    B("盤上では、AI が人間を越えたあとも人間どうしの対局は続き、将棋の中継では、評価値を手がかりに見る楽しみ方も広がった。", gap=14),
    B("数学では、AI が選手として入り、2026年にはミレニアム問題に手をかけた。機械の検証と人間の理解の隔たりが、かつてなく大きく表れた。", gap=14),
    B("数学では、問題を自分で解く過程が人を育ててきた。下の段を AI が登るなら、理解を育て、理解を評価する仕組みが要る。", gap=14)], size=22)
pages.append("16")

s = blank(p)
header(s, "出典", None, len(pages) + 1)
text(s, Inches(0.6), Inches(1.8), Inches(12.1), Inches(5.2), [
    B("盤上：IBM「Deep Blue」、DeepMind の AlphaGo 第4局の解説、聯合ニュース（2019-11-27）、ドワンゴ（電王戦）、テレビ朝日（評価値の歴史、2024）、Chess.com（2026）、Shin ほか PNAS（2023）、藤井聡太のインタビュー"),
    B("数学：DeepMind（IMO 2024・2025）、OpenAI（2025・2026）、Scientific American（2026-05-21）、Anthropic の発表と論文（零点の割合、2026-08）、形式証明の検証の記録（Waterloo 大学、Lean コミュニティ、2026-11）、AP（2026-11-21）、TechCrunch（2026-11-20）、The Next Web（2026-11-21）、Le Monde（2026-09-11）、Clay 研究所の規則と問題文"),
    B("数学者の声と学び：Martingale Foundation「Mathematics in the Age of AI」（2026-10）、フィールズ賞受賞者らの声明（mathandai.org、2026-09-11）、日本学術会議の資料（数理科学分野、学習方法）、Nature の報道（2026-11）、Terence Tao のインタビューと論考（2026）"),
    B("科学：ノーベル財団（2024 物理・化学）、Nature（2022 プラズマ制御、2023 GNoME、2026 AI co-scientist・Robin）、Science（2023 GraphCast）、Nature Medicine（2025 rentosertib）、C&EN（2026-10）"),
    {"p": "作り方：Claude が下書きし、Codex（OpenAI）がウェブの一次資料と報道で事実を確かめた（2026-12-01、12-02）。2026年の出来事の多くは、まだ査読や独立の確認の途中。図は説明のために作った模式図で、盤面・紙の数・印の位置・梯子の並びは例。出典の URL の一覧は、添えた「出典の控え」にある。", "gap": 12}], size=15)
pages.append("17")

p.save(out)
json.dump(pages, open(os.path.join(os.path.dirname(os.path.abspath(out)), "pages.json"), "w"))
print(len(pages), "pages")
