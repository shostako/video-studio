---
name: deck-explainer
description: スライド資料（pptx）と、その資料を読み上げに合わせて動かす解説動画を作る。資料は python-pptx の部品（deckkit）で組み、数字と日本語の間の空白・LibreOffice の和欧文の自動の隙間・数式の組み方（LaTeX と同じ書き方）を部品と検査が守る。動画は、ページの絵を台詞の時刻で並べ、ページの一部を行ごとに現す・図を重ねて動かす・専用の場面を描く（scenes.py）。声は video-mascot の vm voice（手元の Irodori-TTS）、マスコットのワイプも付けられる。「資料を作って解説動画にして」「このスライドを動画にして」「pptx の解説動画」「資料を読み上げる動画」「図や表が動く解説動画」で発動。画面操作の解説は screen-explainer、マスコットの身振りが主役の動画は video-mascot、Veo の場面は video-scene。
---

# 資料から解説動画（deck-explainer）

| 入れるもの | 出てくるもの |
|---|---|
| 話の中身（題材・出典）、台本 | 資料（pptx）、ページの絵、1920×1080 の mp4（声入り）。任意で、左に丸いワイプのマスコットを置いた版 |

道具は `scripts/` にある（以下 `D=~/.claude/skills/deck-explainer/scripts`、Python は `PY=~/.local/share/video-scene/venv/bin/python`）。

| 道具 | 役目 |
|---|---|
| `deckkit.py` | 資料の部品（`new_deck`・`blank`・`header`・`text`・`table`・`card`・`rect` と色）。build のスクリプトで `from deckkit import *` |
| `mixtext.py` | 文字と数式（`$...$`）を混ぜて組む。空白の整理（`tidy`）と、化けた制御文字の検出（`check`）もここ |
| `decklint.py` | 資料の文字の検査（E があれば終了コード 3） |
| `pages.py` | 資料 → 検査 → 自動の隙間を切った PDF → ページの絵 `s-01.png`… と一覧 `grid.png` |
| `deckvid.py` + `dvlib.py` | ページの絵を台詞の時刻で並べて動画にする。動きは `scenes.py`（references/scenes.md） |
| `noautospace.py` | LibreOffice の和欧文の自動の隙間を切って PDF にする（`pages.py` が使う） |

## 準備（機体ごとに初回だけ）

```bash
~/.claude/skills/deck-explainer/scripts/setup.sh          # python-pptx と matplotlib を video-scene の Python に入れる
~/.claude/skills/deck-explainer/scripts/setup.sh --check  # 確かめるだけ
```
LibreOffice（`soffice`）、`pdftoppm`（poppler-utils）、BIZ UDゴシック（`fonts-morisawa-bizud-gothic` か Google Fonts）は setup.sh が入れ方を出す。声には video-mascot の準備（Irodori-TTS）が要る。

## 進め方

1. **中身と台本を決める**。事実は出典で確かめる（必要なら Codex にも事実と図を確かめさせる）。台本は 1 行 6〜9 秒。どの行でどのページを見せ、どの行で何を現すかを決める。
2. **資料を組む**。build のスクリプト（見本 `assets/example/build.py`）を書いて `$PY build.py 資料.pptx`。ページごとに場面の名前を付けて `pages.json` に書く（ページ番号のままでもよい）。
   - 数式は `$...$`、文字列は `r"..."` で書く。数字と日本語の間に空白を入れない（入れても部品が取る）。決まりの全体と理由は references/typesetting.md。
   - 動画で図を重ねる所は、資料の側にも同じ枠と最後の形の図を貼っておく（資料だけで読める）。
