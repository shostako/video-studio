# 「AI は知の世界をどこまで変えるのか」（2026-12-02、15 分 47 秒、マスコットなし）

deck-explainer で作った解説動画の材料。チェス・将棋・囲碁 → 数学（ナビエ–ストークス、リーマン予想）→ 科学の各分野 → 梯子（人が育つ道）の順に、AI が知の分野の役割をどう入れ替えるかを問う。

| ファイル | 中身 |
|---|---|
| `script.py` | 台本 122 行（場面・字幕・読ませる文・行ごとの seed） |
| `figs2.py` | 図解 17 個（平面で描く。立体はゼータの曲面だけ）。`word_time` で、図を読み上げの語の時刻に合わせる |
| `build.py` | 資料（pptx）を組む |
| `scenes.py` | deckvid.py が読む動きの書き方 |
| `chk_words.py` | 図が合わせる語が、聞き取り（master.words.json）に全部見つかるかを確かめる |
| `zeros100.npy`・`zeta_grid.npz` | ゼータの零点と、\|ζ(s)\| の格子（mpmath で計算した物） |

## 作り方

```bash
PY=~/.local/share/video-scene/venv/bin/python; D=~/.claude/skills/deck-explainer/scripts
W=~/.local/share/video-scene/work/ai-knowledge        # vm pack rin3 --new で作り、script.py の行を config.voice.lines に入れて声を作る
mkdir -p figs v && $PY -c "import figs2; from PIL import Image; [Image.fromarray(f(0, None)).save(f'figs/fig_{k}.png') for k, f in figs2.FIGS.items()]"
$PY build.py v/deck.pptx figs && $PY $D/pages.py v/deck.pptx v/pages && cp v/pages.json v/pages/
$PY ~/.claude/skills/video-mascot/scripts/words.py $W/voice/master.wav $W/voice/master.words.json   # 声を作り直したら必ず
$PY chk_words.py $W                                   # 見つからない語が 0 であること（ページの置き場は AIK_PAGES、既定 v/pages）
$PY $D/deckvid.py $W v/pages scenes.py out.mp4
```

## ユーザーの指摘で直したこと（次に作るときの決まり）

- 立体は、奥行きに意味がある図だけ。最初は 7 つの図を matplotlib の 3D で描き、「立体にして逆に分かりにくくなった」と言われて、ゼータの曲面のほかは全部平面に描き直した。
- 字だけのカードと表のページ（7 ページ）を、全部絵の図解に置き換えた。
- 将棋の盤面は実在の局面にする（横歩取りの出だし。後手が王、先手が玉を 1 枚ずつ）。
- 列挙を読み上げる所は、図の項目を、その語が読まれる時刻に出す。図と声の順が食い違ったら、意味のある順の方に合わせる。
- 図の中身（梯子の段）は出典の言葉で書く。最初の「練習問題・計算・文献探し・小さな補題」は作り物で、出典を問われて答えられなかった。Martingale Foundation の報告書（2026-10）と日本学術会議の資料（数理科学分野、学習方法）に沿って書き直した。主張の章を足したときは、足した分も事実確認に通す。
- 読みと高さ: 漢字やカタカナで崩れる語は、say をひらがなにして聞き比べで選ぶ（「下限」→「かげん」、単独の「リーマン」→「りーまん」）。読点を入れる手は不採用。

事実確認は Codex（ウェブ検索つき）に 2 回通した（事実集めと、台本 v1 の照合）。出典は資料の最後のページにある。

## 第三者の確かめ（review.py）を通した直し（2026-12-02）

渡したあとで、deck-explainer に入れた `review.py` に通した。6 回の確かめで指摘は 38 件。採った物・退けた物と理由は、作業フォルダの `review/factcheck.json`（指摘ごとの `note`）にある。出典の控えは `sources.md`（作業フォルダの物の写し）。

- 台本 11 行を直した（10・24・53・60・105・108・109・110・112・119 行と、55 行は元のまま）。主張の行（10 行目）は、出典が支える数学に絞り、ほかの学問への広げ方は推測として述べる形にした。
- 図: 盤上の年表（AI の強さの曲線をやめ、出来事だけ）、囲碁の手の質（折れ線をやめ、前と後の 2 つの段）、たんぱく質（らせんと板の模式図）、梯子（2 つの群・順不同・凡例）、証明が余る図（数を消す）、将棋の盤面と評価値（例であること）、調査の棒（設問と答えた人の条件）。ゼータの曲面は計算した値（−log10|ζ|）なので残し、何の値かを書いた。
- 退けた指摘: 「速さが限りなく大きくなる」（クレイ研究所の問題文にそのままある）、「数学には評価値が無い」（「と思われていた」の中の文）、主張のページの 3 つの札の並び（動画の主張そのもの）。
- 確かめる役は回ごとに新しい所を見つける（同じページでも、前の回に通った所へ次の回で指摘が付く）。5 回目で新しい指摘が 1 件になった所で止めた。
- 声の作り直しで、`vm voice retry` が 53 行の「下限」を漢字に戻した声を選び、音素は「けげん」だった（issue #137）。「下限」を使わない言い方に変えた。

作り直すときは、`DECK_SCRIPTS`（deck-explainer の scripts の場所。既定は `~/.claude/skills/deck-explainer/scripts`）で道具の場所を替えられる。
