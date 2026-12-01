"""「AI に丸投げで解けたわけじゃない」の解説動画を組む。
資料の各ページ（PNG）を読み上げの時刻に合わせて並べ、ページの一部を読み上げに合わせて現し、数字と棒を動かす。
専用の場面: 4b（丸投げの山登り）、8b（二人三脚の山登り）、10b（√X 段の模式図）。
使い方: render_nm.py <作業フォルダ> <ページのPNGの置き場> <出力.mp4> [--from 秒 --to 秒] [--still 秒 出力.png]"""
import json, os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mixtext as MX
_orig_text, _orig_len = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength


def _tidy_text(self, xy, text, *a, **k):
    """数字と日本語の間の空白を取る。$...$ は数式として組む"""
    if isinstance(text, str) and "$" in text:
        f = k.get("font")
        MX.draw(self._image, xy, text, f.size, tuple(k.get("fill", (0, 0, 0))), "B.ttc" in f.path, k.get("anchor") or "la")
        return
    return _orig_text(self, xy, MX.tidy(text) if isinstance(text, str) else text, *a, **k)


def _tidy_len(self, text, *a, **k):
    if isinstance(text, str) and "$" in text:
        f = k.get("font")
        return MX.width(text, f.size, "B.ttc" in f.path)
    return _orig_len(self, MX.tidy(text) if isinstance(text, str) else text, *a, **k)


ImageDraw.ImageDraw.text = _tidy_text
ImageDraw.ImageDraw.textlength = _tidy_len

W, H, FPS = 1920, 1080, 30
PX = W / 13.333
BG = (0xF6, 0xF6, 0xF6)
NAVY, GRAY, LIGHT, WHITE, PALE = (0x33, 0x33, 0x33), (0x6B, 0x72, 0x80), (0xC8, 0xC8, 0xC8), (255, 255, 255), (0xEA, 0xEA, 0xEA)
INK = (0x22, 0x2B, 0x36)
RED = (0xA8, 0x3F, 0x2C)
BLUE = (0x2F, 0x5F, 0x8F)
DGRAY = (0x5A, 0x5A, 0x5A)
GREEN = (0x3F, 0x9A, 0x6B)
FR = os.path.expanduser("~/.local/share/fonts/BIZ-UDGothicR.ttc")
FB = os.path.expanduser("~/.local/share/fonts/BIZ-UDGothicB.ttc")
_fc = {}
def font(sz, b=False):
    k = (sz, b)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if b else FR, sz, index=1)
    return _fc[k]

work, pages, out = sys.argv[1], sys.argv[2], sys.argv[3]
args = sys.argv[4:]
tim = json.load(open(os.path.join(work, "voice", "timing.json")))
slides = json.load(open(os.path.join(work, "slides.json")))
lines = tim["lines"]
PRE = 1.2
TAIL = 1.8
END = 5.0          # 出典（15 枚目）を見せる秒
XF = 0.45
LAST_PAGE = "15"

ls = lambda i: lines[i]["start"] + PRE
le = lambda i: lines[i]["start"] + lines[i]["dur"] + PRE

order = []
for i, s in enumerate(slides):
    s = str(s)
    if not order or order[-1][0] != s:
        order.append([s, i])
seg = []
for k, (s, i0) in enumerate(order):
    seg.append({"key": s, "t0": 0.0 if k == 0 else ls(i0) - 0.5, "l0": i0})
for k in range(len(seg) - 1):
    seg[k]["t1"] = seg[k + 1]["t0"]
seg[-1]["t1"] = le(len(lines) - 1) + TAIL
seg.append({"key": LAST_PAGE, "t0": seg[-1]["t1"], "t1": seg[-1]["t1"] + END, "l0": None})
TOTAL = seg[-1]["t1"]


def first_line(key):
    return next(i for i, s in enumerate(slides) if str(s) == key)


def lt(key, k):           # 場面 key の k 番目の行の開始（動画の時刻）
    return ls(first_line(key) + k)


