"""資料と台本を、渡す前に第三者の目に通す。結果は <フォルダ>/review/ に残り、deckvid.py は確かめが済むまで完成を書き出さない。

  titles  <資料.pptx>            ページのタイトルだけを順に出す（タイトルだけ読んで話が通るかを見る）
  sources <フォルダ>             資料と台本に出てくる数字が、出典の控え（sources.md）にあるかを照らす（無い数字があれば終了コード 3）
  codex   <フォルダ>             Codex（ウェブ検索つき・読むだけ）に、事実・出典・図・話の流れを確かめさせる
  status  <フォルダ>             確かめていない行とページ、閉じていない指摘、控えに無い数字を出す（あれば終了コード 3）
  settle  <フォルダ> [番号 ...]  指摘を閉じる。直した行を確かめ直さずに受け入れるなら --lines 12,13 / --pages 4
                                 （出典の控えの誤字や書式の直しは --sources）。--note は必須
  skip    <フォルダ> "理由"      確かめを省く理由を残す（--undo で取り消す）

<フォルダ> は動画の作業フォルダ（config.json の voice.lines が台本）。資料だけを確かめるなら、どのフォルダでもよい。
  --deck 資料.pptx     資料（一度渡すと覚える）
  --sources sources.md 出典の控え（既定は <フォルダ>/sources.md）。1 行に 1 つ、数字・何の数字か・出典名・URL・時点
  --script 台本.txt    台本を 1 行ずつ書いたファイル。config.json に台本がまだ無い間だけ使う（台本が入ったら config.json を読む）
codex だけのオプション:
  --pages ページの置き場  pages.py が作ったページの絵（s-01.png …）を見せる。図の中身を確かめさせるのに要る。見せないなら --no-images
  --image 絵.png          追加で見せる絵（動画の途中のコマなど。何枚でも）
  --focus "…"             特に見てほしい所（文か、ファイルの名前）
  --only-changed          前に確かめたあとで変わった行とページだけを確かめさせる（ほかは文脈として渡す）
  --timeout 秒            既定 1800

確かめる役は codex（PATH か ~/.nvm の下）。別の道具に替えるなら環境変数 DECK_REVIEW_CMD に、依頼文を標準入力で受けて
答えの JSON を標準出力に出すコマンドを書く（DECK_REVIEW_DIR に依頼文・答えの形 schema.json・絵の置き場が入る）。
codex の推論の強さは DECK_REVIEW_EFFORT（既定 medium）、モデルは DECK_REVIEW_MODEL（書かなければ Codex の既定）。
実際に動いたモデルと強さは、status の「最後の確かめ」の行に出る。"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

KINDS = ["誤り", "不正確", "言い過ぎ", "誤解を招く", "出典なし", "図", "食い違い", "構成"]
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["findings", "flow", "missing", "summary"],
    "properties": {
        "findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["where", "kind", "problem", "fix", "urls"],
            "properties": {"where": {"type": "string"}, "kind": {"type": "string", "enum": KINDS},
                           "problem": {"type": "string"}, "fix": {"type": "string"},
                           "urls": {"type": "array", "items": {"type": "string"}}}}},
        "flow": {"type": "string"}, "missing": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"}}}


# ---------- 資料と台本を読む ----------

_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def _el_hash(el, part):
    """XML の要素と、そこから関係（r:id など）でつながる内部の部品の中身の指紋"""
    from lxml import etree
    h = hashlib.sha1(etree.tostring(el))
    rels = part.rels
    for e in el.iter():
        for k, v in e.attrib.items():
            if k.startswith(_REL) and v in rels and not rels[v].is_external:
                h.update(rels[v].target_part.blob)
    return h.hexdigest()[:12]


def _xml_hash(sh):
    """図形の XML と、そこからつながる別の部品（グラフの数値、SmartArt のデータ、絵）の中身の指紋。
    グラフは数値が別の部品にあるので、図形の XML だけでは値の直しが分からない"""
    return _el_hash(sh._element, sh.part)


def _under_hash(slide):
    """図形の下にある物の指紋: スライドの背景（背景の絵も）と、レイアウト・マスターの中身（そこに置いた絵も）。
    背景やマスターに置いた図を差し替えても、ページが変わったと分かる"""
    out = []
    bg = slide._element.cSld.find("{http://schemas.openxmlformats.org/presentationml/2006/main}bg")
    if bg is not None:
        out.append(_el_hash(bg, slide.part))
    lay = slide.slide_layout
    for obj in (lay, lay.slide_master):
        out.append(_el_hash(obj._element.cSld, obj.part))
    return out


def _shape_items(shapes):
    """箱を (上, 左, 種類, 名前, 字の大きさ, 中身) にする。種類は text / table / pic（中身は絵と置き方の指紋）/
    vec（字の無い図形・線・矢印。中身は形と位置と向きの指紋。矢印の向きを変えただけでもページが変わったと分かる）"""
    for sh in shapes:
        name, top, left = sh.name or "", sh.top or 0, sh.left or 0
        if sh.shape_type == 6:                       # グループ。回転や反転はグループの側に付くので、その置き方も指紋に入れる
            from lxml import etree
            yield top, left, "vec", name, 0, hashlib.sha1(etree.tostring(sh._element.grpSpPr)).hexdigest()[:12]
            yield from _shape_items(sh.shapes)
            continue
        if getattr(sh, "has_table", False) and sh.has_table:
            rows = [" | ".join(c.text_frame.text.replace("\n", " ") for c in row.cells) for row in sh.table.rows]
            yield top, left, "table", name, 0, "\n".join(rows)
        elif sh.shape_type == 13:                    # 絵。deckkit が数式入りの文字を絵にした物は、元の文字が代替テキストにある
            descr = sh._element.nvPicPr.cNvPr.get("descr")
            m = re.match(r"deck-text-([\d.]+)$", name)
            if descr and (m or name == "deck-title"):
                yield top, left, "text", name, float(m.group(1)) if m else 0, descr
            else:
                # 絵の中身に加えて、置き方（位置・大きさ・回転・反転・切り抜き）も指紋に入れる。同じ絵を回しただけでも変わったと分かる
                yield top, left, "pic", name, 0, hashlib.sha1(sh.image.blob).hexdigest()[:12] + _xml_hash(sh)
        elif getattr(sh, "has_text_frame", False) and sh.has_text_frame and sh.text_frame.text.strip():
            sizes = [r.font.size.pt for p in sh.text_frame.paragraphs for r in p.runs if r.font.size]
            yield top, left, "text", name, max(sizes, default=0), sh.text_frame.text
        else:
            yield top, left, "vec", name, 0, _xml_hash(sh)


def read_deck(path):
    """ページごとの {n, title, text, pics}。ページ番号の箱は外す。タイトルは deckkit の印（deck-title）、
    印が無ければいちばん大きい字の箱（同じ大きさなら上の箱）"""
    from pptx import Presentation
    pages = []
    for n, slide in enumerate(Presentation(path).slides, 1):
        items = sorted(_shape_items(slide.shapes), key=lambda i: (i[0], i[1]))
        items = [i for i in items if not (i[3] == "deck-pagenum" or (i[2] == "text" and i[5].strip() == str(n)))]
        texts = [i for i in items if i[2] in ("text", "table")]
        title = next((i[5] for i in texts if i[3] == "deck-title"), None)
        if title is None:
            sized = [i for i in texts if i[2] == "text" and i[4]]
            title = max(sized, key=lambda i: i[4])[5] if sized else None
        pages.append({"n": n, "title": " ".join(title.split()) if title else None,
                      "text": "\n".join(i[5] for i in texts), "pics": [i[5] for i in items if i[2] == "pic"],
                      "vec": [i[5] for i in items if i[2] == "vec"] + _under_hash(slide)})
    return pages


def read_lines(d, script=None):
    """台本の行（字幕の文）と、行ごとの場面の名前（slides.json があれば）。
    config.json に台本（voice.lines）があれば、必ずそれを読む（声を作るのはこの台本なので）。
    script（1 行に 1 つのファイル）は、config.json に台本がまだ無い間だけ使う"""
    lines = []
    p = os.path.join(d, "config.json")
    if os.path.exists(p):
        v = json.load(open(p, encoding="utf-8")).get("voice", {}).get("lines", [])
        lines = [(x.get("text", "") if isinstance(x, dict) else str(x)).strip() for x in v]
    if not lines and script and os.path.exists(script):
        lines = [ln.strip() for ln in open(script, encoding="utf-8") if ln.strip()]
    scenes = None
    p = os.path.join(d, "slides.json")
    if os.path.exists(p):
        s = json.load(open(p, encoding="utf-8"))
        scenes = s if len(s) == len(lines) else None
    return lines, scenes


def _h(*parts):
    return hashlib.sha1("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]


def scene_pages(pages_dir):
    """ページごとの場面の名前の表（<ページの置き場>/pages.json）。無ければ None（場面の名前＝ページの番号）"""
    p = os.path.join(pages_dir, "pages.json") if pages_dir else None
    return [str(x) for x in json.load(open(p, encoding="utf-8"))] if p and os.path.exists(p) else None


def names_for(d, st, pages_dir=None):
    """場面の名前の表を引く。
    書き出すページの置き場が渡されたら、そこの pages.json だけを見る（書き出しと同じ。無ければ場面の名前＝ページの番号）。
    渡されないとき（settle・status・絵を見せない確かめ）は、前に確かめに使った置き場 → 資料の隣（build が書く所）→ 作業フォルダ、の順に探す。
    置き場の pages.json は資料の隣の物の写しなので、ふつうは同じ表に行き着く。置き場に写し忘れると、書き出しの止まり所で行が未確認になる"""
    if pages_dir:
        return scene_pages(pages_dir)
    deck = st.get("deck")
    for c in (st.get("pages_dir"), os.path.dirname(deck) if deck else None, d):
        names = scene_pages(c)
        if names:
            return names
    return None


def line_pages(scenes, names, npages, nlines):
    """行ごとの、見せるページの番号（引けなければ None）。引き方は書き出し（dvlib.page_no）と同じ:
    pages.json に名前があればその番号、無ければ名前が数字ならその番号"""
    out = []
    for i in range(nlines):
        sc, n = (None if not scenes else str(scenes[i])), None
        if sc is not None:
            n = names.index(sc) + 1 if names and sc in names else (int(sc) if sc.isdigit() else None)
            if n is not None and not 1 <= n <= npages:
                n = None
        out.append(n)
    return out


def line_hashes(lines, scenes, fps=None, names=None):
    """行の指紋。字幕の文、その行で見せる場面（slides.json）、その場面が指すページの中身（fps＝ページの指紋を順に並べた物）。
    文が同じでも、場面の割り当て・場面とページの対応・ページの並びを変えると別の図と組むことになるので、確かめ直す"""
    fps = fps or []
    lp = line_pages(scenes, names, len(fps), len(lines))
    return [_h(" ".join(t.split()), "" if not scenes else str(scenes[i]), fps[lp[i] - 1] if lp[i] else "") for i, t in enumerate(lines)]


def deck_fps(pages):
    return [page_hash(p) for p in pages or []]


def source_lines(text):
    """出典の控えの、空でない行（空白をそろえた形）"""
    return [" ".join(ln.split()) for ln in (text or "").splitlines() if ln.strip()]


def page_hash(pg):
    return _h(" ".join(pg["text"].split()), *pg["pics"], "|", *pg.get("vec", []))


# ---------- 数字と出典の控え ----------

_MULT = {"千": 1e3, "万": 1e4, "億": 1e8, "兆": 1e12}
_NUM = re.compile(r"(?<![\dA-Za-z.])(\d+(?:\.\d+)?)([千万億兆]*)([割倍%]?)")


def numbers(text, every=False):
    """文の中の数字を (見た目, 値) で出す。「3,400万」は 3400 万、全角は半角にして読む。
    数式（$...$）の中と、1 桁の整数（「3つ」「2人」。割・倍・% が付く物は残す）は数えない。every=True なら 1 桁も出す"""
    t = unicodedata.normalize("NFKC", text)
    t = re.sub(r"\$[^$]*\$", " ", t)
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    out = []
    for m in _NUM.finditer(t):
        digits, mult, unit = m.groups()
        v = float(digits)
        for ch in mult:
            v *= _MULT[ch]
        if not every and not mult and not unit and "." not in digits and v < 10:
            continue
        out.append((m.group(0), round(v, 6)))
    return out


def missing_numbers(pages, lines, sources_text):
    """出典の控えに無い数字。[(場所, 見た目, 前後の文)]。場所は L12（台本の行）か P4（資料のページ）"""
    have = {v for _, v in numbers(sources_text, every=True)}
    out, seen = [], set()
    for where, text in [(f"P{p['n']}", p["text"]) for p in pages] + [(f"L{i}", t) for i, t in enumerate(lines, 1)]:
        flat = unicodedata.normalize("NFKC", " ".join(text.split()))
        for tok, v in numbers(text):
            if v in have or (where, tok) in seen:
                continue
            seen.add((where, tok))
            k = flat.find(tok)
            out.append((where, tok, flat[max(k - 12, 0):k + len(tok) + 12] if k >= 0 else ""))
    return out


# ---------- 記録 ----------

def _state_path(d):
    return os.path.join(d, "review", "factcheck.json")


def load(d):
    p = _state_path(d)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def save(d, st):
    p = _state_path(d)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def _new():
    return {"version": 1, "deck": None, "sources": None, "script": None, "skip": None,
            "lines": {}, "pages": {}, "srclines": {}, "findings": [], "runs": [], "accepted": []}


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def _inputs(d, st):
    """今の資料・台本・控え。(pages, lines, scenes, src, notes, lost)。
    確かめに使った資料か控えが見つからなければ lost に入れる（比べられないので、止まり所は通さない）"""
    notes, lost = [], []
    pages = None
    if st.get("deck"):
        if os.path.exists(st["deck"]):
            pages = read_deck(st["deck"])
        else:
            lost.append(f"資料が見つからない（{st['deck']}）。review.py sources <フォルダ> --deck で渡し直す")
    script = st.get("script")
    lines, scenes = read_lines(d, script)
    if script and read_lines(d)[0]:
        notes.append(f"config.json に台本があるので、そちらで比べた（前に渡した台本のファイルは使わない: {script}）")
    elif script and not os.path.exists(script):
        notes.append(f"台本のファイルが見つからない: {script}")
    src = None
    sp = st.get("sources") or os.path.join(d, "sources.md")
    if os.path.exists(sp):
        src = open(sp, encoding="utf-8").read()
    else:
        lost.append(f"出典の控えが見つからない（{sp}）。review.py sources <フォルダ> --sources で渡し直す")
    return pages, lines, scenes, src, notes, lost


def _export_fps(pages, pages_dir):
    """ページの指紋の並び。書き出しに使う絵の置き場が渡されたら、そこの記録（pages.stamp.json）の並びを使う
    （並べ替えた資料から作った絵で書き出すと、行と組むページが変わるので）。無ければ資料の並び"""
    p = os.path.join(pages_dir, "pages.stamp.json") if pages_dir else None
    if p and os.path.exists(p):
        return json.load(open(p, encoding="utf-8")).get("pages") or deck_fps(pages)
    return deck_fps(pages)


def check(d, st=None, pages_dir=None):
    """今の中身と記録を比べる。{lines, pages, open, nosrc, notes, skip}"""
    st = st or load(d)
    if st is None:
        return None
    pages, lines, scenes, src, notes, lost = _inputs(d, st)
    r = {"skip": st.get("skip"), "notes": notes, "lost": lost,
         "lines": [i for i, h in enumerate(line_hashes(lines, scenes, _export_fps(pages, pages_dir),
                                                       names_for(d, st, pages_dir)), 1) if h not in st["lines"]],
         "pages": [p["n"] for p in pages or [] if page_hash(p) not in st["pages"]],
         "open": [f for f in st["findings"] if f["state"] == "open"],
         "nosrc": missing_numbers(pages or [], lines, src) if src is not None else [],
         # 確かめのあとで足した・変えた出典の控えの行。控えに数字を足すだけで照合を通せてしまうので、足した行も確かめさせる
         "srcnew": [ln for ln in source_lines(src) if _h(ln) not in st.get("srclines", {})]}
    return r


def _span(nums, limit=12):
    s = ", ".join(str(n) for n in nums[:limit])
    return s + (" …" if len(nums) > limit else "")


def file_hash(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:16]


def pages_problem(st, pages_dir):
    """書き出しに使うページの絵が、確かめた資料の物かを見る。問題の文のリスト。
    絵の置き場の pages.stamp.json（pages.py が残す。ページの指紋と絵のファイルの指紋）を、確かめの記録と照らす"""
    p = os.path.join(pages_dir, "pages.stamp.json")
    if not os.path.exists(p):
        return ["ページの絵に、どの資料から作ったかの記録が無い（pages.py を流し直す）"]
    stamp = json.load(open(p, encoding="utf-8"))
    out = []
    bad = [i for i, h in enumerate(stamp.get("pages", []), 1) if h not in st.get("pages", {})]
    if bad:
        out.append(f"確かめていない資料から作ったページの絵 {len(bad)} 枚（{_span(bad)}）")
    png = stamp.get("png", [])
    moved = [i for i, h in enumerate(png, 1)
             if not os.path.exists(os.path.join(pages_dir, f"s-{i:02d}.png")) or file_hash(os.path.join(pages_dir, f"s-{i:02d}.png")) != h]
    if moved:
        out.append(f"pages.py が作ったあとで変わったページの絵 {len(moved)} 枚（{_span(moved)}）")
    # 記録に無い絵（あとから置いた s-NN.png）も、書き出しが使えてしまうので通さない
    n = min(len(stamp.get("pages", [])), len(png))
    extra = sorted(int(m.group(1)) for m in (re.match(r"s-(\d+)\.png$", f) for f in os.listdir(pages_dir)) if m and int(m.group(1)) > n)
    if extra:
        out.append(f"pages.py の記録に無いページの絵 {len(extra)} 枚（{_span(extra)}）")
    return out


def problem(d, pages_dir=None):
    """deckvid.py の止まり所。完成を書き出してよければ None、だめなら理由の文。
    pages_dir を渡すと、書き出しに使うページの絵が、確かめた資料の物かも見る"""
    r = check(d, pages_dir=pages_dir)
    if r is None:
        return "事実の確認（review.py codex）をまだ通していない"
    if r["skip"]:
        return None
    parts = list(r["lost"])
    if pages_dir:
        parts += pages_problem(load(d), pages_dir)
    if r["lines"]:
        parts.append(f"確かめていない行 {len(r['lines'])} 行（{_span(r['lines'])}）")
    if r["pages"]:
        parts.append(f"確かめていないページ {len(r['pages'])} 枚（{_span(r['pages'])}）")
    if r["open"]:
        parts.append(f"閉じていない指摘 {len(r['open'])} 件")
    if r["nosrc"]:
        parts.append(f"出典の控えに無い数字 {len(r['nosrc'])} 個")
    if r["srcnew"]:
        parts.append(f"確かめのあとで足した・変えた出典の控え {len(r['srcnew'])} 行")
    return ("事実の確認が済んでいない: " + "、".join(parts)) if parts else None


# ---------- 依頼文 ----------

def _prior_section(prior, limit=60):
    """前の回までの指摘を、依頼文に載せる形にする。開いている物は全部、閉じた物は新しい方から limit 件まで。
    載せないと、確かめる役は同じ指摘を別の番号で繰り返す（旧PC で、開いた指摘 5 件のまま流し直すと、新しい 5 件のうち 4 件が重複した）"""
    if not prior:
        return []
    cut = lambda t, n: (t[:n] + "…") if len(t) > n else t
    opened = [f for f in prior if f["state"] == "open"]
    closed = [f for f in prior if f["state"] != "open"][-limit:]
    L = ["## 前の回までの指摘（同じ指摘を繰り返さない）",
         "下の指摘は、もう記録にある。同じ所への同じ指摘は書かない。新しい誤りと、下の「扱い」に誤りがある物だけを書く"
         "（扱いに異論があるときは、根拠の URL を付けて、どこが誤りかを書く）。"]
    if opened:
        L += ["まだ閉じていない指摘:"] + [f"- #{f['id']} {f['where']} [{f['kind']}] {cut(f['problem'], 140)}" for f in opened]
    if closed:
        L += ["閉じた指摘と、その扱い:"]
        L += [f"- #{f['id']} {f['where']} [{f['kind']}] {cut(f['problem'], 90)} → 扱い: {cut(f.get('note') or '', 160)}" for f in closed]
    return L + [""]


def build_prompt(pages, lines, scenes, src, nosrc, targets, images, focus, today, srcnew=(), lpages=None, prior=()):
    L = [f"# 依頼：解説資料と台本を、第三者として確かめる（今日は {today}）", "",
         "日本語で答える。ファイルは書き換えない（読むだけ）。ウェブ検索で、一次資料（論文・公式の発表・公式の文書）と"
         "信頼できる報道に当たって確かめる。あなたの知識より新しい出来事を含むので、日付のある事実は必ず検索する。",
         "あなたは作り手ではない第三者として読む。作り手の言い分や、出典の控えに合わせなくてよい。", "",
         "## 確かめること",
         "1. 事実: 年・数値・人名・肩書き・引用文・誰の言葉か。誤り、不正確、言い過ぎ、誤解を招く言い方を挙げる。"
         "出どころの分からない有名な引用は、そう判定する。",
         "2. 出典: 下の「出典の控え」が、その数字や主張を本当に支えているかを、出典を開いて確かめる。"
         "控えに無い主張は自分で出典を探し、見つからなければ「出典なし」とする。",
         "3. 図: 添付のページの絵の、図の中身（項目の名前、並びの順、数字、実在の物の形）が正しいか。"
         "図の並びや段の名前に、よりどころがあるか。作り手の思いつきに見える分類や順番は「出典なし」とする。",
         "4. 食い違い: 台本と資料で、数字・名前・順番が違う所。",
         "5. 話の流れ: 「ページのタイトル」だけを順に読んで話が通るか。持ち上げすぎ、あおりすぎの偏りが無いか。", ""]
    if targets is not None:
        tl, tp = targets
        L += ["## 今回確かめる範囲",
              f"前に確かめたあとで変わった所だけを確かめる。台本の行: {_span(tl, 999) or 'なし'}。資料のページ: {_span(tp, 999) or 'なし'}。",
              "ほかの行とページは前に確かめてあり、文脈として載せている。指摘は、この範囲の物だけを書く。", ""]
        if srcnew:
            L += ["## 出典の控えの、前の確かめのあとで足した・変えた行（出典を開いて、その主張や数字を本当に支えているかを確かめる）"]
            L += [f"- {ln}" for ln in srcnew] + [""]
    if focus:
        L += ["## 特に見てほしい所", focus.strip(), ""]
    L += _prior_section(list(prior))
    L += ["## 答えの形",
          "findings に、問題のある所だけを 1 件ずつ書く。問題の無い行やページは書かない。",
          "- where: 台本の 12 行目なら L12、資料の 4 ページ目なら P4、全体の話なら ALL。1 件に 1 か所。",
          f"- kind: {'・'.join(KINDS)} のどれか。",
          "- problem: 何がどう違うか。根拠を短く。",
          "- fix: 直した文案（そのまま差し替えられる形）。図なら、どう描き直すか。",
          "- urls: 根拠の URL。",
          "flow に、タイトルの通し読みの評（話が通るか、どこで切れるか）を書く。missing に、抜けている大事な事実を書く。"
          "summary に、全体の評を 2〜3 文で書く。", ""]
    L += ["## 出典の控え（作り手が書いた物）", src.strip() or "（空）", ""]
    if nosrc:
        L += ["## 出典の控えに無い数字（道具が照らした結果。特に確かめる）"]
        L += [f"- {w}: {tok}（…{ctx}…）" for w, tok, ctx in nosrc]
        L += [""]
    if pages:
        L += ["## ページのタイトル（順に）"] + [f"P{p['n']}  {p['title'] or '（タイトルなし）'}" for p in pages] + [""]
        L += ["## 資料の文字（ページごと。$...$ は数式）"]
        for p in pages:
            L += [f"### P{p['n']}" + (f"（図の絵 {len(p['pics'])} 枚）" if p["pics"] else ""), p["text"].strip() or "（文字なし）", ""]
    if images:
        L += ["## 添付の絵（順に）"] + [f"{i}. {label}" for i, (label, _) in enumerate(images, 1)] + [""]
    elif pages and any(p["pics"] for p in pages):
        L += ["## 添付の絵", "無い。図の中身は確かめられないので、その旨を summary に書く。", ""]
    if lines:
        L += ["## 台本（読み上げ。行番号つき。[場面 名前 → P番号] は、その行のあいだ画面に出す資料のページ）"]
        lp = lpages or [None] * len(lines)
        L += [f"L{i}. " + (f"[場面 {scenes[i - 1]}" + (f" → P{lp[i - 1]}" if lp[i - 1] else "") + "] " if scenes else "") + t
              for i, t in enumerate(lines, 1)]
        L += [""]
    return "\n".join(L)


# ---------- 確かめる役を呼ぶ ----------

def _codex_bin():
    b = shutil.which("codex")
    if b:
        return b
    c = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/codex")))
    return c[-1] if c else None


def _parse(text):
    """答えの JSON を取り出す。前後に文や ``` が付いていても読む"""
    for cand in [text] + re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)[::-1] + \
            ([text[text.find("{"):text.rfind("}") + 1]] if "{" in text and "}" in text else []):
        try:
            d = json.loads(cand)
        except ValueError:
            continue
        if isinstance(d, dict) and isinstance(d.get("findings"), list):
            return d
    return None


def run_reviewer(rundir, prompt, images, timeout):
    """依頼文を渡して、答えの dict を返す。失敗したら (None, 理由)"""
    rundir = os.path.abspath(rundir)                 # 役は rundir で動くので、渡すパスは全部絶対にする
    images = [os.path.abspath(p) for p in images]
    open(os.path.join(rundir, "prompt.md"), "w", encoding="utf-8").write(prompt)
    schema = os.path.join(rundir, "schema.json")
    json.dump(SCHEMA, open(schema, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    answer, log = os.path.join(rundir, "answer.json"), os.path.join(rundir, "run.log")
    env = dict(os.environ)
    custom = os.environ.get("DECK_REVIEW_CMD")
    if custom:
        env.update(DECK_REVIEW_DIR=rundir, DECK_REVIEW_SCHEMA=schema, DECK_REVIEW_IMAGES="\n".join(images))
        name = "DECK_REVIEW_CMD（" + os.path.basename(custom.split()[0]) + "）"
        cmd, shell, out = custom, True, open(answer, "w", encoding="utf-8")
    else:
        codex = _codex_bin()
        if not codex:
            return None, "codex が見つからない（PATH か ~/.nvm の下）。別の道具を使うなら DECK_REVIEW_CMD"
        env["PATH"] = os.path.dirname(codex) + os.pathsep + env.get("PATH", "")
        name = "codex"
        # 推論の強さとモデルは、PC ごとの ~/.codex/config.toml の既定に任せない（PC で確かめの深さが変わるので）。
        # 強さは DECK_REVIEW_EFFORT（既定 medium）、モデルは DECK_REVIEW_MODEL（書かなければ Codex の既定）
        effort = os.environ.get("DECK_REVIEW_EFFORT") or "medium"
        cmd = [codex, "--search", "exec", "-s", "read-only", "--skip-git-repo-check",
               "-c", f'model_reasoning_effort="{effort}"']
        if os.environ.get("DECK_REVIEW_MODEL"):
            cmd += ["-m", os.environ["DECK_REVIEW_MODEL"]]
        cmd += ["--output-schema", schema, "-o", answer]
        for im in images:
            cmd += ["-i", im]
        cmd += ["--", "-"]
        shell, out = False, open(log, "w", encoding="utf-8")
    try:
        with out, open(log, "a", encoding="utf-8") as err:
            r = subprocess.run(cmd, shell=shell, input=prompt, text=True, stdout=out,
                               stderr=subprocess.STDOUT if not custom else err, cwd=rundir, env=env, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"{name} が {timeout} 秒で終わらなかった（--timeout で延ばせる）"
    text = open(answer, encoding="utf-8").read() if os.path.exists(answer) else ""
    d = _parse(text)
    if r.returncode != 0 or d is None:
        tail = "".join(open(log, encoding="utf-8", errors="replace").readlines()[-8:]) if os.path.exists(log) else ""
        why = f"{name} が終了コード {r.returncode} で終わった" if r.returncode else f"{name} の答えを JSON として読めなかった"
        return None, f"{why}。記録: {rundir}\n{tail}"
    if not custom:                                   # 実際に動いたモデルと推論の強さを、記録に残す（Codex の記録の先頭から読む）
        head = "".join(open(log, encoding="utf-8", errors="replace").readlines()[:14]) if os.path.exists(log) else ""
        m, e = re.search(r"^model: *(\S+)", head, re.M), re.search(r"^reasoning effort: *(\S+)", head, re.M)
        name = f"codex（{m.group(1) if m else 'モデル不明'}、推論の強さ {e.group(1) if e else '不明'}）"
    return d, name


def _stale_pages(pages_dir, pages, page_nums):
    """ページの絵が、今の資料から作った物かを見る。古い（か、作った記録が無い）ページの番号を返す。
    資料の図を直したあと絵を作り直さずに確かめに出すと、役は古い図を見るのに、新しい資料が「確かめた」になってしまう"""
    p = os.path.join(pages_dir, "pages.stamp.json")
    stamp = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    got, png = stamp.get("pages", []), stamp.get("png", [])

    def ok(n):
        f = os.path.join(pages_dir, f"s-{n:02d}.png")              # 絵のファイルも、pages.py が作ったままであること
        return n <= len(got) and got[n - 1] == page_hash(pages[n - 1]) and n <= len(png) and os.path.exists(f) and file_hash(f) == png[n - 1]
    return [n for n in page_nums if not ok(n)]


def _prep_images(rundir, pages_dir, page_nums, extra):
    """見せる絵を、幅 1280 の JPEG にして rundir に置く。[(札, パス)]"""
    from PIL import Image
    out = []
    todo = [(f"P{n}（資料の {n} ページ目）", os.path.join(pages_dir, f"s-{n:02d}.png")) for n in page_nums] if pages_dir else []
    todo += [(f"追加の絵 {os.path.basename(p)}", p) for p in extra]
    for k, (label, src) in enumerate(todo, 1):
        if not os.path.exists(src):
            sys.exit(f"review: 絵が無い: {src}（pages.py を先に流す）")
        im = Image.open(src).convert("RGB")
        if im.size[0] > 1280:
            im = im.resize((1280, round(im.size[1] * 1280 / im.size[0])), Image.LANCZOS)
        dst = os.path.join(rundir, f"img-{k:02d}.jpg")
        im.save(dst, quality=88)
        out.append((label, dst))
    return out


# ---------- コマンド ----------

def _resolve(d, st, a):
    """--deck・--sources・--script を記録に入れる（渡した物が優先。渡さなければ前の物）"""
    for k in ("deck", "sources", "script"):
        v = getattr(a, k, None)
        if v:
            if not os.path.exists(v):
                sys.exit(f"review: ファイルが無い: {v}")
            st[k] = os.path.abspath(v)
    if not st.get("sources"):
        p = os.path.join(d, "sources.md")
        if os.path.exists(p):
            st["sources"] = os.path.abspath(p)


def cmd_titles(a):
    pages = read_deck(a.deck)
    seen = {}
    for p in pages:
        print(f"P{p['n']:<3} {p['title'] or '（タイトルなし）'}")
        seen.setdefault(p["title"], []).append(p["n"])
    for t, ns in seen.items():
        if t is None:
            print(f"W タイトルの無いページ: {_span(ns)}（header() を使うか、mark_title() で印を付ける）")
        elif len(ns) > 1:
            print(f"W 同じタイトルのページ: {_span(ns)}「{t}」")
    print("titles: タイトルだけを上から読んで、話が通るかを見る")
    return 0


def _print_nosrc(nosrc):
    for w, tok, ctx in nosrc:
        print(f"W {w:<5} {tok}  …{ctx}…")
    print(f"sources: 出典の控えに無い数字 {len(nosrc)} 個" +
          ("（控えに 1 行ずつ足す。試算なら式と入力を書く。出典の要らない数字も、理由を付けて控えに書く）" if nosrc else ""))


def cmd_sources(a):
    old = load(a.dir)
    st = old or _new()
    _resolve(a.dir, st, a)
    if old is not None and (a.deck or a.sources or a.script):
        save(a.dir, st)                              # 置き場が変わった資料や控えを渡し直せる（確かめの記録は変えない）
    pages, lines, _, src, notes, lost = _inputs(a.dir, st)
    for n in notes + lost:
        print("注: " + n)
    if src is None:
        return 2
    nosrc = missing_numbers(pages or [], lines, src)
    _print_nosrc(nosrc)
    return 3 if nosrc else 0


def cmd_codex(a):
    d = a.dir
    st = load(d) or _new()
    _resolve(d, st, a)
    pages, lines, scenes, src, notes, lost = _inputs(d, st)
    if st.get("deck") and pages is None:
        sys.exit("review: " + lost[0])
    if src is None:
        sys.exit(f"review: 出典の控えが無い（{st.get('sources') or os.path.join(d, 'sources.md')}）。"
                 "載せる数字と主張を、出典と一緒に 1 行ずつ控えてから確かめる")
    if not lines and not pages:
        sys.exit("review: 確かめる物が無い（--deck で資料、config.json か --script で台本を渡す）")
    for n in notes:
        print("注: " + n)
    if pages and not a.pages and not a.no_images:
        sys.exit("review: ページの絵の置き場を --pages で渡す（図の中身を見せるため）。見せないなら --no-images")
    if a.pages:
        st["pages_dir"] = os.path.abspath(a.pages)   # 場面とページの対応（pages.json）を、次からもここで引く
    r = check(d, st)
    targets = None
    if a.only_changed:
        targets = (r["lines"], r["pages"])
        if not r["lines"] and not r["pages"] and not r["srcnew"]:
            print("review: 前に確かめたあとで変わった行・ページ・出典の控えは無い")
            return 0
    nosrc = r["nosrc"]
    _print_nosrc(nosrc)
    lpages = line_pages(scenes, names_for(d, st), len(pages or []), len(lines))
    page_nums = (targets[1] if targets else [p["n"] for p in pages or []]) if a.pages else []
    if a.pages and targets:                          # 変わった行と組むページの絵も見せる（行とページの組み合わせを確かめさせる）
        page_nums = sorted(set(page_nums) | {lpages[i - 1] for i in targets[0] if lpages[i - 1]})
    stale = _stale_pages(a.pages, pages, page_nums) if page_nums else []
    if stale:
        sys.exit(f"review: ページの絵が今の資料と合わない（{_span(stale)} ページ）。pages.py を流し直してから確かめる")
    n = len(st["runs"]) + 1
    rundir = os.path.abspath(os.path.join(d, "review", f"run-{n:02d}"))
    os.makedirs(rundir, exist_ok=True)
    images = _prep_images(rundir, a.pages, page_nums, a.image or [])
    focus = a.focus
    if focus and os.path.exists(focus):
        focus = open(focus, encoding="utf-8").read()
    prompt = build_prompt(pages, lines, scenes, src, nosrc, targets, images, focus, datetime.date.today().isoformat(),
                          r["srcnew"] if targets else (), lpages, st["findings"])
    print(f"review: {n} 回目。台本 {len(targets[0]) if targets else len(lines)} 行、"
          f"資料 {len(targets[1]) if targets else len(pages or [])} ページ、絵 {len(images)} 枚を渡す（数分かかる）", flush=True)
    ans, who = run_reviewer(rundir, prompt, [p for _, p in images], a.timeout)
    if ans is None:
        print("ERROR: " + who, file=sys.stderr)
        return 2
    # 記録: 今回渡した行とページを「確かめた」にし、指摘を足す
    tl = set(targets[0]) if targets else set(range(1, len(lines) + 1))
    tp = set(targets[1]) if targets else {p["n"] for p in pages or []}
    for i, h in enumerate(line_hashes(lines, scenes, deck_fps(pages), names_for(d, st)), 1):
        if i in tl:
            st["lines"][h] = n
    for p in pages or []:
        if p["n"] in tp:
            st["pages"][page_hash(p)] = n
    for ln in source_lines(src):                     # 控えは毎回まるごと渡すので、今の行を全部「確かめた」にする
        st.setdefault("srclines", {})[_h(ln)] = n
    nid = max([f["id"] for f in st["findings"]], default=0)
    new = []
    for f in ans["findings"]:
        where = str(f.get("where", "ALL")).strip().upper()
        m = re.match(r"^([LP])(\d+)$", where)
        about = ""
        if m and m.group(1) == "L" and 1 <= int(m.group(2)) <= len(lines):
            about = lines[int(m.group(2)) - 1]
        elif m and m.group(1) == "P" and pages and 1 <= int(m.group(2)) <= len(pages):
            about = pages[int(m.group(2)) - 1]["title"] or ""
        elif where != "ALL":
            where, about = "ALL", f"（場所の書き方が読めなかった: {f.get('where')}）"
        nid += 1
        new.append({"id": nid, "run": n, "where": where, "about": about, "kind": f.get("kind", ""),
                    "problem": f.get("problem", ""), "fix": f.get("fix", ""), "urls": f.get("urls", []),
                    "state": "open", "note": None})
    st["findings"] += new
    st["runs"].append({"n": n, "at": _now(), "by": who, "lines": sorted(tl), "pages": sorted(tp),
                       "images": len(images), "only_changed": bool(targets), "findings": len(new),
                       "flow": ans.get("flow", ""), "missing": ans.get("missing", []), "summary": ans.get("summary", "")})
    save(d, st)
    md = [f"# 確かめの結果（{n} 回目、{who}、{_now()}）", "", ans.get("summary", ""), "",
          "## 話の流れ", ans.get("flow", ""), "", "## 抜けている事実"] + [f"- {m}" for m in ans.get("missing", [])] + ["", "## 指摘"]
    for f in new:
        md += [f"### #{f['id']} {f['where']} [{f['kind']}]", f"> {f['about']}" if f["about"] else "", "",
               f["problem"], "", f"**文案**: {f['fix']}", ""] + [f"- {u}" for u in f["urls"]] + [""]
    open(os.path.join(rundir, "answer.md"), "w", encoding="utf-8").write("\n".join(md))
    print(f"review: 指摘 {len(new)} 件。全文は {os.path.join(rundir, 'answer.md')}")
    return cmd_status(a)


def cmd_status(a):
    st = load(a.dir)
    if st is None:
        print("review: まだ確かめていない（review.py codex）")
        return 3
    r = check(a.dir, st)
    for n in r["notes"]:
        print("注: " + n)
    if r["skip"]:
        print(f"review: 確かめを省いた（{r['skip']['at']}）: {r['skip']['why']}")
        return 0
    for f in r["open"]:
        print(f"#{f['id']} {f['where']} [{f['kind']}] {f['problem']}")
        if f["about"]:
            print(f"    対象: {f['about']}")
        print(f"    文案: {f['fix']}")
    if r["nosrc"]:
        _print_nosrc(r["nosrc"])
    for ln in r["srcnew"][:8]:
        print(f"控えの新しい行: {ln[:90]}")
    if st["runs"]:
        last = st["runs"][-1]
        print(f"最後の確かめ: {last['n']} 回目（{last['at']}、{last['by']}、絵 {last['images']} 枚）")
    if st["accepted"]:
        print(f"確かめ直さずに受け入れた所: {len(st['accepted'])} 件（記録は review/factcheck.json の accepted）")
    why = problem(a.dir)
    print("review: " + (why or "確かめは済んでいる"))
    if why and (r["lines"] or r["pages"]):
        print("  変わった所だけ確かめ直すなら codex --only-changed。Codex の文案どおりに直した所は settle --lines / --pages")
    return 3 if why else 0


def _nums(s):
    return [int(x) for x in re.split(r"[,\s]+", s.strip()) if x] if s else []


def cmd_settle(a):
    st = load(a.dir)
    if st is None:
        sys.exit("review: まだ確かめていない（review.py codex）")
    if not a.note or not a.note.strip():
        sys.exit("review: --note に、どう直したか（そのままにするなら理由）を書く")
    ids = [int(str(x).lstrip("#")) for x in a.ids]
    by_id = {f["id"]: f for f in st["findings"]}
    for i in ids:
        if i not in by_id:
            sys.exit(f"review: #{i} という指摘は無い")
    pages, lines, scenes = _inputs(a.dir, st)[:3]
    ln, pn = _nums(a.lines), _nums(a.pages)
    for i in ln:
        if not 1 <= i <= len(lines):
            sys.exit(f"review: 台本に {i} 行目は無い")
    for i in pn:
        if not pages or not 1 <= i <= len(pages):
            sys.exit(f"review: 資料に {i} ページ目は無い（資料が見つからないか、番号が違う）")
    if not ids and not ln and not pn and not a.sources:
        sys.exit("review: 閉じる指摘の番号か、--lines / --pages / --sources を書く")
    for i in ids:
        by_id[i].update(state="settled", note=a.note.strip(), at=_now())
    for i in ln:
        st["lines"][line_hashes(lines, scenes, deck_fps(pages), names_for(a.dir, st))[i - 1]] = "settle"
        st["accepted"].append({"where": f"L{i}", "text": lines[i - 1], "note": a.note.strip(), "at": _now()})
    for i in pn:
        st["pages"][page_hash(pages[i - 1])] = "settle"
        st["accepted"].append({"where": f"P{i}", "text": pages[i - 1]["title"], "note": a.note.strip(), "at": _now()})
    if a.sources:                                    # 出典の控えの直し（誤字、書式）を、確かめ直さずに受け入れる
        src = _inputs(a.dir, st)[3]
        new = [x for x in source_lines(src) if _h(x) not in st.get("srclines", {})]
        for x in new:
            st.setdefault("srclines", {})[_h(x)] = "settle"
        if new:                                      # 記録は 1 件にまとめる（控えは数百行になる）
            st["accepted"].append({"where": "出典の控え", "text": f"{len(new)} 行（先頭: {new[0][:60]}）",
                                   "note": a.note.strip(), "at": _now()})
    save(a.dir, st)
    print(f"review: 指摘 {len(ids)} 件を閉じ、行 {len(ln)}・ページ {len(pn)} を受け入れた")
    return cmd_status(a)


def cmd_skip(a):
    st = load(a.dir) or _new()
    if a.undo:
        st["skip"] = None
    else:
        if not a.why or not a.why.strip():
            sys.exit("review: 省く理由を書く")
        st["skip"] = {"why": a.why.strip(), "at": _now()}
    save(a.dir, st)
    return cmd_status(a)


def main(argv):
    ap = argparse.ArgumentParser(prog="review.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("titles")
    s.add_argument("deck")
    s.set_defaults(fn=cmd_titles)
    for name, fn in (("sources", cmd_sources), ("codex", cmd_codex), ("status", cmd_status), ("settle", cmd_settle), ("skip", cmd_skip)):
        s = sub.add_parser(name)
        s.add_argument("dir")
        s.set_defaults(fn=fn)
        if name in ("sources", "codex"):
            s.add_argument("--deck")
            s.add_argument("--sources")
            s.add_argument("--script")
        if name == "codex":
            s.add_argument("--pages")
            s.add_argument("--no-images", action="store_true")
            s.add_argument("--image", action="append")
            s.add_argument("--focus")
            s.add_argument("--only-changed", action="store_true")
            s.add_argument("--timeout", type=int, default=1800)
        if name == "settle":
            s.add_argument("ids", nargs="*")
            s.add_argument("--lines")
            s.add_argument("--pages")
            s.add_argument("--sources", action="store_true")
            s.add_argument("--note")
        if name == "skip":
            s.add_argument("why", nargs="?")
            s.add_argument("--undo", action="store_true")
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None):
        sys.exit(__doc__)
    if a.cmd != "titles" and not os.path.isdir(a.dir):
        sys.exit(f"review: フォルダが無い: {a.dir}")
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
