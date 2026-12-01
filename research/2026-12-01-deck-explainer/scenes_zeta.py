"""「ゼータ関数の歩み」を deck-explainer の deckvid.py で組む場面の書き方（render_zeta.py を移したもの）。
図の枠に zfig の動く図を重ね、下の一言は場面の最後の行で現す。まとめ（12）の箇条書きは行ごとに現す。
使い方: deckvid.py <作業フォルダ> <ページの置き場（pages.json つき）> scenes_zeta.py <出力.mp4>"""
from dvlib import *
import zfig

PRE, TAIL, END, XF = 1.2, 1.8, 6.0, 0.45
LAST_PAGE = "13"
FX, FY = 86, 252                              # 資料の図の枠（zeta2.py の FIGBOX と同じ）
ONE = (80, 942, 1832, 1007)                   # 下の一言

OVERLAYS = {k: (FX, FY, fn) for k, fn in zfig.FIGS.items()}
COVERS = {k: [(ONE, -1, 0.3, 0.4)] for k in zfig.FIGS}


def _bullets(S):
    """まとめの箇条書きの行のまとまりを、ページの絵から測る。2 つ目から、場面の 2 行目以降で 1 つずつ現す"""
    a = page("12")[260:940, 80:1840].astype(int).sum(2)
    rows = np.nonzero((a < 500).any(1))[0] + 260
    groups, start, last = [], rows[0], rows[0]
    for y in rows[1:]:
        if y - last > 28:
            groups.append((start, last))
            start = y
        last = y
    groups.append((start, last))
    return [((80, y0 - 6, 1840, y1 + 8), min(k + 1, S.n), -0.1, 0.4) for k, (y0, y1) in enumerate(groups) if k]


COVERS["12"] = _bullets