def ltd(key, k):          # 同じ行の長さ
    return lines[first_line(key) + k]["dur"]


page_img = {}
def page(n):
    if n not in page_img:
        im = Image.open(os.path.join(pages, f"s-{int(n):02d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        page_img[n] = np.asarray(im).copy()
    return page_img[n]


def R(x, y, w, h):
    return (int(x * PX) - 6, int(y * PX) - 6, int((x + w) * PX) + 10, int((y + h) * PX) + 10)


def ease(u):
    u = min(max(u, 0), 1)
    return u * u * (3 - 2 * u)


def eout(u):
    u = min(max(u, 0), 1)
    return 1 - (1 - u) ** 3


def table_rows(img, x, y0, y1):
    """表の行の境目: [見出しの上, 見出しの下, 各行の下 ...]。内側の罫は黒、外枠の下は灰色で、そのあと地の色に戻る"""
    col = img[y0:y1, x].astype(int)
    s = col.sum(1)
    top = int(np.argmax(s < 300))
    ys, last = [y0 + top], -10
    for d in np.where(s < 60)[0]:
        if d - last > 3:
            ys.append(y0 + d)
        last = d
    tail = last + 3
    while tail < len(s) and tuple(col[tail]) != BG:
        tail += 1
    ys.append(y0 + tail - 1)
    return ys


# ---- ページの一部を読み上げに合わせて現す: (範囲, 現す行) ----
COVERS = {
    "2": [(R(0.6, 1.9, 3.9, 1.6), 1), (R(4.7, 1.9, 3.9, 1.6), 2), (R(8.8, 1.9, 3.9, 1.6), 3),
          (R(0.6, 3.55, 12.1, 3.1), 4), (R(0.6, 6.95, 11.5, 0.4), 4)],
    "4": [(R(0.6, 5.65, 12.1, 1.0), 5)],
    "5": [(R(0.6, 5.4, 12.1, 1.45), 4)],
    "7": [(R(0.6, 1.85, 12.1, 1.75), 2), (R(6.75, 3.85, 5.95, 2.85), 3)],
    "8": [((80, 260, 953, 918), 1), ((966, 260, 1838, 918), 2), ((80, 918, 1838, 1025), 4)],   # カードの影は 914 で消え、下の引用の字は 928 から（ページの絵で測った値）
    "9": [(R(0.6, 5.9, 12.1, 1.0), 3)],
    "10": [(R(0.6, 1.85, 12.1, 1.6), 1), (R(0.75, 2.62, 11.8, 0.72), 2), (R(0.6, 3.6, 12.1, 1.0), 3), (R(0.6, 4.75, 12.1, 1.95), 4)],
    "11": [(R(7.5, 1.85, 5.2, 4.85), 3), (R(0.6, 6.95, 11.5, 0.4), 4)],
    "12": [(R(0.6, 1.85, 5.95, 4.85), 1), (R(6.75, 1.85, 5.95, 4.85), 2)],
    "13": [(R(0.6, 5.2, 12.1, 1.5), 4)],
}
# 表の行: ページ → {表の行番号(見出し=0): 現す行}
TABLES = {"11": (0.6, 7.25, {2: 1, 3: 1, 4: 2}), "13": (0.6, 12.75, {1: 1, 2: 2, 3: 3})}
_rows = {}


def fade(out, box, a, col=BG):
    x0, y0, x1, y1 = box
    reg = out[y0:y1, x0:x1].astype(np.float32)
    out[y0:y1, x0:x1] = (reg * (1 - a) + np.array(col, np.float32) * a).astype(np.uint8)


def covers_of(key):
    cov = list(COVERS.get(key, []))
    if key in TABLES:
        xa, xb, rev = TABLES[key]
        if key not in _rows:
            _rows[key] = table_rows(page(key), int((xa + 0.08) * PX), int(1.7 * PX), int(6.0 * PX))
        ys = _rows[key]
        for r, k in rev.items():
            if r + 1 < len(ys):
                cov.append(((int(xa * PX) - 4, ys[r] + 2, int(xb * PX) + 6, ys[r + 1] + 3), k))
    return cov


def apply_covers(img, key, t):
    out = img.copy()
    for box, k in covers_of(key):
        a = 1 - ease((t - (lt(key, k) - 0.15)) / 0.35)
        if a > 0:
            fade(out, box, a)
    return out


# ---- ページ 4: 3 つの数を数え上げる ----
def page4(t):
    out = apply_covers(page("4"), "4", t)
    im = Image.fromarray(out)
    d = ImageDraw.Draw(im)
    spec = [("", 650, " 個", 2, lambda v: f"{v:,}"), ("約 ", 60, " 体", 3, lambda v: f"{v}"), ("約 ", 3100, " 万", 4, lambda v: f"{v:,}")]
    for i, (pre, n, unit, k, fmt) in enumerate(spec):
        x0, y0 = 0.6 + i * 4.1, 3.3
        box = R(x0, y0, 3.9, 2.1)
        t0 = lt("4", k) - 0.1
        if t < t0 - 0.2:
            d.rectangle(box, fill=BG)
            continue
        v = int(round(n * eout((t - t0) / 1.6)))
        # 数の欄だけ塗り直して描く
        d.rectangle([int((x0 + 0.08) * PX), int((y0 + 0.12) * PX), int((x0 + 3.82) * PX), int((y0 + 1.08) * PX)], fill=WHITE)
        man = unit.strip() == "万"
        s1, s2 = pre + fmt(v) + ("万" if man else ""), ("" if man else unit.strip())
        f1, f2 = font(60, True), font(30)
        tail = (" トークン" if i == 2 else "")
        w1 = d.textlength(s1, font=f1)
        w2 = d.textlength(s2 + tail, font=f2)
        cx = (x0 + 1.95) * PX
        bx = cx - (w1 + w2) / 2
        by = (y0 + 0.9) * PX
        d.text((bx, by), s1, font=f1, fill=NAVY, anchor="ls")
        d.text((bx + w1, by), s2 + tail, font=f2, fill=GRAY, anchor="ls")
        a = 1 - ease((t - (t0 - 0.2)) / 0.3)
        if a > 0:
            arr = np.asarray(im).copy()
            fade(arr, box, a)
            im = Image.fromarray(arr)
            d = ImageDraw.Draw(im)
    return np.asarray(im).copy()


# ---- ページ 5: 割合の棒が伸びる ----
def page5(t):
    base = page("5")
    out = apply_covers(base, "5", t)
    gx = 6.7
    cols = [tuple(base[int((2.0 + i * 1.15 + 0.35) * PX), int((gx + 1.85) * PX)]) for i in range(3)]
    im = Image.fromarray(out)
    d = ImageDraw.Draw(im)
    d.rectangle([int((gx + 1.75) * PX), int(1.95 * PX), int(12.75 * PX), int(5.5 * PX)], fill=BG)
    d.rectangle([int(gx * PX) - 4, int(4.92 * PX), int(12.75 * PX), int(5.38 * PX)], fill=BG)
    k2, k3 = lt("5", 2), lt("5", 3)
    full = (5.6 - 3.4) * PX
    plan = [(41.6, k2, 0.7, "41.6%"), (67.25, k2 + 1.0, 2.6, "67.25%"), (100.0, k3, 0.6, "100%（全部）")]
    for i, (v, t0, dur, lab) in enumerate(plan):
        u = eout((t - t0) / dur)
        if u <= 0:
            continue
        y = (2.0 + i * 1.15 + 0.1) * PX
        x = (gx + 1.8) * PX
        bw = full * v / 100 * u
        if i == 2:
            # 全部の棒は、届いていない分が分かるように枠だけ先に描き、67.25% までを薄く重ねる
            d.rectangle([x, y, x + full * u, y + 0.5 * PX], fill=cols[2])
            if u >= 1:
                gap0 = x + full * 0.6725
                d.rectangle([gap0, y - 4, x + full, y + 0.5 * PX + 4], outline=RED, width=4)
                d.text((gap0 + (full * 0.3275) / 2, y - 10), "まだ届かない", font=font(22, True), fill=RED, anchor="md")
        else:
            d.rectangle([x, y, x + bw, y + 0.5 * PX], fill=cols[i])
        shown = f"{v * u:.2f}%" if i == 1 and u < 1 else lab
        if i == 0 and u < 1:
            shown = f"{v * u:.1f}%"
        if i < 2 or u >= 1:
            d.text((x + (bw if i < 2 else full) + 0.08 * PX, y + 0.25 * PX), shown, font=font(28, True), fill=NAVY, anchor="lm")
    if t >= k3:
        a = ease((t - k3) / 0.4)
        c = tuple(int(BG[j] * (1 - a) + GRAY[j] * a) for j in range(3))
        d.text((gx * PX, 5.0 * PX), "割合が 99% になっても、「全部」の証明にはならない。", font=font(26), fill=c)
    return np.asarray(im).copy()


# ---- ページ 9: 作業記録の棒が日付順に立つ ----
DAYS = [("10/6", 4), ("10/8", 1), ("10/9", 1), ("10/14", 2), ("10/19", 2), ("10/20", 1), ("11/15", 8), ("11/16", 1)]


def page9(t):
    base = page("9")
    out = apply_covers(base, "9", t)
    im = Image.fromarray(out)
    d = ImageDraw.Draw(im)
    bx, by, bh, colw = 1.0, 5.3, 3.0, 1.35
    gcol = tuple(base[int((by - 0.3) * PX), int((bx + 0.65) * PX)])
    ncol = tuple(base[int((by - 0.3) * PX), int((bx + colw * 6 + 0.65) * PX)])
    d.rectangle([int(bx * PX), int(1.9 * PX), int((bx + colw * 8) * PX), int(by * PX) - 3], fill=BG)
    k1, k2 = lt("9", 1), lt("9", 2)
    d1 = ltd("9", 1)
    starts = [k1 + j * (d1 * 0.9 / 6) for j in range(6)] + [k2 + 0.6, k2 + 0.6 + 1.6]
    total = 0
    for i, (dd, n) in enumerate(DAYS):
        u = eout((t - starts[i]) / (0.5 if i < 6 else 1.2))
        if u <= 0:
            continue
        h = max(bh * n / 8 * u * PX, 3)
        x = (bx + colw * i + 0.25) * PX
        d.rectangle([x, by * PX - h, x + 0.85 * PX, by * PX - 2], fill=ncol if i >= 6 else gcol)
        d.text((x + 0.425 * PX, by * PX - h - 0.08 * PX), str(n) if u >= 1 else "", font=font(32, True), fill=NAVY, anchor="md")
        total += n if u >= 1 else 0
    if t >= k1:
        d.text((int(1.0 * PX), int(2.0 * PX)), f"節目：{total} / 20", font=font(40, True), fill=NAVY)
    return np.asarray(im).copy()


# ---- 共通: 見出し ----
def header(d, kicker, title):
    d.rectangle([0, 0, int(0.18 * PX), H], fill=NAVY)
    d.text((int(0.6 * PX), int(0.38 * PX)), kicker, font=font(26, True), fill=GRAY)
    d.text((int(0.6 * PX), int(0.72 * PX)), title, font=font(58, True), fill=NAVY)
    d.rectangle([int(0.62 * PX), int(1.45 * PX), int(1.72 * PX), int(1.51 * PX)], fill=(0x8C, 0x8C, 0x8C))


# ---- 山（4b と 8b で同じ山を使う） ----
BASE_Y, TOP_Y, CX = 980, 300, 690
CEIL = 560          # 丸投げで届いた高さ（模式）
RIDGE = (590, 520)  # 8b: 案内で着く尾根
MPOLY = [(70, BASE_Y), (180, 900), (260, 860), (330, 790), (400, 760), (450, 690), (520, 640), (575, 560), (610, 470),
         (650, 400), (CX, TOP_Y), (730, 380), (790, 430), (850, 520), (930, 600), (1000, 660), (1080, 760), (1160, 830),
         (1240, 900), (1330, BASE_Y)]
_mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(_mask).polygon(MPOLY, fill=255)
MASK = np.asarray(_mask) > 0


def mountain(d, rocks=False):
    d.polygon(MPOLY, fill=(0xDD, 0xDD, 0xD8), outline=(0x9A, 0x9A, 0x94))
    if rocks:
        for k in range(16):
            y = 430 + k * 8
            xs = [x for x in range(400, 1000, 3) if MASK[y, x]]
            if xs:
                a, b = xs[0] + 10, xs[-1] - 10
                for x in range(a + (k % 3) * 9, b, 34):
                    d.line([x, y, x + 14, y - 6], fill=(0xA8, 0xA8, 0xA2), width=2)
    d.line([CX, TOP_Y, CX, TOP_Y - 70], fill=INK, width=4)
    d.polygon([(CX, TOP_Y - 70), (CX + 58, TOP_Y - 55), (CX, TOP_Y - 40)], fill=RED)
    d.text((CX + 70, TOP_Y - 62), "山頂：リーマン予想", font=font(28, True), fill=NAVY)


def person(d, x, y, col, label, r=13, left=False):
    d.ellipse([x - r, y - 3 * r, x + r, y - r], fill=col, outline=INK, width=2)
    d.polygon([(x - r * 1.2, y + r * 0.6), (x + r * 1.2, y + r * 0.6), (x, y - r * 0.9)], fill=col, outline=INK)
    if left:
        d.text((x - r * 1.6, y - 2 * r), label, font=font(22, True), fill=col, anchor="ra")
    else:
        d.text((x + r * 1.6, y - 2 * r), label, font=font(22, True), fill=col)


# 4b の手先の道筋（あらかじめ決めておく）
_rng = np.random.default_rng(42)
AGENTS = []
for a in range(60):
    pts = []
    x, y = float(_rng.uniform(250, 1150)), float(BASE_Y - 8)
    top = CEIL + float(_rng.uniform(4, 210)) if a % 6 else CEIL + float(_rng.uniform(2, 14))
    for s in range(12):
        y = max(top, y - float(_rng.uniform(15, 70)))
        x += float(_rng.normal(0, 38))
        for _ in range(40):
            if MASK[int(y), int(np.clip(x, 0, W - 1))]:
                break
            x += (CX - x) * 0.15
        pts.append((x, y))
    AGENTS.append({"pts": pts, "delay": float(_rng.uniform(0, 0.35))})
NIDEA = sum(len(a["pts"]) for a in AGENTS[:])  # 720 点の中から 650 点を数える


def scene_4b(t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "第 1 幕を絵にすると", "丸投げの探索：たくさんの手先が、片端から試す")
    mountain(d)
    a0, a1 = lt("4b", 1) - 0.3, lt("4b", 2) + ltd("4b", 2) * 0.55
    u = min(max((t - a0) / (a1 - a0), 0), 1)
    shown = 0
    for ag in AGENTS:
        v = min(max((u - ag["delay"]) / (1 - ag["delay"]) if u > ag["delay"] else 0, 0), 1)
        n = int(v * len(ag["pts"]))
        prev = None
        for j in range(n):
            p = ag["pts"][j]
            if prev:
                d.line([prev, p], fill=(0x9F, 0xB4, 0xC8), width=2)
            d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(0x6D, 0x8E, 0xAE))
            prev = p
            shown += 1
        if 0 < n:
            p = ag["pts"][n - 1]
            d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=BLUE, outline=INK)
    ideas = min(650, int(round(shown * 650 / NIDEA)))
    # 天井（どこからも上へ行けない高さ）
    k2 = lt("4b", 2)
    if t > k2 + ltd("4b", 2) * 0.45:
        a = ease((t - k2 - ltd("4b", 2) * 0.45) / 0.5)
        c = tuple(int(BG[j] * (1 - a) + RED[j] * a) for j in range(3))
        for x in range(240, 1160, 26):
            if MASK[CEIL, x]:
                d.line([x, CEIL, x + 14, CEIL], fill=c, width=4)
        d.text((900, CEIL - 20), "ここから上へ行く道が\n見つからない", font=font(26, True), fill=c)
    # 右の欄
    px = 1420
    d.text((px, 330), "試したアイデア", font=font(26), fill=GRAY)
    d.text((px, 365), f"{ideas}", font=font(72, True), fill=NAVY)
    d.text((px + 10 + d.textlength(f"{ideas}", font=font(72, True)), 405), "/ 650", font=font(30), fill=GRAY)
    d.text((px, 480), "動いた手先", font=font(26), fill=GRAY)
    d.text((px, 515), "約 60 体", font=font(44, True), fill=NAVY)
    # 人間：励ましだけ
    person(d, 150, 1040, DGRAY, "")
    msgs = ["続けて", "自分を信じて"]
    if t > a0:
        m = msgs[int((t - a0) / 2.2) % 2]
        ph = ((t - a0) % 2.2) / 2.2
        if ph < 0.75:
            d.rounded_rectangle([190, 930, 190 + 30 + d.textlength(m, font=font(28, True)), 985], radius=14, fill=WHITE, outline=INK, width=2)
            d.text((205, 942), m, font=font(28, True), fill=NAVY)
    d.text((95, 1050), "人間の入力は、ほぼ励ましだけ", font=font(20), fill=GRAY)
    d.text((px, 1000), "模式図。山の高さは数学の距離の目安で、実際の量ではない。", font=font(18), fill=GRAY, anchor="ls")
    return np.asarray(im).copy()


