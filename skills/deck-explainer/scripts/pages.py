"""資料（pptx）を、動画に使うページの絵にする。
  1. decklint で文字を検査する（E があれば止める。--no-lint で飛ばせるが、飛ばさない）
  2. LibreOffice の和欧文の自動の隙間を切って PDF にする（noautospace）
  3. 各ページを 1920×1080 の PNG にする（s-01.png, s-02.png …。ページが 9 枚以下でも 2 桁）
  4. 一覧の絵 grid.png（3 列、縮小）を作る。目で全ページを見るとき用
  5. ページのタイトルだけを順に出す（review.py titles と同じ）。タイトルだけ読んで話が通るかを見る
使い方: pages.py <資料.pptx> <出力フォルダ> [--width 1920] [--no-lint]"""
import glob
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import decklint  # noqa: E402
import noautospace  # noqa: E402
import review  # noqa: E402


def make_grid(pngs, out, cols=3, w=640):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in pngs]
    h = round(ims[0].size[1] * w / ims[0].size[0])
    g = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)), "white")
    for i, im in enumerate(ims):
        g.paste(im.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
    g.save(out)


def main(argv):
    if len(argv) < 2 or argv[0].startswith("-"):
        sys.exit(__doc__)
    src, outdir = argv[0], argv[1]
    width = int(argv[argv.index("--width") + 1]) if "--width" in argv else 1920
    if "--no-lint" not in argv:
        res = decklint.lint(src)
        for r in res:
            print(f"{r['level']} p{r['page']:>2}  {r['rule']}:  …{r['at']}…")
        if any(r["level"] == "E" for r in res):
            print("pages: decklint に E があるので止めた（資料を直してからもう一度）", file=sys.stderr)
            return 3
    if not shutil.which("pdftoppm"):
        print("pages: pdftoppm（poppler-utils）が無い。setup.sh を見る", file=sys.stderr)
        return 1
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(os.path.join(outdir, "s-*.png")):
        os.remove(f)
    pdf = os.path.join(outdir, "deck.pdf")
    n = noautospace.to_pdf(src, pdf)
    print(f"autospace を切った所: {n}")
    height = round(width * 9 / 16)
    subprocess.run(["pdftoppm", "-png", "-scale-to-x", str(width), "-scale-to-y", str(height), pdf,
                    os.path.join(outdir, "s")], check=True)
    pngs = sorted(glob.glob(os.path.join(outdir, "s-*.png")), key=lambda p: int(p.rsplit("-", 1)[1][:-4]))
    for i, p in enumerate(pngs, 1):                  # pdftoppm はページの数で桁をそろえる（9 枚以下だと s-1.png）
        q = os.path.join(outdir, f"s-{i:02d}.png")
        if p != q:
            os.replace(p, q)
    pngs = [os.path.join(outdir, f"s-{i:02d}.png") for i in range(1, len(pngs) + 1)]
    make_grid(pngs, os.path.join(outdir, "grid.png"))
    # どの資料から作った絵かを残す（review.py が、資料より古い絵を確かめに出さないように見る）
    with open(os.path.join(outdir, "pages.stamp.json"), "w", encoding="utf-8") as f:
        json.dump({"deck": os.path.abspath(src), "pages": [review.page_hash(p) for p in review.read_deck(src)],
                   "png": [review.file_hash(p) for p in pngs]}, f)
    print(f"pages: {len(pngs)} 枚 → {outdir}（一覧 grid.png）")
    review.cmd_titles(type("A", (), {"deck": src}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
