"""「AI は知の世界をどこまで変えるのか」の動き（deck-explainer の deckvid.py が読む）。図解を作り直した版。
どの場面も、図の枠に動く図を重ね、下の一言を場面の最後の行で現す。"""
from dvlib import *
import figs2

PRE, TAIL, END, XF = 1.2, 1.8, 6.0, 0.45
LAST_PAGE = "17"
FX, FY = 86, 252
ONE = (80, 934, 1760, 1062)                 # 下の一言（2 行まで。右下のページ番号は外す）
_cache = {}


def _q(fn, key):
    """1 秒に 15 コマで描き、間のコマは同じ絵を使う"""
    def g(t, S):
        k = (key, round(t * 15))
        if k not in _cache:
            if len(_cache) > 48:
                _cache.clear()
            _cache[k] = fn(round(t * 15) / 15, S)
        return _cache[k]
    return g


OVERLAYS = {k: (FX, FY, _q(fn, k)) for k, fn in figs2.FIGS.items()}
COVERS = {k: [(ONE, -1, 0.3, 0.4)] for k in figs2.FIGS}
