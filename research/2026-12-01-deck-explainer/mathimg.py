"""数式を LaTeX と同じ書き方で画像にする（matplotlib の mathtext、Computer Modern の字形）。
math_rgba(tex, px, color) は、字の高さ px 程度の透明背景の PIL 画像を返す。"""
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

plt.rcParams["mathtext.fontset"] = "cm"
_cache = {}


def math_rgba(tex, px, color=(0x22, 0x2B, 0x36)):
    k = (tex, px, color)
    if k in _cache:
        return _cache[k]
    dpi = 200
    fig = plt.figure(figsize=(0.01, 0.01), dpi=dpi)
    fig.text(0, 0, f"${tex}$", fontsize=px * 72 / dpi * 1.35, color=tuple(c / 255 for c in color))
    buf = io.BytesIO()
    fig.savefig(buf, dpi=dpi, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    im = Image.open(io.BytesIO(buf.getvalue())).convert("RGBA")
    _cache[k] = im
    return im


def paste_math(img, xy, tex, px, color=(0x22, 0x2B, 0x36), anchor="lm"):
    """img（PIL RGB）の xy に貼る。anchor: lm=左中央, rm=右中央, mm=中央, ls=左下。貼った幅を返す。"""
    m = math_rgba(tex, px, color)
    x, y = xy
    w, h = m.size
    if anchor[0] == "r":
        x -= w
    elif anchor[0] == "m":
        x -= w / 2
    if anchor[1] == "m":
        y -= h / 2
    elif anchor[1] == "s":
        y -= h
    img.paste(m, (int(round(x)), int(round(y))), m)
    return w
