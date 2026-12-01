"""文字と数式を混ぜて組む。数式は $...$ で囲む（LaTeX と同じ書き方、matplotlib の mathtext、Computer Modern）。
- draw(img, xy, s, size, color, bold, anchor): 1 行を PIL の画像に描く（基準線で文字と数式をそろえる）。
- width(s, size, bold): 1 行の幅。
- box(paras, width_px, ...): 段落（折り返し・箇条書き・段落の間）を組んだ透明の画像。pptx に貼る用。
数字と日本語の間の半角空白は tidy で取る。
非 raw の文字列で化けた制御文字（"\\times" の \\t → TAB、"\\frac" の \\f → 改ページ）は、描く前に止める（BadText）。
字形は BIZ UDPゴシック（DECK_FONT_R / DECK_FONT_B と DECK_FONT_INDEX で替えられる）。"""
import os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties

plt.rcParams["mathtext.fontset"] = "cm"


def _find_font(env, names):
    """環境変数 → 利用者の字形の置き場 → /usr/share/fonts の下（apt の fonts-morisawa-bizud-gothic）→ Windows の順に探す"""
    e = os.environ.get(env)
    if e and os.path.exists(e):
        return e
    for d in ("~/.local/share/fonts", "~/.fonts", "/usr/share/fonts", "/usr/local/share/fonts",
              "/mnt/c/Windows/Fonts", "C:/Windows/Fonts"):
        d = os.path.expanduser(d)
        if not os.path.isdir(d):
            continue
        for n in names:
            if os.path.exists(os.path.join(d, n)):
                return os.path.join(d, n)
        if not d.startswith("/mnt/") and not d.startswith("C:"):      # 字形の置き場はサブフォルダも見る（fc-list と同じ。Windows の置き場は直下だけ）
            for root, _, files in os.walk(d):
                for n in names:
                    if n in files:
                        return os.path.join(root, n)
    return None


FR = _find_font("DECK_FONT_R", ("BIZ-UDGothicR.ttc", "BIZUDPGothic-Regular.ttf"))
FB = _find_font("DECK_FONT_B", ("BIZ-UDGothicB.ttc", "BIZUDPGothic-Bold.ttf")) or FR
FONT_INDEX = int(os.environ.get("DECK_FONT_INDEX", "1"))   # BIZ-UDGothic*.ttc の 1 番目が BIZ UDPゴシック（字幅が文字ごと）
MATH_SCALE = 1.12        # 数式の字は、同じ大きさの日本語よりやや小さく見えるので少し大きく
SUP_DELTA = 0.04         # 上付き・下付きの手前の空き（x の高さに対する割合）。mathtext の既定は 0.133 で、r² の r と 2 の間が空いて見える
SUP_SLANT = 0.2          # 背の高い斜体の字（f、T）のあとの上付きに足す空き。既定は 0.3


def _tighten_superscripts():
    """mathtext（Computer Modern）の上付き・下付きの手前の空きを、LaTeX の見た目に近づける。

    mathtext は斜体の字のあとの上付きに 2×delta×(x の高さ) + delta_slanted×(字の高さ − 2/3 x の高さ) を空ける。
    r や x のような背の低い字では delta の分がほとんどなので、delta を詰める。delta は積分記号（∫）の上下の添え字の
    位置にも使われるので、積分のときだけ元の値を返す（積分の見た目は変えない）。
    matplotlib の内側（_mathtext）に手を入れるので、形が変わっていたら何もしない（テストが知らせる）。3.8〜3.11 で確かめた"""
    try:
        import matplotlib._mathtext as _M
        base = _M.ComputerModernFontConstants
        if getattr(_M, "_deck_tight", False):
            return True
        state = {"drop": False}
        orig_drop = _M.Parser.is_dropsub

        def is_dropsub(self, nucleus):
            state["drop"] = orig_drop(self, nucleus)   # 上付き・下付きを置く処理は、値を読む前に必ずこれを呼ぶ
            return state["drop"]

        class _Tight:
            def __getattr__(self, name):
                if not state["drop"]:
                    if name == "delta":
                        return SUP_DELTA
                    if name == "delta_slanted":
                        return SUP_SLANT
                return getattr(base, name)

        tight = _Tight()
        # 値の読み方は matplotlib の版で違う。3.11 以降は字形の組の get_font_constants、それより前は _get_font_constant_set
        if hasattr(_M.BakomaFonts, "get_font_constants"):
            _M.BakomaFonts.get_font_constants = lambda self: tight
        elif hasattr(_M, "_get_font_constant_set"):
            orig_get = _M._get_font_constant_set

            def _get_font_constant_set(st):
                got = orig_get(st)
                return tight if got is base else got

            _M._get_font_constant_set = _get_font_constant_set
        else:
            return False
        _M.Parser.is_dropsub = is_dropsub
        _M._deck_tight = True
        return True
    except Exception:
        return False


