"""図解（作り直し、2026-12-02）。平面で大きく描く。立体はゼータの曲面だけ。
fig(t, S) → 図の枠（FW×FH）の RGB。S が None なら最後の形（資料に貼る）。2 倍で描いて縮める（線をなめらかに）。"""
import math
import os
import sys

sys.path.insert(0, os.path.expanduser(os.environ.get("DECK_SCRIPTS") or "~/.claude/skills/deck-explainer/scripts"))
from dvlib import *  # noqa: F401,F403

FW, FH, SS = 1742, 640, 2
PAPER = (0xF6, 0xF6, 0xF6)
INK = (0x22, 0x2B, 0x36)
NAVY = (0x33, 0x33, 0x33)
GRAY = (0x6B, 0x72, 0x80)
LGRAY = (0xD4, 0xD4, 0xD4)
PALE = (0xE8, 0xE8, 0xE8)
BLUE = (0x2F, 0x5F, 0x8F)
RED = (0xB0, 0x3A, 0x2A)
GREEN = (0x3F, 0x9A, 0x6B)
GOLD = (0xC7, 0x96, 0x2C)
WOOD = (0x8A, 0x6E, 0x3C)
WHITE = (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))


def mix(a, b, u):
    u = min(max(u, 0.0), 1.0)
    return tuple(int(round(x + (y - x) * u)) for x, y in zip(a, b))


class Cv:
    def __init__(s, bg=PAPER):
        s.im = Image.new("RGB", (FW * SS, FH * SS), bg)
        s.d = ImageDraw.Draw(s.im)
        s.bg = bg

    def c(s, col, a=1.0):
        return mix(s.bg, col, a)

    def rect(s, x0, y0, x1, y1, fill=None, outline=None, w=3, r=0, a=1.0):
        if a <= 0 or x1 <= x0 or y1 <= y0:
            return
        kw = dict(fill=s.c(fill, a) if fill else None, outline=s.c(outline, a) if outline else None, width=int(w * SS))
        box = [x0 * SS, y0 * SS, x1 * SS, y1 * SS]
        if r:
            s.d.rounded_rectangle(box, min(r * SS, (x1 - x0) * SS / 2, (y1 - y0) * SS / 2), **kw)
        else:
            s.d.rectangle(box, **kw)

    def line(s, pts, col, w=3, a=1.0):
        if a <= 0 or len(pts) < 2:
            return
        s.d.line([(x * SS, y * SS) for x, y in pts], fill=s.c(col, a), width=max(1, int(w * SS)), joint="curve")

    def circ(s, x, y, r, fill=None, outline=None, w=3, a=1.0):
        if a <= 0 or r <= 0:
            return
        s.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=s.c(fill, a) if fill else None,
                    outline=s.c(outline, a) if outline else None, width=int(w * SS))

    def poly(s, pts, fill=None, outline=None, w=3, a=1.0):
        if a <= 0:
            return
        s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=s.c(fill, a) if fill else None,
                    outline=s.c(outline, a) if outline else None, width=int(w * SS))

    def text(s, x, y, t, size, col=INK, bold=False, anchor="la", a=1.0):
        if a <= 0:
            return
        s.d.text((x * SS, y * SS), t, font=font(size * SS, bold), fill=s.c(col, a), anchor=anchor)

    def arrow(s, x0, y0, x1, y1, col, w=5, a=1.0, head=18):
        if a <= 0:
            return
        ang = math.atan2(y1 - y0, x1 - x0)
        bx, by = x1 - head * math.cos(ang), y1 - head * math.sin(ang)
        s.line([(x0, y0), (bx, by)], col, w, a)
        s.poly([(x1, y1), (bx - head * 0.6 * math.sin(ang), by + head * 0.6 * math.cos(ang)),
                (bx + head * 0.6 * math.sin(ang), by - head * 0.6 * math.cos(ang))], fill=col, a=a)

    def dash(s, x0, y0, x1, y1, col, w=3, a=1.0, seg=14, gap=10):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L // (seg + gap)) + 1
        for i in range(n):
            u0, u1 = i * (seg + gap) / L, min((i * (seg + gap) + seg) / L, 1)
            if u0 >= 1:
                break
            s.line([(x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0), (x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1)], col, w, a)

    def paste(s, im, x, y):
        s.im.paste(im, (int(x * SS), int(y * SS)), im if im.mode == "RGBA" else None)

    def out(s):
        return np.asarray(s.im.resize((FW, FH), Image.LANCZOS)).copy()


def tw(t, size, bold=False):
    return MX.width(t, size, bold)


def person(cv, x, y, h, col, a=1.0):
    """人の印。(x, y) は足もとの中央、h は背の高さ"""
    r = h * 0.2
    cv.circ(x, y - h + r, r, fill=col, a=a)
    cv.rect(x - h * 0.27, y - h + 2 * r + h * 0.05, x + h * 0.27, y, fill=col, r=h * 0.16, a=a)


def robot(cv, x, y, h, col, a=1.0):
    """AI の印（四角い頭と目）"""
    w, top = h * 0.84, y - h
    cv.line([(x, top + h * 0.02), (x, top + h * 0.16)], col, max(2, h * 0.05), a)
    cv.circ(x, top + h * 0.04, h * 0.06, fill=col, a=a)
    cv.rect(x - w / 2, top + h * 0.15, x + w / 2, top + h * 0.64, fill=col, r=h * 0.1, a=a)
    for dx in (-0.2, 0.2):
        cv.circ(x + w * dx, top + h * 0.39, h * 0.075, fill=WHITE, a=a)
    cv.rect(x - w * 0.36, top + h * 0.7, x + w * 0.36, y, fill=col, r=h * 0.08, a=a)


def check(cv, x, y, sz, col, a=1.0, w=6):
    cv.line([(x - sz * 0.5, y), (x - sz * 0.12, y + sz * 0.38), (x + sz * 0.55, y - sz * 0.42)], col, w, a)


def chip(cv, x, y, t, size=28, fg=WHITE, fill=BLUE, outline=None, a=1.0, anchor="l", bold=True, padx=18, h=None):
    """角の丸い札。(x, y) は左端（anchor="m" なら中央）と縦の中央。幅を返す"""
    wd = tw(t, size, bold) + padx * 2
    h = h or size + 22
    x0 = x - wd / 2 if anchor == "m" else (x - wd if anchor == "r" else x)
    cv.rect(x0, y - h / 2, x0 + wd, y + h / 2, fill=fill, outline=outline, w=3, r=h / 2 if h < 70 else 14, a=a)
    cv.text(x0 + padx, y + 1, t, size, fg, bold, "lm", a)
    return wd


def medal(cv, x, y, r, col, a=1.0):
    cv.poly([(x - r * 0.6, y - r * 1.9), (x - r * 0.1, y - r * 1.9), (x + r * 0.25, y - r * 0.6), (x - r * 0.25, y - r * 0.6)], fill=BLUE, a=a)
    cv.poly([(x + r * 0.6, y - r * 1.9), (x + r * 0.1, y - r * 1.9), (x - r * 0.25, y - r * 0.6), (x + r * 0.25, y - r * 0.6)], fill=RED, a=a)
    cv.circ(x, y, r, fill=col, outline=mix(col, INK, 0.3), w=3, a=a)


def page_icon(cv, x, y, w, h, col=WHITE, a=1.0, lines=3):
    cv.rect(x, y, x + w, y + h, fill=col, outline=GRAY, w=2, r=3, a=a)
    for i in range(lines):
        yy = y + h * (0.28 + 0.2 * i)
        cv.line([(x + w * 0.2, yy), (x + w * 0.8, yy)], LGRAY, 2, a)


def work_dir():
    """語の時刻を読む作業フォルダ。声と行の時刻を読んだのと同じ所を使う:
    deckvid が知らせた所（CTX.work、新しい deck-explainer）→ AIK_WORK → コマンドの 1 つ目の引数（deckvid.py・chk_words.py の作業フォルダ）"""
    cands = [getattr(CTX, "work", None), os.environ.get("AIK_WORK")] + sys.argv[1:2] + ["~/.local/share/video-scene/work/ai-knowledge"]
    for c in cands:
        if c and os.path.exists(os.path.join(os.path.expanduser(c), "voice", "timing.json")):
            return os.path.expanduser(c)
    return os.path.expanduser(cands[-1])


_words = {}
MISS = []


def word_time(S, k, key):
    """場面 S の k 行目で、語 key が読まれ始める動画の時刻。聞き取り（master.words.json）に無ければ None"""
    if "w" not in _words:
        import json
        p = os.path.join(work_dir(), "voice", "master.words.json")
        _words["w"] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    i = S.i0 + k - 1
    ck = (i, key)
    if ck not in _words:
        a = CTX.lines[i]["start"] - 0.05
        b = a + CTX.lines[i]["dur"] + 0.3
        chars = []
        for w, ws, we in _words["w"]:
            if a <= ws < b and w:
                for j, ch in enumerate(w):
                    chars.append((ch, ws + (we - ws) * j / len(w)))
        txt = "".join(c for c, _ in chars)
        j = txt.find(key)
        _words[ck] = chars[j][1] + CTX.PRE if j >= 0 else None
        if j < 0:
            MISS.append((S.key, k, key, txt))
    return _words[ck]


def timing(t, S):
    """A(k, off, d): k 行目が始まって off 秒後から d 秒で 0→1。P(k): k 行目の間に 0→1。S が None なら 1。
    A(k, "語", d): その語が読まれる 0.15 秒前から d 秒で 0→1（語が聞き取りに無ければ、行の始まりから）"""
    if S is None:
        return (lambda k, off=0.3, d=0.5: 1.0), (lambda k, off=0.3, tail=0.4: 1.0), 1e9

    def A(k, off=0.3, d=0.5):
        if isinstance(off, str):
            wt = word_time(S, k, off) if k <= S.n else None
            return ease((t - ((wt - 0.15) if wt is not None else S.ls(k) + 0.3)) / d)
        return ease((t - (S.ls(k) + off)) / d)
    P = lambda k, off=0.3, tail=0.4: min(max((t - (S.ls(k) + off)) / max(S.dur(k) - off - tail, 0.5), 0.0), 1.0)
    return A, P, t


# ================================================================ 2 評価値（将棋の盤面）
KAN = "一二三四五六七八九"
# 横歩取りの出だし（▲7六歩 △3四歩 ▲2六歩 △8四歩 ▲2五歩 △8五歩 ▲7八金 △3二金 の局面。次の一手が ▲2四歩）
GOTE = [(9, 1, "香"), (8, 1, "桂"), (7, 1, "銀"), (6, 1, "金"), (5, 1, "王"), (3, 1, "銀"), (2, 1, "桂"), (1, 1, "香"),
        (8, 2, "飛"), (3, 2, "金"), (2, 2, "角"),
        (9, 3, "歩"), (7, 3, "歩"), (6, 3, "歩"), (5, 3, "歩"), (4, 3, "歩"), (2, 3, "歩"), (1, 3, "歩"), (3, 4, "歩"), (8, 5, "歩")]
SENTE = [(9, 9, "香"), (8, 9, "桂"), (7, 9, "銀"), (5, 9, "玉"), (4, 9, "金"), (3, 9, "銀"), (2, 9, "桂"), (1, 9, "香"),
         (8, 8, "角"), (7, 8, "金"), (2, 8, "飛"),
         (9, 7, "歩"), (8, 7, "歩"), (6, 7, "歩"), (5, 7, "歩"), (4, 7, "歩"), (3, 7, "歩"), (1, 7, "歩"), (7, 6, "歩")]
