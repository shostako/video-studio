"""覆いの矩形の縁が、ページの絵の線や帯を途中で切っていないかを調べる。
縁のすぐ内側と外側の両方が暗い（字ではなく線・帯が続いている）画素が、縁に沿って 6 px 以上続けば疑う。"""
import sys, re, ast, numpy as np
from PIL import Image
src, pages = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
PX = 1920 / 13.333
def R(x, y, w, h): return (int(x * PX) - 6, int(y * PX) - 6, int((x + w) * PX) + 10, int((y + h) * PX) + 10)
m = re.search(r"COVERS = \{(.*?)\n\}", s, re.S)
covers = eval("{" + m.group(1) + "}", {"R": R})
for key, lst in covers.items():
    try: a = np.asarray(Image.open(f"{pages}/s-{int(key):02d}.png").convert("RGB").resize((1920, 1080))).astype(int).sum(2)
    except Exception as e: print(key, "skip", e); continue
    for box, k in lst:
        x0, y0, x1, y1 = box[:4]
        if len(box) > 4: continue   # 罫を残す覆いは対象外
        x0c, y0c, x1c, y1c = max(x0, 1), max(y0, 1), min(x1, 1919), min(y1, 1079)
        probs = []
        for name, inn, out in [("上", a[y0c, x0c:x1c], a[y0c - 1, x0c:x1c]), ("下", a[y1c - 1, x0c:x1c], a[y1c, x0c:x1c]),
                               ("左", a[y0c:y1c, x0c], a[y0c:y1c, x0c - 1]), ("右", a[y0c:y1c, x1c - 1], a[y0c:y1c, x1c])]:
            both = (inn < 500) & (out < 500)
            run = best = 0
            for v in both:
                run = run + 1 if v else 0; best = max(best, run)
            if best >= 6: probs.append(f"{name}の縁で {best}px 続く")
        print(key, k, box, "OK" if not probs else "疑い: " + "、".join(probs))
