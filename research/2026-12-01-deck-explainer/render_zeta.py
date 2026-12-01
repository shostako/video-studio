"""「ゼータ関数の歩み」の解説動画を組む。
資料のページ（PNG）を読み上げの時刻に合わせて並べ、図の枠に zfig の動く図を重ね、下の一言は場面の最後の行で現す。
使い方: render_zeta.py <作業フォルダ> <ページのPNGの置き場> <pages.json> <出力.mp4> [--from 秒 --to 秒] [--still 秒 出力.png ...] [--times]"""
import json, os, sys, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zfig

W, H, FPS = 1920, 1080, 30
BG = (0xF6, 0xF6, 0xF6)
FX, FY = 86, 252
ONE_COVER = (80, 942, 1832, 1007)
PRE, TAIL, END, XF = 1.2, 1.8, 6.0, 0.45

work, pages_dir, pages_json, out = sys.argv[1:5]
args = sys.argv[5:]
tim = json.load(open(os.path.join(work, "voice", "timing.json")))
slides = [str(s) for s in json.load(open(os.path.join(work, "slides.json")))]
lines = tim["lines"]
PAGES = json.load(open(pages_json))
LAST_PAGE = "13"

ls = lambda i: lines[i]["start"] + PRE
le = lambda i: lines[i]["start"] + lines[i]["dur"] + PRE


def first_line(key):
    return slides.index(key)


def n_lines(key):
    return slides.count(key)


class Scene:
    def __init__(self, key):
        self.i0 = first_line(key)
        self.n = n_lines(key)

    def ls(self, k):
        return ls(self.i0 + min(k, self.n) - 1) if k <= self.n else le(self.i0 + self.n - 1) + 99

    def le(self, k):
        return le(self.i0 + min(k, self.n) - 1)


order = []
for i, s in enumerate(slides):
    if not order or order[-1][0] != s:
        order.append([s, i])
seg = []
for k, (s, i0) in enumerate(order):
    seg.append({"key": s, "t0": 0.0 if k == 0 else ls(i0) - 0.5})
for k in range(len(seg) - 1):
    seg[k]["t1"] = seg[k + 1]["t0"]
seg[-1]["t1"] = le(len(lines) - 1) + TAIL
seg.append({"key": LAST_PAGE, "t0": seg[-1]["t1"], "t1": seg[-1]["t1"] + END})
TOTAL = seg[-1]["t1"]

_page = {}


def page(key):
    if key not in _page:
        n = PAGES.index(key) + 1
        im = Image.open(os.path.join(pages_dir, f"s-{n:02d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        _page[key] = np.asarray(im).copy()
    return _page[key]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def cover(img, box, a):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    reg = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (reg * (1 - a) + np.array(BG, np.float32) * a).astype(np.uint8)


_bul = None


def bullets12():
    """まとめのページの箇条書きの行のまとまり（上下の y）を、ページの絵から測る"""
    global _bul
    if _bul is None:
        a = page("12")[260:940, 80:1840].astype(int).sum(2)
        rows = np.nonzero((a < 500).any(1))[0] + 260
        groups, start, last = [], rows[0], rows[0]
        for y in rows[1:]:
            if y - last > 28:
                groups.append((start, last))
                start = y
            last = y
        groups.append((start, last))
        _bul = groups
    return _bul


_scenes = {}


def frame_of(key, t):
    img = page(key).copy()
    if key in zfig.FIGS:
        S = _scenes.setdefault(key, Scene(key))
        f = np.asarray(zfig.FIGS[key](t, S))
        img[FY:FY + zfig.FH, FX:FX + zfig.FW] = f
        a = 1 - ease((t - (S.ls(S.n) + 0.3)) / 0.4)
        cover(img, ONE_COVER, a)
    elif key == "12":
        S = _scenes.setdefault(key, Scene(key))
        g = bullets12()
        for k, (y0, y1) in enumerate(g):
            if k == 0:
                continue
            a = 1 - ease((t - (S.ls(min(k + 1, S.n)) - 0.1)) / 0.4)
            cover(img, (80, y0 - 6, 1840, y1 + 8), a)
    return img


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
    if "--times" in args:
        for s_ in seg:
            print(s_["key"], round(s_["t0"], 2), round(s_["t1"], 2))
        print("bullets12", bullets12())
        return
    if "--still" in args:
        i = args.index("--still")
        for tt, path in zip(args[i + 1::2], args[i + 2::2]):
            Image.fromarray(frame(float(tt))).save(path)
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
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int((t_to - t_from) * FPS)
    for i in range(nf):
        t = t_from + i / FPS
        p.stdin.write(frame(t).tobytes())
        if i % (FPS * 30) == 0:
            print(f"{t:.0f}/{TOTAL:.0f} 秒", flush=True)
    p.stdin.close()
    rc = p.wait()
    print("total", round(TOTAL, 2), "frames", nf, "rc", rc)
    if rc:
        sys.exit(rc)


main()
