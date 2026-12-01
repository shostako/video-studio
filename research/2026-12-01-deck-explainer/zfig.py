"""ゼータ関数の歩み：動画と資料で共通に使う図。
fig_<場面>(t, S) は、時刻 t（秒、動画の時刻）での図を返す（FW×FH の RGB）。
S は場面の行の時刻を持つ（S.ls(k) は場面の k 行目の始まり、S.le(k) は終わり。k は 1 から）。
資料に貼る最後の形は t=1e9、S=FINAL で描く（全部の行が終わった状態）。"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FW, FH = 1742, 684
BG = (0xF6, 0xF6, 0xF6)
WHITE = (255, 255, 255)
INK = (0x22, 0x2B, 0x36)
NAVY = (0x33, 0x33, 0x33)
GRAY = (0x6B, 0x72, 0x80)
MID = (0x9A, 0x9F, 0xA8)
LIGHT = (0xC8, 0xC8, 0xC8)
PALE = (0xE6, 0xE6, 0xE6)
BLUE = (0x2F, 0x5F, 0x8F)
LBLUE = (0xD6, 0xE2, 0xEE)
RED = (0xA8, 0x3F, 0x2C)
LRED = (0xF1, 0xD9, 0xD4)
GREEN = (0x3F, 0x9A, 0x6B)
GOLD = (0xC0, 0x8A, 0x1E)
FR = os.path.expanduser("~/.local/share/fonts/BIZ-UDGothicR.ttc")
FB = os.path.expanduser("~/.local/share/fonts/BIZ-UDGothicB.ttc")
_fc = {}


def font(sz, b=False):
    k = (sz, b)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if b else FR, sz, index=1)
    return _fc[k]


def clamp(u):
    return 0.0 if u < 0 else 1.0 if u > 1 else u


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def prog(t, a, b):
    return clamp((t - a) / max(b - a, 1e-6))


def mix(c1, c2, a):
    return tuple(int(round(x * (1 - a) + y * a)) for x, y in zip(c1, c2))


class Final:
    def ls(self, k):
        return -1e9 + k

    def le(self, k):
        return -1e9 + k + 0.5


FINAL = Final()


def canvas():
    im = Image.new("RGB", (FW, FH), BG)
    return im, ImageDraw.Draw(im)


def tw(s, f):
    b = f.getbbox(s)
    return b[2] - b[0]


import mixtext as MX
_orig_text = ImageDraw.ImageDraw.text


def _tidy_text(self, xy, text, *a, **k):
    return _orig_text(self, xy, MX.tidy(text) if isinstance(text, str) else text, *a, **k)


ImageDraw.ImageDraw.text = _tidy_text
_ANCH = {"la": "la", "ls": "ls", "lm": "lm", "mm": "mm", "ms": "ms", "ma": "ma", "rm": "rm", "rs": "rs", "ra": "ra"}


def TX(d, xy, s, f, fill, anchor="la"):
    """文字を描く。$...$ があれば数式として組む。数字と日本語の間の空白は取る。"""
    if "$" in s:
        MX.draw(d._image, xy, s, f.size, tuple(fill), "B.ttc" in f.path, _ANCH.get(anchor, "ls"))
    else:
        d.text(xy, MX.tidy(s), font=f, fill=fill, anchor=anchor)


def ctext(d, xy, s, f, fill, anchor="mm"):
    TX(d, xy, s, f, fill, anchor)


def fade_text(d, xy, s, f, fill, a, anchor="la"):
    if a <= 0:
        return
    TX(d, xy, s, f, mix(BG, fill, a), anchor)


def rich(d, x, y, toks, size, fill=INK, bold=False, measure=False):
    """toks: [(文字列, 'n'|'sup')]。y は基準線（文字の下端の目安）。幅を返す。"""
    f = font(size, bold)
    fs = font(int(size * 0.6), bold)
    cx = x
    for s, kind in toks:
        if kind == "sup":
            if not measure:
                d.text((cx + 2, y - size * 0.62), s, font=fs, fill=fill, anchor="ls")
            cx += tw(s, fs) + 4
        else:
            if not measure:
                d.text((cx, y), s, font=f, fill=fill, anchor="ls")
            cx += tw(s, f)
    return cx - x


def fmt(n):
    return f"{n:,}"


# ---------------------------------------------------------------- 素数の表
NMAX = 1_000_000
_sv = np.ones(NMAX + 1, bool)
_sv[:2] = False
for _i in range(2, int(NMAX ** 0.5) + 1):
    if _sv[_i]:
        _sv[_i * _i::_i] = False
PRIMES = np.nonzero(_sv)[0]


# ---------------------------------------------------------------- 2 年表
STAGES = [(1650, 1735, "1650〜1735", "和の値の当てっこ"),
          (1737, 1737, "1737", "素数とつながる"),
          (1792, 1852, "1790 年代〜1850", "素数を数える道具に"),
          (1859, 1859, "1859", "複素数に広げる")]


def fig_2(t, S):
    im, d = canvas()
    X = lambda y: 90 + (y - 1640) / (2035 - 1640) * (FW - 180)
    ay = 470
    d.line([(X(1640), ay), (X(2035), ay)], fill=MID, width=3)
    for y in range(1650, 2031, 50):
        d.line([(X(y), ay - 8), (X(y), ay + 8)], fill=MID, width=2)
        ctext(d, (X(y), ay + 34), str(y), font(22), GRAY)
    show = [(1, 0), (2, 1), (2, 2), (3, 3)]   # (行, 段階)
    for k, i in show:
        a = ease(prog(t, S.ls(k) + 0.3 + (0.9 if (k == 2 and i == 2) else 0), S.ls(k) + 1.0 + (0.9 if (k == 2 and i == 2) else 0)))
        if a <= 0:
            continue
        y0, y1, yl, name = STAGES[i]
        x0, x1 = X(y0), X(y1)
        col = mix(BG, NAVY, a)
        if y1 > y0:
            d.rectangle([x0, ay - 9, x0 + (x1 - x0) * a, ay + 9], fill=col)
        else:
            r = 11 * a
            d.ellipse([x0 - r, ay - r, x0 + r, ay + r], fill=col)
        cxs = [250, 640, 1080, 1480]
        cy = 150 + (i % 2) * 130 if i < 2 else 150 + (i % 2) * 130
        cx = cxs[i]
        bw, bh = 330, 108
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 10, fill=mix(BG, WHITE, a), outline=mix(BG, LIGHT, a), width=2)
        ctext(d, (cx, cy - 22), yl, font(22, True), mix(BG, GRAY, a))
        ctext(d, (cx, cy + 20), name, font(30, True), mix(BG, NAVY, a))
        mx = (x0 + x1) / 2
        d.line([(cx, cy + bh / 2), (mx, ay - 14)], fill=mix(BG, LIGHT, a), width=2)
    a = ease(prog(t, S.ls(3) + 2.5, S.ls(3) + 3.5))
    if a > 0:
        d.line([(X(2026), ay - 14), (X(2026), ay + 14)], fill=mix(BG, MID, a), width=3)
        ctext(d, (X(2026), ay - 34), "2026", font(22), mix(BG, GRAY, a))
    a = ease(prog(t, S.ls(3) + 3.0, S.ls(3) + 4.0))
    fade_text(d, (FW / 2, 620), "約 200 年かけて、素数の秘密を握る関数になった", font(30, True), NAVY, a, "mm")
    return im


# ---------------------------------------------------------------- 3 正方形を並べる
def fig_3(t, S):
    im, d = canvas()
    # 式
    a = ease(prog(t, S.ls(1), S.ls(1) + 1.0))
    fade_text(d, (FW / 2, 70), r"$1+\frac{1}{4}+\frac{1}{9}+\frac{1}{16}+\frac{1}{25}+\cdots\ =\ ?$", font(46, True), NAVY, a, "mm")
    # 正方形
    base = 520
    U = 300
    n_show = 0
    p2 = prog(t, S.ls(2) + 0.2, S.le(2) - 0.5)
    n_show = int(round(1 + 29 * p2 ** 1.6)) if t >= S.ls(2) else 0
    x = 90
    total = 0.0
    for n in range(1, 31):
        s = U / n
        if n <= n_show:
            fill = LBLUE if n % 2 else (0xC2, 0xD3, 0xE4)
            d.rectangle([x, base - s, x + s, base], fill=fill, outline=BLUE, width=2)
            total += 1 / n ** 2
            if n <= 4:
                lab = "$1$" if n == 1 else f"$\\frac{{1}}{{{n * n}}}$"
                ctext(d, (x + s / 2, base + 36), lab, font(26 if n < 3 else 22), INK)
                ctext(d, (x + s / 2, base - s - 22), "辺 $1$" if n == 1 else f"辺 $1/{n}$", font(20), GRAY)
        x += s + 6
    if n_show:
        d.line([(80, base), (FW - 80, base)], fill=MID, width=2)
        d.text((FW - 90, 210), f"{n_show} 個の面積の和", font=font(24), fill=GRAY, anchor="rs")
        d.text((FW - 90, 280), f"{total:.4f}…", font=font(54, True), fill=NAVY, anchor="rs")
    # 歴史の札
    for k, (yy, txt) in enumerate([(1, "1650年、メンゴリが値を問う"), (2, "1689年、ヤコブ・ベルヌーイが収束を論じる")]):
        a = ease(prog(t, S.ls(3) + 0.3 + 1.5 * k, S.ls(3) + 1.2 + 1.5 * k))
        fade_text(d, (FW - 90, 380 + 46 * k), txt, font(26), INK, a, "rs")
    a = ease(prog(t, S.ls(3) + 4.5, S.ls(3) + 5.5))
    fade_text(d, (FW - 90, 380 + 92), "値は誰も出せなかった", font(26, True), RED, a, "rs")
    return im


# ---------------------------------------------------------------- 3b 部分和が π²/6 に近づく
Z2 = math.pi ** 2 / 6
_ns = np.unique(np.round(np.logspace(0, 5, 1200)).astype(int))
_cs = np.cumsum(1.0 / np.arange(1, 100001) ** 2)


def fig_3b(t, S):
    im, d = canvas()
    L, R, T, B = 150, FW - 470, 50, FH - 80
    X = lambda n: L + math.log10(n) / 5 * (R - L)
    Y = lambda v: B - (v - 1.0) / (1.72 - 1.0) * (B - T)
    d.rectangle([L, T, R, B], fill=WHITE)
    for e in range(6):
        d.line([(X(10 ** e), B), (X(10 ** e), B + 8)], fill=MID, width=2)
        ctext(d, (X(10 ** e), B + 30), fmt(10 ** e), font(20), GRAY)
    for v in [1.0, 1.2, 1.4, 1.6]:
        d.line([(L - 8, Y(v)), (L, Y(v))], fill=MID, width=2)
        ctext(d, (L - 16, Y(v)), f"{v:.1f}", font(20), GRAY, "rm")
    ctext(d, ((L + R) / 2, B + 62), "足した項の数（目盛りは 10 倍ごと）", font(20), GRAY)
    # 目標の線
    d.line([(L, Y(Z2)), (R, Y(Z2))], fill=mix(WHITE, RED, 0.7), width=2)
    # 曲線
    p = prog(t, S.ls(1) + 0.3, S.le(2) - 0.8)
    m = max(2, int(len(_ns) * ease(p))) if t >= S.ls(1) else 0
    if m:
        pts = [(X(n), Y(_cs[n - 1])) for n in _ns[:m]]
        d.line(pts, fill=BLUE, width=4)
        n = _ns[m - 1]
        d.ellipse([X(n) - 7, Y(_cs[n - 1]) - 7, X(n) + 7, Y(_cs[n - 1]) + 7], fill=BLUE)
        d.text((R + 40, 120), "項の数", font=font(22), fill=GRAY)
        d.text((R + 40, 180), fmt(int(n)), font=font(44, True), fill=NAVY)
        d.text((R + 40, 250), "和", font=font(22), fill=GRAY)
        d.text((R + 40, 310), f"{_cs[n - 1]:.6f}", font=font(44, True), fill=BLUE)
    a = ease(prog(t, S.ls(2) + 2.5, S.ls(2) + 3.3))
    if a > 0:
        ctext(d, (X(10000), Y(_cs[9999]) + 40), "1 万項：1.644834", font(22, True), mix(WHITE, BLUE, a))
    q = ease(prog(t, S.ls(3) + 3.0, S.ls(3) + 4.0))
    lab = r"$\pi^2/6 = 1.644934\ldots$" if q > 0 else "？"
    TX(d, (L + 14, Y(Z2) - 12), lab, font(26, True), mix(WHITE, RED, max(q, 0.7)), "ls")
    if q > 0:
        d.text((R + 40, 400), "1735 年", font=font(24), fill=mix(BG, GRAY, q))
        d.text((R + 40, 440), "オイラーが答えた", font=font(30, True), fill=mix(BG, NAVY, q))
        TX(d, (R + 40, 530), r"$\frac{\pi^2}{6}$（6分のパイの2乗）", font(24), mix(BG, RED, q), "lm")
    return im


# ---------------------------------------------------------------- 4 オイラー積（s=2）
PCOL = {2: BLUE, 3: RED, 5: GREEN, 7: GOLD}
OTHER = (0x7A, 0x5C, 0x8E)


def factor(n):
    out, m, p = [], n, 2
    while m > 1:
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            out.append((p, e))
        p += 1
    return out


def fig_4(t, S):
    im, d = canvas()
    y1 = 70
    a = ease(prog(t, S.ls(1) + 0.3, S.ls(1) + 1.2))
    fade_text(d, (FW / 2, y1), r"$1+\frac{1}{2^2}+\frac{1}{3^2}+\frac{1}{4^2}+\frac{1}{5^2}+\cdots$", font(36, True), NAVY, a, "mm")
    y2 = 170
    parens = [(2, r"$\left(1+\frac{1}{2^2}+\frac{1}{2^4}+\cdots\right)$"),
              (3, r"$\left(1+\frac{1}{3^2}+\frac{1}{3^4}+\cdots\right)$"),
              (5, r"$\left(1+\frac{1}{5^2}+\frac{1}{5^4}+\cdots\right)$")]
    ws = [MX.width(tk, 32) for _, tk in parens]
    gap = 56
    tot = sum(ws) + gap * 3 + 60
    x = (FW - tot) / 2
    eq = ease(prog(t, S.ls(5) + 0.2, S.ls(5) + 1.0))
    fade_text(d, (FW / 2, (y1 + y2) / 2), "$=$", font(36, True), NAVY, eq, "mm")
    for i, (p, tk) in enumerate(parens):
        a = ease(prog(t, S.ls(2) + 0.3 + 1.6 * i, S.ls(2) + 1.1 + 1.6 * i))
        fade_text(d, (x, y2), tk, font(32, True), PCOL[p], a, "lm")
        if i < 2:
            fade_text(d, (x + ws[i] + gap / 2, y2), r"$\times$", font(30, True), NAVY, a, "mm")
        x += ws[i] + gap
    a = ease(prog(t, S.ls(2) + 5.0, S.ls(2) + 5.8))
    fade_text(d, (x - gap + 16, y2), r"$\times\ \cdots$", font(32, True), NAVY, a, "lm")
    ex = ease(prog(t, S.ls(3) + 0.5, S.ls(3) + 1.5))
    fade_text(d, (FW / 2, 250), r"$\frac{1}{2^4}\times\frac{1}{3^2}=\frac{1}{12^2}$　　（$12=2^2\times 3$）", font(30, True), INK, ex, "mm")
    # 1〜30 のマス
    cw, ch = 150, 88
    gx = (FW - 10 * cw) / 2
    gy = 300
    p4 = prog(t, S.ls(4) + 0.3, S.le(4) - 0.5)
    lit_n = int(round(30 * p4)) if t >= S.ls(4) else 0
    for n in range(1, 31):
        r, c = divmod(n - 1, 10)
        x0, y0 = gx + c * cw + 4, gy + r * (ch + 10)
        on = (n <= lit_n) or (n == 12 and ex > 0)
        a = 1.0 if n <= lit_n else (ex if n == 12 else 0)
        d.rounded_rectangle([x0, y0, x0 + cw - 8, y0 + ch], 8, fill=mix(WHITE, (0xEE, 0xF3, 0xF8), a) if on else WHITE,
                            outline=mix(LIGHT, NAVY, a) if on else LIGHT, width=3 if (n == 12 and ex > 0 and lit_n < 12) else 2)
        ctext(d, (x0 + (cw - 8) / 2, y0 + 30), str(n), font(30, True), mix(MID, NAVY, a) if on else MID)
        if on:
            fs = factor(n)
            if not fs:
                ctext(d, (x0 + (cw - 8) / 2, y0 + 66), "（どれも 1）", font(16), mix(WHITE, GRAY, a))
            else:
                parts = []
                for j, (p, e) in enumerate(fs):
                    if j:
                        parts.append((r"$\cdot$", GRAY))
                    parts.append((f"${p}^{{{e}}}$" if e > 1 else f"${p}$", PCOL.get(p, OTHER)))
                ww = sum(MX.width(tk, 24) for tk, _ in parts)
                xx = x0 + (cw - 8 - ww) / 2
                for tk, col in parts:
                    MX.draw(im, (xx, y0 + 66), tk, 24, mix(WHITE, col, a), True, "lm")
                    xx += MX.width(tk, 24)
    a = ease(prog(t, S.ls(5) + 2.5, S.ls(5) + 3.5))
    fade_text(d, (FW / 2, FH - 22), r"どの数も、素数の掛け算でただ1通りに書ける → どの $1/n^2$ もちょうど1回ずつ出てくる", font(24, True), NAVY, a, "ms")
    return im


# ---------------------------------------------------------------- 4b 素数の逆数の和
_rp = np.cumsum(1.0 / PRIMES)


def fig_4b(t, S):
    im, d = canvas()
    L, R, T, B = 150, FW - 470, 50, FH - 90
    X = lambda x: L + (math.log10(x) - math.log10(2)) / (6 - math.log10(2)) * (R - L)
    Y = lambda v: B - v / 3.3 * (B - T)
    d.rectangle([L, T, R, B], fill=WHITE)
    for e in range(1, 7):
        d.line([(X(10 ** e), B), (X(10 ** e), B + 8)], fill=MID, width=2)
        ctext(d, (X(10 ** e), B + 30), fmt(10 ** e), font(20), GRAY)
    for v in [0, 1, 2, 3]:
        d.line([(L - 8, Y(v)), (L, Y(v))], fill=MID, width=2)
        ctext(d, (L - 16, Y(v)), str(v), font(20), GRAY, "rm")
    ctext(d, ((L + R) / 2, B + 62), "ここまでの素数を全部使う（目盛りは 10 倍ごと）", font(20), GRAY)
    d.line([(L, Y(3)), (R, Y(3))], fill=mix(WHITE, RED, 0.5), width=2)
    d.text((R - 10, Y(3) - 10), "3", font=font(22, True), fill=mix(WHITE, RED, 0.7), anchor="rs")
    p = prog(t, S.ls(1) + 0.3, S.le(2) - 1.0)
    if t >= S.ls(1):
        xm = 2 * (NMAX / 2) ** ease(p)
        k = int(np.searchsorted(PRIMES, xm, side="right"))
        k = max(k, 1)
        idx = np.unique(np.round(np.logspace(0, math.log10(k), 900)).astype(int)) - 1
        pts = [(X(PRIMES[i]), Y(_rp[i])) for i in idx]
        if len(pts) > 1:
            d.line(pts, fill=BLUE, width=4)
        d.text((R + 40, 120), "使った素数", font=font(22), fill=GRAY)
        d.text((R + 40, 175), f"{fmt(int(PRIMES[k - 1]))} まで", font=font(36, True), fill=NAVY)
        d.text((R + 40, 240), "逆数の和", font=font(22), fill=GRAY)
        d.text((R + 40, 295), f"{_rp[k - 1]:.4f}", font=font(44, True), fill=BLUE)
    top = r"$\frac{1}{2}+\frac{1}{3}+\frac{1}{5}+\frac{1}{7}+\frac{1}{11}+\cdots$"
    ctext(d, ((L + R) / 2, T + 46), top, font(30, True), NAVY)
    a = ease(prog(t, S.ls(1) + 2.0, S.ls(1) + 3.0))
    fade_text(d, (R + 40, 400), "限りなく大きくなる", font(28, True), NAVY, a)
    a = ease(prog(t, S.ls(2) + 1.0, S.ls(2) + 2.0))
    fade_text(d, (R + 40, 445), "ただし、とても遅い", font(28, True), RED, a)
    return im


# ---------------------------------------------------------------- 5 ふるい
def fig_5(t, S):
    im, d = canvas()
    cols, rows = 20, 10
    cw, ch = 62, 52
    gx, gy = 60, 46
    # 消す順番: 1, 2 の倍数, 3, 5, 7, 11, 13
    steps = [2, 3, 5, 7, 11, 13]
    p = prog(t, S.ls(2) + 0.2, S.le(2) - 0.6)
    act = p * len(steps) if t >= S.ls(2) else -1
    crossed = {}
    for i, q in enumerate(steps):
        if act > i:
            u = clamp(act - i)
            for m in range(q * q, 201, q):
                if m not in crossed:
                    crossed[m] = (q, u)
    one = ease(prog(t, S.ls(2) + 2.8, S.ls(2) + 3.6))
    a0 = ease(prog(t, S.ls(1), S.ls(1) + 1.0))
    for n in range(1, 201):
        r, c = divmod(n - 1, cols)
        x0, y0 = gx + c * cw, gy + r * ch
        state = crossed.get(n)
        if n == 1:
            fill, fg = mix(WHITE, PALE, one), mix(INK, LIGHT, one)
        elif state:
            u = state[1]
            fill, fg = mix(WHITE, PALE, u), mix(INK, LIGHT, u)
        else:
            done = act >= len(steps)
            fill = mix(WHITE, LBLUE, 1.0 if done else 0) if _sv[n] else WHITE
            fg = mix(INK, NAVY, 1.0) if _sv[n] else INK
        d.rectangle([x0, y0, x0 + cw - 4, y0 + ch - 4], fill=mix(BG, fill, a0), outline=mix(BG, LIGHT, a0))
        ctext(d, (x0 + (cw - 4) / 2, y0 + (ch - 4) / 2), str(n), font(22, _sv[n] and act >= len(steps)), mix(BG, fg, a0))
    if one > 0:
        x0 = gx
        d.text((gx, gy - 14), "1 は素数に数えない", font=font(20), fill=mix(BG, RED, one), anchor="ls")
    # 行ごとの素数の数
    fin = ease(prog(t, S.le(2) - 0.6, S.le(2) + 0.4))
    if fin > 0:
        bx = gx + cols * cw + 40
        d.text((bx, gy - 14), "20 個ずつの中の素数", font=font(20), fill=mix(BG, GRAY, fin), anchor="ls")
        for r in range(rows):
            cnt = int(_sv[r * cols + 1:(r + 1) * cols + 1].sum())
            y0 = gy + r * ch + 8
            d.rectangle([bx, y0, bx + cnt * 26 * fin, y0 + ch - 20], fill=mix(BG, BLUE, fin))
            d.text((bx + cnt * 26 * fin + 10, y0 + (ch - 20) / 2), str(cnt), font=font(22, True), fill=mix(BG, NAVY, fin), anchor="lm")
    for k, txt in enumerate(["ガウス：1792 年ごろに素数の表を調べた（後の手紙で回想）", r"ルジャンドル：1798年に近似式 $x/(\log x - A)$ を公表"]):
        a = ease(prog(t, S.ls(3) + 0.3 + 3.5 * k, S.ls(3) + 1.2 + 3.5 * k))
        fade_text(d, (gx, gy + rows * ch + 22 + 36 * k), txt, font(24, True), NAVY, a)
    return im


# ---------------------------------------------------------------- 5b π(x)、x/log x、li(x)
_pi_x = np.arange(0, 100001, 50)
_pi_y = np.searchsorted(PRIMES, _pi_x, side="right")


def _li(x):
    # li(x) = Ei(log x)、級数（x≥2 で十分）
    lx = math.log(x)
    s, term = 0.0, 1.0
    for k in range(1, 200):
        term *= lx / k
        s += term / k
    return 0.5772156649015329 + math.log(lx) + s


_lix = np.array([_li(x) if x >= 2 else 0 for x in _pi_x])
_xlx = np.array([x / math.log(x) if x >= 2 else 0 for x in _pi_x])


def fig_5b(t, S):
    im, d = canvas()
    L, R, T, B = 150, FW - 480, 40, FH - 90
    X = lambda x: L + x / 100000 * (R - L)
    Y = lambda v: B - v / 10500 * (B - T)
    d.rectangle([L, T, R, B], fill=WHITE)
    for x in range(0, 100001, 20000):
        d.line([(X(x), B), (X(x), B + 8)], fill=MID, width=2)
        ctext(d, (X(x), B + 30), fmt(x), font(20), GRAY)
    for v in range(0, 10001, 2000):
        d.line([(L - 8, Y(v)), (L, Y(v))], fill=MID, width=2)
        ctext(d, (L - 16, Y(v)), fmt(v), font(20), GRAY, "rm")
    ctext(d, ((L + R) / 2, B + 62), "$x$（ここまでの数）", font(20), GRAY)
    p = prog(t, S.ls(1) + 0.5, S.le(1))
    m = max(2, int(len(_pi_x) * ease(p))) if t >= S.ls(1) else 0
    if m:
        d.line([(X(x), Y(v)) for x, v in zip(_pi_x[:m], _xlx[:m]) if x >= 2], fill=MID, width=3)
        pts = []
        for x, v in zip(_pi_x[:m], _pi_y[:m]):
            pts.append((X(x), Y(v)))
        d.line(pts, fill=NAVY, width=4)
    q = ease(prog(t, S.ls(3) + 0.3, S.ls(3) + 2.0))
    if q > 0:
        mm = max(2, int(len(_pi_x) * q))
        d.line([(X(x), Y(v)) for x, v in zip(_pi_x[:mm], _lix[:mm]) if x >= 2], fill=BLUE, width=3)
    # 右の数字
    rows = [(r"$\pi(x)$：素数の数", "9,592", NAVY, prog(t, S.ls(2) + 0.5, S.ls(2) + 1.5)),
            (r"$x/\log x$", "8,686", GRAY, prog(t, S.ls(2) + 3.0, S.ls(2) + 4.0)),
            (r"対数積分 $\mathrm{li}(x)$", "9,630", BLUE, prog(t, S.ls(3) + 0.5, S.ls(3) + 1.5))]
    TX(d, (R + 40, 84), "$x = 10^5$（10万）のとき", font(24, True), GRAY, "lm")
    for i, (lab, val, col, a) in enumerate(rows):
        a = ease(a)
        fade_text(d, (R + 40, 152 + 110 * i), lab, font(22), GRAY, a, "lm")
        fade_text(d, (R + 40, 172 + 110 * i), val, font(44, True), col, a)
    a = ease(prog(t, S.ls(2) + 5.0, S.ls(2) + 6.0))
    fade_text(d, (R + 40, 480), "比：9,592 ÷ 8,686 ≒ 1.104", font(24, True), RED, a)
    a = ease(prog(t, S.ls(3) + 4.0, S.ls(3) + 5.0))
    fade_text(d, (R + 40, 530), "比が 1 に向かうことは", font(24), NAVY, a)
    fade_text(d, (R + 40, 564), "約 100 年後（1896）に証明", font(24, True), NAVY, a)
    return im


# ---------------------------------------------------------------- 6 素数レース（4 で割った余り）
_r1 = np.cumsum(PRIMES % 4 == 1)
_r3 = np.cumsum(PRIMES % 4 == 3)
_diff = _r3 - _r1


def fig_6(t, S):
    im, d = canvas()
    # 上：小さい素数の帯
    a = ease(prog(t, S.ls(2) + 0.2, S.ls(2) + 1.2))
    ps = [p for p in PRIMES[:40] if p > 2][:24]
    x0 = 70
    for i, p in enumerate(ps):
        c = BLUE if p % 4 == 1 else RED
        xx = x0 + i * 67
        d.rounded_rectangle([xx, 30, xx + 58, 78], 8, fill=mix(BG, WHITE, a), outline=mix(BG, c, a), width=3)
        ctext(d, (xx + 29, 54), str(p), font(22, True), mix(BG, c, a))
    fade_text(d, (x0, 110), "■ 4 で割って 1 余る", font(22, True), BLUE, a)
    fade_text(d, (x0 + 290, 110), "■ 4 で割って 3 余る", font(22, True), RED, a)
    # 下：差のグラフ
    L, R, T, B = 150, FW - 470, 150, FH - 70
    y0 = (T + B) / 2
    k3, k4 = S.ls(3), S.ls(4)
    p = prog(t, k3 + 0.3, S.le(3) - 1.5)
    p2 = prog(t, k4 + 0.2, S.le(4))
    xmax = 30000 if p2 <= 0 else 30000 * (1e6 / 30000) ** ease(p2)
    logx = p2 > 0
    if t < k3:
        xm = 0
    else:
        xm = 30000 * ease(p) if p2 <= 0 else xmax
    X = (lambda x: L + x / 30000 * (R - L)) if not logx else (lambda x: L + (math.log(max(x, 3)) - math.log(3)) / (math.log(xmax) - math.log(3)) * (R - L))
    kk = int(np.searchsorted(PRIMES, max(xm, 30000), side="right"))
    amp = max(8, float(np.abs(_diff[:kk]).max()) * 1.15)
    Y = lambda v: y0 - v / amp * (B - T) / 2
    d.rectangle([L, T, R, B], fill=WHITE)
    d.line([(L, y0), (R, y0)], fill=MID, width=2)
    d.text((L - 14, Y(amp * 0.85)), "3 余る方が多い", font=font(20), fill=RED, anchor="rm")
    d.text((L - 14, Y(-amp * 0.85)), "1 余る方が多い", font=font(20), fill=BLUE, anchor="rm")
    if xm > 3:
        k = int(np.searchsorted(PRIMES, xm, side="right"))
        idx = np.arange(1, k)
        if len(idx) > 3000:
            idx = np.unique(np.concatenate([np.linspace(1, k - 1, 3000).astype(int), np.nonzero(_diff[:k] <= 0)[0]]))
        pts = [(X(PRIMES[i]), min(max(Y(_diff[i]), T + 2), B - 2)) for i in idx if PRIMES[i] > 2]
        if len(pts) > 1:
            d.line(pts, fill=NAVY, width=2)
        # 数
        d.text((R + 40, 190), "1 余る素数", font=font(22), fill=BLUE)
        d.text((R + 40, 240), fmt(int(_r1[k - 1])), font=font(40, True), fill=BLUE)
        d.text((R + 40, 300), "3 余る素数", font=font(22), fill=RED)
        d.text((R + 40, 350), fmt(int(_r3[k - 1])), font=font(40, True), fill=RED)
        d.text((R + 40, 420), f"{fmt(int(PRIMES[k - 1]))} まで", font=font(24), fill=GRAY)
        if xm >= 26861:
            xx = X(26861)
            d.line([(xx, T + 10), (xx, B - 10)], fill=mix(WHITE, BLUE, 0.6), width=2)
            lab = "26,861：初めて 1 余る側が先頭"
            if logx:
                d.text((xx + 8, B - 20), lab, font=font(20, True), fill=BLUE, anchor="ls")
            else:
                d.text((xx - 8, B - 20), lab, font=font(20, True), fill=BLUE, anchor="rs")
    if logx:
        ctext(d, ((L + R) / 2, B + 34), "（ここから目盛りを 10 倍ごとに縮めて、100 万まで）", font(20), GRAY)
    else:
        ctext(d, ((L + R) / 2, B + 34), "素数を小さい方から数えていく", font(20), GRAY)
    return im


# ---------------------------------------------------------------- 6b チェビシェフの幅
_rx = np.unique(np.round(np.logspace(2, 6, 900)).astype(int))
_rr = np.searchsorted(PRIMES, _rx, side="right") / (_rx / np.log(_rx))


def fig_6b(t, S):
    im, d = canvas()
    L, R, T, B = 150, FW - 480, 40, FH - 90
    X = lambda x: L + (math.log10(x) - 2) / 4 * (R - L)
    Y = lambda v: B - (v - 0.85) / (1.30 - 0.85) * (B - T)
    d.rectangle([L, T, R, B], fill=WHITE)
    for e in range(2, 7):
        d.line([(X(10 ** e), B), (X(10 ** e), B + 8)], fill=MID, width=2)
        ctext(d, (X(10 ** e), B + 30), fmt(10 ** e), font(20), GRAY)
    for v in [0.9, 1.0, 1.1, 1.2, 1.3]:
        d.line([(L - 8, Y(v)), (L, Y(v))], fill=MID, width=2)
        ctext(d, (L - 16, Y(v)), f"{v:.1f}", font(20), GRAY, "rm")
    ctext(d, ((L + R) / 2, B + 62), "$x$（目盛りは10倍ごと）", font(20), GRAY)
    a = ease(prog(t, S.ls(1) + 0.5, S.ls(1) + 2.0))
    if a > 0:
        d.rectangle([L, Y(1.10555), R, Y(0.92129)], fill=mix(WHITE, LBLUE, a))
        d.line([(L, Y(1.10555)), (R, Y(1.10555))], fill=mix(WHITE, BLUE, a), width=2)
        d.line([(L, Y(0.92129)), (R, Y(0.92129))], fill=mix(WHITE, BLUE, a), width=2)
    d.line([(L, Y(1.0)), (R, Y(1.0))], fill=MID, width=1)
    q = ease(prog(t, S.ls(1) + 1.5, S.le(1) - 1.0))
    m = max(2, int(len(_rx) * q)) if t >= S.ls(1) + 1.5 else 0
    if m:
        d.line([(X(x), Y(v)) for x, v in zip(_rx[:m], _rr[:m])], fill=NAVY, width=4)
    fade_text(d, (L + 14, T + 34), r"縦：$\pi(x) \div (x/\log x)$", font(22, True), NAVY, 1.0, "lm")
    fade_text(d, (R + 40, 120), "上の線：1.10555", font(22), BLUE, a)
    fade_text(d, (R + 40, 160), "下の線：0.92129", font(22), BLUE, a)
    fade_text(d, (R + 40, 266), "十分大きい $x$ で、", font(26, True), NAVY, a, "lm")
    fade_text(d, (R + 40, 290), "比はこの幅に収まる", font(26, True), NAVY, a)
    fade_text(d, (R + 40, 350), "（チェビシェフ、1850 年前後）", font(22), GRAY, a)
    fade_text(d, (R + 40, 430), "比が 1 になることの", font(22), GRAY, q)
    fade_text(d, (R + 40, 464), "証明は、まだ先", font(22), GRAY, q)
    return im


# ---------------------------------------------------------------- 7 複素平面
ZEROS = [14.134725, 21.022040, 25.010858]


def plane_xy():
    L, R, T, B = 140, 1240, 20, FH - 60
    X = lambda re: L + (re + 7.5) / 11 * (R - L)
    Y = lambda im_: B - im_ / 30 * (B - T - 20)
    return L, R, T, B, X, Y


def fig_7(t, S):
    im, d = canvas()
    L, R, T, B, X, Y = plane_xy()
    # 論文の札（1 行目）
    a = ease(prog(t, S.ls(1) + 0.3, S.ls(1) + 1.2))
    if a > 0:
        cx = 1290
        d.rounded_rectangle([cx, 30, FW - 30, 250], 10, fill=mix(BG, WHITE, a), outline=mix(BG, LIGHT, a), width=2)
        fade_text(d, (cx + 24, 70), "1859 年 リーマン", font(24, True), GRAY, a)
        fade_text(d, (cx + 24, 115), "「与えられた数より", font(26, True), NAVY, a)
        fade_text(d, (cx + 24, 152), "小さい素数の個数について」", font(26, True), NAVY, a)
        fade_text(d, (cx + 24, 205), "自筆の原稿は 6 ページ", font(22), GRAY, a)
    ap = ease(prog(t, S.ls(2) + 0.3, S.ls(2) + 1.3))
    if ap <= 0:
        return im
    # 領域
    r3 = ease(prog(t, S.ls(3) + 0.3, S.ls(3) + 1.3))
    r4 = ease(prog(t, S.ls(4) + 1.0, S.ls(4) + 3.0))
    d.rectangle([L, T, R, B], fill=mix(BG, WHITE, ap))
    if r4 > 0:
        d.rectangle([L, T, R, B], fill=mix(WHITE, (0xEE, 0xF2, 0xF6), r4))
    if r3 > 0:
        d.rectangle([X(1), T, R, B], fill=mix(WHITE, LBLUE, r3))
        if r4 < 1:
            fade_text(d, (X(1) + 16, T + 40), "和がそのまま意味を持つ所", font(22, True), BLUE, r3 * (1 - r4))
            fade_text(d, (X(1) + 16, T + 86), "（実部 $>1$）", font(22), BLUE, r3 * (1 - r4), "lm")
    # 帯と線
    r7 = ease(prog(t, S.ls(7) + 0.3, S.ls(7) + 1.5))
    if r7 > 0:
        d.rectangle([X(0), T, X(1), B], fill=mix((0xEE, 0xF2, 0xF6), (0xFB, 0xEF, 0xD8), r7))
    # 軸
    col = mix(BG, MID, ap)
    d.line([(L, Y(0)), (R, Y(0))], fill=col, width=2)
    d.line([(X(0), T), (X(0), B)], fill=col, width=2)
    for re in range(-7, 4):
        d.line([(X(re), Y(0) - 6), (X(re), Y(0) + 6)], fill=col, width=2)
        ctext(d, (X(re), Y(0) + 24), str(re), font(18), mix(BG, GRAY, ap))
    for im_ in (10, 20, 30):
        d.line([(X(0) - 6, Y(im_)), (X(0) + 6, Y(im_))], fill=col, width=2)
        ctext(d, (X(0) - 12, Y(im_)), str(im_), font(18), mix(BG, GRAY, ap), "rm")
    fade_text(d, (R - 6, Y(0) - 12), "実部", font(20, True), GRAY, ap, "rs")
    fade_text(d, (X(0) - 14, Y(26)), "虚部（上半分だけ表示）", font(20, True), GRAY, ap, "rm")
    if r7 > 0:
        for yy in range(int(T), int(B), 18):
            d.line([(X(0.5), yy), (X(0.5), yy + 10)], fill=mix(BG, BLUE, r7), width=3)
        fade_text(d, (X(1) + 12, Y(29)), "↙ 実部 $1/2$ の線", font(20, True), BLUE, r7, "lm")
        fade_text(d, (X(1) + 10, Y(3)), "← 帯：実部 0〜1", font(20), GOLD, r7, "lm")
    # s=1
    if r4 > 0:
        cx, cy = X(1), Y(0)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=mix(WHITE, RED, r4))
        fade_text(d, (cx + 14, cy + 44), "$s=1$ は除く", font(20, True), RED, r4, "lm")
        fade_text(d, (L + 16, T + 40), "別の式で、平面全体へ続きを定める（解析接続）", font(22, True), NAVY, r4)
    # ζ
    r5 = ease(prog(t, S.ls(5) + 0.3, S.ls(5) + 1.2))
    fade_text(d, (1300, 370), r"$\zeta(s)$", font(64, True), NAVY, r5, "lm")
    fade_text(d, (1300, 410), "ゼータ（リーマンが使った記号）", font(22), GRAY, r5)
    # 自明な零点
    r6 = ease(prog(t, S.ls(6) + 2.0, S.ls(6) + 3.0))
    if r6 > 0:
        for re in (-2, -4, -6):
            cx, cy = X(re), Y(0)
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=mix(WHITE, NAVY, r6))
        fade_text(d, (X(-4), Y(0) - 30), r"自明な零点 $-2,\,-4,\,-6,\,\ldots$", font(20, True), NAVY, r6, "ms")
    # 非自明な零点
    for i, g in enumerate(ZEROS):
        a = ease(prog(t, S.ls(8) + 1.5 + 1.0 * i, S.ls(8) + 2.2 + 1.0 * i))
        if a > 0:
            cx, cy = X(0.5), Y(g)
            r = 10
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(WHITE, RED, a))
            fade_text(d, (cx + 22, cy), f"$\\frac{{1}}{{2}}+{g:.2f}\\,i$", font(22, True), RED, a, "lm")
    a = ease(prog(t, S.ls(8) + 5.0, S.ls(8) + 6.0))
    fade_text(d, (1300, 520), "計算で確かめた最初の零点", font(22, True), RED, a)
    fade_text(d, (1300, 568), "どれも実部 $1/2$ の線の上", font(22, True), RED, a, "lm")
    return im


# ---------------------------------------------------------------- 8 予想の一文
def fig_8(t, S):
    im, d = canvas()
    # 左：引用
    qa = ease(prog(t, S.ls(1) + 2.5, S.ls(1) + 3.5))
    qb = ease(prog(t, S.ls(3) + 0.3, S.ls(3) + 1.3))
    d.rectangle([0, 20, 900, 420], fill=mix(BG, NAVY, max(qa, 0.0)))
    if qa > 0:
        lines_a = ["「根がすべて実数であることは、", "　たいへんありそうなこと", "　（sehr wahrscheinlich）だ。"]
        for i, s in enumerate(lines_a):
            d.text((40, 70 + 52 * i), s, font=font(32, True), fill=mix(NAVY, WHITE, qa))
    if qb > 0:
        lines_b = ["厳密な証明が望ましいが、手短に何度か試して", "実らなかった。次の目的には要らないので、", "ひとまず脇に置いた。」"]
        for i, s in enumerate(lines_b):
            d.text((40, 250 + 42 * i), s, font=font(24), fill=mix(NAVY, LIGHT, qb))
    fade_text(d, (0, 462), r"リーマン（1859）。自分の作った関数 $\xi(t)$ について書いた。", font(20), GRAY, qa, "lm")
    # 右：t の実数の根 → 実部 1/2 の線
    u = ease(prog(t, S.ls(2) + 0.5, S.ls(2) + 3.5))
    a2 = ease(prog(t, S.ls(2) + 0.0, S.ls(2) + 0.8))
    if a2 > 0:
        ox, oy = 1300, 560
        Lh = 380
        # 角度 0（横の t 軸）→ 90 度（縦の線）
        ang = u * math.pi / 2
        dx, dy = math.cos(ang), -math.sin(ang)
        x0, y0 = ox + 0 * dx, oy
        d.line([(ox - 260, oy), (ox + 420, oy)], fill=mix(BG, LIGHT, a2 * (1 - u * 0.5)), width=2)
        ex, ey = ox + dx * (Lh + 30), oy + dy * (Lh + 30)
        d.line([(ox, oy), (ex, ey)], fill=mix(BG, BLUE, a2), width=4)
        for g in [14.13, 21.02, 25.01]:
            r = g / 30 * Lh
            cx, cy = ox + dx * r, oy + dy * r
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=mix(BG, RED, a2))
        lab0 = "$t$ の実数の根（リーマンの書き方）"
        lab1 = "実部 $1/2$ の線の上の零点（今の言い方）"
        fade_text(d, (ox - 260, oy + 40), lab0, font(22, True), GRAY, a2 * (1 - u))
        fade_text(d, (ox - 260, oy + 40), r"$s=\frac{1}{2}+it$ で写すと", font(22, True), GRAY, u)
        fade_text(d, (ox + 30, oy - Lh - 20), lab1, font(22, True), BLUE, u, "ls")
    a4 = ease(prog(t, S.ls(4) + 0.3, S.ls(4) + 1.3))
    fade_text(d, (0, 560), "論文の脇道の一文 → リーマン予想", font(34, True), NAVY, a4)
    a5 = ease(prog(t, S.ls(4) + 3.0, S.ls(4) + 4.0))
    fade_text(d, (0, 620), "では、なぜ線の位置が大事なのか？", font(28, True), RED, a5)
    return im


# ---------------------------------------------------------------- 9 零点が素数の階段を描く
ZN = None
X9 = np.linspace(1.5, 60, 1400)


def _vm(n):
    for p in range(2, n + 1):
        if n % p == 0:
            m = n
            while m % p == 0:
                m //= p
            return math.log(p) if m == 1 else 0.0
    return 0.0


PSI9 = np.zeros_like(X9)
for _n in range(2, 61):
    PSI9 += _vm(_n) * (X9 >= _n)
_A9 = None


def approx9(N):
    global _A9
    if _A9 is None:
        z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zeros100.npy"))
        base = X9 - math.log(2 * math.pi) - 0.5 * np.log(1 - X9 ** -2.0)
        lx = np.log(X9)
        terms = []
        for g in z:
            rho = 0.5 + 1j * g
            terms.append(-2 * np.real(np.exp(rho * lx) / rho))
        cum = np.cumsum(np.array(terms), axis=0)
        _A9 = (base, cum)
    base, cum = _A9
    if N <= 0:
        return base
    return base + cum[min(N, 100) - 1]


def fig_9(t, S):
    im, d = canvas()
    L, R = 120, 1250
    T1, B1 = 20, 410
    T2, B2 = 440, FH - 40
    X = lambda x: L + (x - 1.5) / (60 - 1.5) * (R - L)
    Y1 = lambda v: B1 - v / 64 * (B1 - T1)
    Y2 = lambda v: (T2 + B2) / 2 - v / 9 * (B2 - T2) / 2
    d.rectangle([L, T1, R, B1], fill=WHITE)
    for x in range(10, 61, 10):
        d.line([(X(x), B1), (X(x), B1 + 6)], fill=MID, width=2)
        ctext(d, (X(x), B1 + 18), str(x), font(16), GRAY)
    # 階段
    p1 = prog(t, S.ls(1) + 0.3, S.le(1) - 0.5)
    if t >= S.ls(1):
        xm = 1.5 + (60 - 1.5) * ease(p1)
        m = int(np.searchsorted(X9, xm))
        if m > 1:
            pts = []
            for x, v in zip(X9[:m], PSI9[:m]):
                pts.append((X(x), Y1(v)))
            d.line(pts, fill=NAVY, width=4)
    a = ease(prog(t, S.ls(1) + 3.0, S.ls(1) + 4.0))
    fade_text(d, (L + 16, T1 + 34), r"素数の階段：素数と素数の累乗 $p^k$ で、$\log p$ ずつ上がる", font(20, True), NAVY, a, "lm")
    # 平均の線
    a2 = ease(prog(t, S.ls(2) + 0.3, S.ls(2) + 1.5))
    if a2 > 0:
        d.line([(X(1.5), Y1(1.5)), (X(1.5 + (60 - 1.5) * a2), Y1(1.5 + (60 - 1.5) * a2))], fill=MID, width=2)
        fade_text(d, (X(52), Y1(56)), "平均：$y=x$", font(20, True), GRAY, a2, "rs")
    # 零点の数
    N = 0
    for k, n in [(4, 1), (5, 5), (6, 20), (7, 100)]:
        if t >= S.ls(k) + 0.6:
            N = n
    # 4→5 の間などは、行の中で数を増やす
    if t >= S.ls(5) + 0.6 and t < S.ls(6):
        N = min(5, 1 + int(4 * prog(t, S.ls(5) + 0.6, S.ls(5) + 2.6) + 0.999))
    if t >= S.ls(6) + 0.6 and t < S.ls(7):
        N = min(20, 5 + int(15 * prog(t, S.ls(6) + 0.6, S.ls(6) + 2.6) + 0.999))
    if t >= S.ls(7) + 0.6:
        N = min(100, 20 + int(80 * prog(t, S.ls(7) + 0.6, S.ls(7) + 3.6) + 0.999))
    a3 = ease(prog(t, S.ls(4) + 0.3, S.ls(4) + 1.0))
    if N > 0:
        ap = approx9(N)
        d.line([(X(x), Y1(v)) for x, v in zip(X9, ap)], fill=mix(WHITE, BLUE, a3), width=3)
    # 右の説明
    rx = 1300
    a = ease(prog(t, S.ls(3) + 0.3, S.ls(3) + 1.3))
    fade_text(d, (rx, 50), "リーマンの明示公式", font(24, True), GRAY, a)
    fade_text(d, (rx, 110), "階段 $= x$", font(30, True), NAVY, a, "lm")
    fade_text(d, (rx, 150), "$-$（零点ごとの波の和）", font(26, True), BLUE, a, "lm")
    fade_text(d, (rx, 186), "$-$ 小さな項", font(22), GRAY, a, "lm")
    if N > 0:
        d.text((rx, 250), "足した零点", font=font(22), fill=GRAY)
        d.text((rx, 300), f"{N} 組", font=font(48, True), fill=BLUE)
        d.text((rx, 372), "（上下の 1 組で 1 つの波）", font=font(18), fill=GRAY)
    # 下の段：ずれ
    a8 = ease(prog(t, S.ls(8) + 0.3, S.ls(8) + 1.5))
    if a8 > 0:
        d.rectangle([L, T2, R, B2], fill=mix(BG, WHITE, a8))
        d.line([(L, Y2(0)), (R, Y2(0))], fill=mix(BG, MID, a8), width=2)
        dev = PSI9 - X9
        d.line([(X(x), Y2(v)) for x, v in zip(X9, dev)], fill=mix(WHITE, NAVY, a8), width=3)
        ap = approx9(max(N, 1)) - X9
        d.line([(X(x), Y2(v)) for x, v in zip(X9, ap)], fill=mix(WHITE, BLUE, a8), width=2)
        fade_text(d, (L + 14, T2 + 26), "ずれ：階段 − 平均（黒）と、零点の波の和（青）", font(20, True), NAVY, a8)
    a10 = ease(prog(t, S.ls(10) + 1.0, S.ls(10) + 2.5))
    if a10 > 0:
        env = [(X(x), Y2(math.sqrt(x))) for x in X9]
        env2 = [(X(x), Y2(-math.sqrt(x))) for x in X9]
        for pts in (env, env2):
            for i in range(0, len(pts) - 8, 16):
                d.line(pts[i:i + 8], fill=mix(WHITE, RED, a10), width=2)
        fade_text(d, (R - 10, Y2(math.sqrt(60)) + 30), r"$\pm\sqrt{x}$", font(20, True), RED, a10, "rs")
    # 波の 2 つの性質
    a9 = ease(prog(t, S.ls(9) + 0.3, S.ls(9) + 1.3))
    fade_text(d, (rx, 462), r"零点 $\frac{1}{2}+i\gamma$ の", font(22), GRAY, a9, "lm")
    fade_text(d, (rx, 506), r"高さ $\gamma$ → 波の細かさ", font(24, True), BLUE, a9, "lm")
    a9b = ease(prog(t, S.ls(9) + 3.0, S.ls(9) + 4.0))
    fade_text(d, (rx, 546), "実部 → 波の伸び方", font(24, True), RED, a9b, "lm")
    a11 = ease(prog(t, S.ls(11) + 0.5, S.ls(11) + 1.5))
    fade_text(d, (rx, 600), "平均からのずれは", font(24, True), NAVY, a11)
    fade_text(d, (rx, 636), "ほぼ平方根の程度", font(24, True), NAVY, a11)
    return im


# ---------------------------------------------------------------- 10 その後（年表と帯）
ROWS10 = [("1896", "アダマールとド・ラ・ヴァレ・プーサンが素数定理を証明", "決め手：実部 1 の線の上に零点が無い"),
          ("1900", "ヒルベルトの 23 の問題", "第 8 問題の一部に挙げられた"),
          ("1914", "ハーディ", "実部 $1/2$ の線の上に零点が無限にある（全部ではない）")]


def fig_10(t, S):
    im, d = canvas()
    show = [(1, 0), (3, 1), (3, 2)]
    for i, (k, r) in enumerate(show):
        off = 0.3 if i != 2 else 5.0
        a = ease(prog(t, S.ls(k) + off, S.ls(k) + off + 0.9))
        y = 40 + 190 * r
        d.rectangle([0, y, 1050, y + 160], fill=mix(BG, WHITE, a), outline=mix(BG, LIGHT, a), width=2)
        fade_text(d, (30, y + 30), ROWS10[r][0], font(40, True), NAVY, a)
        fade_text(d, (200, y + 32), ROWS10[r][1], font(26, True), NAVY, a)
        fade_text(d, (200, y + 104), ROWS10[r][2], font(24), BLUE if r != 0 else RED, a, "lm")
    # 右：帯の右の縁
    a = ease(prog(t, S.ls(2) + 0.3, S.ls(2) + 1.3))
    if a > 0:
        L, R, T, B = 1180, 1700, 40, 560
        X = lambda re: L + (re + 0.5) / 2.0 * (R - L)
        d.rectangle([L, T, R, B], fill=mix(BG, WHITE, a))
        d.rectangle([X(0), T, X(1), B], fill=mix(BG, (0xFB, 0xEF, 0xD8), a))
        d.line([(X(0), T), (X(0), B)], fill=mix(BG, MID, a), width=2)
        d.line([(X(1), T), (X(1), B)], fill=mix(BG, RED, a), width=6)
        for yy in range(T, B, 18):
            d.line([(X(0.5), yy), (X(0.5), yy + 10)], fill=mix(BG, BLUE, a), width=3)
        ctext(d, (X(0), B + 24), "0", font(20), mix(BG, GRAY, a))
        ctext(d, (X(0.5), B + 28), r"$\frac{1}{2}$", font(20), mix(BG, BLUE, a))
        ctext(d, (X(1), B + 24), "1", font(20), mix(BG, RED, a))
        fade_text(d, (X(1) + 14, T + 50), "ここに", font(22, True), RED, a)
        fade_text(d, (X(1) + 14, T + 84), "零点が無い", font(22, True), RED, a)
        fade_text(d, (L, B + 70), "素数定理にはこれで足りた", font(24, True), NAVY, a)
    return im


# ---------------------------------------------------------------- 10b 零点の確認の伸び
BARS10 = [("1903", "グラム", 15, "15 個", None),
          ("1953", "チューリング", 1104, "1,104 個", None),
          ("2004", "グルドンら", 1e13, "10 兆個", "最初の $10^{13}$ 個"),
          ("2021", "プラット、トルド", 1.2363e13, "約 12 兆個", "高さ 3 兆まで厳密に。個数は換算")]


def fig_10b(t, S):
    im, d = canvas()
    L, R, T, B = 300, 1230, 40, FH - 70
    Xv = lambda v: L + math.log10(v) / 14 * (R - L)
    d.rectangle([L, T, R, B], fill=WHITE)
    for e in range(0, 15, 2):
        d.line([(Xv(10 ** e), B), (Xv(10 ** e), B + 8)], fill=MID, width=2)
        lab = {0: "1", 2: "100", 4: "1 万", 6: "100 万", 8: "1 億", 10: "100 億", 12: "1 兆", 14: "100 兆"}[e]
        ctext(d, (Xv(10 ** e), B + 30), lab, font(20), GRAY)
    ctext(d, ((L + R) / 2, B + 58), "線の上にあると確かめた零点の数（目盛りは 100 倍ごと）", font(20), GRAY)
    bh = 92
    for i, (yr, who, v, lab, note) in enumerate(BARS10):
        k, off = (1, 0.5 + 2.6 * i) if i < 2 else (2, 0.5 + 3.5 * (i - 2))
        a = ease(prog(t, S.ls(k) + off, S.ls(k) + off + 1.2))
        if a <= 0:
            continue
        y = T + 30 + i * (bh + 30)
        ctext(d, (L - 20, y + 30), yr, font(30, True), mix(BG, NAVY, a), "rm")
        ctext(d, (L - 20, y + 68), who, font(20), mix(BG, GRAY, a), "rm")
        xe = L + (Xv(v) - L) * a
        d.rectangle([L, y + 10, xe, y + bh], fill=mix(WHITE, BLUE if i < 3 else (0x24, 0x4B, 0x73), a))
        d.text((xe + 14, y + 40), lab, font=font(28, True), fill=mix(WHITE, NAVY, a), anchor="lm")
        if note:
            TX(d, (xe + 14, y + 78), note, font(18), mix(WHITE, GRAY, a), "lm")
    a = ease(prog(t, S.ls(3) + 0.3, S.ls(3) + 1.3))
    if a > 0:
        fade_text(d, (1530, 220), "零点は", font(30, True), NAVY, a)
        fade_text(d, (1530, 270), "無限にある", font(40, True), RED, a)
        fade_text(d, (1530, 330), "計算で全部は", font(26), NAVY, a)
        fade_text(d, (1530, 366), "確かめられない", font(26), NAVY, a)
    return im


# ---------------------------------------------------------------- 11 2026 年の今
STAT = [("2026 年 11 月", "アルポゲが Claude と作った形式証明を発表", "済", GREEN),
        ("機械の検査", "Lean による検査は通ったと報告されている", "報告", GREEN),
        ("数学者の確認", "独立した確認と、広い受け入れ", "途中", GOLD),
        ("クレイ研究所", "懸賞の認定", "まだ", MID)]


def fig_11(t, S):
    im, d = canvas()
    when = [(1, 0.3), (2, 0.3), (2, 3.5), (3, 0.3)]
    for i, (lab, body, st, col) in enumerate(STAT):
        k, off = when[i]
        a = ease(prog(t, S.ls(k) + off, S.ls(k) + off + 0.9))
        y = 30 + i * 158
        d.rectangle([180, y, 1560, y + 132], fill=mix(BG, WHITE, a), outline=mix(BG, LIGHT, a), width=2)
        d.rectangle([180, y, 192, y + 132], fill=mix(BG, col, a))
        fade_text(d, (230, y + 44), lab, font(26, True), GRAY, a, "lm")
        fade_text(d, (230, y + 92), body, font(30, True), NAVY, a, "lm")
        d.rounded_rectangle([1380, y + 36, 1520, y + 96], 30, fill=mix(BG, col, a))
        ctext(d, (1450, y + 66), st, font(28, True), mix(BG, WHITE, a))
        if i < 3:
            ctext(d, (110, y + 66), str(i + 1), font(34, True), mix(BG, MID, a))
        else:
            ctext(d, (110, y + 66), "4", font(34, True), mix(BG, MID, a))
    return im


FIGS = {"2": fig_2, "3": fig_3, "3b": fig_3b, "4": fig_4, "4b": fig_4b, "5": fig_5, "5b": fig_5b,
        "6": fig_6, "6b": fig_6b, "7": fig_7, "8": fig_8, "9": fig_9, "10": fig_10, "10b": fig_10b, "11": fig_11}


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in FIGS.items():
        f(1e9, FINAL).save(os.path.join(out, f"fig_{k}.png"))
        print(k)
