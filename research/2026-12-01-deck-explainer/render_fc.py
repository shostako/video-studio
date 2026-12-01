"""四色定理の解説動画を組む。資料の各ページ（PNG）を読み上げの時刻に合わせて並べ、
地図を塗る場面（2b）としらみつぶしの場面（4b）を描き、ページの一部を読み上げに合わせて現す。
使い方: render_fc.py <作業フォルダ> <ページのPNGの置き場> <出力.mp4> [--from 秒 --to 秒] [--still 秒 出力.png]"""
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
from fcmap import Map, PAL, INK

W, H, FPS = 1920, 1080, 30
PX = W / 13.333  # 1 インチの画素
BG = (0xF6, 0xF6, 0xF6)
NAVY, GRAY, LIGHT, WHITE, PALE = (0x33, 0x33, 0x33), (0x6B, 0x72, 0x80), (0xC8, 0xC8, 0xC8), (255, 255, 255), (0xEA, 0xEA, 0xEA)
RED = (0xC0, 0x39, 0x2B)
FR = os.path.expanduser("~/.local/share/fonts/BIZ-UDGothicR.ttc")
FB = os.path.expanduser("~/.local/share/fonts/BIZ-UDGothicB.ttc")
font = lambda sz, b=False: ImageFont.truetype(FB if b else FR, sz, index=1)

work, pages, out = sys.argv[1], sys.argv[2], sys.argv[3]
args = sys.argv[4:]
cfg = json.load(open(os.path.join(work, "config.json")))
tim = json.load(open(os.path.join(work, "voice", "timing.json")))
slides = json.load(open(os.path.join(work, "slides.json")))
lines = tim["lines"]
PRE = 1.2          # 声の前に表紙だけを見せる秒
TAIL_12 = 1.8      # 最後の台詞のあと、まとめを残す秒
END_13 = 5.0       # 出典を見せる秒
XF = 0.45          # ページの切り替えの溶け合わせの秒

ls = lambda i: lines[i]["start"] + PRE      # 行 i（0 始まり）の開始（動画の時刻）
le = lambda i: lines[i]["start"] + lines[i]["dur"] + PRE

# ページ（場面）の並びと、各場面の開始時刻
order = []
for i, s in enumerate(slides):
    s = str(s)
    if not order or order[-1][0] != s:
        order.append([s, i])
seg = []
for k, (s, i0) in enumerate(order):
    t0 = 0.0 if k == 0 else ls(i0) - 0.5
    seg.append({"key": s, "t0": t0, "l0": i0})
for k in range(len(seg) - 1):
    seg[k]["t1"] = seg[k + 1]["t0"]
seg[-1]["t1"] = le(len(lines) - 1) + TAIL_12
seg.append({"key": "13", "t0": seg[-1]["t1"], "t1": seg[-1]["t1"] + END_13, "l0": None})
TOTAL = seg[-1]["t1"]


def first_line(key):
    return next(i for i, s in enumerate(slides) if str(s) == key)


def line_of(key, k):
    """場面 key の k 番目（0 始まり）の行の番号"""
    return first_line(key) + k


