"""見本の場面の書き方（build.py の資料用）。書き方の全体は references/scenes.md。
台詞（slides.json）は ["1", "2", "2", "2", "3", "3", "4"] を想定: 2 ページ目の箇条書きを行ごとに現し、
3 ページ目の表の右の列を、罫を残して 2 行目で現す。"""
from dvlib import *

PRE, TAIL, END, XF = 1.2, 1.8, 4.0, 0.45
LAST_PAGE = None              # 台詞のあとに出典などを残すなら、その場面の名前

# 覆い: 場面の名前 → [(矩形, 現す行（場面の中で 1 から）[, ずらす秒, かける秒])]
# R(x, y, 幅, 高さ) は資料のインチ。測った画素で書くなら (x0, y0, x1, y1)。
COVERS = {
    "2": [(R(0.6, 2.55, 12.1, 0.55), 2), (R(0.6, 3.25, 12.1, 0.55), 3)],
    "3": [((1242, 384, 1826, 703, "cells"), 2)],      # 罫を残す覆い（罫の内側を測って書く）
}


def counter(img, t, S):
    """POST の見本: 3 ページ目の右下に、場面の経過秒を描く（ImageDraw の文字も $...$ で数式が書ける）"""
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.text((1840, 1000), f"$t={max(t - S.ls(1), 0):.1f}$ 秒", font=font(28), fill=(0x6B, 0x72, 0x80), anchor="rs")
    return np.asarray(im).copy()


POST = {"3": counter}
