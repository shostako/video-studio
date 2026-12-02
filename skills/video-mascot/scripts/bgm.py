"""動画のナレーションの後ろに BGM を重ねる（vm bgm）。映像は作り直さない（そのまま写して、音だけ作り直す）。

  重ねる:     vm bgm <動画.mp4> <曲> --out <出力.mp4> [--level -20] [--fade-in 1.5] [--fade-out 4] [--skip 秒]
                                                      [--duck dB] [--no-carve] [--credit "曲名 / 作者 / 出どころ / 利用の決まり"]
  聞き比べ:   vm bgm <動画.mp4> --compare <曲1> [<曲2> ...] --out <聞き比べ.mp3> [--from 秒] [--len 20] [--levels -24,-20,-16]

  --level N    BGM の大きさ。ナレーションの大きさ（LUFS）より N だけ低くする（既定 -20。-24 は控えめ、-16 ははっきり聞こえる）
  --fade-in 秒 / --fade-out 秒   始まりと終わりの出入り（既定 1.5 と 4）
  --skip 秒    曲の頭を飛ばす（前奏が長い曲）
  --duck dB    声が出ている間だけ BGM をさらに下げる（既定 0＝下げない。ずっと話す解説では、下げない方が音が揺れない）
  --no-carve   声の帯（1.5 kHz のあたり）を BGM から 3 dB 削る処理をやめる（既定は削る。言葉が聞き取りやすくなる）
  --credit     曲の出どころと利用の決まりを、<出力>.bgm.json に残す（公開するときの表示に使う）

曲が動画より短ければ、つなぎ目を重ねて（3 秒）くり返す。ナレーションの大きさは変えない。
聞き比べは、ナレーションの同じ所（--from から --len 秒）に、曲 × 大きさを重ねて順に並べた mp3 と、並びの一覧（.md）を作る。
大きさは測って出すが、聞こえ方は耳で決める（道具は音を聞けない）。"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile

XF = 3.0          # くり返しのつなぎ目を重ねる秒数
CARVE = "equalizer=f=1500:t=o:w=2:g=-3"      # 声の帯を BGM から少し削る
LIMIT = 0.84      # 重ねたあとの頭打ち（約 -1.5 dBFS）


def die(msg, code=2):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    try:
        return float(r.stdout.strip())
    except ValueError:
        die(f"長さを読めない: {path}\n{r.stderr[-300:]}")


def has_audio(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", path])
    return bool(r.stdout.strip())


def loudness(path, ss=None, t=None, filt=None):
    """(大きさ LUFS, 最大 dBTP)。ffmpeg の loudnorm で測る。無音なら (-inf, -inf)"""
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    if t is not None:
        cmd += ["-t", f"{t:.3f}"]
    cmd += ["-i", path, "-vn", "-af", (filt + "," if filt else "") + "loudnorm=print_format=json", "-f", "null", "-"]
    r = run(cmd)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        die(f"大きさを測れない: {path}\n{r.stderr[-400:]}")
    j = json.loads(m.group(0))
    f = lambda v: float("-inf") if str(v).strip() in ("-inf", "inf") else float(v)
    return f(j["input_i"]), f(j["input_tp"])


def music_gain(narr_i, music_i, level):
    """曲に掛ける音量（dB）。ナレーションより level だけ低い大きさにする"""
    return narr_i + level - music_i


def loop_plan(music_dur, need, xf=XF):
    """(くり返す数, つなぎ目の秒)。つなぎ目を xf 秒重ねながら、need 秒を埋める。曲が短すぎるときは、つなぎ目を曲の 1/4 にする"""
    if music_dur <= 0:
        die("曲の長さが 0")
    if music_dur >= need:
        return 1, 0.0
    xf = min(xf, music_dur / 4)
    return max(2, math.ceil((need - xf) / (music_dur - xf))), xf


def music_graph(n, xf, need, gain_db, fade_in, fade_out, carve=True, skip=0.0, first=1, out="bgm"):
    """曲の入力 first..first+n-1（同じ曲を n 回渡す）から、need 秒の BGM [out] を作るフィルタの列"""
    f, last = [], None
    for k in range(n):
        trim = f"atrim=start={skip:.3f},asetpts=PTS-STARTPTS," if skip > 0 else ""
        f.append(f"[{first + k}:a]{trim}aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[m{k}]")
        if last is None:
            last = f"m{k}"
        else:
            # つなぎ目は等パワー（qsin）で重ねる。直線（tri）だと、つなぎ目の音量が約 2 dB 落ちる（曲の終わりと頭は別の音なので）
            f.append(f"[{last}][m{k}]acrossfade=d={xf:.3f}:c1=qsin:c2=qsin[x{k}]")
            last = f"x{k}"
    fo = max(need - fade_out, 0)
    tail = [f"atrim=0:{need:.3f}", "asetpts=PTS-STARTPTS", f"volume={gain_db:.2f}dB"] + ([CARVE] if carve else [])
    tail += [f"afade=t=in:st=0:d={fade_in:.2f}"] if fade_in > 0 else []
    tail += [f"afade=t=out:st={fo:.3f}:d={min(fade_out, need):.2f}"] if fade_out > 0 else []
    f.append(f"[{last}]" + ",".join(tail) + f"[{out}]")
    return f


def to_stereo(ch):
    """ナレーションを左右 2 つの音にするフィルタ。モノラルは左右に同じ音、5.1 などは決まった混ぜ方で左右にまとめる
    （先頭の 2 つだけを取ると、真ん中の声が落ちる）。大きさを測るときも、重ねるときも、これを通す"""
    return "pan=stereo|c0=c0|c1=c0" if ch < 2 else "aformat=channel_layouts=stereo"


def mix_graph(duck=0.0, narr="0:a", bgm="bgm", out="a", ch=1):
    """ナレーション（大きさは変えない。モノラルなら左右に同じ音）と BGM を重ねる。
    長さは BGM（動画の長さに切ってある）で決める。ナレーションの音が動画より先に終わる動画（vm layout --full など）でも、
    終わりの絵の間 BGM が流れて消えていくように、ナレーションの後ろを無音で伸ばす"""
    f = [f"[{narr}]aresample=48000,aformat=sample_fmts=fltp,{to_stereo(ch)},apad[na]"]
    if duck > 0:
        ratio = max(2, round(10 ** (duck / 20) * 2))
        f += ["[na]asplit=2[na1][key]", f"[{bgm}][key]sidechaincompress=threshold=0.03:ratio={ratio}:attack=30:release=600[bd]",
              f"[na1][bd]amix=inputs=2:normalize=0:duration=shortest,alimiter=limit={LIMIT}:level=false[{out}]"]
    else:
        f.append(f"[na][{bgm}]amix=inputs=2:normalize=0:duration=shortest,alimiter=limit={LIMIT}:level=false[{out}]")
    return f


def channels(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", path])
    try:
        return int(r.stdout.strip().split(",")[0])
    except ValueError:
        return 1


def _graph(video, n, xf, need, gain, a, skip, ss=None):
    f = music_graph(n, xf, need, gain, a.fade_in, a.fade_out, not a.no_carve, skip)
    return ";".join(f + mix_graph(a.duck, ch=channels(video)))


def narration_loudness(video):
    """ナレーションの大きさ。重ねたあとの形（モノラルなら左右に同じ音を出した形）で測る。
    モノラルのまま測ると、左右に出したあとより約 3 低く出て、BGM がその分だけ小さくなる"""
    return loudness(video, filt=to_stereo(channels(video)))


def music_loudness(music, skip, total):
    """(曲の大きさ, 曲の使える長さ)。動画の全体（total 秒）で使う範囲を測る。
    聞き比べと本番で同じ測り方にする（測る範囲が違うと、同じ --level でも曲に掛かる音量が変わり、聞き比べで選んだ釣り合いが本番で変わる）"""
    md = duration(music) - skip
    if md <= 1:
        die(f"曲が短すぎる（--skip のあと {md:.1f} 秒）: {music}")
    mus_i, _ = loudness(music, ss=skip or None, t=min(md, total))
    if mus_i == float("-inf"):
        die(f"曲が無音: {music}")
    return mus_i, md


def measure(video, music, a, need):
    narr_i, narr_tp = narration_loudness(video)
    if narr_i == float("-inf"):
        die("動画の音が無音で、BGM の大きさを決められない")
    mus_i, md = music_loudness(music, a.skip, need)
    n, xf = loop_plan(md, need)
    return narr_i, narr_tp, mus_i, n, xf


def cmd_mix(a):
    video, music, out = a.video, a.music[0], a.out
    for p in (video, music):
        if not os.path.exists(p):
            die(f"ファイルが無い: {p}")
    if not has_audio(video):
        die(f"動画に音が無い: {video}")
    if os.path.abspath(out) == os.path.abspath(video):
        die("出力は、元の動画と別の名前にする（元を残す）")
    need = duration(video)
    narr_i, narr_tp, mus_i, n, xf = measure(video, music, a, need)
    gain = music_gain(narr_i, mus_i, a.level)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", video] + sum((["-i", music] for _ in range(n)), [])
    cmd += ["-filter_complex", _graph(video, n, xf, need, gain, a, a.skip), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{need:.3f}", "-movflags", "+faststart", out]
    r = run(cmd)
    if r.returncode:
        die("重ねの書き出しに失敗\n" + r.stderr[-600:], 6)
    mix_i, mix_tp = loudness(out)
    info = {"video": os.path.basename(video), "music": os.path.basename(music), "music_sha1": hashlib.sha1(open(music, "rb").read()).hexdigest(),
            "level": a.level, "gain_db": round(gain, 2), "narration_lufs": narr_i, "music_lufs": mus_i, "bgm_lufs": round(narr_i + a.level, 1),
            "mix_lufs": mix_i, "mix_true_peak": mix_tp, "loops": n, "crossfade": xf, "skip": a.skip, "duck": a.duck, "carve": not a.no_carve,
            "fade_in": a.fade_in, "fade_out": a.fade_out, "credit": a.credit, "at": datetime.datetime.now().isoformat(timespec="seconds")}
    json.dump(info, open(os.path.splitext(out)[0] + ".bgm.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ナレーション {narr_i:.1f} LUFS（そのまま）、BGM {narr_i + a.level:.1f} LUFS（ナレーションより {-a.level:g} 低い。元の曲は {mus_i:.1f}、音量 {gain:+.1f} dB）")
    print(f"くり返し {n} 回" + (f"（つなぎ目 {xf:.1f} 秒）" if n > 1 else "") + f"、重ねたあと {mix_i:.1f} LUFS、最大 {mix_tp:.1f} dBTP")
    if not a.credit:
        print("注: --credit が無い。公開するなら、曲の出どころと利用の決まりを残す")
    print(out)
    return 0


def cmd_compare(a):
    video, out = a.video, a.out
    if not out.lower().endswith(".mp3"):
        die("聞き比べの出力は .mp3 にする")
    levels = [float(x) for x in a.levels.split(",") if x.strip()]
    total = duration(video)
    ss = min(max(a.start, 0), max(total - a.len, 0))
    ln = min(a.len, total - ss)
    rows, parts = [], []
    with tempfile.TemporaryDirectory() as tmp:
        gap = os.path.join(tmp, "gap.wav")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.8", gap])
        narr_i, _ = narration_loudness(video)
        k = 0
        for music in a.compare:
            if not os.path.exists(music):
                die(f"ファイルが無い: {music}")
            mus_i, md = music_loudness(music, a.skip, total)      # 本番と同じ測り方（動画の全体で使う範囲）
            n, xf = loop_plan(md, ln)
            for lv in levels:
                k += 1
                gain = music_gain(narr_i, mus_i, lv)
                seg = os.path.join(tmp, f"seg{k:02d}.wav")
                g = music_graph(n, xf, ln, gain, 0.5, 0.8, not a.no_carve, a.skip)
                g += mix_graph(a.duck, ch=channels(video))
                cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{ln:.3f}", "-i", video] + sum((["-i", music] for _ in range(n)), [])
                r = run(cmd + ["-filter_complex", ";".join(g), "-map", "[a]", "-ar", "48000", "-ac", "2", seg])
                if r.returncode:
                    die("聞き比べの切り出しに失敗\n" + r.stderr[-500:], 6)
                parts += [seg, gap]
                rows.append((k, os.path.basename(music), lv, narr_i + lv))
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
        r = run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "libmp3lame", "-b:a", "160k", out])
        if r.returncode:
            die("聞き比べの書き出しに失敗\n" + r.stderr[-500:], 6)
    md = [f"# BGM の聞き比べ（{os.path.basename(video)} の {ss:.0f} 秒から {ln:.0f} 秒）", "",
          f"ナレーションは {narr_i:.1f} LUFS。同じ所に、曲と大きさを替えて重ねた物を、0.8 秒あけて順に並べてある。番号で選ぶ。", "",
          "| 番号 | 始まり | 曲 | 大きさ（ナレーションより） | BGM の大きさ |", "|---|---|---|---|---|"]
    for k, name, lv, bl in rows:
        md.append(f"| {k} | {(k - 1) * (ln + 0.8):.0f} 秒 | {name} | {lv:g} | {bl:.1f} LUFS |")
    open(os.path.splitext(out)[0] + ".md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    for k, name, lv, bl in rows:
        print(f"{k:>2}. {(k - 1) * (ln + 0.8):5.0f} 秒  {name}  {lv:g}（{bl:.1f} LUFS）")
    print(f"{out}（一覧 {os.path.splitext(out)[0]}.md、{len(rows)} 通り × {ln:.0f} 秒）")
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    ap = argparse.ArgumentParser(prog="vm bgm", add_help=False)
    ap.add_argument("video")
    ap.add_argument("music", nargs="*")
    ap.add_argument("--compare", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--level", type=float, default=-20.0)
    ap.add_argument("--levels", default="-24,-20,-16")
    ap.add_argument("--fade-in", type=float, default=1.5)
    ap.add_argument("--fade-out", type=float, default=4.0)
    ap.add_argument("--skip", type=float, default=0.0)
    ap.add_argument("--duck", type=float, default=0.0)
    ap.add_argument("--no-carve", action="store_true")
    ap.add_argument("--credit")
    ap.add_argument("--from", dest="start", type=float, default=60.0)
    ap.add_argument("--len", type=float, default=20.0)
    a = ap.parse_args(argv)
    if a.level > 0 or any(float(x) > 0 for x in a.levels.split(",") if x.strip()):
        die("--level は 0 以下（ナレーションより低くする分を、負の数で書く）")
    if a.compare:
        if a.music:
            die("--compare のときは、曲を --compare のあとに並べる")
        return cmd_compare(a)
    if len(a.music) != 1:
        die("曲を 1 つ渡す（聞き比べは --compare）")
    return cmd_mix(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