# 8b の道筋
ROUTE_A = [(300, BASE_Y - 10), (360, 900), (330, 830), (420, 780), (470, 720), (520, 660), (560, 600), RIDGE]
ROUTE_C = [RIDGE, (640, 470), (610, 430), (660, 400), (650, 360), (CX - 6, TOP_Y + 6)]


def along(route, u):
    seglen = [math.dist(route[i], route[i + 1]) for i in range(len(route) - 1)]
    L = sum(seglen) * min(max(u, 0), 1)
    pts = [route[0]]
    for i, s in enumerate(seglen):
        if L <= s:
            a = L / s if s else 0
            p = (route[i][0] + (route[i + 1][0] - route[i][0]) * a, route[i][1] + (route[i + 1][1] - route[i][1]) * a)
            return pts + [p], p
        L -= s
        pts.append(route[i + 1])
    return pts, route[-1]


def dashed(d, pts, col, w=5, on=16, off=10):
    acc = 0.0
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.dist(pts[i], pts[i + 1])
        s = 0.0
        while s < L:
            ph = (acc + s) % (on + off)
            e = min(L, s + (on - ph if ph < on else on + off - ph))
            if ph < on:
                d.line([x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L, x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L], fill=col, width=w)
            s = e
        acc += L


def scene_8b(t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "第 2 幕を絵にすると", "二人三脚：地図を読む人と、岩場を登る Claude")
    mountain(d, rocks=True)
    d.text((780, 455), "専門の外の技術の岩場", font=font(22), fill=GRAY)
    k1, k2 = lt("8b", 1), lt("8b", 2)
    d1, d2 = ltd("8b", 1), ltd("8b", 2)
    ua = (t - k1 + 0.2) / (d1 * 0.85)
    pa, posa = along(ROUTE_A, ua)
    dashed(d, pa, DGRAY)
    if ua >= 1:
        d.ellipse([RIDGE[0] - 9, RIDGE[1] - 9, RIDGE[0] + 9, RIDGE[1] + 9], fill=WHITE, outline=INK, width=3)
        d.text((RIDGE[0] - 30, RIDGE[1] + 6), "本番の状況（尾根）", font=font(22, True), fill=DGRAY, anchor="ra")
    uc = (t - k2 - 0.2) / (d2 * 0.62)
    # Claude は最初、アルポゲのすぐ後ろを歩き、尾根から先で一気に登る
    if uc <= 0:
        _, posc = along(ROUTE_A, ua - 0.12)
        posa_now = posa
    else:
        pc, posc = along(ROUTE_C, uc)
        d.line(pc, fill=BLUE, width=6, joint="curve")
        _, posa_now = along(ROUTE_C, uc * 0.45)
    person(d, posa_now[0], posa_now[1] - 4, DGRAY, "アルポゲ", left=True)
    person(d, posc[0] + (0 if uc > 0 else -4), posc[1] - 4, BLUE, "Claude")
    if uc >= 1:
        d.text((CX + 345, TOP_Y - 62), "（11/16 到達）", font=font(28, True), fill=BLUE)
    px = 1360
    d.text((px, 360), "① 地図を読み、尾根へ導く", font=font(28, True), fill=DGRAY if t >= k1 else LIGHT)
    d.text((px + 34, 400), "問題の見方・類推・判断", font=font(22), fill=GRAY if t >= k1 else LIGHT)
    d.text((px, 470), "② 岩場を一気に登る", font=font(28, True), fill=BLUE if t >= k2 else LIGHT)
    d.text((px + 34, 510), "専門外の技術・着想の提案", font=font(22), fill=GRAY if t >= k2 else LIGHT)
    d.text((px, 580), "③ ゴール手前で追い越す", font=font(28, True), fill=BLUE if uc >= 0.6 else LIGHT)
    d.text((px, 1000), "模式図。道筋は説明のための絵。", font=font(18), fill=GRAY, anchor="ls")
    return np.asarray(im).copy()


