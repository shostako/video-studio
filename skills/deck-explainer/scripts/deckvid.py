"""資料のページの絵を、読み上げの時刻に合わせて並べ、1 本の解説動画（mp4、声入り）にする。
動き（覆いを外して現す・図を重ねて動かす・専用の場面）は scenes.py に書く（書き方は references/scenes.md）。

入れるもの:
  <作業フォルダ>/voice/timing.json と master.wav   声（video-mascot の vm voice で作る）
  <作業フォルダ>/slides.json                         行ごとの場面の名前（台詞の 1 行に 1 つ。同じ名前が続く所が 1 場面）
  <ページの置き場>/s-01.png …                        pages.py で作ったページの絵。pages.json（ページごとの場面の名前）は任意
  scenes.py                                          動き。何も書かなければ、ページを順に溶かして替えるだけ

使い方: deckvid.py <作業フォルダ> <ページの置き場> <scenes.py> <出力.mp4> [オプション]
  --from 秒 --to 秒        その範囲だけ書き出す（確かめ用）
  --still 秒 出力.png ...  その時刻の 1 コマを絵にする（何組でも）
  --times                  場面ごとの開始と終わりの時刻を出す
  --check-covers           覆いの縁がページの線や帯を切っていないかを調べる（疑いがあれば終了コード 3）
  --check-words            scenes.py が S.word(行, "語") で合わせる語が、聞き取り（voice/master.words.json）に見つかるかを調べる
                           （見つからない語があれば終了コード 3。全場面の各行の終わりのコマを 1 回ずつ描く）
  --margin N               左に N px の余白を空け、縮めたページを右に置く（マスコットのワイプ用。496 で vm layout と合う）
  --crf N                  画質（既定 20、--margin のときは 14）
  --draft                  声の確認（config の voice.review）と事実の確認（review.py）が済んでいなくても書き出す
                           （下書き。完成には使わない）
完成の書き出しは、声の確認が済むまで終了コード 7、事実の確認（review.py codex → status が 0）が済むまで終了コード 8 で止まる。"""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import dvlib  # noqa: E402
from dvlib import CTX, W, H, Scene, ease, page  # noqa: E402