TIGHT = _tighten_superscripts()
_CJK = "[　-〿぀-ヿ㐀-鿿＀-￯]"
_fc, _mc = {}, {}
_parser = MathTextParser("agg")


class BadText(ValueError):
    """文字列に、書き間違いで入った制御文字がある"""


_BAD = re.compile("[\x00-\x09\x0b-\x1f]")   # 改行（\x0a）は除く
_NAMES = {"\t": "\\t（\\times・\\theta・\\tau の頭）", "\x0c": "\\f（\\frac の頭）", "\x08": "\\b（\\beta の頭）",
          "\x07": "\\a（\\alpha の頭）", "\x0b": "\\v（\\varepsilon の頭）", "\r": "\\r（\\rho・\\right の頭）"}


def check(s):
    """制御文字（改行は除く）があれば BadText。LaTeX の命令を r"..." でない文字列に書くと、\\t や \\f が化けて入る"""
    m = _BAD.search(s)
    if m:
        ch = m.group(0)
        raise BadText(f"文字列に制御文字 {_NAMES.get(ch, repr(ch))} が入っている: {s!r}。"
                      "LaTeX の命令は r\"...\" で書くか、バックスラッシュを 2 つ重ねる")
    return s


def tidy(t):
    t = re.sub(r"([0-9%％]) +(?=" + _CJK + ")", r"\1", t)
    t = re.sub("(?<=" + _CJK + r") +(?=[0-9$])", "", t)
    t = re.sub(r"(?<=\$) +(?=" + _CJK + ")", "", t)
    return t


def font(size, bold=False):
    k = (int(round(size)), bold)
    if k not in _fc:
        path = FB if bold else FR
        if path is None:
            raise FileNotFoundError("BIZ UDゴシックが見つからない。setup.sh を見るか、DECK_FONT_R / DECK_FONT_B で字形のファイルを指す")
        _fc[k] = ImageFont.truetype(path, k[0], index=FONT_INDEX if path.lower().endswith(".ttc") else 0)
    return _fc[k]


def parse(s):
    """[(kind, str)]。kind は 't'（文字）か 'm'（数式）。$ の数が奇数なら BadText"""
    check(s.replace("\n", ""))
    if s.count("$") % 2:
        raise BadText(f"$ の数が奇数（数式の閉じ忘れ）: {s!r}。お金の記号なら \\$ ではなく「ドル」と書く")
    out, parts = [], s.split("$")
    for i, p in enumerate(parts):
        if p:
            out.append(("m" if i % 2 else "t", p))
    return out


def math(tex, size, color):
    """(RGBA の画像, 基準線から上の高さ, 下の深さ)"""
    k = (tex, int(round(size)), tuple(color))
    if k not in _mc:
        r = _parser.parse(f"${tex}$", dpi=72, prop=FontProperties(size=size * MATH_SCALE))
        a = np.asarray(r.image).astype(np.float32) / 255.0
        h, w = a.shape
        rgba = np.zeros((h, w, 4), np.uint8)
        rgba[..., :3] = color
        rgba[..., 3] = (a * 255).astype(np.uint8)
        depth = int(round(r.depth))
        _mc[k] = (Image.fromarray(rgba, "RGBA"), h - depth, depth)
    return _mc[k]


def seg_width(kind, s, size, bold, color=(0, 0, 0)):
    if kind == "m":
        return math(s, size, color)[0].size[0] + max(2, int(size * 0.08)) * 2
    return font(size, bold).getlength(s)


def width(s, size, bold=False):
    return sum(seg_width(k, p, size, bold) for k, p in parse(tidy(s)))


def draw(img, xy, s, size, color, bold=False, anchor="ls"):
    """img: PIL RGB/RGBA。anchor: [l|m|r][s|m|a]（s=基準線、m=字の中ほど、a=上端）。描いた幅を返す。"""
    s = tidy(s)
    segs = parse(s)
    total = sum(seg_width(k, p, size, bold, color) for k, p in segs)
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    if anchor[1] == "m":
        y += size * 0.36
    elif anchor[1] == "a":
        y += size * 0.88
    d = ImageDraw.Draw(img)
    for k, p in segs:
        if k == "t":
            d.text((x, y), p, font=font(size, bold), fill=tuple(color), anchor="ls")
            x += font(size, bold).getlength(p)
        else:
            m, up, dn = math(p, size, color)
            pad = max(2, int(size * 0.08))
            img.paste(m, (int(round(x + pad)), int(round(y - up))), m)
            x += m.size[0] + pad * 2
    return total


