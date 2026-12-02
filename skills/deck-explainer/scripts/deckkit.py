"""python-pptx で資料を作る薄い部品。使い方は SKILL.md と assets/example/build.py。
組版の決まりを部品の中で守る（手で気を付けなくてよい）:
- 数字と日本語の間の半角空白を取る（「8 月」→「8月」。大きさの違う run の切れ目も）
- $...$ を含む文字の箱は、文字と数式を一緒に組んだ画像にして貼る（mixtext。LaTeX と同じ書き方）
- 非 raw の文字列で化けた制御文字（\\times の \\t など）があれば止める（mixtext.BadText）
- 日本語フォントを latin と ea の両方に入れる"""
import os
import re
import sys

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import mixtext  # noqa: E402

_CJK = mixtext._CJK


def tidy(t):
    """数字と日本語の間の半角空白を取る（「8 月」→「8月」、「約 60 体」→「約60体」）。英字の前後の空白は残す。"""
    if not isinstance(t, str):
        return t
    return mixtext.tidy(mixtext.check(t))

FONT = "BIZ UDPGothic"
NAVY = RGBColor(0x33, 0x33, 0x33)   # 見出し・表紙（グレー）
INK = RGBColor(0x22, 0x2B, 0x36)
GOLD = RGBColor(0x8C, 0x8C, 0x8C)   # 飾り線（グレー）
PAPER = RGBColor(0xF6, 0xF6, 0xF6)
GRAY = RGBColor(0x6B, 0x72, 0x80)
LINE = RGBColor(0xD4, 0xD4, 0xD4)
BLUE = RGBColor(0x2F, 0x5F, 0x8F)
RED = RGBColor(0xA8, 0x3F, 0x2C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xEA, 0xEA, 0xEA)
LIGHT = RGBColor(0xC8, 0xC8, 0xC8)   # 濃い地の上の強調
DGRAY = RGBColor(0x5A, 0x5A, 0x5A)   # カードの飾り線の 2 色目

W, H = Inches(13.333), Inches(7.5)


def new_deck():
    p = Presentation()
    p.slide_width, p.slide_height = W, H
    return p


def _font(run, size, color=INK, bold=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)


