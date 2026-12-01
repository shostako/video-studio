"""deckvid の場面の書き方（scenes.py）で使う部品。scenes.py の頭で `from dvlib import *` と書く。

読み込むと、PIL の ImageDraw.text / textlength が次のように変わる（場面の絵の文字も資料と同じ決まりで組む）:
- 数字と日本語の間の半角空白を取る
- $...$ を含む文字は、文字と数式を一緒に組む（mixtext。anchor は l/m/r × a/m/s だけ）
- 制御文字（非 raw の文字列で化けた \\t など）があれば止める（mixtext.BadText）

時刻はすべて動画の時刻（秒）。行の番号は、場面の中で 1 から数える（-1 は場面の最後の行）。"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import mixtext as MX  # noqa: E402

W, H = 1920, 1080
PX = W / 13.333                       # 資料の 1 インチの画素（13.333×7.5 インチのページを 1920×1080 にしたとき）
BG = (0xF6, 0xF6, 0xF6)               # 覆いの色（資料の地の色。deckkit.PAPER と同じ）


class _Ctx:
    lines = []          # timing.json の lines（start, dur）
    slides = []         # 行ごとの場面の名前（slides.json、文字列）
    pages = None        # 資料のページごとの場面の名前（pages.json）。無ければ名前＝ページの番号
    pages_dir = None
    work = None         # 作業フォルダ（voice/master.words.json を読むため）
    PRE = 1.2           # 声の前に表紙だけを見せる秒


CTX = _Ctx()

# ---------------------------------------------------------------- 文字の組み方（ImageDraw を差し替える）
_orig_text, _orig_len = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength


def _is_bold(f):
    p = getattr(f, "path", "") or ""
    return bool(MX.FB) and (p == MX.FB or p.endswith("B.ttc") or "Bold" in os.path.basename(p))


def _text(self, xy, text, *a, **k):
    if isinstance(text, str) and "$" in text:
        f = k.get("font")
        MX.draw(self._image, xy, text, f.size, tuple(k.get("fill", (0, 0, 0))), _is_bold(f), k.get("anchor") or "la")
        return
    return _orig_text(self, xy, MX.tidy(MX.check(text)) if isinstance(text, str) else text, *a, **k)


def _len(self, text, *a, **k):
    if isinstance(text, str) and "$" in text:
        f = k.get("font")
        return MX.width(text, f.size, _is_bold(f))
    return _orig_len(self, MX.tidy(text) if isinstance(text, str) else text, *a, **k)


ImageDraw.ImageDraw.text = _text
ImageDraw.ImageDraw.textlength = _len
font = MX.font                        # font(大きさ px, bold=False)


# ---------------------------------------------------------------- 時刻
def ls(i):
    """行 i（全体の 0 始まり）が始まる動画の時刻"""
    return CTX.lines[i]["start"] + CTX.PRE


def le(i):
    """行 i が終わる動画の時刻"""
    return CTX.lines[i]["start"] + CTX.lines[i]["dur"] + CTX.PRE


class Scene:
    """場面（slides.json で同じ名前が続く行のまとまり）。k は場面の中の行の番号（1 始まり、-1 は最後の行）。
    同じページに戻ってくる台本（["1", "2", "1"]）では、まとまりごとに別の場面になる。i0 はそのまとまりの最初の行
    （省くと最初のまとまり）"""

    def __init__(self, key, i0=None):
        self.key = str(key)
        self.i0 = CTX.slides.index(self.key) if i0 is None else i0
        if CTX.slides[self.i0] != self.key:
            raise ValueError(f"行 {self.i0} は場面 {self.key!r} ではない")
        n = 0
        while self.i0 + n < len(CTX.slides) and CTX.slides[self.i0 + n] == self.key:
            n += 1
        self.n = n

    def _k(self, k):
        return self.n + 1 + k if k < 0 else k

    def ls(self, k):
        """k 行目が始まる時刻。場面の行の数より大きい k は、場面が終わってずっと後（その時刻は来ない）"""
        k = self._k(k)
        return ls(self.i0 + max(k, 1) - 1) if k <= self.n else le(self.i0 + self.n - 1) + 99

    def le(self, k):
        return le(self.i0 + min(max(self._k(k), 1), self.n) - 1)

    def dur(self, k):
        return CTX.lines[self.i0 + min(max(self._k(k), 1), self.n) - 1]["dur"]

    def word(self, k, key, default=None):
        """k 行目で、語 key が読まれ始める時刻。聞き取りに無ければ default（省くと k 行目の始まり）を返し、MISSING に控える。
        列挙を読み上げる所（「A、B、C」）で、図の項目をその語に合わせて出すために使う"""
        k = self._k(k)
        i = self.i0 + k - 1
        t = word_time(i, key) if 1 <= k <= self.n else None
        if t is None:
            if 1 <= k <= self.n and (self.key, k, key, i) not in MISSING:
                MISSING.append((self.key, k, key, i))       # i（全体の行の番号）で、戻ってきた場面の別の区間と区別する
            return self.ls(k) if default is None else default
        return t


# ---------------------------------------------------------------- 語の時刻（voice/master.words.json）
class StaleWords(RuntimeError):
    """語の時刻の記録が、声（master.wav）より古い"""


_words = {}
MISSING = []            # 聞き取りに見つからなかった語 [(場面, 場面の中の行, 語, 全体の行の番号)]。deckvid.py --check-words が出す


def words_path():
    return os.path.join(CTX.work, "voice", "master.words.json") if CTX.work else None


def words_problem():
    """語の時刻の記録が使えない理由。使えるなら None"""
    p = words_path()
    if not p or not os.path.exists(p):
        return "語の時刻の記録が無い（voice/master.words.json）。video-mascot の words.py <master.wav> <master.words.json> で作る"
    m = os.path.join(CTX.work, "voice", "master.wav")
    if os.path.exists(m) and os.path.getmtime(p) + 1 < os.path.getmtime(m):
        return ("語の時刻の記録（master.words.json）が声（master.wav）より古い。声を作り直したら "
                "video-mascot の words.py <master.wav> <master.words.json> で作り直す（古いままだと図が声とずれる）")
    return None


def word_time(i, key):
    """行 i（全体の 0 始まり）で、語 key が読まれ始める動画の時刻。聞き取りに無ければ None。
    記録が無い・声より古いときは StaleWords（ずれた動画を黙って作らない）"""
    k = (CTX.work, i, key)
    if k not in _words:
        chars = [(ch, ws + (we - ws) * j / len(w)) for w, ws, we in _line_words(i) for j, ch in enumerate(w)]
        j = "".join(c for c, _ in chars).find(key) if key else -1
        _words[k] = chars[j][1] + CTX.PRE if 0 <= j < len(chars) else None
    return _words[k]


def _all_words():
    ck = (CTX.work, "words")
    if ck not in _words:
        why = words_problem()
        if why:
            raise StaleWords(why)
        import json
        _words[ck] = json.load(open(words_path(), encoding="utf-8"))
    return _words[ck]


def _line_words(i):
    """行 i の時間の中で聞き取られた語 [(語, 始め, 終わり)]。聞き取りがその行を落としていれば空"""
    a = CTX.lines[i]["start"] - 0.05
    b = a + CTX.lines[i]["dur"] + 0.3
    return [(w, ws, we) for w, ws, we in _all_words() if a <= ws < b and w]


def heard(i):
    """行 i の聞き取りの文字（語が見つからないときに、何と聞き取られたかを見る）。行ごと落ちていれば空の文字列"""
    return "".join(w for w, _, _ in _line_words(i))


# ---------------------------------------------------------------- 絵
_page = {}


def page_no(key):
    key = str(key)
    if CTX.pages and key in CTX.pages:
        return CTX.pages.index(key) + 1
    if key.isdigit():
        return int(key)
    raise KeyError(f"場面 {key!r} のページが無い（pages.json に無く、番号でもない）。SCENES で絵を作るか、pages.json に足す")


def page(key):
    """資料のページの絵（H×W×3 の uint8、読むだけ。描くときは .copy()）"""
    k = (CTX.pages_dir, str(key))
    if k not in _page:
        im = Image.open(os.path.join(CTX.pages_dir, f"s-{page_no(key):02d}.png")).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        _page[k] = np.asarray(im)
    return _page[k]


def R(x, y, w, h):
    """資料のインチの矩形 → 覆いの画素の矩形（字の外に少し余裕を取る）"""
    return (int(x * PX) - 6, int(y * PX) - 6, int((x + w) * PX) + 10, int((y + h) * PX) + 10)


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def eout(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def cover(img, box, a, target=None):
    """img（H×W×3 の uint8、書き換える）の box を、a（0〜1）の濃さで覆う。target は地の色か、同じ大きさの配列"""
    if a <= 0:
        return img
    x0, y0, x1, y1 = box[:4]
    reg = img[y0:y1, x0:x1].astype(np.float32)
    tgt = np.array(BG if target is None else target, np.float32)
    img[y0:y1, x0:x1] = (reg * (1 - a) + tgt * a).astype(np.uint8)
    return img


_blank = {}


def blank_cells(key, box):
    """表の列の中身だけを消した絵（罫と見出しの帯を残す）。行ごとに明るい側の色（セルの地）で塗る。
    横罫の行は全部が暗いので、そのまま残る。box は表の罫の内側に取る"""
    k = (CTX.pages_dir, str(key), tuple(box[:4]))
    if k not in _blank:
        x0, y0, x1, y1 = box[:4]
        reg = page(key)[y0:y1, x0:x1].astype(np.float32)
        row = np.percentile(reg, 90, axis=1)
        _blank[k] = np.repeat(row[:, None, :], x1 - x0, axis=1)
    return _blank[k]


def edge_problems(arr, box, dark=500, run=6):
    """覆いの縁が、ページの線や帯を途中で切っていないか。縁のすぐ内と外が両方暗い画素が run 以上続く辺を返す"""
    a = arr.astype(int).sum(2)
    x0, y0, x1, y1 = box[:4]
    x0, y0, x1, y1 = max(x0, 1), max(y0, 1), min(x1, a.shape[1] - 1), min(y1, a.shape[0] - 1)
    out = []
    for name, inn, outer in [("上", a[y0, x0:x1], a[y0 - 1, x0:x1]), ("下", a[y1 - 1, x0:x1], a[y1, x0:x1]),
                             ("左", a[y0:y1, x0], a[y0:y1, x0 - 1]), ("右", a[y0:y1, x1 - 1], a[y0:y1, x1])]:
        both = (inn < dark) & (outer < dark)
        cur = best = 0
        for v in both:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        if best >= run:
            out.append(f"{name}の縁で {best}px")
    return out


__all__ = ["W", "H", "PX", "BG", "CTX", "MX", "font", "ls", "le", "Scene", "word_time", "MISSING", "page", "page_no", "R", "ease", "eout",
           "cover", "blank_cells", "edge_problems", "np", "Image", "ImageDraw"]