# ---------------------------------------------------------------- 段落を組む（pptx 用）
NO_HEAD = set("、。，．）」』】〉》・ー！？!?)]%％:：;；")


def _tokens(runs):
    """runs: [(文字列, opts)] → 折り返しの単位の列 [(kind, str, opts)]。英字・数字の語と数式は分けない"""
    toks = []
    for s, o in runs:
        for k, p in parse(tidy(s)):
            if k == "m":
                toks.append(("m", p, o))
                continue
            for j, piece in enumerate(p.split("\n")):
                if j:
                    toks.append(("br", "\n", o))            # 改行は、その場で行を改める
                for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9.,'’\-/%]*|[^\S\n]+|.", piece):
                    toks.append(("t", w, o))
    return toks


def box(paras, width_px, size, color, bold=False, spacing=1.15, align="l", scale=1.0):
    """paras: 文字列 / [(文字列, opts)] / {"p":..., "bullet":bool, "level":n, "gap":pt} の列。
    opts: size, color, bold。大きさは pt で渡し、scale（1pt あたりの画素）を掛けて描く。RGBA を返す。"""
    lines = []          # (y_base 相対, [(x, kind, str, size, color, bold)], line_h)
    y = 0.0
    for pi, para in enumerate(paras):
        bullet, level, gap = False, 0, 0
        if isinstance(para, dict):
            bullet, level, gap = para.get("bullet", False), para.get("level", 0), para.get("gap", 0)
            para = para["p"]
        if isinstance(para, str):
            para = [(para, {})]
        if pi:
            y += gap * scale
        ind = 0.0
        marker = None
        if bullet:
            ind = (0.32 + 0.4 * level) * 72 * scale
            marker = ("●" if level == 0 else "―", (0x8C, 0x8C, 0x8C) if level == 0 else (0x6B, 0x72, 0x80),
                      (para[0][1].get("size", size)) * (0.6 if level == 0 else 0.9))
        toks = _tokens(para)
        cur, cx = [], ind
        first = True

        def flush():
            nonlocal y, cur, cx, first
            szs = [o.get("size", size) for _, _, o in cur] or [size]
            asc, desc = max(szs) * scale * 0.88, max(szs) * scale * 0.25
            for k, w, o in cur:
                if k == "m":
                    _, up, dn = math(w, o["_sz"], o["_c"])
                    asc, desc = max(asc, up + 2), max(desc, dn + 2)
            lh = max(max(szs) * scale * 1.2 * spacing, (asc + desc) * 1.08)
            yb = y + (lh - (asc + desc)) / 2 + asc
            y += lh
            lines.append((yb, cur, lh, first and marker, ind))
            cur, cx, first = [], ind, False

        for k, w, o in toks:
            if k == "br":
                flush()
                continue
            sz = o.get("size", size) * scale
            b = o.get("bold", bold)
            col = o.get("color", color)
            ww = seg_width(k, w, sz, b, col)
            if cx + ww > width_px and cur:
                if k == "t" and w.isspace():
                    flush()
                    continue
                if k == "t" and w[:1] in NO_HEAD:
                    # 行頭に置けない字は、前の 1 字と一緒に次の行へ送る（はみ出さない）
                    if len(cur) >= 2:
                        prev = cur.pop()
                        flush()
                        pk, pw, po = prev
                        po = {**po, "_x": cx}
                        cur.append((pk, pw, po))
                        cx += seg_width(pk, pw, po["_sz"], po["_b"], po["_c"])
                    else:
                        flush()
                else:
                    flush()
            if not cur and k == "t" and w.isspace():
                continue
            cur.append((k, w, {**o, "_x": cx, "_sz": sz, "_b": b, "_c": col}))
            cx += ww
        if cur:
            flush()
    H = int(np.ceil(y + size * scale * 0.4))
    img = Image.new("RGBA", (int(width_px), max(H, 1)), (0, 0, 0, 0))
    for yb, toks, lh, marker, ind in lines:
        lw = max([o["_x"] + seg_width(k, w, o["_sz"], o["_b"], o["_c"]) for k, w, o in toks] or [0])
        off = 0 if align == "l" else ((width_px - lw) / 2 if align == "c" else width_px - lw)
        if marker:
            mch, mcol, msz = marker
            ImageDraw.Draw(img).text((off + ind - 0.3 * 72 * scale, yb), mch, font=font(msz * scale), fill=mcol, anchor="ls")
        for k, w, o in toks:
            draw(img, (off + o["_x"], yb), f"${w}$" if k == "m" else w, o["_sz"], o["_c"], o["_b"], "ls")
    return img