def load_scenes(path):
    d = os.path.dirname(os.path.abspath(path))
    if d not in sys.path:
        sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location("scenes", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Video:
    def __init__(self, work, pages_dir, scenes_path):
        self.work = work
        tim = json.load(open(os.path.join(work, "voice", "timing.json"), encoding="utf-8"))
        CTX.lines = tim["lines"]
        CTX.slides = [str(s) for s in json.load(open(os.path.join(work, "slides.json"), encoding="utf-8"))]
        if len(CTX.slides) != len(CTX.lines):
            raise SystemExit(f"slides.json の数（{len(CTX.slides)}）と台詞の行の数（{len(CTX.lines)}）が違う")
        pj = os.path.join(pages_dir, "pages.json")
        CTX.pages = [str(s) for s in json.load(open(pj, encoding="utf-8"))] if os.path.exists(pj) else None
        CTX.pages_dir = pages_dir
        CTX.work = work
        CTX.PRE = 1.2
        sc = load_scenes(scenes_path) if scenes_path and scenes_path != "-" else None
        g = lambda name, dv: getattr(sc, name, dv) if sc else dv
        CTX.PRE = self.PRE = float(g("PRE", 1.2))      # 声の前に表紙を見せる秒
        self.TAIL = float(g("TAIL", 1.8))               # 最後の台詞のあと、その場面を残す秒
        self.END = float(g("END", 5.0))                 # LAST_PAGE（出典など）を見せる秒
        self.XF = float(g("XF", 0.45))                  # 場面の替わりの溶け合わせの秒
        self.FPS = int(g("FPS", 30))
        self.LAST_PAGE = g("LAST_PAGE", None)
        self.COVERS, self.OVERLAYS = g("COVERS", {}), g("OVERLAYS", {})
        self.SCENES, self.POST = g("SCENES", {}), g("POST", {})
        dvlib.BG = tuple(g("BG", dvlib.BG))
        self._segments()
        self._scene, self._covers = {}, {}

    def _segments(self):
        order = []
        for i, s in enumerate(CTX.slides):
            if not order or order[-1][0] != s:
                order.append((s, i))
        seg = [{"key": s, "i0": i0, "t0": 0.0 if k == 0 else dvlib.ls(i0) - 0.5} for k, (s, i0) in enumerate(order)]
        for k in range(len(seg) - 1):
            seg[k]["t1"] = seg[k + 1]["t0"]
        seg[-1]["t1"] = dvlib.le(len(CTX.lines) - 1) + self.TAIL
        if self.LAST_PAGE is not None:
            seg.append({"key": str(self.LAST_PAGE), "i0": None, "t0": seg[-1]["t1"], "t1": seg[-1]["t1"] + self.END})
        self.seg, self.TOTAL = seg, seg[-1]["t1"]

    def scene(self, seg):
        """その区間（同じ名前が続く行のまとまり）の場面。台詞の無い区間（LAST_PAGE）は None"""
        k = (seg["key"], seg.get("i0"))
        if k not in self._scene:
            self._scene[k] = Scene(seg["key"], seg["i0"]) if seg.get("i0") is not None else None
        return self._scene[k]

    def covers(self, seg):
        """[(box, 行, ずらす秒, かける秒)]。COVERS の値が関数なら、区間ごとに 1 回だけ呼ぶ"""
        k = (seg["key"], seg.get("i0"))
        if k not in self._covers:
            v = self.COVERS.get(seg["key"], [])
            if callable(v):
                v = v(self.scene(seg))
            out = []
            for c in v:
                box, ln, *rest = c
                out.append((box, ln, rest[0] if rest else -0.15, rest[1] if len(rest) > 1 else 0.35))
            self._covers[k] = out
        return self._covers[k]

    def frame_of(self, seg, t):
        key = seg["key"]
        S = self.scene(seg)
        if key in self.SCENES:
            img = np.array(self.SCENES[key](t, S), np.uint8)[..., :3].copy()
        else:
            img = page(key).copy()
        if key in self.OVERLAYS:
            x, y, fn = self.OVERLAYS[key]
            f = np.asarray(fn(t, S))
            h, w = f.shape[:2]
            if f.shape[2] == 4:
                a = f[..., 3:4].astype(np.float32) / 255
                img[y:y + h, x:x + w] = (img[y:y + h, x:x + w] * (1 - a) + f[..., :3] * a).astype(np.uint8)
            else:
                img[y:y + h, x:x + w] = f
        if S is not None:
            for box, ln, off, dur in self.covers(seg):
                a = 1 - ease((t - (S.ls(ln) + off)) / dur)
                if a > 0:
                    tgt = dvlib.blank_cells(key, box) if len(box) > 4 and box[4] == "cells" else None
                    dvlib.cover(img, box, a, tgt)
        if key in self.POST:
            img = self.POST[key](img, t, S)
        return img

    def frame(self, t):
        seg = self.seg
        cur = next((s for s in seg if s["t0"] <= t < s["t1"]), seg[-1])
        f = self.frame_of(cur, t)
        k = seg.index(cur)
        if k > 0 and t < cur["t0"] + self.XF:
            g = self.frame_of(seg[k - 1], t)
            a = ease((t - cur["t0"]) / self.XF)
            f = (g.astype(np.float32) * (1 - a) + f.astype(np.float32) * a).astype(np.uint8)
        return f

    def check_words(self):
        """全場面の各行の終わりのコマを描いて、S.word が引いた語のうち聞き取りに無い物を並べる"""
        del dvlib.MISSING[:]
        for seg in self.seg:
            S = self.scene(seg)
            if S is None:
                continue
            for k in range(1, S.n + 1):
                self.frame_of(seg, S.le(k) - 0.05)
        for key, k, word, i in dvlib.MISSING:
            got = dvlib.heard(i)
            print(f"{key:>4} 行{k:>3}（全体の {i + 1} 行目）「{word}」が聞き取りに無い。聞き取り: {got or '（この行は聞き取りに無い）'}")
        print(f"check-words: 見つからない語 {len(dvlib.MISSING)} 件" + ("（聞き取りの表記に合わせて語を選び直す）" if dvlib.MISSING else ""))
        return 3 if dvlib.MISSING else 0

    def check_covers(self):
        bad, seen = 0, set()
        for seg in self.seg:
            key = seg["key"]
            if key in self.SCENES or seg.get("i0") is None:
                continue
            for box, ln, *_ in self.covers(seg):
                if (key, tuple(box)) in seen:
                    continue
                seen.add((key, tuple(box)))
                if len(box) > 4:
                    print(f"{key:>4} 行{ln:>3} {tuple(box[:4])}  罫を残す覆い（目で見る）")
                    continue
                p = dvlib.edge_problems(page(key), box)
                bad += bool(p)
                print(f"{key:>4} 行{ln:>3} {tuple(box[:4])}  " + ("OK" if not p else "疑い: " + "、".join(p)))
        print(f"check-covers: 疑い {bad} 件" + ("（--still でその場面の現す前のコマを見る）" if bad else ""))
        return 3 if bad else 0


def _gate(work, draft):
    """声の確認（video-mascot の voice.review）が済むまで止める。--draft なら止めずに知らせる"""
    vm = os.path.join(HERE, "..", "..", "video-mascot", "scripts")
    if not os.path.exists(os.path.join(vm, "voice_gate.py")):
        return
    sys.path.insert(0, vm)
    import voice_gate
    p = os.path.join(work, "config.json")
    cfg = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    why = voice_gate.problem(work, cfg)
    if why and draft:
        print(f"下書き（声の確認が済んでいない）: {why}", file=sys.stderr)
    elif why:
        print(f"ERROR: {why}（下書きなら --draft）", file=sys.stderr)
        sys.exit(7)


def _gate_review(work, draft, pages_dir):
    """事実の確認（review.py。第三者の Codex に通した記録）が済むまで止める。台本や資料を直すと、直した所がまた未確認になる。
    書き出しに使うページの絵が、確かめた資料から作った物かも見る"""
    import review
    why = review.problem(work, pages_dir)
    if why and draft:
        print(f"下書き（{why}）", file=sys.stderr)
    elif why:
        print(f"ERROR: {why}（一覧は review.py status。下書きなら --draft）", file=sys.stderr)
        sys.exit(8)


def main(argv):
    if len(argv) < 4 or argv[0].startswith("-"):
        sys.exit(__doc__)
    work, pages_dir, scenes, out = argv[:4]
    args = argv[4:]
    V = Video(work, pages_dir, scenes)
    if "--times" in args:
        for s in V.seg:
            print(f"{s['key']:>5} {s['t0']:8.2f} {s['t1']:8.2f}")
        print(f"total {V.TOTAL:.2f}")
        return 0
    if "--check-covers" in args:
        return V.check_covers()
    if "--check-words" in args:
        return V.check_words()
    if "--still" in args:
        i = args.index("--still")
        for tt, path in zip(args[i + 1::2], args[i + 2::2]):
            Image.fromarray(V.frame(float(tt))).save(path)
        return 0
    t_from = float(args[args.index("--from") + 1]) if "--from" in args else 0.0
    t_to = float(args[args.index("--to") + 1]) if "--to" in args else V.TOTAL
    _gate(work, "--draft" in args or "--from" in args)
    _gate_review(work, "--draft" in args or "--from" in args, pages_dir)
    master = os.path.join(work, "voice", "master.wav")
    mg = int(args[args.index("--margin") + 1]) if "--margin" in args else 0
    crf = args[args.index("--crf") + 1] if "--crf" in args else ("14" if mg else "20")
    pre = V.PRE
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(V.FPS), "-i", "-",
           *([] if t_from <= pre else ["-ss", str(t_from - pre)]), "-i", master, "-map", "0:v", "-map", "1:a",
           *(["-af", f"adelay={int((pre - t_from) * 1000)}:all=1,apad"] if t_from <= pre else ["-af", "apad"]),
           "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{t_to - t_from:.3f}", "-movflags", "+faststart", out]
    if mg:
        sw = W - mg
        sh = round(H * sw / W)
        oy = (H - sh) // 2
        canvas = np.full((H, W, 3), dvlib.BG, np.uint8)
        print(f"margin {mg}: ページ {sw}x{sh} を ({mg},{oy}) に置く", flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(round((t_to - t_from) * V.FPS))
    for i in range(nf):
        t = t_from + i / V.FPS
        f = V.frame(t)
        if mg:
            canvas[oy:oy + sh, mg:] = np.asarray(Image.fromarray(f).resize((sw, sh), Image.LANCZOS))
            f = canvas
        p.stdin.write(f.tobytes())
        if i % (V.FPS * 30) == 0:
            print(f"{t:.0f}/{V.TOTAL:.0f} 秒", flush=True)
    p.stdin.close()
    rc = p.wait()
    print(f"total {V.TOTAL:.2f} 秒、{nf} コマ → {out}", flush=True)
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except dvlib.StaleWords as x:
        print(f"ERROR: {x}", file=sys.stderr)
        sys.exit(3)