3. **ページの絵にする**: `$PY $D/pages.py 資料.pptx pages/` → `cp pages.json pages/`。decklint の E があれば止まる。`pages/grid.png` を Read して全ページを見る。
4. **声を作る**: 作業フォルダを `vm pack <rin|ran> --new ~/.local/share/video-scene/work/<名前>` で作り、`config.voice.lines` に台本を書いて、video-mascot の手順（lint → synth → reading → accent → retry → master）で作る。**声の確認（しない／疑い所だけ／全部）を始めに一度ユーザーに聞く**。作業フォルダに `slides.json`（台詞の行ごとの場面の名前。行の数と同じ長さ）を置く。
5. **動きを書く**: `scenes.py`（references/scenes.md、見本 `assets/example/scenes.py`）。
   - `$PY $D/deckvid.py <作業フォルダ> pages/ scenes.py x --times` で場面の時刻を見る。
   - `--check-covers` で、覆いの縁が線や帯を切っていないかを見る（疑いがあれば終了コード 3）。
   - 項目を順に読み上げる行は、図の項目を `S.word(行, "語")` でその語の時刻に出し、`--check-words` で語が聞き取りに見つかるかを見る。図の並びは読み上げの順（意味のある順）にそろえる。声を作り直したら `words.py` で語の時刻も作り直す。
   - `--still 秒 出力.png ...` で、現す前後・図の動きの途中のコマを Read して確かめる。
6. **書き出す**: `$PY $D/deckvid.py <作業フォルダ> pages/ scenes.py 出力.mp4`。声の確認が済むまで止まる（終了コード 7）。確認の前に通しで見せるなら `--draft`（下書き）。
7. **マスコットを付ける（任意）**: 主動画を `--margin 496`（左に余白、ページを縮めて右へ）で書き出し、video-mascot のワイプの型で重ねる（`vm render <作業フォルダ> --mode alpha --no-events --crop face --out out/mascot_face.webm` → `vm layout 主動画.mp4 <作業フォルダ> --style wipe --mascot out/mascot_face.webm --out 出力.mp4 --full [--chapters 章.json]`）。
   - deckvid は声を `PRE` 秒（既定 1.2）遅らせて始める。マスコットの口と揃えるには、声の行の `start` を全部 `PRE` 秒後ろへずらして `vm voice master` を作り直し（承認もやり直し）、`scenes.py` に `PRE = 0` と書く。こうすると deckvid と vm render が同じ声の時刻で揃う。
8. **確かめて渡す**（下）。資料と動画をユーザーの置き場（デスクトップと Google ドライブ）に置き、大きさが一致することを確かめる。

## Critical: 渡す前に確かめる

- `decklint` の E が 0。W は 1 件ずつ見て、数式で組むべき所なら `$...$` に直す。
- `grid.png` で全ページ。数式の行は `--still` の原寸で、根号の横棒・分数の線・上付きの位置。
- 数字の左右に余白が無い（「2 人」になっていない）。表の中、図の中、場面の絵の中も。
- `--check-covers` が疑い 0。現す前のコマで、見出し・罫・帯が欠けていない。
- `--check-words` が 0 件。列挙を読む場面で、図の項目が読まれる順に、読まれる時刻に出ている。
- 図は、立体にする意味（奥行きが情報を持つ）が無ければ平面で大きく描く。字だけのページを残さない。図の中身（段の名前・数字・局面）は出典か実物に合わせる。
- 最後のコマ（出典）が `END` 秒残り、声が切れていない（`ffprobe` で長さ）。
- 私は音を聞けない。声と動画の通しは、ユーザーに見て聞いてもらう。

## してはいけないこと

- `soffice --convert-to pdf` で直に絵にする（自動の隙間が残る）。`pages.py` を使う。
- 数式を BIZ UD の字（√、²）で並べて済ませる。
- LaTeX の命令を `r"..."` でない文字列に書く（`\times` が TAB に化ける。部品が止めるが、書かない）。
- 声の確認が済む前に、完成として書き出す（`--draft` は下書きだけ）。

## 参照

- references/typesetting.md — 組版の 3 つの決まりと理由、化ける文字、目の確かめ
- references/scenes.md — scenes.py の書き方（覆い・重ねる図・専用の場面・描き足し）
- assets/example/ — 4 ページの見本の資料（数式・表・箇条書き）と場面の書き方
- `research/2026-12-01-deck-explainer/`（リポ）— このスキルの元になった道具（リーマン予想 5 本・四色定理・ゼータの資料と動画、2026-11-30〜12-01）。`scenes_zeta.py`・`scenes_fc.py` は今の書き方に移した実例（元の動画とコマが 1 画素も違わないことを確かめた）