def blank(p, bg=PAPER):
    s = p.slides.add_slide(p.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def rect(s, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(shape, x, y, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    sh.shadow.inherit = False
    return sh


def _tidy_runs(para):
    """大きさの違う run の切れ目をまたぐ数字と日本語の間の空白も取る（「650」＋「 個」→「650」＋「個」、
    「人」＋「 650」→「人」＋「650」）。空白が切れ目のどちら側にあっても取る"""
    out = [list(r) for r in para]
    num, cjk = r"[0-9%％$]", _CJK          # $ は数式の閉じ（「$x$」＋「 の」）と開き（「段の」＋「 $x$」）
    for i in range(1, len(out)):
        a, b = out[i - 1][0], out[i][0]
        for left, right in ((num, cjk), (cjk, r"[0-9$]")):
            if re.search(left + " *$", a) and re.match(" *" + right, b) and (a.endswith(" ") or b.startswith(" ")) \
                    and re.search(left + "$", a.rstrip(" ")) and re.match(right, b.lstrip(" ")):
                out[i - 1][0], out[i][0] = a.rstrip(" "), b.lstrip(" ")
                break
    return [tuple(r) for r in out]


def _has_math(runs):
    paras = runs if isinstance(runs, list) else [runs]
    for para in paras:
        if isinstance(para, dict):
            para = para["p"]
        if isinstance(para, str):
            para = [(para, {})]
        if any("$" in t for t, _ in para):
            return True
    return False


def _text_img(s, x, y, w, h, runs, size, color, bold, align, anchor, spacing):
    """数式（$...$）を含む文字の箱は、文字と数式を一緒に組んだ画像にして貼る（mixtext）"""
    import io
    SC = 4.0                                       # 1pt あたり 4 画素（288 dpi）
    conv = lambda c: tuple(c) if c is not None else None
    paras = runs if isinstance(runs, list) else [runs]
    norm = []
    for para in paras:
        meta = {}
        if isinstance(para, dict):
            meta = {k: v for k, v in para.items() if k != "p"}
            para = para["p"]
        if isinstance(para, str):
            para = [(para, {})]
        para = [(t, {**o, **({"color": conv(o["color"])} if "color" in o else {})}) for t, o in _tidy_runs(para)]
        norm.append({"p": para, **meta} if meta else para)
    wpx = (w - Inches(0.1)) / 914400 * 72 * SC
    al = {PP_ALIGN.CENTER: "c", PP_ALIGN.RIGHT: "r"}.get(align, "l")
    im = mixtext.box(norm, wpx, size, conv(color), bold, spacing, al, SC)
    iw, ih = Emu(int(im.size[0] / SC / 72 * 914400)), Emu(int(im.size[1] / SC / 72 * 914400))
    top = y + Inches(0.03)
    if anchor == MSO_ANCHOR.MIDDLE:
        # 画像の下には次の行のための余白があるので、字の付いている所（インクの上下）の中ほどを箱の中ほどに合わせる
        bb = im.getchannel("A").getbbox() or (0, 0, 0, im.size[1])
        mid = Emu(int((bb[1] + bb[3]) / 2 / SC / 72 * 914400))
        top = y + h // 2 - mid
    elif anchor == MSO_ANCHOR.BOTTOM:
        top = y + h - ih - Inches(0.03)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    buf.seek(0)
    pic = s.shapes.add_picture(buf, x + Inches(0.05), top, iw, ih)
    # 画像にすると文字が資料から消えるので、元の文字（$...$ のまま）を代替テキストに残す（review.py が読む）
    pic.name = f"deck-text-{size:g}"
    pic._element.nvPicPr.cNvPr.set("descr", "\n".join("".join(t for t, _ in (q["p"] if isinstance(q, dict) else q))
                                                      for q in norm))
    return pic


def text(s, x, y, w, h, runs, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.15):
    """runs: 文字列、または段落のリスト。段落は文字列か [(文字列, {opts})...]。
    opts: size, color, bold。段落を dict {"p": [...], "level": n, "bullet": True} にもできる。"""
    if _has_math(runs):
        return _text_img(s, x, y, w, h, runs, size, color, bold, align, anchor, spacing)
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        pg = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pg.alignment = align
        pg.line_spacing = spacing
        level, bullet, gap = 0, False, 0
        if isinstance(para, dict):
            level, bullet, gap = para.get("level", 0), para.get("bullet", False), para.get("gap", 0)
            para = para["p"]
        if gap:
            pg.space_before = Pt(gap)
        if isinstance(para, str):
            para = [(para, {})]
        para = _tidy_runs(para)
        if bullet:
            mark = "●" if level == 0 else "―"
            para = [(mark + " ", {"color": GOLD if level == 0 else GRAY,
                                        "size": (para[0][1].get("size", size) * (0.6 if level == 0 else 0.9))})] + list(para)
            pg.level = 0
            ind = Inches(0.32 + 0.4 * level)
            pPr = pg._p.get_or_add_pPr()
            pPr.set("marL", str(int(ind)))
            pPr.set("indent", str(-int(Inches(0.3))))
        for t, o in para:
            r = pg.add_run()
            r.text = tidy(t)
            _font(r, o.get("size", size), o.get("color", color), o.get("bold", bold))
            if o.get("sup"):
                r._r.get_or_add_rPr().set("baseline", "30000")
    return tb


def header(s, title, kicker=None, num=None):
    rect(s, Inches(0), Inches(0), Inches(0.18), H, NAVY)
    if kicker:
        text(s, Inches(0.6), Inches(0.35), Inches(11), Inches(0.4), kicker, size=14, color=GOLD, bold=True)
    mark_title(text(s, Inches(0.6), Inches(0.68), Inches(12.2), Inches(0.8), title, size=30, color=NAVY, bold=True))
    rect(s, Inches(0.62), Inches(1.45), Inches(1.1), Inches(0.06), GOLD)
    if num is not None:
        text(s, Inches(12.3), Inches(7.0), Inches(0.8), Inches(0.35), str(num), size=11, color=GRAY,
             align=PP_ALIGN.RIGHT).name = "deck-pagenum"


def mark_title(shape):
    """この箱がページのタイトルだと印を付ける（review.py の「タイトルだけの通し読み」が読む）。
    header() は自分で付ける。表紙のように header() を使わないページは、タイトルの text() をこれで包む"""
    shape.name = "deck-title"
    return shape


def footnote(s, t):
    text(s, Inches(0.6), Inches(6.95), Inches(11.5), Inches(0.4), t, size=11, color=GRAY)


def card(s, x, y, w, h, title, body, accent=GOLD, size=16, title_size=18, fill=WHITE):
    rect(s, x, y, w, h, fill, line=LINE)
    rect(s, x, y, Inches(0.08), h, accent)
    text(s, x + Inches(0.25), y + Inches(0.15), w - Inches(0.4), Inches(0.5), title,
         size=title_size, color=NAVY, bold=True)
    text(s, x + Inches(0.25), y + Inches(0.68), w - Inches(0.4), h - Inches(0.8), body, size=size)


def table(s, x, y, w, rows, colw, size=15, head_fill=NAVY, rowh=0.55, first_bold=True, fills=None):
    nr, nc = len(rows), len(rows[0])
    rh = rowh if isinstance(rowh, list) else [rowh] * nr
    gt = s.shapes.add_table(nr, nc, x, y, w, Inches(sum(rh)))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    style = tblPr.find(qn("a:tableStyleId"))
    if style is None:
        style = tblPr.makeelement(qn("a:tableStyleId"), {})
        tblPr.append(style)
    style.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # No Style, Table Grid
    math_cells = []
    for j, cw in enumerate(colw):
        tbl.columns[j].width = Inches(cw)
    for i in range(nr):
        tbl.rows[i].height = Inches(rh[i])
        for j in range(nc):
            c = tbl.cell(i, j)
            val = rows[i][j]
            opts = {}
            if isinstance(val, tuple):
                val, opts = val
            c.text = ""
            tf = c.text_frame
            tf.word_wrap = True
            c.margin_left = c.margin_right = Inches(0.1)
            c.margin_top = c.margin_bottom = Inches(0.05)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            if "$" in val:                         # 数式のあるセルは空けておき、あとで組んだ画像を重ねる
                math_cells.append((i, j, val, opts))
                val = ""
            lines = val.split("\n")
            for k, ln in enumerate(lines):
                pg = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                pg.line_spacing = 1.2
                r = pg.add_run()
                r.text = tidy(ln)
                if i == 0:
                    _font(r, size, WHITE, True)
                else:
                    _font(r, opts.get("size", size), opts.get("color", INK),
                          opts.get("bold", first_bold and j == 0))
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = head_fill
            elif fills and fills.get((i, j)):
                c.fill.fore_color.rgb = fills[(i, j)]
            else:
                c.fill.fore_color.rgb = WHITE if i % 2 else RGBColor(0xF9, 0xF9, 0xF9)
    for i, j, val, opts in math_cells:
        cx = x + Inches(sum(colw[:j]))
        cy = y + Inches(sum(rh[:i]))
        col = WHITE if i == 0 else opts.get("color", INK)
        bd = True if i == 0 else opts.get("bold", first_bold and j == 0)
        text(s, cx + Inches(0.05), cy, Inches(colw[j]) - Inches(0.1), Inches(rh[i]), val.split("\n"),
             size=opts.get("size", size), color=col, bold=bd, anchor=MSO_ANCHOR.MIDDLE, spacing=1.2)
    return tbl


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t
