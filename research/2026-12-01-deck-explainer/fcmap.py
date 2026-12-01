"""架空の地図（重みつきボロノイ）を作り、4 色で塗る。塗る過程（試し・戻り）も記録する。"""
import numpy as np
from PIL import Image

PAL = [(0xE2, 0x57, 0x2E), (0x2D, 0x7F, 0xAE), (0xF1, 0xBF, 0x35), (0x3F, 0x9A, 0x6B)]
INK = (0x1B, 0x1E, 0x24)
BLANK = (0xF2, 0xF1, 0xEE)


class Map:
    def __init__(self, w, h, n, seed=20261130):
        rng = np.random.default_rng(seed)
        self.w, self.h, self.n = w, h, n
        pts = np.c_[rng.uniform(0, w, n), rng.uniform(0, h, n), rng.uniform(0.7, 1.3, n)]
        yy, xx = np.mgrid[0:h, 0:w]
        d = ((xx[None] - pts[:, 0, None, None]) ** 2 + (yy[None] - pts[:, 1, None, None]) ** 2) * pts[:, 2, None, None]
        self.own = d.argmin(0)
        o = self.own
        self.edge = np.zeros((h, w), bool)
        self.edge[:, :-1] |= o[:, :-1] != o[:, 1:]
        self.edge[:-1, :] |= o[:-1, :] != o[1:, :]
        self.edge[:, 1:] |= o[:, :-1] != o[:, 1:]
        self.edge[1:, :] |= o[:-1, :] != o[1:, :]
        self.edge[[0, -1], :] = True
        self.edge[:, [0, -1]] = True
        adj = [set() for _ in range(n)]
        a, b = o[:, :-1].ravel(), o[:, 1:].ravel()
        m = a != b
        for p, q in zip(a[m], b[m]):
            adj[p].add(q); adj[q].add(p)
        a, b = o[:-1, :].ravel(), o[1:, :].ravel()
        m = a != b
        for p, q in zip(a[m], b[m]):
            adj[p].add(q); adj[q].add(p)
        self.adj = adj
        self.center = [(float(xx[o == i].mean()), float(yy[o == i].mean())) for i in range(n)]

    def solve(self, order="left"):
        """4 色で塗る。手順の記録 [(区画, 色 or -1 で戻り, 試した色の候補)] を返す。"""
        n = self.n
        if order == "left":
            od = sorted(range(n), key=lambda i: (self.center[i][0] + 0.35 * self.center[i][1]))
        else:
            od = sorted(range(n), key=lambda i: -len(self.adj[i]))
        cl = [-1] * n
        steps = []

        def go(k):
            if k == n:
                return True
            v = od[k]
            for c in range(4):
                if all(cl[u] != c for u in self.adj[v]):
                    cl[v] = c
                    steps.append((v, c))
                    if go(k + 1):
                        return True
                    cl[v] = -1
                    steps.append((v, -1))
            return False

        go(0)
        self.colors = cl
        return steps

    def render(self, cl, scale=1, highlight=None, flash=None):
        """cl: 区画ごとの色（-1 は未塗り）。highlight: 枠を太く見せる区画。flash: (区画, rgb) を上塗り。"""
        lut = np.array([PAL[c] if c >= 0 else BLANK for c in cl], np.uint8)
        img = lut[self.own]
        if flash is not None:
            v, rgb = flash
            img[self.own == v] = rgb
        img[self.edge] = INK
        if highlight is not None:
            m = self.own == highlight
            ring = m & ~np.pad(m, 3, mode="edge")[3:-3, 3:-3] | (m & self.edge)
            img[ring] = INK
        im = Image.fromarray(img)
        if scale != 1:
            im = im.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return im