# ---- 場面 10b: 長さ X の列を √X 段に折りたたむ ----
PHASES = [(100, 10), (400, 20), (1600, 40)]


def scene_10b(t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "数の感覚", r"長さ $X$ の列を折りたたむと、段の数は $\sqrt{X}$")
    k1, k2 = lt("10b", 1), lt("10b", 2)
    d2 = ltd("10b", 2)
    starts = [k1 + 0.3, k2 + d2 * 0.22, k2 + d2 * 0.42]
    ph = max([i for i, s in enumerate(starts) if t >= s - 0.6] or [0])
    X, s = PHASES[ph]
    t0 = starts[ph]
    u = ease((t - t0) / 2.2)
    if t < starts[0] - 0.6:
        u = 0
    lx0, lx1, ly = 110, 1810, 300
    sq, sx, sy = 600, 160, 400
    cell = sq / s
    dot = max(2.0, cell * 0.72)
    arr = np.asarray(im).copy()
    rowc = [np.array(BLUE), np.array((0x8F, 0xB0, 0xD0))]
    i = np.arange(X)
    xl, yl = lx0 + (lx1 - lx0) * (i + 0.5) / X, np.full(X, ly, float)
    xg, yg = sx + (i % s + 0.5) * cell, sy + (i // s + 0.5) * cell
    xs, ys = xl + (xg - xl) * u, yl + (yg - yl) * u
    hl = max(1.0, min(dot, (lx1 - lx0) / X * 0.8))
    half = (hl * (1 - u) + dot * u) / 2
    hv = (10 * (1 - u) + dot * u) / 2
    for j in range(X):
        c = rowc[(j // s) % 2]
        x0, x1 = int(xs[j] - half), int(xs[j] + half + 1)
        y0, y1 = int(ys[j] - hv), int(ys[j] + hv + 1)
        arr[y0:y1, max(x0, 0):x1] = c
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    if u < 0.5:
        d.text((lx0, ly - 46), "長さ $X = " + f"{X:,}".replace(",", "{,}") + "$ の列", font=font(28, True), fill=NAVY)
    if u >= 0.98:
        for r in range(s):
            if s <= 20 or r % 5 == 4:
                d.text((sx - 16, sy + (r + 0.5) * cell), f"{r + 1}", font=font(18 if s > 10 else 22), fill=GRAY, anchor="rm")
        d.text((sx + sq / 2, sy + sq + 18), f"${s}\\times {s}$ に折りたたむ → {s}段", font=font(30, True), fill=NAVY, anchor="ma")
    # 右の表
    px, py = 1000, 430
    d.text((px, py), "長さ $X$", font=font(26), fill=GRAY)
    d.text((px + 330, py), r"段の数 $\sqrt{X}$", font=font(26), fill=GRAY)
    d.line([px, py + 44, px + 600, py + 44], fill=LIGHT, width=2)
    for r, (x, n) in enumerate(PHASES):
        if t >= starts[r] + 2.2 or (r == ph and u >= 0.98):
            y = py + 70 + r * 80
            d.text((px, y), f"{x:,}", font=font(52, True), fill=NAVY)
            d.text((px + 330, y), f"{n} 段", font=font(52, True), fill=BLUE)
    if t >= starts[2] + 2.6:
        d.text((px, py + 330), "長さが 16 倍でも、段は 4 倍で済む", font=font(32, True), fill=RED)
    d.text((px, 1000), "数の大きさの感覚だけを示す模式図。実際の証明の構成ではない。", font=font(18), fill=GRAY, anchor="ls")
    return np.asarray(im).copy()


def frame_of(key, t):
    if key == "4b":
        return scene_4b(t)
    if key == "8b":
        return scene_8b(t)
    if key == "10b":
        return scene_10b(t)
    if key == "4":
        return page4(t)
    if key == "5":
        return page5(t)
    if key == "9":
        return page9(t)
    return apply_covers(page(key), key, t)


def frame(t):
    cur = next(s for s in seg if s["t0"] <= t < s["t1"]) if t < TOTAL else seg[-1]
    f = frame_of(cur["key"], t)
    k = seg.index(cur)
    if k > 0 and t < cur["t0"] + XF:
        g = frame_of(seg[k - 1]["key"], t)
        a = ease((t - cur["t0"]) / XF)
        f = (g.astype(np.float32) * (1 - a) + f.astype(np.float32) * a).astype(np.uint8)
    return f


def main():
    t_from, t_to = 0.0, TOTAL
    if "--still" in args:
        i = args.index("--still")
        for tt, path in zip(args[i + 1::2], args[i + 2::2]):
            Image.fromarray(frame(float(tt))).save(path)
        return
    if "--times" in args:
        for s_ in seg:
            print(s_["key"], round(s_["t0"], 2), round(s_["t1"], 2))
        return
    if "--from" in args:
        t_from = float(args[args.index("--from") + 1])
    if "--to" in args:
        t_to = float(args[args.index("--to") + 1])
    master = os.path.join(work, "voice", "master.wav")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           *([] if t_from <= PRE else ["-ss", str(t_from - PRE)]), "-i", master,
           "-map", "0:v", "-map", "1:a", *(["-af", f"adelay={int((PRE - t_from) * 1000)}:all=1,apad"] if t_from <= PRE else ["-af", "apad"]),
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", str(t_to - t_from), "-movflags", "+faststart", out]
    MG = int(args[args.index("--margin") + 1]) if "--margin" in args else 0   # 左に余白を空けて縮めたスライドを右に置く（マスコットのワイプ用）
    if MG:
        sw_ = W - MG; sh_ = round(H * sw_ / W); oy_ = (H - sh_) // 2
        canvas = np.full((H, W, 3), 246, np.uint8)
        cmd[cmd.index("-crf") + 1] = "14"
        print(f"margin {MG}: slide {sw_}x{sh_} at ({MG},{oy_})", flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int((t_to - t_from) * FPS)
    for i in range(nf):
        t = t_from + i / FPS
        f_ = frame(t)
        if MG:
            canvas[oy_:oy_ + sh_, MG:] = np.asarray(Image.fromarray(f_).resize((sw_, sh_), Image.LANCZOS))
            f_ = canvas
        p.stdin.write(f_.tobytes())
        if i % (FPS * 30) == 0:
            print(f"{t:.0f}/{TOTAL:.0f} 秒", flush=True)
    p.stdin.close()
    p.wait()
    print("total", round(TOTAL, 2), "frames", nf)


main()