page_img = {}
def page(n):
    if n not in page_img:
        im = Image.open(os.path.join(pages, f"s-{int(n):02d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        page_img[n] = np.asarray(im).copy()
    return page_img[n]


def R(x, y, w, h):
    return (int(x * PX) - 6, int(y * PX) - 6, int((x + w) * PX) + 10, int((y + h) * PX) + 10)


# ページの一部を読み上げに合わせて現す: (ページ, 範囲(インチ), 現す行(場面の中の番号))
COVERS = {
    "3": [(R(6.75, 1.85, 5.95, 3.42), 2), (R(0.6, 5.5, 12.1, 1.22), 4)],
    "4": [(R(0.6, 2.75, 3.92, 2.62), 3), (R(4.7, 2.75, 3.92, 2.62), 4), (R(8.8, 2.75, 3.92, 2.62), 5), (R(0.6, 5.6, 12.1, 1.1), 6)],
    "6": [(R(0.6, 5.45, 12.1, 1.27), 5)],
    "7": [(R(0.6, 1.85, 12.1, 1.77), 1), (R(0.6, 3.9, 12.12, 2.82), 4)],
    "9": [((1340, 325, 1828, 791, "cells"), 2), (R(0.6, 5.75, 12.1, 0.97), 4)],   # 表の 4 列目は罫の内側だけ（見出しの帯・縦罫・外枠は残す。ページの絵で測った値）
    "11": [(R(0.6, 1.85, 5.97, 2.27), 1), (R(6.75, 1.85, 5.97, 2.27), 2), (R(0.6, 4.3, 5.97, 2.27), 3), (R(6.75, 4.3, 5.97, 2.27), 4)],
}
ROWS8 = None  # 年表の行の範囲（ページの絵から測る）


def table_rows(img, x, y0, y1):
    """表の黒い横罫（見出しの下と各行の下）の位置を拾う。最後の行の下は、表の外の地の色に変わる所"""
    col = img[y0:y1, x].astype(int).sum(1)
    ys, last = [], -10
    for d in np.where(col == 0)[0]:
        if d - last > 3:
            ys.append(y0 + d)
        last = d
    tail = ys[-1] + 4
    while tail < y1 and img[tail, x].sum() > 700 and tuple(img[tail, x]) != tuple(BG):
        tail += 1
    ys.append(tail)
    return ys


_blank = {}
def blank_cells(key, box):
    """表の列の中身だけを消した絵: 行ごとに明るい側の色（セルの地。字は暗いので外れる）で塗る。横罫の行は全部が暗いのでそのまま残る"""
    k = (key, box)
    if k not in _blank:
        x0, y0, x1, y1 = box[:4]
        reg = page(key)[y0:y1, x0:x1].astype(np.float32)
        row = np.percentile(reg, 90, axis=1)          # (高さ, 3)
        _blank[k] = np.repeat(row[:, None, :], x1 - x0, axis=1)
    return _blank[k]


def ease(u):
    u = min(max(u, 0), 1)
    return u * u * (3 - 2 * u)


def apply_covers(img, key, t):
    cov = COVERS.get(key, [])
    out = img
    if key == "8":
        global ROWS8
        if ROWS8 is None:
            ys = table_rows(page("8"), int(0.65 * PX), int(1.7 * PX), H - 4)
            ROWS8 = ys
        # 行の境目: ys[0]=見出しの上, ys[1]=見出しの下, 以降は各行の下
        reveal = {2: 1, 3: 3, 4: 4, 5: 7}  # 表の行（1913=0..）を現す場面の中の行番号
        rows = list(zip(ROWS8[:-1], ROWS8[1:]))
        cov = []
        for r, k in reveal.items():
            if r < len(rows):
                a, b = rows[r]
                cov.append(((int(0.6 * PX) - 4, a + 2, int(12.7 * PX) + 6, b + 3), k))
    for box, k in cov:
        x0, y0, x1, y1 = box[:4]
        tr = ls(line_of(key, k)) - 0.15
        a = 1 - ease((t - tr) / 0.35)
        if a <= 0:
            continue
        if out is img:
            out = img.copy()
        reg = out[y0:y1, x0:x1].astype(np.float32)
        if len(box) > 4 and box[4] == "cells":
            tgt = blank_cells(key, box)
        else:
            tgt = np.array(BG, np.float32)
        out[y0:y1, x0:x1] = (reg * (1 - a) + tgt * a).astype(np.uint8)
    return out


# ---- 場面 2b: 地図を 4 色で塗る ----
MW, MH = 1180, 664
M = Map(MW // 2, MH // 2, 30, seed=18)
STEPS = M.solve("left")


def header(d, kicker, title):
    d.rectangle([0, 0, int(0.18 * PX), H], fill=NAVY)
    d.text((int(0.6 * PX), int(0.35 * PX)), kicker, font=font(20, True), fill=GRAY)
    d.text((int(0.6 * PX), int(0.62 * PX)), title, font=font(43, True), fill=NAVY)
    d.rectangle([int(0.62 * PX), int(1.45 * PX), int(1.72 * PX), int(1.51 * PX)], fill=(0x8C, 0x8C, 0x8C))


def scene_2b(t):
    key = "2b"
    a0, a1 = ls(line_of(key, 1)) - 0.3, le(line_of(key, 3)) - 1.2
    n = len(STEPS)
    u = (t - a0) / max(a1 - a0, 1)
    # はじめはゆっくり、だんだん速く（ペペペペ）
    k = int(n * min(max(u, 0), 1) ** 1.35) if t >= a0 else 0
    cl = [-1] * M.n
    back = 0
    last = None
    for v, c in STEPS[:k]:
        cl[v] = c if c >= 0 else -1
        if c < 0:
            back += 1
        last = (v, c)
    flash = None
    if last and last[1] < 0:
        flash = (last[0], (0xF5, 0xB7, 0xB1))
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "やってみる", "プログラムに 4 色で塗らせてみる")
    mx, my = int(0.6 * PX), int(1.95 * PX)
    mp = M.render(cl, scale=2, highlight=last[0] if last else None, flash=flash)
    im.paste(mp, (mx, my))
    d.rectangle([mx - 3, my - 3, mx + MW + 2, my + MH + 2], outline=INK, width=3)
    # 右の欄
    px = mx + MW + 60
    d.text((px, my), "塗った手順", font=font(24), fill=GRAY)
    d.text((px, my + 34), f"{k}", font=font(72, True), fill=NAVY)
    d.text((px, my + 140), "行き詰まって戻った回数", font=font(24), fill=GRAY)
    d.text((px, my + 174), f"{back}", font=font(72, True), fill=RED if back else NAVY)
    for i, c in enumerate(PAL):
        d.rectangle([px + i * 70, my + 300, px + i * 70 + 54, my + 354], fill=c, outline=INK, width=2)
    d.text((px, my + 372), "使える色は 4 つだけ", font=font(24), fill=GRAY)
    if last and last[1] < 0:
        d.text((px, my + 430), "↩ 戻って別の色へ", font=font(32, True), fill=RED)
    done = k >= n
    if done:
        d.text((px, my + 430), "✓ 4 色で塗り分け完了", font=font(32, True), fill=(0x3F, 0x9A, 0x6B))
    d.text((mx, my + MH + 18), "区画は、点で接するだけなら隣り合うに数えない。どんな地図でも、塗り方は必ず見つかる。", font=font(22), fill=GRAY)
    return np.asarray(im).copy()


# ---- 場面 4b: しらみつぶし ----
COLS, ROWS_ = 57, 26  # 1,482
rng = np.random.default_rng(7)
TILE = 22
GAPX = 3
tiles = []
for j in range(24):
    tm = Map(TILE, TILE, int(rng.integers(5, 9)), seed=100 + j)
    tg = tm.own
    shade = rng.uniform(0.55, 0.9, tm.n)
    tiles.append((tg, tm.edge, shade))


def scene_4b(t):
    key = "4b"
    a0 = ls(first_line(key)) - 0.2
    a1 = le(first_line(key)) + 0.8
    N = COLS * ROWS_
    u = min(max((t - a0) / (a1 - a0), 0), 1)
    k = int(N * (u ** 1.6))
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "1976 年の証明", "1,482 個の形を、計算機がしらみつぶしに確かめる")
    gx, gy = int(0.6 * PX), int(2.0 * PX)
    arr = np.asarray(im).copy()
    for idx in range(N):
        r, c = divmod(idx, COLS)
        x, y = gx + c * (TILE + GAPX), gy + r * (TILE + GAPX)
        tg, te, sh = tiles[(idx * 7 + r) % len(tiles)]
        if idx < k:
            base = np.array([0x3F, 0x9A, 0x6B], np.float32) * (0.75 + 0.35 * sh[tg])[..., None]
        else:
            base = np.array([0xB8, 0xB8, 0xB8], np.float32) * (0.8 + 0.25 * sh[tg])[..., None]
        tile = np.clip(base, 0, 255).astype(np.uint8)
        tile[te] = (0x55, 0x55, 0x55)
        arr[y:y + TILE, x:x + TILE] = tile
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    by = gy + ROWS_ * (TILE + GAPX) + 18
    d.text((gx, by), f"確認済み {min(k, 1482):,} / 1,482", font=font(40, True), fill=NAVY)
    d.text((gx + 620, by + 12), "1976 年当時は、3 台の計算機で合計約 1,200 時間。図は模式図。", font=font(24), fill=GRAY)
    return np.asarray(im).copy()


def frame_of(key, t):
    if key == "2b":
        return scene_2b(t)
    if key == "4b":
        return scene_4b(t)
    return apply_covers(page(key), key, t)


def frame(t):
    cur = next(s for s in seg if s["t0"] <= t < s["t1"]) if t < TOTAL else seg[-1]
    f = frame_of(cur["key"], t)
    k = seg.index(cur)
    if k > 0 and t < cur["t0"] + XF:
        prev = seg[k - 1]
        g = frame_of(prev["key"], t)
        a = ease((t - cur["t0"]) / XF)
        f = (g.astype(np.float32) * (1 - a) + f.astype(np.float32) * a).astype(np.uint8)
    return f


def main():
    t_from, t_to = 0.0, TOTAL
    if "--still" in args:
        i = args.index("--still")
        Image.fromarray(frame(float(args[i + 1]))).save(args[i + 2])
        return
    if "--from" in args:
        t_from = float(args[args.index("--from") + 1])
    if "--to" in args:
        t_to = float(args[args.index("--to") + 1])
    master = os.path.join(work, "voice", "master.wav")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           *([] if t_from <= PRE else ["-ss", str(t_from - PRE)]), "-i", master,
           "-map", "0:v", "-map", "1:a", *(["-af", f"adelay={int((PRE - t_from) * 1000)}:all=1,apad"] if t_from <= PRE else ["-af", "apad"]), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", str(t_to - t_from), "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int((t_to - t_from) * FPS)
    cache = {}
    for i in range(nf):
        t = t_from + i / FPS
        p.stdin.write(frame(t).tobytes())
        if i % (FPS * 30) == 0:
            print(f"{t:.0f}/{TOTAL:.0f} 秒", flush=True)
    p.stdin.close()
    p.wait()
    print("total", round(TOTAL, 2), "frames", nf)


main()