_tile = {}


def koma(ch, gote, cs):
    k = (ch, gote, cs)
    if k not in _tile:
        n = cs * SS
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        pts = [(0.5, 0.05), (0.84, 0.25), (0.93, 0.95), (0.07, 0.95), (0.16, 0.25)]
        d.polygon([(x * n, y * n) for x, y in pts], fill=(0xF6, 0xE6, 0xB8), outline=(0x7A, 0x60, 0x30), width=SS * 2)
        d.text((n * 0.5, n * 0.6), ch, font=font(int(cs * 0.52) * SS, True), fill=INK, anchor="mm")
        _tile[k] = im.rotate(180) if gote else im
    return _tile[k]


def fig_2(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    cs, bx, by = 62, 64, 52
    cv.rect(bx - 12, by - 12, bx + 9 * cs + 12, by + 9 * cs + 12, fill=(0xE9, 0xD3, 0x9A), outline=(0x8A, 0x6E, 0x3C), w=4, r=6)
    for i in range(10):
        cv.line([(bx + i * cs, by), (bx + i * cs, by + 9 * cs)], (0x6E, 0x5A, 0x34), 2)
        cv.line([(bx, by + i * cs), (bx + 9 * cs, by + i * cs)], (0x6E, 0x5A, 0x34), 2)
    for f in range(1, 10):
        cv.text(bx + (9 - f) * cs + cs / 2, by - 28, str(f), 22, GRAY, True, "mm")
        cv.text(bx + 9 * cs + 30, by + (f - 1) * cs + cs / 2, KAN[f - 1], 22, GRAY, True, "mm")
    sq = lambda f, r: (bx + (9 - f) * cs, by + (r - 1) * cs)
    best = A(3, 0.4, 0.5)                      # AI の最善手を示す
    mv = A(3, 2.4, 0.7)                        # 棋士が指す
    if best > 0:
        x, y = sq(2, 4)
        cv.rect(x + 3, y + 3, x + cs - 3, y + cs - 3, fill=mix((0xE9, 0xD3, 0x9A), BLUE, 0.35 * best), a=1)
    for f, r, ch in GOTE:
        cv.paste(koma(ch, True, cs), *sq(f, r))
    for f, r, ch in SENTE:
        cv.paste(koma(ch, False, cs), *sq(f, r))
    x0, y0 = sq(2, 5)
    x1, y1 = sq(2, 4)
    cv.paste(koma("歩", False, cs), x0 + (x1 - x0) * mv, y0 + (y1 - y0) * mv)
    if best > 0 and mv < 1:
        cv.arrow(x0 + cs / 2, y0 + 6, x1 + cs / 2, y1 + cs * 0.55, BLUE, 6, best * (1 - mv))
    if mv > 0:
        cv.rect(x1 + 2, y1 + 2, x1 + cs - 2, y1 + cs - 2, outline=RED, w=5, a=mv)
    # 右：評価値のバー
    rx, rw = 760, 920
    p = 0.5 + 0.04 * A(1, 0.6, 2.0) + 0.02 * mv + (0.008 * math.sin(T * 1.3) if S is not None else 0)
    cv.text(rx, 20, "AI の評価値（勝率）", 34, NAVY, True)
    cv.rect(rx, 74, rx + rw, 154, fill=WHITE, outline=INK, w=3)
    cv.rect(rx, 74, rx + rw * p, 154, fill=INK)
    cv.line([(rx + rw / 2, 62), (rx + rw / 2, 166)], RED, 3)
    cv.text(rx + 24, 114, f"先手 {round(p * 100)}%", 40, WHITE, True, "lm")
    cv.text(rx + rw - 24, 114, f"後手 {round((1 - p) * 100)}%", 40, INK, True, "rm")
    a2 = A(2)
    cv.text(rx, 190, "2013年の竜王戦：タイトル戦の中継に、評価値が本格的に出た早い例", 26, GRAY, False, "la", a2)
    cv.text(rx, 356, "※ 盤面（横歩取りの出だし）と勝率と手は、説明のための例。実際の対局の中継ではない", 20, GRAY, False, "la")
    if best > 0:
        cv.rect(rx, 250, rx + 440, 340, fill=WHITE, outline=BLUE, w=4, r=14, a=best)
        cv.text(rx + 26, 295, "AI の最善の手　▲2四歩", 34, BLUE, True, "lm", best)
    if mv > 0:
        cv.rect(rx + 480, 250, rx + rw, 340, fill=WHITE, outline=RED, w=4, r=14, a=mv)
        cv.text(rx + 506, 295, "棋士の手　▲2四歩", 34, RED, True, "lm", mv)
        check(cv, rx + rw - 50, 295, 34, RED, mv, 7)
    # 観客
    a4 = A(4)
    if a4 > 0:
        for i in range(9):
            person(cv, rx + 60 + i * 86, 600, 110, mix(PAPER, GRAY, 0.75), a4 * ease((T - _t(S, 4) - 0.2 - i * 0.08) / 0.4) if S is not None else 1)
        cv.rect(rx + 20, 392, rx + 760, 452, fill=WHITE, outline=BLUE, w=3, r=30, a=a4)
        cv.text(rx + 390, 422, "観客は、AI の答えを先に知っている", 30, BLUE, True, "mm", a4)
    return cv.out()


def _t(S, k, off=0.0):
    return -1e9 if S is None else S.ls(k) + off


# ================================================================ 2b 主張
def fig_2b(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    W3 = 520
    X = [30, 611, 1192]
    # ① 答えの値段
    a = A(2)
    if a > 0:
        x = X[0]
        cv.text(x, 14, "① 答えを出す値段", 36, NAVY, True, "la", a)
        cv.line([(x + 30, 110), (x + 30, 470), (x + W3 - 20, 470)], INK, 4, a)
        u = P(2, 0.5, 2.5)
        pts = [(x + 30 + (W3 - 60) * v, 150 + 300 * (1 - 1 / (1 + math.exp((v - 0.45) * 14)))) for v in [i / 60 * u for i in range(61)]]
        cv.line(pts, RED, 7, a)
        if u > 0.5:
            robot(cv, x + 300, 250, 80, RED, ease((u - 0.5) * 4))
            cv.text(x + 350, 215, "AI", 34, RED, True, "lm", ease((u - 0.5) * 4))
        cv.text(x + W3 - 20, 505, "時間 →", 24, GRAY, False, "ra", a)
        a2 = A(2, "しかも")
        check(cv, x + 22, 585, 30, GREEN, a2, 7)
        cv.text(x + 50, 585, "確かめやすい所から、先に進む", 28, GREEN, True, "lm", a2)
    # ② 人間の価値が移る
    a = A(3)
    if a > 0:
        x = X[1]
        cv.arrow(X[0] + W3 + 8, 300, x - 14, 300, GRAY, 6, a)
        cv.text(x, 14, "② 人間の価値が移る", 36, NAVY, True, "la", a)
        chip(cv, x + W3 / 2, 130, "答えそのもの", 32, GRAY, PALE, LGRAY, a, "m", h=64)
        cv.arrow(x + W3 / 2, 175, x + W3 / 2, 250, BLUE, 7, A(3, "から"))
        for k, (name, key) in enumerate([("理解すること", "理解"), ("問いを選ぶこと", "問い"), ("たどり着く過程", "たどり")]):
            chip(cv, x + W3 / 2, 300 + k * 92, name, 34, WHITE, BLUE, None, A(3, key), "m", h=72)
    # ③ 学ぶ人の足もと
    a = A(4)
    if a > 0:
        x = X[2]
        cv.arrow(X[1] + W3 + 8, 300, x - 14, 300, GRAY, 6, a)
        cv.text(x, 14, "③ 学ぶ人の足もと", 36, NAVY, True, "la", a)
        hit = A(5, 0.5, 0.4)
        sh = 6 * math.sin(T * 40) * hit * (1 - A(5, 1.6, 0.6)) if S is not None else 0
        px, py = x + 110 + sh, 100
        cv.rect(px, py, px + 300, py + 380, fill=WHITE, outline=GRAY, w=3, r=6, a=a)
        cv.text(px + 24, py + 22, "テスト", 28, GRAY, True, "la", a)
        cv.text(px + 276, py + 16, "100", 44, RED, True, "ra", a)
        for i in range(4):
            yy = py + 110 + i * 62
            cv.text(px + 26, yy, f"問{i + 1}　答え", 28, INK, False, "lm", a)
            cv.circ(px + 240, yy, 22, outline=RED, w=5, a=A(4, 0.8 + 0.3 * i))
        cv.text(x + W3 / 2 + 20, 515, "解くことが、育成と評価の方法の一つ", 26, NAVY, True, "ma", a)
        if hit > 0:
            zz = [(px + 184 + (9 if i % 2 else -9), py + i * 38) for i in range(11)]
            cv.line(zz, RED, 6, hit)
            cv.text(x + W3 / 2 + 20, 565, "ここを直撃する", 34, RED, True, "ma", hit)
    return cv.out()


# ================================================================ 3 盤上の年表
# 出来事と年だけを置く。AI の強さの曲線は描かない（測った値が無いので、形に根拠が無い。2026-12-02 の確かめで直した）
EV3 = [(1997, "チェス", BLUE), (2016, "囲碁", RED), (2017, "将棋", GREEN), (2019, "囲碁", NAVY)]


def fig_3(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    X0, X1, AY = 120, 1690, 330
    xx = lambda yr: 150 + (yr - 1994) / (2021 - 1994) * (1640 - 150)
    u = 1.0 if S is None else min(max((T - S.ls(1) - 0.3) / 2.5, 0), 1)
    cv.line([(X0, AY), (X0 + (X1 - X0) * u, AY)], INK, 5)
    if u >= 1:
        cv.poly([(X1 + 22, AY), (X1, AY - 12), (X1, AY + 12)], fill=INK)
    for yr in (2000, 2010, 2020):
        if xx(yr) <= X0 + (X1 - X0) * u:
            cv.line([(xx(yr), AY - 8), (xx(yr), AY + 8)], INK, 3)
            cv.text(xx(yr), AY + 14, str(yr), 22, GRAY, False, "ma")
    # 左下：盤をはさむ人間と AI
    a1 = A(1)
    person(cv, 190, 610, 130, NAVY, a1)
    _board(cv, 270, 500, 170, 100, a1)
    robot(cv, 520, 610, 130, RED, a1)
    cv.text(355, 452, "盤の上で", 26, GRAY, True, "ma", a1)
    al = [A(2, 1.6), A(3, 1.6), A(5, 1.6), A(6)]
    for (yr, game, col), a in zip(EV3, al):
        cv.circ(xx(yr), AY, 15, fill=col, outline=WHITE, w=4, a=a)
    # 1997
    a, x = al[0], xx(1997)
    cv.line([(x, AY - 18), (x, 256)], BLUE, 3, a)
    cv.text(x - 40, 110, "1997", 48, BLUE, True, "la", a)
    chip(cv, x - 40 + tw("1997", 48, True) + 16, 138, "チェス", 24, WHITE, BLUE, None, a, h=44)
    cv.text(x - 40, 176, "Deep Blue が、世界王者", 28, INK, False, "la", a)
    cv.text(x - 40, 212, "カスパロフに勝つ", 28, INK, False, "la", a)
    # 2016
    a, x = al[1], xx(2016)
    cv.line([(x, AY - 18), (x, 202)], RED, 3, a)
    cv.text(1400, 36, "2016", 48, RED, True, "ra", a)
    chip(cv, 1400 - tw("2016", 48, True) - 16, 64, "囲碁", 24, WHITE, RED, None, a, "r", h=44)
    cv.text(1400, 100, "AlphaGo が、イ・セドルに 4勝1敗", 28, INK, False, "ra", a)
    a4 = A(4)
    cv.rect(970, 146, 1400, 192, fill=WHITE, outline=RED, w=3, r=22, a=a4)
    cv.text(1185, 169, "人間の 1 勝：第4局の 78手目", 24, RED, True, "mm", a4)
    # 2017
    a, x = al[2], xx(2017)
    cv.line([(x, AY + 18), (x, 392)], GREEN, 3, a)
    cv.text(1450, 396, "2017", 48, GREEN, True, "ra", a)
    chip(cv, 1450 - tw("2017", 48, True) - 16, 424, "将棋", 24, WHITE, GREEN, None, a, "r", h=44)
    cv.text(1450, 460, "Ponanza が、佐藤天彦名人に 2連勝", 28, INK, False, "ra", a)
    # 2019
    a, x = al[3], xx(2019)
    cv.line([(x, AY + 18), (x, 520)], NAVY, 3, a)
    cv.text(1722, 526, "2019　イ・セドルが引退", 32, NAVY, True, "ra", a)
    cv.text(1722, 574, "「一番になっても、倒せない存在がある」", 24, GRAY, False, "ra", a)
    return cv.out()


# ================================================================ 4 負けたあと
def fig_4(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    X = [30, 611, 1192]
    W3 = 520
    for i in (1, 2):
        cv.line([(X[i] - 30, 20), (X[i] - 30, 620)], LGRAY, 2)
    # ① 見る人が増えた
    a = A(2)
    if a > 0:
        x = X[0]
        cv.text(x, 14, "登録アカウントは増えた", 36, NAVY, True, "la", a)
        cv.text(x, 62, "チェスの対局サイトの、累計の登録アカウント", 24, GRAY, False, "la", a)
        u = P(2, 1.0, 1.5)
        base = 540
        cv.rect(x + 60, base - 48, x + 200, base, fill=GRAY, a=a)
        cv.text(x + 130, base - 58, "約3,400万", 30, GRAY, True, "ms", a)
        cv.text(x + 130, base + 12, "2020年", 26, INK, True, "ma", a)
        hh = 48 + (354 - 48) * u
        cv.rect(x + 290, base - hh, x + 430, base, fill=BLUE, a=a)
        v = 3400 + (25000 - 3400) * u
        cv.text(x + 360, base - hh - 10, f"{v / 10000:.1f}億".replace(".0億", "億") if u < 1 else "2億5,000万超", 30, BLUE, True, "ms", a)
        cv.text(x + 360, base + 12, "2026年初め", 26, INK, True, "ma", a)
        cv.text(x, 580, "※ 見る人や、毎日遊ぶ人の数ではない", 22, GRAY, False, "la", A(3))
        cv.text(x, 608, "※ 増えた理由は、AI だけではない", 22, GRAY, False, "la", A(3))
    # ② 人間の手が良くなった
    a = A(4)
    if a > 0:
        x = X[1]
        cv.text(x, 14, "人間の手が良くなった", 36, NAVY, True, "la", a)
        cv.text(x, 62, "プロの囲碁の手（AI で測った平均）", 24, GRAY, False, "la", a)
        u = P(5, 0.5, 1.5) if S is not None else 1
        base = 480                                   # 前と後の 2 つの段。目盛りは付けない（実測の線に見せない）
        cv.line([(x + 10, base), (x + W3 - 30, base)], INK, 4, a)
        cv.rect(x + 50, base - 120, x + 220, base, fill=GRAY, a=a)
        cv.text(x + 135, base + 14, "アルファ碁の前", 26, INK, True, "ma", a)
        cv.rect(x + 290, base - 120 - 150 * u, x + 460, base, fill=RED, a=a)
        cv.text(x + 375, base + 14, "あと（2016年〜）", 26, INK, True, "ma", a)
        cv.text(x + 375, base - 346, "手の質と新しさが", 26, RED, True, "ma", a * ease((u - 0.7) / 0.3))
        cv.text(x + 375, base - 312, "上がった", 26, RED, True, "ma", a * ease((u - 0.7) / 0.3))
        a5 = A(5)
        cv.text(x, 548, "1950〜2021年の 580万手以上を AI で評価した研究", 22, GRAY, False, "la", a5)
        cv.text(x, 578, "段の高さは模式（目盛りは無い）", 22, GRAY, False, "la", a5)
        cv.text(x, 608, "観察による研究で、因果は確かめられていない", 22, GRAY, False, "la", a5)
    # ③ 藤井聡太
    a = A(6)
    if a > 0:
        x = X[2]
        cv.text(x, 14, "自分で考える", 36, NAVY, True, "la", a)
        cv.text(x, 62, "藤井聡太の言葉", 24, GRAY, False, "la", a)
        cv.rect(x + 20, 130, x + 250, 220, fill=WHITE, outline=GRAY, w=3, r=12, a=a)
        cv.text(x + 135, 175, "評価値 +312", 30, GRAY, True, "mm", a)
        a2 = A(6, "見るだけ")
        cv.line([(x + 10, 228), (x + 260, 122)], RED, 6, a2)
        cv.text(x + 20, 250, "数字を見るだけでは、", 28, INK, False, "la", a2)
        cv.text(x + 20, 288, "あまり意味がない", 28, INK, False, "la", a2)
        a3 = A(6, "自分")
        cv.arrow(x + 150, 340, x + 150, 392, BLUE, 7, a3)
        person(cv, x + 90, 590, 150, BLUE, a3)
        for i, r in enumerate((8, 12, 17)):
            cv.circ(x + 150 + i * 26, 470 - i * 14, r, fill=BLUE, a=a3)
        cv.rect(x + 240, 400, x + W3 - 4, 500, fill=WHITE, outline=BLUE, w=4, r=40, a=a3)
        cv.text(x + 240 + (W3 - 244) / 2, 450, "自分なりに考える", 32, BLUE, True, "mm", a3)
    return cv.out()


# ================================================================ 5 数学は違う？
def fig_5(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    a = A(1)
    cv.text(20, 14, "数学には評価値が無い", 34, NAVY, True, "la", a)
    cv.rect(20, 80, 420, 130, fill=WHITE, outline=GRAY, w=3, a=a)
    cv.rect(20, 80, 250, 130, fill=GRAY, a=a)
    cv.line([(10, 150), (430, 60)], RED, 7, A(1, 1.2))
    a1 = A(1, "正しさ")
    cv.text(20, 200, "正しさは、一行ずつの", 30, INK, True, "la", a1)
    cv.text(20, 240, "証明で決まる", 30, INK, True, "la", a1)
    for i in range(4):
        ai = A(1, 4.0 + i * 0.45)
        cv.rect(30, 320 + i * 66, 330, 364 + i * 66, fill=WHITE, outline=LGRAY, w=3, r=8, a=ai)
        cv.line([(50, 342 + i * 66), (50 + (220, 250, 180, 235)[i], 342 + i * 66)], GRAY, 5, ai)
        check(cv, 380, 342 + i * 66, 28, GREEN, ai, 6)
        if i < 3:
            cv.arrow(180, 366 + i * 66, 180, 384 + i * 66, LGRAY, 4, ai, head=10)
    cv.line([(480, 20), (480, 620)], LGRAY, 2)
    # 年表
    ty, xs = 320, [640, 930, 1230, 1560]
    aL = A(2, 0.0)
    cv.line([(520, ty), (520 + (1720 - 520) * (1 if S is None else min(max((T - S.ls(2)) / max(S.ls(8) + 2 - S.ls(2), 1), 0), 1)), ty)], INK, 5, aL)
    ev = [(2, "2024年7月"), (3, "2025年7月"), (5, "2025年10月"), (8, "2026年5月")]
    for (ln, date), x in zip(ev, xs):
        a = A(ln)
        cv.circ(x, ty, 14, fill=INK, outline=WHITE, w=3, a=a)
    # 2024 銀（上）
    a = A(2)
    medal(cv, xs[0], 150, 44, (0xC0, 0xC4, 0xCC), a)
    cv.text(xs[0], 214, "2024年7月", 26, GRAY, True, "ma", a)
    cv.text(xs[0], 246, "数学オリンピック 銀メダル相当", 24, INK, True, "ma", a)
    # 2025 金（下）
    a = A(3)
    medal(cv, xs[1], 440, 44, GOLD, a)
    cv.text(xs[1], 504, "2025年7月　金メダル相当", 26, INK, True, "ma", a)
    cv.text(xs[1], 540, "Google の答案は大会の側が採点", 22, GRAY, False, "ma", A(4))
    # 2025.10 文献（上）
    a = A(5)
    bx_, by_ = xs[2] - 46, 96
    cv.rect(bx_, by_, bx_ + 92, by_ + 74, fill=WHITE, outline=GRAY, w=4, r=4, a=a)
    cv.line([(bx_ + 46, by_), (bx_ + 46, by_ + 74)], GRAY, 3, a)
    cv.circ(bx_ + 92, by_ + 74, 26, outline=BLUE, w=6, a=a)
    cv.line([(bx_ + 110, by_ + 92), (bx_ + 134, by_ + 116)], BLUE, 8, a)
    cv.text(xs[2], 214, "2025年10月", 26, GRAY, True, "ma", a)
    cv.text(xs[2], 246, "「Erdős の 10問の答えを発見」", 24, INK, True, "ma", a)
    cv.text(xs[2], 278, "→ 昔の論文にあった答えだった", 24, RED, True, "ma", A(6))
    # 2026.5 反例（下）
    a = A(8)
    rng = np.random.default_rng(5)
    for i in range(22):
        px, py = xs[3] - 70 + rng.random() * 140, 370 + rng.random() * 90
        cv.circ(px, py, 6, fill=RED, a=A(8, 0.3 + i * 0.05))
    cv.text(xs[3], 478, "2026年5月", 26, GRAY, True, "ma", a)
    cv.text(xs[3], 510, "80年前の予想を、反例で覆す", 26, RED, True, "ma", a)
    a = A(9)
    cv.rect(1140, 566, 1730, 624, fill=WHITE, outline=NAVY, w=3, r=29, a=a)
    cv.text(1435, 595, "Gowers：最高峰の雑誌に、ためらわず推せる", 26, NAVY, True, "mm", a)
    return cv.out()


# ================================================================ 6 ナビエ–ストークス
MILL = ["P対NP", "ホッジ予想", "ポアンカレ予想", "リーマン予想", "ヤン–ミルズ", "ナビエ–ストークス", "BSD予想"]
TERMS = [(r"$\partial_t u$", "流れの変わり方", BLUE), (r"$+\,(u\cdot\nabla)u$", "流れが自分を運ぶ", BLUE),
         (r"$=\,-\nabla p$", "圧力", BLUE), (r"$+\,\nu\,\Delta u$", "粘り", BLUE), (r"$+\,f$", "外から加える力", RED)]
_rng6 = np.random.default_rng(3)
N6 = 230
R6 = 0.16 + 0.84 * np.sqrt(_rng6.random(N6))
TH6 = _rng6.random(N6) * 2 * math.pi


def _hot(v):
    """速さ 0〜1 → 青から赤"""
    return mix(mix(BLUE, (0x8E, 0x44, 0xAD), min(v * 2, 1)), (0xE0, 0x3B, 0x24), max(v * 2 - 1, 0))


def fig_6(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    # 1 行目：7 つの問題
    a1 = A(1) * (1 - A(2, 0.0, 0.5)) if S is not None else 0
    if a1 > 0:
        cv.text(20, 6, "ミレニアム問題：7 問、それぞれに 100万ドル", 30, NAVY, True, "la", a1)
        for i, name in enumerate(MILL):
            x = 12 + i * 247
            hot = name in ("リーマン予想", "ナビエ–ストークス")
            ai = a1 * ease((T - S.ls(1) - 0.6 - i * 0.12) / 0.4)
            cv.rect(x, 70, x + 235, 140, fill=RED if hot else WHITE, outline=RED if hot else GRAY, w=3, r=12, a=ai)
            cv.text(x + 117, 105, name, 24, WHITE if hot else INK, True, "mm", ai)
            if name == "ポアンカレ予想":
                cv.text(x + 117, 162, "解決済み（2003）", 20, GRAY, False, "mm", ai)
    # 2 行目から：方程式
    a_eq = A(2, 0.2, 0.6)
    if a_eq > 0:
        x, yb, size = 60, 84, 58
        d3 = S.dur(3) if S is not None else 1
        for k, (tex, lab, col) in enumerate(TERMS):
            w = tw(tex, size)
            hi = A(3, ("変わり", "運ぶ", "圧力", "粘り", "外から")[k], 0.35)
            if hi > 0:
                cv.rect(x - 8, yb - 66, x + w + 6, yb + 26, outline=col, w=4, r=10, a=hi)
                cv.text(x + w / 2, yb + 66, lab, 28, col, True, "mm", hi)
            cv.text(x, yb, tex, size, INK, False, "ls", a_eq)
            x += w + 30
        cv.text(x + 40, yb, r"$\nabla\cdot u = 0$", size, INK, False, "ls", a_eq)
        cv.text(x + 40, yb + 66, "流体は縮まない", 28, GRAY, True, "lm", a_eq)
    # 渦
    if S is None:
        tau = 0.55
    else:
        t0, t1 = S.ls(5) + 0.5, S.le(6) - 0.2
        tau = 0.985 * min(max((T - t0) / max(t1 - t0, 1), 0), 1) ** 0.8
    L = math.sqrt(1 - tau)
    a_v = A(2, 0.8)
    cx, cy, RR = 400, 420, 195
    if a_v > 0:
        ph = 0.5 * (T if S is not None else 0) + 4.0 * math.log(1 / max(1 - tau, 1e-3))
        for i in range(N6):
            rn = R6[i] * (0.3 + 0.7 * L)
            w_ = 1 / (R6[i] ** 1.3)
            th = TH6[i] + ph * w_
            sp = min((0.25 + 0.75 * (1 - L)) / (rn * 3 + 0.25) + 0.15 * w_ / 10, 1)
            dth = min(0.18 + 1.1 * sp, 1.6)
            pts = [(cx + rn * RR * math.cos(th - dth * j / 6), cy + rn * RR * 0.92 * math.sin(th - dth * j / 6)) for j in range(7)]
            cv.line(pts, _hot(sp), 3 + 2 * sp, a_v)
        cv.text(cx, 198, "渦が縮み、回りが速くなる（模式図）", 26, GRAY, True, "ma", a_v)
    # 速さのグラフ
    a_g = A(5)
    if a_g > 0:
        gx, gy, gw, gh = 900, 240, 760, 320
        cv.line([(gx, gy - 20), (gx, gy + gh), (gx + gw, gy + gh)], INK, 4, a_g)
        cv.text(gx + 12, gy - 14, "いちばん速い所の速さ", 28, NAVY, True, "ls", a_g)
        Ts = gx + gw - 110
        cv.dash(Ts, gy - 20, Ts, gy + gh, RED, 3, a_g)
        cv.text(Ts, gy + gh + 14, "$T^*$", 34, RED, False, "ma", a_g)
        cv.text(gx + gw * 0.4, gy + gh + 18, "時刻 →", 26, GRAY, False, "ma", a_g)
        pts = []
        tg = 0.975 if S is None else tau
        for k in range(160):
            s_ = k / 159 * tg
            y = gy + gh - min(0.07 / math.sqrt(1 - s_) / 0.55, 1.0) * gh
            pts.append((gx + s_ * (Ts - gx), y))
        cv.line(pts, RED, 7, a_g)
        if tg > 0.88:
            cv.text(Ts - 26, gy + 10, "限りなく大きく ↑", 30, RED, True, "ra", ease((tg - 0.88) * 12))
        cv.text(Ts + 14, gy + gh * 0.45, "ここで", 24, RED, True, "la", a_g * ease((tg - 0.5) * 4))
        cv.text(Ts + 14, gy + gh * 0.45 + 30, "壊れる？", 24, RED, True, "la", a_g * ease((tg - 0.5) * 4))
    return cv.out()


# ================================================================ 6b 2026 年の秋
def fig_6b(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    ty = 44
    cols = [(30, 560, "9月8日", 1), (610, 1060, "9月11日", 5), (1110, 1722, "11月20日", 7)]
    cv.line([(30, ty), (1722, ty)], LGRAY, 5)
    for x0, x1, name, ln in cols:
        a = A(ln, 0.0)
        cv.circ(x0 + 16, ty, 16, fill=INK, a=a)
        cv.text(x0 + 44, ty, name, 34, NAVY, True, "lm", a)
    # 9月8日 OpenAI
    x0 = 30
    a = A(1)
    if a > 0:
        u = P(1, 0.6, 1.0)
        n = int(10000 * u)
        cells = np.full((100, 100, 3), (0xD0, 0xD0, 0xD0), np.uint8)
        cells.reshape(-1, 3)[:n] = RED
        g = np.full((400, 400, 3), PAPER, np.uint8)
        for dy in range(3):
            for dx in range(3):
                g[dy::4, dx::4] = cells
        gi = Image.fromarray(g)
        cv.paste(gi, x0, 86)
        cv.text(x0 + 220, 96, "OpenAI", 34, INK, True, "la", a)
        cv.text(x0 + 220, 146, f"同時に AIエージェント 約 {n:,}", 22, RED, True, "la", a)   # 24 だと隣の列の丸に触れる
        cv.text(x0 + 220, 186, "開始から約88時間で到達", 26, RED, True, "la", a)
        cv.text(x0 + 220, 222, "形式化と検査に、さらに17時間", 22, GRAY, False, "la", a)
        cv.text(x0 + 220, 258, "外から滑らかな力を加えた", 24, INK, False, "la", a)
        cv.text(x0 + 220, 288, "流れが壊れる例に着いた、と発表", 24, INK, False, "la", a)
    for k, (ln, txt, col) in enumerate([(2, "批判：力の作り方が人工的", RED), (3, "問題文は、外からの力を認めている", BLUE), (4, "賞金は請求しない", GRAY)]):
        ak = A(ln)
        cv.rect(x0, 330 + k * 84, x0 + 520, 398 + k * 84, fill=WHITE, outline=col, w=4, r=14, a=ak)
        cv.text(x0 + 22, 364 + k * 84, txt, 28, col, True, "lm", ak)
    # 9月11日 フィールズ賞 25 人
    x0 = 610
    a = A(5)
    if a > 0:
        for i in range(25):
            ai = a if S is None else ease((T - S.ls(5) - 0.4 - i * 0.05) / 0.3)
            cv.circ(x0 + 30 + (i % 5) * 46, 116 + (i // 5) * 46, 18, fill=GOLD, outline=mix(GOLD, INK, 0.3), w=2, a=ai)
        cv.text(x0 + 262, 112, "フィールズ賞の", 28, INK, True, "la", a)
        cv.text(x0 + 262, 150, "受賞者 25人", 34, GOLD, True, "la", a)
        cv.text(x0 + 262, 198, "の声明", 28, INK, True, "la", a)
        ac = A(5, 2.2)                                # 同じ日のクレイ研究所の発表（読み上げには無い。図だけ）
        cv.text(x0, 604, "同じ日、クレイ研究所：「解決されたらしい」という発表を検討する。急がない", 20, GRAY, False, "la", ac)
    a = A(6)
    if a > 0:
        cv.rect(x0, 350, x0 + 440, 418, fill=WHITE, outline=RED, w=4, r=14, a=a)
        cv.text(x0 + 220, 384, "企業：難問を、競争の的に", 28, RED, True, "mm", a)
        a2 = A(6, "理解")
        cv.rect(x0, 518, x0 + 440, 586, fill=WHITE, outline=BLUE, w=4, r=14, a=a2)
        cv.text(x0 + 220, 552, "数学界：理解と、人を育てる", 28, BLUE, True, "mm", a2)
        a3 = A(6, "深刻")
        cv.arrow(x0 + 220, 462, x0 + 220, 426, NAVY, 6, a3, 14)
        cv.arrow(x0 + 220, 474, x0 + 220, 510, NAVY, 6, a3, 14)
        cv.text(x0 + 244, 468, "深刻にずれている", 28, NAVY, True, "lm", a3)
    # 11月20日
    x0 = 1110
    a = A(7)
    if a > 0:
        cv.text(x0, 92, "外からの力が無くても壊れる、", 30, INK, True, "la", a)
        cv.text(x0, 132, "と主張する論文", 30, INK, True, "la", a)
    a = A(8)
    chip(cv, x0, 204, "AI を大きく使って書いた", 26, RED, WHITE, RED, a, h=52)
    chip(cv, x0 + 350, 204, "検証はまだ", 26, WHITE, RED, None, A(8, "検証"), h=52)
    a = A(9)
    if a > 0:
        cv.text(x0, 262, "「", 60, GRAY, True, "la", a)
        cv.text(x0 + 50, 272, "待つ危険は、冒せなかった", 32, INK, True, "la", a)
        cv.text(x0 + 50, 316, "―― 著者の一人", 24, GRAY, False, "la", a)
    a = A(10)
    if a > 0:
        cv.text(x0, 376, "先を越される恐れ", 28, RED, True, "la", a)
        cv.arrow(x0 + 250, 392, x0 + 300, 392, RED, 6, a, 14)
        cv.text(x0 + 314, 376, "急いで発表", 28, RED, True, "la", a)
    a = A(11)
    if a > 0:
        cv.rect(x0, 470, 1722, 600, fill=NAVY, r=18, a=a)
        cv.text(x0 + 30, 512, "同じ日に、もう 1 つ", 28, WHITE, False, "lm", a)
        cv.text(x0 + 30, 560, "リーマン予想を証明した、という発表", 32, WHITE, True, "lm", a)
    return cv.out()


# ================================================================ 7 リーマン予想（ここだけ立体：ゼータの曲面）
def _zeta_grid():
    p = os.path.join(HERE, "zeta_grid.npz")
    g = np.load(p)
    return g["s"], g["t"], g["z"]


ZEROS = np.load(os.path.join(HERE, "zeros100.npy"))
_mpl = {}


def _surface(T, S, nz_u, a_lab):
    if not _mpl:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib import font_manager as fm
        fams = ["BIZ UDPGothic"]                      # 字形は mixtext が見つけた物を使う（apt の字形や DECK_FONT_R/B でも動く）
        for f in (MX.FR, MX.FB):
            if f and os.path.exists(f):
                fm.fontManager.addfont(f)
                fams.append(fm.FontProperties(fname=f).get_name())
        plt.rcParams["font.family"] = fams
        _mpl["plt"] = plt
    plt = _mpl["plt"]
    C = lambda rgb, a=1.0: tuple(c / 255 for c in rgb) + (a,)
    s, ts, z = _zeta_grid()
    Hh = np.clip(-z, -0.9, 1.6)
    w, h = 980, 640
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    fig.patch.set_facecolor(C(PAPER))
    zoom = 1.62
    ax = fig.add_axes([0.5 - zoom / 2 * (h / w) * 1.9, 0.47 - zoom / 2, zoom * (h / w) * 1.9, zoom], projection="3d")
    ax.set_facecolor(C(PAPER))
    ax.set_axis_off()
    Xg, Yg = np.meshgrid(s, ts)
    ax.plot_surface(Xg, Yg, Hh, cmap="Blues", vmin=-1.2, vmax=1.8, linewidth=0, antialiased=True, rcount=120, ccount=41, alpha=0.93)
    ax.plot([0.5, 0.5], [0.5, 45], [-0.9, -0.9], color=C(RED), lw=3)
    nz = int(np.sum(ZEROS < 45) * nz_u)
    if nz:
        ax.scatter(np.full(nz, 0.5), ZEROS[:nz], np.full(nz, 1.64), color=C(RED), s=70, depthshade=False)
    if a_lab > 0:
        ax.text(0.5, 26, 2.45, "零点（●）は、どれも実部 1/2 の線の上にある", fontsize=20, color=C(RED, a_lab), ha="center", va="center", fontweight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(0.5, 45); ax.set_zlim(-0.9, 1.7)
    az = -28 if S is None else -28 + 10 * math.sin(T * 0.1)
    ax.view_init(30, az)
    ax.set_box_aspect((1.3, 2.6, 1.1))
    fig.canvas.draw()
    arr = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return arr


def fig_7(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    x0, x1 = 1000, 1636
    a = A(2)
    cv.text(x0, 4, "8月：AI に丸投げ", 30, NAVY, True, "la", a)
    chip(cv, x1, 22, "解けず", 24, WHITE, GRAY, None, a, "r", h=44)
    u = P(3, 1.5, 0.8)
    a3 = A(3)
    cv.text(x0, 46, "線の上にある単純な零点の割合の、保証できる下限", 22, GRAY, False, "la", a3)
    cv.rect(x0, 78, x1 - 90, 106, fill=PALE, a=a3)
    cv.rect(x0, 78, x0 + (x1 - 90 - x0) * (0.42 + 0.25 * u), 106, fill=GRAY, a=a3)
    cv.text(x1, 92, f"{42 + round(25 * u)}%", 30, NAVY, True, "rm", a3)
    a = A(4)
    cv.text(x0, 128, "10〜11月：専門家 ＋ Claude、6週間", 30, NAVY, True, "la", a)
    a5 = A(5)
    u5 = P(5, 0.6, 0.6)
    cv.text(x0, 184, "形式証明（Lean）。機械の検査を通った", 28, BLUE, True, "la", a5)
    cv.rect(x0, 224, x1, 284, fill=PALE, a=a5)
    cv.rect(x0, 224, x0 + (x1 - x0) * u5, 284, fill=BLUE, a=a5)
    cv.text(x0 + 16, 254, f"約 {round(1740 * u5):,}万行", 32, WHITE if u5 > 0.3 else BLUE, True, "lm", a5)
    a6 = A(6, 1.0)
    check(cv, x1 - 40, 254, 34, WHITE, a6, 7)
    cv.text(x0, 296, "翌日、Lean と Mathlib の団体が「正しい」と声明", 24, BLUE, True, "la", a6)
    a7 = A(7)
    cv.text(x0, 344, "同じ日：AI を使わない別の草稿、940ページ・約12年", 24, GRAY, False, "la", a7)
    chip(cv, x0, 396, "未完成の部分が残る", 22, GRAY, WHITE, GRAY, A(8), h=40)
    a9 = A(9)
    cv.text(x0, 430, "人間が、最初から最後まで読み通した", 28, RED, True, "la", a9)
    cv.rect(x0, 468, x1, 520, fill=PALE, outline=RED, w=3, a=a9)
    cv.text(x0 + 16, 494, "0人（公開の時点）", 32, RED, True, "lm", a9)
    a55 = A(10, "縮め")
    cv.text(x0, 532, "11月25日：約11万行（コードは約7.6万行）に縮めた版を公開", 22, BLUE, True, "la", a55)
    cv.text(x0, 558, "11月26日：その版が、6種の検査器を通過", 22, BLUE, True, "la", a55)
    a10 = A(10, "クレイ")
    cv.text(x0, 594, "クレイ研究所の賞金：まだ", 26, NAVY, True, "la", a10)
    cv.text(x0 + tw("クレイ研究所の賞金：まだ", 26, True) + 10, 598, "（掲載から 2年以上、など）", 20, GRAY, False, "la", A(11))
    arr = cv.out()
    a12 = A(12)
    nz_u = 1.0 if S is None else ease((T - S.ls(1) - 0.5) / 5.0)
    a_lab = 1.0 if S is None else ease((T - S.ls(1) - 2.5) / 0.6)
    arr[0:640, 0:980] = _surface(T, S, nz_u, a_lab)
    im = Image.fromarray(arr)                       # 面が何の値かを書く（模式図ではなく、計算した値）
    d = ImageDraw.Draw(im)
    d.text((20, 84), r"面の高さは $-\log_{10}|\zeta(s)|$（mpmath で計算した値）", font=font(20), fill=GRAY)
    d.text((20, 112), "ζ(s) が 0 になる点（零点）で、鋭く尖る", font=font(20), fill=GRAY)
    d.text((16, 606), "実部 = 1/2 の線", font=font(22, True), fill=RED)
    arr = np.asarray(im).copy()
    if a12 > 0:
        im = Image.fromarray(arr)
        d = ImageDraw.Draw(im)
        col = mix(PAPER, RED, a12)
        d.line([(1646, 254), (1664, 254), (1664, 494), (1646, 494)], fill=col, width=6)
        for i, ch in enumerate("隔たり"):
            d.text((1704, 330 + i * 50), ch, font=font(42, True), fill=col, anchor="mm")
        arr = np.asarray(im).copy()
    return arr


# ================================================================ 8 数学者の不安
BARS8 = [(3, 90, "AI は、数学者の仕事を脅かす", "「今後5年に、少なくとも中くらいには」と予想した人。答えた 262人のうち", RED),
         (4, 62, "研究者への道が遠のいた", "学生への問い（答えた 50人）", RED),
         (5, 59, "5年以内に、研究職が減る", "研究者・教員（答えた 124人）", RED)]


def fig_8(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    a = A(2)
    cv.text(20, 6, "英国の財団 Martingale による、大学の数学者へのアンケート（2026年10月）", 30, NAVY, True, "la", a)
    y = 70
    for ln, v, lab, src, col in BARS8:
        a = A(ln)
        u = P(ln, 0.5, 1.2) if S is not None else 1
        cv.text(20, y + 8, lab, 34, INK, True, "la", a)
        cv.text(20, y + 56, src, 22, GRAY, False, "la", a)
        cv.rect(760, y + 6, 1560, y + 86, fill=PALE, a=a)
        cv.rect(760, y + 6, 760 + 800 * v / 100 * u, y + 86, fill=col, a=a)
        cv.text(760 + 800 * v / 100 * u + 18, y + 46, f"{round(v * u)}%", 52, col, True, "lm", a)
        y += 128
    a = A(6)
    if a > 0:
        cv.rect(20, 462, 1722, 546, fill=WHITE, outline=BLUE, w=4, r=16, a=a)
        cv.text(44, 504, "約60の大学の大学院生・ポスドク 268人：「AI で、教授職につながる職に就きやすくなる」は約7%", 28, BLUE, True, "lm", a)
    cv.text(20, 574, "※ どちらも、答えたい人が答えた調査。数学者全体の縮図ではない", 26, GRAY, False, "la", A(7))
    return cv.out()


# ================================================================ 9 審判は誰か
def _board(cv, x, y, w, h, a):
    cv.rect(x, y, x + w, y + h, fill=(0xE9, 0xD3, 0x9A), outline=WOOD, w=3, r=4, a=a)
    for i in range(1, 6):
        cv.line([(x + w * i / 6, y), (x + w * i / 6, y + h)], WOOD, 1, a)
    for i in range(1, 4):
        cv.line([(x, y + h * i / 4), (x + w, y + h * i / 4)], WOOD, 1, a)


def fig_9(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    for x0, name in ((20, "将棋・囲碁"), (891, "数学")):
        cv.rect(x0, 10, x0 + 831, 630, fill=WHITE, outline=LGRAY, w=3, r=20)
        cv.text(x0 + 28, 28, name, 38, NAVY, True, "la")
        cv.rect(x0 + 300, 150, x0 + 531, 166, fill=GRAY, r=4)              # 審判の台
        cv.rect(x0 + 400, 166, x0 + 431, 330, fill=GRAY)
        cv.text(x0 + 415, 108, "", 20, GRAY, True, "mm")
        cv.text(x0 + 560, 158, "審判の席", 24, GRAY, True, "lm")
    # 将棋：選手 2 人と盤
    x0 = 20
    _board(cv, x0 + 316, 440, 200, 120, 1)
    person(cv, x0 + 220, 600, 150, NAVY)
    person(cv, x0 + 612, 600, 150, NAVY)
    a = A(2)
    if a > 0:
        dy = -60 * (1 - a)
        robot(cv, x0 + 415, 150 + dy, 110, RED, a)
        cv.text(x0 + 330, 90, "AI", 34, RED, True, "rm", a)
        a2 = A(2, "評価")
        cv.rect(x0 + 40, 196, x0 + 372, 256, fill=WHITE, outline=RED, w=3, r=30, a=a2)
        cv.text(x0 + 206, 226, "評価値 先手 71%", 28, RED, True, "mm", a2)
        a3 = A(2, "強い")
        cv.text(x0 + 460, 210, "強いソフトの「意見」", 28, RED, True, "la", a3)
        cv.text(x0 + 460, 250, "本当の正解は、誰も知らない", 26, INK, False, "la", a3)
    # 数学
    x0 = 891
    cv.rect(x0 + 316, 470, x0 + 516, 560, fill=WHITE, outline=GRAY, w=3, r=6)
    cv.text(x0 + 416, 515, "証明", 34, INK, True, "mm")
    person(cv, x0 + 220, 600, 150, NAVY)
    a = A(3)
    if a > 0:
        dy = -60 * (1 - a)
        cv.rect(x0 + 340, 60 + dy, x0 + 490, 150 + dy, fill=BLUE, r=14, a=a)
        cv.text(x0 + 415, 105 + dy, "Lean", 38, WHITE, True, "mm", a)
        a2 = A(3, 1.2)
        check(cv, x0 + 300, 105, 34, GREEN, a2, 8)
        cv.text(x0 + 40, 226, "決められた規則で検査", 28, BLUE, True, "la", a2)
    a = A(4)
    if a > 0:
        person(cv, x0 + 580, 330, 110, GREEN, a)
        cv.text(x0 + 626, 232, "人間", 28, GREEN, True, "la", a)
        cv.text(x0 + 626, 272, "定理の文が正しいか", 22, INK, False, "la", a)
        cv.text(x0 + 626, 300, "を確かめる", 22, INK, False, "la", a)
    a = A(5)
    if a > 0:
        run = 0.0 if S is None else max(0.0, T - S.ls(6))
        bx_ = x0 + 612 + 260 * (1 - a) + (36 * math.sin(run * 9) if run > 0 else 0)
        robot(cv, bx_, 600, 150, RED, a)
        cv.rect(x0 + 520, 372, x0 + 800, 432, fill=RED, r=30, a=a)
        cv.text(x0 + 660, 402, "AI は選手として入る", 26, WHITE, True, "mm", a)
        if run > 0.3:
            for j in range(3):
                cv.line([(bx_ + 80 + j * 16, 500 + j * 30), (bx_ + 130 + j * 16, 500 + j * 30)], RED, 5, 0.6)
    return cv.out()


# ================================================================ 10 証明があり余る（漏斗）
_r10 = np.random.default_rng(11)
N10 = 360
SP10 = np.sort(_r10.random(N10)) * 0.92
SX10 = _r10.random(N10)


def _slots():
    """漏斗の中に積もる位置（下から順）"""
    out = []
    y = 418
    while y > 130 and len(out) < N10:
        half = 34 + (418 - y) * 1.02
        n = int((2 * half - 20) // 24)
        for i in range(n):
            out.append((871 - (n - 1) * 12 + i * 24 + (_r10.random() - 0.5) * 6, y + (_r10.random() - 0.5) * 4))
        y -= 26
    return out


SLOT10 = _slots()


def fig_10(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    prog = 1.0 if S is None else min(max((T - S.ls(1) - 0.3) / max(S.le(3) - S.ls(1) - 0.6, 1), 0), 1)
    # 漏斗
    cv.poly([(520, 110), (1222, 110), (905, 432), (905, 500), (837, 500), (837, 432)], fill=WHITE, outline=GRAY, w=5)
    robot(cv, 300, 140, 120, RED)
    cv.text(300, 150, "AI が作る証明", 30, RED, True, "ma")
    made = passed = 0
    k = 0
    for i in range(N10):
        age = (prog - SP10[i]) * 26
        if age < 0:
            continue
        made += 1
        if i % 12 == 5:                                   # 理解をくぐり抜ける物
            y = 20 + age * 300
            if y > 560:
                passed += 1
                page_icon(cv, 790 + (passed % 8) * 21, 606 - (passed // 8) * 8, 18, 22, mix(WHITE, BLUE, 0.35), lines=2)
            else:
                page_icon(cv, 862, min(y, 560), 18, 22, mix(WHITE, BLUE, 0.35), lines=2)
            continue
        sx, sy = SLOT10[min(k, len(SLOT10) - 1)]
        k += 1
        u = min(age / 1.4, 1.0)
        x = 420 + SX10[i] * 900 + (sx - (420 + SX10[i] * 900)) * ease(u)
        y = 20 + (sy - 20) * u * u
        page_icon(cv, x - 9, y - 11, 18, 22, mix(WHITE, RED, 0.25), lines=2)
    cv.text(40, 300, "作られた証明", 34, RED, True, "la")
    cv.text(40, 350, "積もっていく", 26, RED, False, "la")
    a2 = A(2)
    cv.line([(905, 466), (1010, 466)], NAVY, 4, a2)
    cv.text(1022, 446, "人間の理解", 34, NAVY, True, "lm", a2)
    cv.text(1022, 492, "何を問うべきかを選ぶ目", 28, NAVY, True, "lm", a2)
    chip(cv, 1022, 548, "ここが足りなくなる", 28, WHITE, RED, None, a2, h=54)
    cv.text(1300, 300, "人が理解できた証明", 34, BLUE, True, "la")
    cv.text(1300, 350, "少しずつしか通らない", 26, BLUE, False, "la")
    cv.text(40, 600, "模式図（紙の数や割合は、測った値ではない）", 22, GRAY, False, "la")
    return cv.out()


# ================================================================ 11 物理
def fig_11(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    X = [30, 611, 1192]
    tm = T if S is not None else 3.0
    for i in (1, 2):
        cv.line([(X[i] - 30, 20), (X[i] - 30, 620)], LGRAY, 2)
    # ① ノーベル賞：ニューラルネットワーク
    a = A(2)
    if a > 0:
        x = X[0]
        cv.text(x, 14, "2024　ノーベル物理学賞", 34, NAVY, True, "la", a)
        layers = [(x + 70, 3), (x + 210, 5), (x + 350, 5), (x + 480, 2)]
        pos = [[(lx, 290 + (j - (n - 1) / 2) * 62) for j in range(n)] for lx, n in layers]
        for L0, L1 in zip(pos[:-1], pos[1:]):
            for p0 in L0:
                for p1 in L1:
                    cv.line([p0, p1], LGRAY, 2, a)
        for li, Lr in enumerate(pos):
            for j, (px, py) in enumerate(Lr):
                glow = 0.5 + 0.5 * math.sin(tm * 2.2 - li * 1.2 + j * 0.9)
                cv.circ(px, py, 20, fill=mix(BLUE, GOLD, glow * 0.8), outline=WHITE, w=3, a=a)
        cv.text(x, 500, "人工ニューラルネットワークによる", 26, INK, False, "la", a)
        cv.text(x, 536, "機械学習の基礎を作った", 26, INK, False, "la", a)
        cv.text(x, 580, "Hopfield と Hinton", 28, BLUE, True, "la", a)
    # ② プラズマの制御
    a = A(3)
    if a > 0:
        x = X[1]
        cv.text(x, 14, "2022　プラズマの形を制御", 34, NAVY, True, "la", a)
        cx, cy = x + 250, 290
        cv.rect(cx - 150, cy - 185, cx + 150, cy + 185, fill=WHITE, outline=GRAY, w=6, r=70, a=a)
        for i in range(19):
            ang = 2 * math.pi * i / 19 - math.pi / 2
            ex, ey = cx + 185 * math.cos(ang), cy + 215 * math.sin(ang)
            on = 0.5 + 0.5 * math.sin(tm * 3 + i * 1.7)
            cv.rect(ex - 15, ey - 11, ex + 15, ey + 11, fill=mix(GRAY, RED, on), r=4, a=a)
        dl = 0.3 + 0.3 * math.sin(tm * 0.9)
        kp = 1.45 + 0.3 * math.sin(tm * 0.6 + 1)
        pts = [(cx - 10 + 85 * math.cos(th + dl * math.sin(th)), cy + 85 * kp * math.sin(th)) for th in [2 * math.pi * i / 60 for i in range(60)]]
        cv.poly(pts, fill=(0xE9, 0x8F, 0xC4), outline=(0xB0, 0x3A, 0x8A), w=4, a=a)
        cv.text(cx + 200, 120, "磁石の", 24, GRAY, True, "la", a)
        cv.text(cx + 200, 152, "コイル", 24, GRAY, True, "la", a)
        cv.text(cx + 200, 186, "19個", 34, RED, True, "la", a)
        cv.text(cx - 10, cy, "プラズマ", 26, WHITE, True, "mm", a)
        cv.text(x, 536, "スイスの研究用の装置（TCV）", 24, GRAY, False, "la", a)
        a4 = A(4)
        cv.rect(x, 572, x + 500, 624, fill=WHITE, outline=RED, w=3, r=26, a=a4)
        cv.text(x + 250, 598, "※ 核融合発電の実現ではない", 26, RED, True, "mm", a4)
    # ③ 天気予報
    a = A(5)
    if a > 0:
        x = X[2]
        cv.text(x, 14, "2023　天気予報（GraphCast）", 34, NAVY, True, "la", a)
        mx0, my0, mw, mh = x, 80, 520, 250
        cv.rect(mx0, my0, mx0 + mw, my0 + mh, fill=(0xE3, 0xEE, 0xF6), outline=GRAY, w=3, r=8, a=a)
        for k in range(6):
            pts = [(mx0 + 8 + (mw - 16) * i / 40, my0 + 30 + k * 38 + 16 * math.sin(i * 0.35 + tm * 1.2 + k * 0.8) + 8 * math.sin(i * 0.9 - tm * 0.7)) for i in range(41)]
            cv.line(pts, mix((0xE3, 0xEE, 0xF6), BLUE, 0.75), 3, a)
        lx = mx0 + 80 + (mw - 160) * (0.5 + 0.5 * math.sin(tm * 0.35))
        for r in (38, 26, 14):
            cv.circ(lx, my0 + 130, r, outline=RED, w=3, a=a)
        cv.text(lx, my0 + 130, "低", 20, RED, True, "mm", a)
        day = 10 if S is None else min(10, 1 + int(max(0, T - S.ls(5) - 0.6) * 2.2))
        cv.text(x, 356, f"{day}日先", 56, BLUE, True, "la", a)
        cv.text(x + 250, 372, "までを 1分足らずで", 28, INK, True, "la", a)
        u = 1.0 if S is None else A(5, "ヨーロッパ", 2.0)
        cv.rect(x, 462, x + 520, 520, fill=PALE, a=a)
        cv.rect(x, 462, x + 520 * 0.9 * u, 520, fill=BLUE, a=a)
        cv.text(x + 14, 491, f"約 {round(90 * u)}%", 32, WHITE, True, "lm", a)
        cv.text(x, 536, "ECMWF の予報（HRES）と比べた", 24, GRAY, False, "la", a)
        cv.text(x, 568, "1380 の項目のうち、上回った割合", 24, GRAY, False, "la", a)
    return cv.out()


# ================================================================ 12 化学・生物
def _fold12():
    """折りたたまれた鎖の模式図の道筋。[(x, y, 種類)]。種類は L（つなぎ）・H（らせん）・E（板）。弧の長さで等間隔に取り直す"""
    raw = []

    def bez(p0, p1, p2, p3, k, n=24):
        for j in range(n):
            u = j / n
            raw.append(tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d
                             for a, b, c, d in zip(p0, p1, p2, p3)) + (k,))

    def helix(p0, p1, turns, r, n=120):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        for j in range(n):
            u = j / n
            th = u * turns * 2 * math.pi
            raw.append((p0[0] + dx * u + r * 0.45 * math.cos(th) * ux - r * math.sin(th) * uy,
                        p0[1] + dy * u + r * 0.45 * math.cos(th) * uy + r * math.sin(th) * ux, "H"))

    def seg(p0, p1, k, n=30):
        for j in range(n):
            raw.append((p0[0] + (p1[0] - p0[0]) * j / n, p0[1] + (p1[1] - p0[1]) * j / n, k))

    bez((20, 330), (24, 290), (30, 262), (48, 246), "L")
    helix((54, 240), (250, 132), 4.5, 26)                      # らせん 1
    bez((256, 128), (300, 104), (350, 104), (372, 128), "L")
    seg((374, 132), (350, 320), "E")                           # 板 1（下へ）
    bez((349, 326), (352, 366), (410, 366), (413, 326), "L")
    seg((414, 320), (438, 132), "E")                           # 板 2（上へ。逆向きに並ぶ）
    bez((440, 126), (452, 100), (496, 104), (500, 140), "L")
    seg((500, 146), (476, 320), "E")                           # 板 3
    bez((474, 326), (440, 372), (300, 372), (270, 330), "L")
    helix((262, 322), (110, 322), 2.5, 22)                     # らせん 2
    raw.append((96, 322, "L"))
    d = [0.0]
    for (x0, y0, _), (x1, y1, _) in zip(raw, raw[1:]):
        d.append(d[-1] + math.hypot(x1 - x0, y1 - y0))
    n, out, j = 150, [], 0
    for i in range(n):
        tgt = d[-1] * i / (n - 1)
        while j < len(d) - 2 and d[j + 1] < tgt:
            j += 1
        u = (tgt - d[j]) / max(d[j + 1] - d[j], 1e-9)
        out.append((raw[j][0] + (raw[j + 1][0] - raw[j][0]) * u, raw[j][1] + (raw[j + 1][1] - raw[j][1]) * u, raw[j][2]))
    return out


FOLD12 = _fold12()


def fig_12(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    X = [30, 611, 1192]
    tm = T if S is not None else 0.0
    for i in (1, 2):
        cv.line([(X[i] - 30, 20), (X[i] - 30, 620)], LGRAY, 2)
    # ① AlphaFold：鎖が折りたたまれる
    a = A(2)
    if a > 0:
        x = X[0]
        cv.text(x, 14, "AlphaFold：たんぱく質の形", 34, NAVY, True, "la", a)
        u = 1.0 if S is None else ease((T - S.ls(2) - 0.8) / 3.5)
        n = len(FOLD12)
        pts = []
        for i, (bx_, by_, _) in enumerate(FOLD12):
            ax_, ay_ = x + 14 + i * 500 / n, 230 + 22 * math.sin(i * 0.35)     # 伸びた鎖
            pts.append((ax_ + (x + bx_ - ax_) * u, ay_ + (by_ - ay_) * u))
        org = (0xE0, 0x7B, 0x24)
        for i in range(n - 1):
            wide = FOLD12[i][2] == "E" and u > 0.85                             # 板（βシート）は太い帯
            cv.line([pts[i], pts[i + 1]], mix(BLUE, org, i / n), 20 if wide else 9, a)
        for i in range(n - 1):
            if FOLD12[i][2] == "E" and FOLD12[i + 1][2] != "E" and u > 0.85:    # 板の先に矢じり
                (qx, qy), (rx_, ry_) = pts[i - 3], pts[i]
                g = math.atan2(ry_ - qy, rx_ - qx)
                cv.poly([(rx_ + 26 * math.cos(g), ry_ + 26 * math.sin(g)), (rx_ - 20 * math.sin(g), ry_ + 20 * math.cos(g)),
                         (rx_ + 20 * math.sin(g), ry_ - 20 * math.cos(g))], fill=mix(BLUE, org, i / n), a=a)
        ah = a * ease((u - 0.85) / 0.15)
        cv.text(x + 150, 84, "らせん", 22, GRAY, True, "ma", ah)
        cv.text(x + 420, 84, "板", 22, GRAY, True, "ma", ah)
        cv.text(x, 366, "折りたたまれた鎖の模式図（実在のたんぱく質の形ではない）", 20, GRAY, False, "la", a)
        cnt = 2.0 if S is None else 2.0 * ease((T - S.ls(2) - 1.5) / 2.5)
        cv.text(x, 400, ("2億を超える" if cnt >= 2 else f"{cnt:.1f}億"), 46, BLUE, True, "la", a)
        cv.text(x, 460, "形の「予測」を公開", 28, INK, True, "la", a)
        a3 = A(3)
        medal(cv, x + 40, 580, 26, GOLD, a3)
        cv.text(x + 84, 572, "2024 ノーベル化学賞の対象", 26, INK, True, "lm", a3)
    # ② 220 万の結晶
    a = A(4)
    if a > 0:
        x = X[1]
        cv.text(x, 14, "結晶：220万の「予測」", 34, NAVY, True, "la", a)
        rng = np.random.default_rng(8)
        q = rng.random(220)
        for i in range(220):
            cx_, cy_ = x + 8 + (i % 22) * 23, 84 + (i // 22) * 23
            ai = a if S is None else ease((T - S.ls(4) - 0.4 - i * 0.008) / 0.3)
            doubt = q[i] < 0.4 and A(4, 3.2) > 0
            cv.rect(cx_, cy_, cx_ + 17, cy_ + 17, fill=mix(BLUE, PALE, 0.8 * A(4, 3.2)) if doubt else BLUE, r=3, a=ai)
        cv.text(x, 322, "■ 1つ ＝ 1万（模式図。割合は示していない）", 20, GRAY, False, "la", a)
        a2 = A(4, 3.2)
        cv.text(x, 366, "批判：既知の物に近い物、", 26, RED, True, "la", a2)
        cv.text(x, 402, "本当に作れるか分からない物が多い", 26, RED, True, "la", a2)
        a5 = A(5)
        cv.rect(x, 470, x + 516, 590, fill=WHITE, outline=NAVY, w=4, r=16, a=a5)
        cv.text(x + 258, 506, "予測の数", 32, NAVY, True, "mm", a5)
        cv.text(x + 258, 554, "≠ 作った物の数", 32, RED, True, "mm", a5)
    # ③ AI で設計した薬（Rentosertib。2026年9月に第 III 相が始まった。2026-12-02 の確かめ直しで足した）
    a = A(6)
    if a > 0:
        x = X[2]
        cv.text(x, 14, "AI で設計した薬", 34, NAVY, True, "la", a)
        st = ["標的を見つける", "分子を設計", "第 I 相", "第 IIa 相", "第 III 相", "承認"]
        u = 4.0 if S is None else 4.0 * ease((T - S.ls(6) - 0.6) / 3.5)
        for i, name in enumerate(st):
            yy = 96 + i * 84
            done = u >= i - 0.01
            if i < 5:
                cv.line([(x + 34, yy + 26), (x + 34, yy + 58)], BLUE if u >= i + 1 else LGRAY, 7, a)
            col = BLUE if done else LGRAY
            cv.circ(x + 34, yy, 26, fill=col if i < 5 else None, outline=col if i < 5 else GRAY, w=5, a=a)
            if i < 2:
                robot(cv, x + 34, yy + 17, 34, WHITE, a if done else 0)
            cv.text(x + 84, yy, name, 32, INK if done else GRAY, True, "lm", a)
        cv.text(x + 290, 348, "71人（終了）", 28, BLUE, True, "lm", A(6, "71"))
        a3 = A(6, "320")
        cv.text(x + 290, 426, "320人を予定", 28, BLUE, True, "lm", a3)
        cv.text(x + 290, 458, "2026年9月に開始", 22, GRAY, False, "lm", a3)
        a7 = A(7)
        cv.text(x + 290, 396, "効き目を確かめる段階", 22, GRAY, False, "lm", a7)
        chip(cv, x + 200, 516, "まだ承認されていない", 26, WHITE, RED, None, a7, h=52)
    return cv.out()


# ================================================================ 13 AI 科学者
def fig_13(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    tm = T if S is not None else 0.0
    a = A(1)
    cx, cy, R = 300, 290, 190
    steps = ["仮説を立てる", "実験を計画", "実験する", "結果を読む"]
    ang = [-math.pi / 2 + i * math.pi / 2 for i in range(4)]
    for i in range(4):
        a0, a1 = ang[i] + 0.42, ang[i] + math.pi / 2 - 0.42
        pts = [(cx + R * math.cos(a0 + (a1 - a0) * j / 12), cy + R * math.sin(a0 + (a1 - a0) * j / 12)) for j in range(13)]
        cv.line(pts, BLUE, 6, a)
        e = pts[-1]
        cv.poly([(e[0] + 14 * math.cos(a1 + 1.57), e[1] + 14 * math.sin(a1 + 1.57)), (e[0] + 12 * math.cos(a1), e[1] + 12 * math.sin(a1)),
                 (e[0] - 12 * math.cos(a1), e[1] - 12 * math.sin(a1))], fill=BLUE, a=a)
    for i, name in enumerate(steps):
        px, py = cx + R * math.cos(ang[i]), cy + R * math.sin(ang[i])
        chip(cv, px, py, name, 28, WHITE, GREEN if name == "実験する" else BLUE, None, a, "m", h=60)
    robot(cv, cx, cy + 60, 120, RED, a)
    if S is not None and a > 0:
        ph = tm * 1.4
        cv.circ(cx + R * math.cos(ph), cy + R * math.sin(ph), 12, fill=GOLD, outline=WHITE, w=3, a=a)
    cv.text(cx, 528, "AI に回させる", 30, RED, True, "ma", a)
    cv.text(cx, 574, "緑の「実験する」は、人が手を動かす", 22, GREEN, True, "ma", a)
    a = A(2)
    if a > 0:
        cv.rect(600, 30, 1140, 290, fill=WHITE, outline=NAVY, w=4, r=18, a=a)
        cv.text(626, 54, "Nature に報告（2026年）", 32, NAVY, True, "la", a)
        cv.text(626, 112, "・Google の AI 共同科学者", 28, INK, True, "la", a)
        cv.text(626, 156, "・FutureHouse の Robin", 28, INK, True, "la", a)
        cv.text(626, 216, "人間の研究チームが、AI で仮説を", 24, GRAY, False, "la", a)
        cv.text(626, 248, "出して実験し、結果を報告した", 24, GRAY, False, "la", a)
    a = A(3)
    if a > 0:
        cv.rect(1190, 30, 1722, 290, fill=WHITE, outline=NAVY, w=4, r=18, a=a)
        cv.text(1216, 54, "歴史学（2026年11月）", 32, NAVY, True, "la", a)
        cv.rect(1216, 112, 1316, 190, fill=(0xEE, 0xE2, 0xC2), outline=WOOD, w=3, r=4, a=a)
        cv.line([(1232, 172), (1254, 140), (1272, 160), (1296, 128)], WOOD, 3, a)
        cv.text(1334, 116, "1808年の匿名の", 26, INK, True, "la", a)
        cv.text(1334, 152, "スケッチ帳", 26, INK, True, "la", a)
        cv.text(1216, 212, "AI が描いた人の候補を挙げ、", 24, GRAY, False, "la", a)
        cv.text(1216, 244, "歴史家が日記や手紙で裏付けた", 24, GRAY, False, "la", a)
        chip(cv, 1700, 54 + 18, "査読の前", 24, WHITE, RED, None, A(4), "r", h=46)
    a = A(5)
    if a > 0:
        cv.text(600, 336, "どの例でも、ここは人間", 32, GREEN, True, "la", a)
        for i, name in enumerate(["問題を選ぶ", "実験する", "確かめる", "責任を持つ"]):
            ai = A(5, ("問題", "実験", "確かめ", "責任")[i], 0.4)
            px = 690 + i * 275
            person(cv, px, 530, 120, GREEN, ai)
            cv.text(px, 546, name, 30, GREEN, True, "ma", ai)
    return cv.out()


# ================================================================ 14 浸食の型（平面：段階 × 確かめやすさ）
TOK14 = [(4, "チェス・囲碁・将棋", 2.62, 0.88, RED, "勝ち負けがルールで決まる"),
         (5, "数学の一部", 1.95, 0.66, RED, "証明を機械で検査できる"),
         (6, "たんぱく質の形・天気予報", 2.4, 0.44, BLUE, "答え合わせがしやすい"),
         (7, "実験に時間とお金のかかる分野", 0.95, 0.14, BLUE, "")]


def fig_14(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    px0, px1, py0, py1 = 300, 1722, 600, 96
    xx = lambda v: px0 + v / 3 * (px1 - px0)
    yy = lambda v: py0 + v * (py1 - py0)
    for i, name in enumerate(["道具", "相棒", "先を走る"]):
        a = A(1, 0.3 + 0.3 * i) if S is not None else 1
        cv.rect(xx(i) + 4, py1, xx(i + 1) - 4, py0, fill=[(0xEE, 0xEE, 0xEE), (0xE2, 0xE2, 0xE2), (0xD4, 0xD4, 0xD4)][i], a=a)
        a2 = A(2, ("道具", "相棒", "先を")[i])
        cv.rect(xx(i) + 4, 20, xx(i + 1) - 4, 84, fill=NAVY, r=10, a=a2)
        cv.text((xx(i) + xx(i + 1)) / 2, 52, name, 34, WHITE, True, "mm", a2)
    a = A(3)
    cv.arrow(250, py0, 250, py1, GRAY, 5, a)
    cv.text(20, 190, "正しさの", 28, NAVY, True, "la", a)
    cv.text(20, 228, "確かめやすさ", 28, NAVY, True, "la", a)
    cv.text(236, py1 + 4, "高い", 24, GRAY, True, "ra", a)
    cv.text(236, py0 - 4, "低い", 24, GRAY, True, "rs", a)
    a8 = A(8, 0.6)
    if a8 > 0:
        cv.arrow(xx(0.5), yy(0.04), xx(2.9), yy(0.99), mix(PAPER, RED, 0.35), 22, a8, head=50)
    for ln, name, vx, vy, col, why in TOK14:
        u = 1.0 if S is None else ease((T - S.ls(ln) - 0.3) / 2.0)
        if u <= 0:
            continue
        x = xx(0.12 + (vx - 0.12) * u)
        cv.line([(xx(0.12), yy(vy)), (x, yy(vy))], mix(PAPER, col, 0.45), 8)
        cv.circ(x, yy(vy), 24, fill=col, outline=WHITE, w=4)
        left = vx > 1.5
        cv.text(x - 38 if left else x + 38, yy(vy) - 20 if why else yy(vy), name, 30, col, True, "rm" if left else "lm")
        if why:
            cv.text(x - 38 if left else x + 38, yy(vy) + 18, why, 22, GRAY, False, "rm" if left else "lm", min(1, u * 1.2))
    cv.text(px1, py0 + 6, "※ 3つの段の分け方と、印の位置は、この動画の見立て（測った値ではない）", 24, NAVY, True, "ra")
    return cv.out()


# ================================================================ 14b 梯子
def _ladder(cv, x, y0, y1, rungs, col, a=1.0, half=90):
    cv.line([(x - half, y0), (x - half, y1)], col, 10, a)
    cv.line([(x + half, y0), (x + half, y1)], col, 10, a)
    for y in rungs:
        cv.line([(x - half, y), (x + half, y)], col, 10, a)


def fig_14b(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    lx = 330
    # 下の段：訓練の作業（日本学術会議の資料の「演習」、Martingale の報告書の「博士課程の訓練の中心」の 3 つ）。読み上げと同じ順
    low = [("演習問題を解く", 560, "演習"), ("文献を読み込む", 488, "文献"), ("予想を試す", 416, "予想"), ("途中の結果を証明する", 344, "途中")]
    # 上の段：その中で育つもの（Martingale の報告書の Hess 教授の前書き）
    up = [("粘り強さ", 260, "粘り"), ("深い理解", 180, "深い"), ("どの考えを追うかの判断", 100, "どの")]
    a = A(2, 0.0) if S is not None else 1
    _ladder(cv, lx, 30, 620, [y for _, y, _ in up], WOOD, a)
    gone = A(3, "AI", 1.6)
    cv.text(lx, 2, "数学者が育つ梯子", 26, GRAY, True, "ma", a)
    cv.text(lx + 116, 46, "その中で育つ力（順不同）", 22, GRAY, True, "la", a)
    cv.text(lx + 116, 296, "訓練の作業（順不同）", 22, GRAY, True, "la", a)
    cv.text(1722, 4, "出典をもとにした、この動画の整理。出典：Martingale Foundation の報告書（2026）、日本学術会議の資料", 18, GRAY, False, "ra", a)
    if gone > 0:
        cv.dash(lx + 116, 606, lx + 176, 606, mix(PAPER, RED, 0.55), 6, gone, 16, 12)
        cv.text(lx + 190, 606, "破線：AI が数時間でできるようになりつつある作業", 22, mix(PAPER, RED, 0.8), True, "lm", gone)
    for i, (name, y, key) in enumerate(up):
        hi = 0.0 if S is None else A(4, key, 0.3) * (1 - ease((T - S.le(4)) / 0.5))
        cv.text(lx + 116, y, name, 32, mix(NAVY, BLUE, hi), True, "lm", a)
        if hi > 0:
            cv.line([(lx + 116, y + 22), (lx + 116 + tw(name, 32, True), y + 22)], BLUE, 5, hi)
            cv.line([(lx - 90, y), (lx + 90, y)], BLUE, 10, hi)
    for i, (name, y, key) in enumerate(low):
        ai = a if S is None else a * A(2, key, 0.4)
        col = mix(WOOD, RED, gone)
        if gone < 0.6:
            cv.line([(lx - 90, y), (lx + 90, y)], col, 10, ai)
        else:
            cv.dash(lx - 90, y, lx + 90, y, mix(PAPER, RED, 0.55), 6, ai, 16, 12)
        cv.text(lx + 116, y, name, 32, mix(NAVY, mix(PAPER, RED, 0.7), gone), True, "lm", ai)
        if gone > 0:
            robot(cv, lx + 116 + tw(name, 32, True) + 44, y + 24, 46, RED, gone)
    a4 = A(4, "下の段")
    if a4 > 0:
        person(cv, lx - 190, 620, 130, NAVY, a4)
        cv.text(lx - 190, 420, "？", 80, RED, True, "mm", a4)
    rb = A(9, 0.5, 1.2)
    if rb > 0:
        for i, (_, y, _) in enumerate(low):
            cv.line([(lx - 90, y - 36), (lx + 90, y - 36)], GREEN, 10, rb)
        chip(cv, 790, 462, "理解を競い、示す場", 30, WHITE, GREEN, None, rb, h=60)
        cv.text(790, 506, "を、新しい段として作る", 26, GREEN, True, "la", rb)
    a5 = A(5)
    if a5 > 0:
        bx_ = 880
        cv.text(bx_, 60, "89%", 120, RED, True, "la", a5)
        cv.text(bx_, 210, "答えた修士・博士課程の学生のうち", 26, NAVY, True, "la", a5)
        cv.text(bx_, 254, "「AI を使うと、数学者として", 30, NAVY, True, "la", a5)
        cv.text(bx_, 298, "　育つ力が弱まりうる」", 30, NAVY, True, "la", a5)
        cv.text(bx_, 350, "英国の財団 Martingale の調査（2026年10月）", 20, GRAY, False, "la", a5)
        cv.text(bx_, 378, "答えたい人が答えた調査", 20, GRAY, False, "la", a5)
    a6 = A(6)
    if a6 > 0:
        rx = 1440
        _ladder(cv, rx, 150, 620, [560, 488, 416, 344, 272, 200], WOOD, a6, 70)
        cv.text(rx, 104, "盤上の梯子", 30, NAVY, True, "ma", a6)
        robot(cv, rx - 150, 620, 110, RED, a6)
        cv.text(rx - 150, 478, "AI＝先生", 28, RED, True, "ma", a6)
        cl = 1.0 if S is None else ease((T - S.ls(7) - 0.2) / 3.5)
        person(cv, rx, 600 - 330 * cl, 100, NAVY, a6)
        a8 = A(8)
        cv.text(rx + 96, 250, "人間どうしで", 24, GREEN, True, "la", a8)
        cv.text(rx + 96, 282, "勝負する場", 24, GREEN, True, "la", a8)
    return cv.out()


# ================================================================ 15 3 つの問い
def fig_15(t, S):
    A, P, T = timing(t, S)
    cv = Cv()
    X = [290, 871, 1452]
    Q = [(2, "誰も読み切れない証明を、", "正しいと受け入れるのか"), (3, "AI が答えを出す時代に、", "人をどう育てるのか"), (4, "それでも、", "人がやる意味は何か")]
    for i, (ln, l1, l2) in enumerate(Q):
        a = A(ln)
        if a <= 0:
            continue
        x = X[i]
        cv.circ(x, 120, 96, fill=WHITE, outline=RED, w=6, a=a)
        cv.text(x - 190, 44, f"{i + 1}", 80, RED, True, "mm", a)
        if i == 0:
            for j in range(5):
                cv.rect(x - 54, 84 + j * 18, x + 54 + (j % 2) * 6 - 6, 98 + j * 18, fill=mix(WHITE, BLUE, 0.5 + 0.1 * j), r=3, a=a)
            cv.text(x + 4, 122, "？", 60, RED, True, "mm", a)
        elif i == 1:
            person(cv, x - 44, 176, 62, GRAY, a)
            person(cv, x, 176, 88, mix(GRAY, GREEN, 0.5), a)
            person(cv, x + 50, 176, 116, GREEN, a)
        else:
            person(cv, x, 180, 120, NAVY, a)
            cv.circ(x + 48, 76, 12, fill=GOLD, a=a)
            for k in range(8):
                an = k * math.pi / 4
                cv.line([(x + 48 + 18 * math.cos(an), 76 + 18 * math.sin(an)), (x + 48 + 28 * math.cos(an), 76 + 28 * math.sin(an))], GOLD, 4, a)
        cv.text(x, 240, l1, 30, NAVY, True, "ma", a)
        cv.text(x, 284, l2, 30, NAVY, True, "ma", a)
    a = A(5)
    if a > 0:
        cv.rect(20, 370, 1722, 630, fill=WHITE, outline=LGRAY, w=3, r=20, a=a)
        cv.text(50, 392, "盤上が見せている、1 つの答え", 30, GREEN, True, "la", a)
        _board(cv, 240, 480, 170, 110, a)
        person(cv, 170, 610, 140, NAVY, a)
        person(cv, 480, 610, 140, NAVY, a)
        for i in range(10):
            person(cv, 640 + i * 62, 618, 70, mix(PAPER, GRAY, 0.7), a)
        cv.text(640, 452, "AI が人間を越えたあとも、", 30, INK, True, "la", a)
        cv.text(640, 496, "人は、人間どうしの対局を見続けている", 30, INK, True, "la", a)
        a6 = A(6)
        robot(cv, 1400, 610, 110, mix(PAPER, RED, 0.6), a6)
        cv.text(1400, 462, "答えを知る機械", 24, RED, True, "ma", a6)
        person(cv, 1580, 610, 130, GREEN, a6)
        cv.text(1580, 402, "たどり着こうと", 24, GREEN, True, "ma", a6)
        cv.text(1580, 432, "する人間", 24, GREEN, True, "ma", a6)
    return cv.out()


FIGS = {"2": fig_2, "2b": fig_2b, "3": fig_3, "4": fig_4, "5": fig_5, "6": fig_6, "6b": fig_6b, "7": fig_7, "8": fig_8,
        "9": fig_9, "10": fig_10, "11": fig_11, "12": fig_12, "13": fig_13, "14": fig_14, "14b": fig_14b, "15": fig_15}
