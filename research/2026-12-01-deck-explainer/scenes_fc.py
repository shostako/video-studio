"""「四色定理と美しい証明」を deck-explainer の deckvid.py で組む場面の書き方（render_fc.py を移したもの）。
専用の場面 2b（地図を 4 色で塗る）と 4b（しらみつぶし）、表の 4 列目を罫を残して現す覆い（9）、
年表の行を読み上げに合わせて現す覆い（8、行の境目はページの絵から測る）。
使い方: deckvid.py <作業フォルダ> <ページの置き場> scenes_fc.py <出力.mp4>"""
from dvlib import *
from fcmap import Map, PAL, INK

PRE, TAIL, END, XF = 1.2, 1.8, 5.0, 0.45
LAST_PAGE = "13"
NAVY, GRAY, RED = (0x33, 0x33, 0x33), (0x6B, 0x72, 0x80), (0xC0, 0x39, 0x2B)

# (覆う矩形, 現す行（場面の中で 1 から）)
COVERS = {
    "3": [(R(6.75, 1.85, 5.95, 3.42), 3), (R(0.6, 5.5, 12.1, 1.22), 5)],
    "4": [(R(0.6, 2.75, 3.92, 2.62), 4), (R(4.7, 2.75, 3.92, 2.62), 5), (R(8.8, 2.75, 3.92, 2.62), 6), (R(0.6, 5.6, 12.1, 1.1), 7)],
    "6": [(R(0.6, 5.45, 12.1, 1.27), 6)],
    "7": [(R(0.6, 1.85, 12.1, 1.77), 2), (R(0.6, 3.9, 12.12, 2.82), 5)],
    "9": [((1340, 325, 1828, 791, "cells"), 3), (R(0.6, 5.75, 12.1, 0.97), 5)],   # 表の 4 列目は罫の内側だけ
    "11": [(R(0.6, 1.85, 5.97, 2.27), 2), (R(6.75, 1.85, 5.97, 2.27), 3), (R(0.6, 4.3, 5.97, 2.27), 4), (R(6.75, 4.3, 5.97, 2.27), 5)],
}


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



# ---- 場面 2b: 地図を 4 色で塗る ----
MW, MH = 1180, 664
M = Map(MW // 2, MH // 2, 30, seed=18)
STEPS = M.solve("left")


def header(d, kicker, title):
    d.rectangle([0, 0, int(0.18 * PX), H], fill=NAVY)
    d.text((int(0.6 * PX), int(0.35 * PX)), kicker, font=font(20, True), fill=GRAY)
    d.text((int(0.6 * PX), int(0.62 * PX)), title, font=font(43, True), fill=NAVY)
    d.rectangle([int(0.62 * PX), int(1.45 * PX), int(1.72 * PX), int(1.51 * PX)], fill=(0x8C, 0x8C, 0x8C))


def scene_2b(t, S):
    key = "2b"
    a0, a1 = S.ls(2) - 0.3, S.le(4) - 1.2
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


def scene_4b(t, S):
    key = "4b"
    a0 = S.ls(1) - 0.2
    a1 = S.le(1) + 0.8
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


def _rows8(S):
    """年表（8）の行を読み上げに合わせて現す。行の境目は、表の黒い横罫をページの絵から拾う"""
    ys = table_rows(page("8"), int(0.65 * PX), int(1.7 * PX), H - 4)
    rows = list(zip(ys[:-1], ys[1:]))
    reveal = {2: 2, 3: 4, 4: 5, 5: 8}            # 表の行 → 現す行（場面の中で 1 から）
    return [((int(0.6 * PX) - 4, a + 2, int(12.7 * PX) + 6, b + 3), k) for r, k in reveal.items() if r < len(rows)
            for a, b in [rows[r]]]


COVERS["8"] = _rows8
SCENES = {"2b": scene_2b, "4b": scene_4b}
