"""pitchfix.py — 声の中の 1 語の高低（アクセント）を、あとから直す（vm pitchfix）。

  vm pitchfix diag  <声.wav> --say "<読ませた文>" --word <語> [--pat LH] [--next L]
  vm pitchfix fix   <入力.wav> <出力.wav> --say "<読ませた文>" --word <語> (--pat LH | --hz "220 315 300")
                    [--nth 何番目] [--mode set|scale] [--ratio 1.22]
  vm pitchfix batch <指定.json> [--out フォルダ] [--compare 聞き比べ.wav]

高低を指定できない音声合成（ElevenLabs など）が、語を違う型で読んだときに使う。読ませ方（言い回し・助詞・読点・仮名書き）を
変えても直らない語を、出てきた声のほうで直す。その語の拍だけ高さを書き替え、ほかは 1 標本も変えない（16 ビットの wav のとき）。

  --word  語。漢字でも仮名でもよい（読み手の見本 ojt で音素に直し、文の中の同じ音素の並びを探す）。助詞まで含めてよい（組の）。
  --pat   拍ごとの L / H（組の尾高は LH）。高さは、語の拍の今の高さの平均から決める（高低の比が --ratio より小さければ広げる）。
  --hz    拍ごとの高さを Hz で直に決める（--pat の代わり）。間のあとの語のように、語が丸ごと高い所に乗っているときに使う。
  --next  diag の判定で、語の次の拍に期待する高さ（L か H）。尾高の名詞＋助詞なら L、「の」なら H（下の「分かっていること」）。
  --at    拍の境目の時刻（秒）を直に渡す。語の拍の数 + 1 個（各拍の頭と、最後の拍の終わり）。diag は次の拍の終わりも足せる。
          音素の書き起こし（Irodori の venv のモデル）や pyopenjtalk-plus が無い所で使う。このときは --say と --word は要らない。
  --phones 書き起こし済みの音素（[[音素, 始め, 終わり], ...] の JSON）。無ければ書き起こす。

やり方
  1. 拍の時刻: 読ませた文を読み手の見本（ojt）でモーラに分け、声の音素の書き起こしと並べて、モーラの頭の時刻を取る（accent_check と同じ）。
  2. 高さ: Praat（parselmouth）の PSOLA で、語の拍の F0 を置き直す。
     set（既定）  拍ごとに高さを置き直す。拍の中の元の動きは弱める（ALPHA 乗、±6%）。語の終わりの拍のあとは、次の拍の頭 80 ms で元の高さへ戻す。
     scale        拍ごとに倍率を掛けるだけ。拍の中の動きはそのまま残る。
  3. 語の前 70 ms から後ろ 140 ms（scale は 80 ms）までの区間だけを、元の声に重ね戻す（つなぎ目は 12 ms）。

分かっていること（2026-12-14、ElevenLabs の声の「組（くみ、尾高）」8 か所を、ユーザーが聞いて確かめた）
  - 拍ごとの高さの平均が合っていても、拍の中で下がり始めていると、前の拍が高い型に聞こえる。scale では直らない行があった。
    確かめは平均でなく、拍の頭・中・終わりの高さと、山の場所で見る（diag）。
  - 「低い拍」は、語の中の相対でなく、声の地の高さに対して低くなければ低く聞こえない。間のあとの語が丸ごと高い所に乗っていると、
    語の中で低高にしても、前の文節の終わりから見て頭が高い。このときは --hz で、頭を前の声の高さの近くに置く。
  - 尾高の名詞に「の」が付くと、下がらずに平らに続く（組の質＝く↑みのしつ）。「の」で下がったままだと、み まで直しても高低に聞こえた。
    語に「の」まで含めて、の も高く置く（--word 組の --hz "220 315 300"）。
  - 声が無い・かすれていて高さが測れない拍は直せない。ただし「測れない」は、まず拍の区切りを疑う（語のあとに間がある行で、
    最後の拍を間のあとまで延ばして無音を測っていた事がある。今は声が途切れる所で切る）。
  声を加工するので、直した所は必ず聞いて確かめる（batch --compare が、元と直した後を並べた音を作る）。

指定（batch）の JSON
  {"out": "voice_fixed", "items": [
     {"in": "voice/l34.wav", "say": "これを、組の質という。", "word": "組の", "hz": [220, 315, 300]},
     {"in": "voice/l37.wav", "say": "…いちばん高い組は、…", "word": "組", "pat": "LH", "next": "L"}]}
  in と out は、指定の JSON のあるフォルダから見た場所。出力は out/<in のファイル名>。report.json に、直す前後の高さと判定を残す。
  同じ in に項目がいくつあってもよい（1 行の中の別の語）。直しは積み重ねて、入力ごとに 1 回書く。形・判定・聞き比べは、全部の直しが入った声で作る。
  聞き比べは、最初の項目と標本化周波数が同じ声だけを並べる（違う声は入れず、report.json に "compare": false と書く）。
"""
import argparse, json, math, os, sys, wave

import numpy as np

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "video-scene", "scripts"))

ALPHA = 0.25                      # set: 拍の中の元の動きを残す割合（べき）
CLIP = 0.06                       # set: 拍の中の動きの上限（置いた高さの ±6%）
PRE, POST, XF = 0.07, 0.14, 0.012  # 重ね戻す区間（語の前・後、秒）と、つなぎ目の長さ
OCTAVE = 12.0                     # 判定: 次の拍が語の終わりの拍からこの半音より離れていたら、測り損ねとして捨てる
GAP, HEADUP = 0.15, 3.0           # 判定: 語の前の間がこの秒より長いとき、語の頭が前の声よりこの半音を超えて高ければ知らせる
FLOOR, CEIL = 75.0, 600.0
MARGIN, PAUSE = 0.03, 0.15        # 拍の終わり: 声の無い拍で音素の終わりに足す余裕と、声が途切れてから次の拍までこの秒より空いていれば「間がある」とする


def st(hz): return 12.0 * math.log2(hz)


# ---- 声の読み書き ----
def read_wav(path):
    """→ (標本 float64、標本化周波数、16 ビットの元の標本（そうでなければ None）)。モノラルだけ。"""
    try:
        with wave.open(path) as w:
            ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            raw = w.readframes(n)
        if ch != 1: raise SystemExit(f"ERROR: モノラルの wav にしてから渡す（{ch} チャンネル）: {path}")
        if sw == 2:
            pcm = np.frombuffer(raw, "<i2").copy(); return pcm.astype(np.float64) / 32768.0, sr, pcm
    except wave.Error:
        pass
    import parselmouth
    snd = parselmouth.Sound(path)
    if snd.n_channels != 1: raise SystemExit(f"ERROR: モノラルの wav にしてから渡す: {path}")
    return snd.values[0].astype(np.float64), int(snd.sampling_frequency), None


def write_wav(path, y, sr, pcm=None, regions=()):
    """16 ビットで書く。元の標本（pcm）があれば、直した区間（regions）の外は元の標本をそのまま書く。"""
    out = np.clip(np.round(y * 32768.0), -32768, 32767).astype("<i2")
    if pcm is not None:
        keep = pcm.copy()
        for a, b in regions: keep[a:b] = out[a:b]
        out = keep
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(sr)); w.writeframes(out.tobytes())


def track(x, sr, floor=FLOOR, ceil=CEIL):
    """F0（時刻、Hz。声の無い所は 0）。"""
    import parselmouth
    p = parselmouth.Sound(np.asarray(x, dtype=np.float64), sampling_frequency=float(sr)).to_pitch_ac(time_step=0.005, pitch_floor=floor, pitch_ceiling=ceil)
    return p.xs(), p.selected_array["frequency"]


def _med(ts, f0, a, b, lo=0.15, hi=0.85):
    v = f0[(ts >= a + lo * (b - a)) & (ts < a + hi * (b - a)) & (f0 > 0)]
    return float(np.median(v)) if len(v) >= 2 else None


# ---- 語の拍の時刻 ----
def mora_ends(ra, heard):
    """モーラごとに、そのモーラの音素が声の中で終わる時刻（並べられなかったモーラは None）。"""
    import reading_check as R
    rt = R.norm([(p, mi) for mi, m in enumerate(ra["moras"]) for p in m["phs"]]); hh = R.norm([(p, j) for j, (p, _, _) in enumerate(heard)]); end = {}
    for i, j in R.align([p for p, _ in rt], [p for p, _ in hh]):
        if i is None or j is None or rt[i][0] != hh[j][0]: continue
        end[rt[i][1]] = max(end.get(rt[i][1], 0.0), float(heard[hh[j][1]][2]))
    return [end.get(k) for k in range(len(ra["moras"]))]


def locate(say, word, wav, heard=None):
    """読ませた文の中の語を探し、語ごとに拍の境目の時刻を返す。→ [[語の各拍の頭..., 最後の拍の終わり, （続いていれば）次の拍の終わり], ...]
    拍の終わりは、次の拍の頭。ただし語のあとに間（読点・句点・文末の無音）があるときは、その拍の声が途切れる時刻で切る
    （次の拍の頭やファイルの終わりまでを拍にすると、無音を測って「高さを測れない」になる）。間のあとの拍は「次の拍」に入れない。"""
    import ojt, accent_check as AC
    if not ojt.available(): raise SystemExit("ERROR: 読み手の見本（pyopenjtalk-plus）が無い。VS_ACCENT_CHECK=1 で setup.sh を流すか、--at で時刻を渡す")
    ra, wa = ojt.analyze(say), ojt.analyze(word)
    key = lambda m: tuple(p.lower() for p in m["phs"])
    sp, wp = [key(m) for m in ra["moras"]], [key(m) for m in wa["moras"]]
    hits = [i for i in range(len(sp) - len(wp) + 1) if sp[i:i + len(wp)] == wp] if wp else []
    if not hits: return []
    if heard is None:
        import phonemes as P
        heard = P.hear([wav])[0]["phones"]
    c = AC.mora_onsets(ra, heard); e = mora_ends(ra, heard); N = len(c)
    x, sr, _ = read_wav(wav); dur = len(x) / sr
    try: ts, f0 = track(x, sr)
    except ImportError: ts, f0 = np.zeros(0), np.zeros(0)

    def voiced_end(k, nx):
        """拍 k の中で声が出始めてから、声が途切れる所まで（20 ms までの切れ目はつなぐ）。声が無ければ None。
        書き起こしの音素の終わりは、音の頭の近くで切れる（母音の終わりより早い）ので、終わりは声の続き方で決める。"""
        lim = min(c[k] + 0.3, dur if nx is None else nx); tv = ts[(ts >= c[k]) & (f0 > 0)]
        if not len(tv) or tv[0] > lim: return None
        end = tv[0]
        for t in tv[1:]:
            if t - end > 0.02: break
            end = t
        return float(end) + 0.015

    def end_of(k):
        """拍 k の終わりと、次の拍へ続いているか。"""
        nx = c[k + 1] if k + 1 < N and c[k + 1] is not None else None
        own = voiced_end(k, nx)
        if own is None and e[k] is not None and e[k] > c[k]: own = e[k] + MARGIN         # 声の無い拍（無声化）は、音素の終わりに少し足す
        if nx is not None and (own is None or nx <= own + PAUSE): return nx, True         # 次の拍が続く（無声の子音ぶんの切れ目は「続く」に入れる）
        if own is not None: return min(own, dur if nx is None else nx), False              # 間がある・文の終わり
        return min(c[k] + 0.3, dur if nx is None else nx), False                           # 終わりが分からない: 長くても 0.3 秒
    out, n = [], len(wp)
    for i in hits:
        if any(c[k] is None for k in range(i, i + n)): continue
        b = [float(c[k]) for k in range(i, i + n)]; last, joined = end_of(i + n - 1); b.append(float(last))
        if joined and i + n < N: b.append(float(end_of(i + n)[0]))
        for k in range(1, len(b)): b[k] = max(b[k], b[k - 1])
        out.append(b)
    return out


# ---- 高さの置き直し ----
def targets(cur, pat, ratio=1.22):
    """語の拍の今の高さ（Hz）と型（L/H の並び）から、置く高さを決める。高低の比は、今の比と ratio の大きい方（上限 1.45）。"""
    if len(pat) != len(cur) or set(pat) - {"L", "H"}: raise ValueError(f"型は拍の数だけ L か H を並べる: {pat}（拍 {len(cur)}）")
    gm = math.exp(sum(math.log(c) for c in cur) / len(cur)); r = min(1.45, max(ratio, max(cur) / min(cur)))
    lo, hi = gm / math.sqrt(r), gm * math.sqrt(r)
    return [hi if p == "H" else lo for p in pat]


def contour(b, tgt, cur, mode="set"):
    """新しい高さの関数 f(時刻, 元の高さ) を返す。b は語の拍の境目（拍の数 + 1 個）。"""
    n = len(tgt); a0, bl = b[0], b[n]
    if mode == "scale":
        lf = [math.log(t / c) for t, c in zip(tgt, cur)]; kt, kv = [a0 - 0.03], [0.0]
        for k in range(n): kt += [b[k] + 0.02, b[k + 1] - 0.025]; kv += [lf[k], lf[k]]
        kt.append(bl + 0.03); kv.append(0.0)
        return lambda t, v: v * math.exp(float(np.interp(t, kt, kv)))

    def shaped(k, v): return tgt[k] * min(1 + CLIP, max(1 - CLIP, (v / cur[k]) ** ALPHA))

    def f(t, v):
        if t < a0 - 0.03 or t > bl + 0.08: return v
        if t < a0 + 0.01:
            w = (t - (a0 - 0.03)) / 0.04; return v * (1 - w) + shaped(0, v) * w
        if t > bl:
            w = (t - bl) / 0.08; return tgt[-1] * (1 - w) + v * w
        for k in range(n):
            if k == n - 1 or t <= b[k + 1] - 0.02: return shaped(k, v)
            if t <= b[k + 1] + 0.02:
                w = (t - (b[k + 1] - 0.02)) / 0.04; return shaped(k, v) * (1 - w) + shaped(k + 1, v) * w
        return v
    return f


def reshape(x, sr, b, pat=None, hz=None, mode="set", ratio=1.22):
    """語の拍の高さを置き直す。b は語の拍の境目（拍の数 + 1 個以上）。→ (新しい標本, 直した区間（標本の番号）, 今の高さ, 置いた高さ)"""
    import parselmouth
    from parselmouth.praat import call
    n = len(hz) if hz else len(pat); b = list(b[:n + 1])
    if len(b) != n + 1: raise ValueError(f"拍の境目は {n + 1} 個要る（{len(b)} 個）")
    ts, f0 = track(x, sr); cur = [_med(ts, f0, b[k], b[k + 1]) for k in range(n)]
    if any(c is None for c in cur): raise ValueError("高さを測れない拍がある（声がかすれている・無声）: " + str([None if c is None else round(c) for c in cur]))
    tgt = [float(v) for v in hz] if hz else targets(cur, pat, ratio)
    f = contour(b, tgt, cur, mode)
    snd = parselmouth.Sound(np.asarray(x, dtype=np.float64), sampling_frequency=float(sr))
    man = call(snd, "To Manipulation", 0.005, 90, CEIL); pt = call(man, "Extract pitch tier"); new = call("Create PitchTier", "p", 0.0, snd.duration)
    for j in range(1, call(pt, "Get number of points") + 1):
        t = call(pt, "Get time from index", j); v = call(pt, "Get value at index", j); call(new, "Add point", t, f(t, v))
    call([man, new], "Replace pitch tier"); res = call(man, "Get resynthesis (overlap-add)").values[0]
    s0 = max(0, int((b[0] - PRE) * sr)); s1 = min(len(x), len(res), int((b[n] + (POST if mode == "set" else 0.08)) * sr)); k = min(int(XF * sr), max(1, (s1 - s0) // 2))
    w = np.ones(s1 - s0); w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
    y = np.array(x, dtype=np.float64); y[s0:s1] = y[s0:s1] * (1 - w) + res[s0:s1] * w
    return y, (s0, s1), cur, tgt


# ---- 形を見る ----
def shape(x, sr, b, n):
    """語の n 拍と、境目があれば次の拍について、頭・中・終わりの高さ（Hz）と後ろ半分の中央値、山の場所、語の前の声の高さと間を出す。"""
    ts, f0 = track(x, sr); rows = []
    for k in range(len(b) - 1):
        v = f0[(ts >= b[k]) & (ts < b[k + 1]) & (f0 > 0)]
        rows.append({"hz": [round(float(v[int(q * (len(v) - 1))])) for q in (0, 0.5, 1)] if len(v) >= 3 else None,
                     "late": _med(ts, f0, b[k], b[k + 1], 0.5, 1.0), "early": _med(ts, f0, b[k], b[k + 1], 0.2, 0.7)})
    sel = (ts >= b[0]) & (ts < b[-1]) & (f0 > 0); peak = None
    if sel.any():
        tp = float(ts[sel][np.argmax(f0[sel])]); k = max(j for j in range(len(b) - 1) if b[j] <= tp)
        peak = (k, round((tp - b[k]) / max(1e-6, b[k + 1] - b[k]), 2))
    before = (ts < b[0] - 0.02) & (f0 > 0); prev = gap = None
    if before.any():
        tv = float(ts[before][-1]); pv = f0[(ts >= tv - 0.12) & (ts <= tv) & (f0 > 0)]; prev = float(np.median(pv))
        after = ts[(ts >= b[0]) & (f0 > 0)]; gap = float(after[0] - tv) if len(after) else None
    return {"moras": rows, "word": n, "peak": peak, "prev": prev, "gap": gap}


def judge(sh, pat, nxt=None):
    """形が型に合うかの目安。合わない理由の並びを返す（無ければ []）。
    語の拍（と、nxt があれば次の拍）の後ろ半分の高さを、vm voice accent と同じ判定（accent_check.verdict）に通す。
    加えて、語が間のあとにあって頭が低い型のとき、語の頭が前の声より HEADUP 半音を超えて高ければ知らせる。"""
    import accent_check as AC
    n = sh["word"]; want = pat + (nxt or ""); rows = sh["moras"][:len(want)]
    # 語の拍は後ろ半分の高さ（拍の中で下がり始めていれば低く出る）。次の拍は前寄り（2〜7 割）の高さ: 助詞の終わりは、読点の前の上がりを拾う
    p = [None if r[key] is None else st(r[key]) for r, key in ((r, "late" if k < n else "early") for k, r in enumerate(rows))] + [None] * (len(want) - len(rows))
    if len(p) > n and p[n] is not None and p[n - 1] is not None and abs(p[n] - p[n - 1]) > OCTAVE: p[n] = None      # 文末のかすれ声は、F0 が 1 オクターブ以上飛ぶ。測れなかった物として扱う
    why = list(AC.verdict(want, p))
    head = sh["moras"][0]["hz"]
    if pat[0] == "L" and sh.get("prev") and sh.get("gap") is not None and sh["gap"] >= GAP and head:
        d = st(head[1]) - st(sh["prev"])
        if d > HEADUP: why.append(f"語の頭が、前の声より高い（+{d:.1f} 半音）")
    return why


def describe(sh, names=None):
    out = []
    for k, r in enumerate(sh["moras"]):
        nm = (names[k] if names and k < len(names) else f"{k + 1} 拍目") + ("（次）" if k >= sh["word"] else "")
        out.append(f"{nm} " + ("測れない" if r["hz"] is None else "→".join(str(v) for v in r["hz"])))
    s = " ｜ ".join(out)
    if sh["peak"]: s += f" ｜ 山: {sh['peak'][0] + 1} 拍目の {int(sh['peak'][1] * 100)}% の所"
    if sh["prev"] and sh["gap"] is not None: s += f" ｜ 前の声 {round(sh['prev'])} Hz（間 {sh['gap']:.2f} 秒）"
    return s


# ---- コマンド ----
def _check_len(word, pat, hz):
    """型（か高さ）の数が、語の拍の数と同じかを確かめる。違うと、次の助詞まで書き替えたり、語の後ろの拍を直し残したりする。
    次の拍まで直すときは、語にその拍まで含める（組の → LHH）。--at で時刻を渡したときは語が無いので確かめない。"""
    import ojt
    n = len(hz) if hz else len(pat or ""); m = len(ojt.analyze(word)["moras"])
    if n != m: raise ValueError(f"型の数（{n}）が、語「{word}」の拍の数（{m}）と違う。次の拍まで直すなら、語にその拍まで含める")


def _bounds(a, wav):
    if a.at:
        return [[float(v) for v in a.at.split()]]
    if not (a.say and a.word): raise SystemExit("ERROR: --say と --word（か --at）が要る")
    heard = json.load(open(a.phones, encoding="utf-8")) if a.phones else None
    if a.pat or getattr(a, "hz", None):
        try: _check_len(a.word, a.pat, a.hz.split() if getattr(a, "hz", None) else None)
        except ValueError as e: raise SystemExit(f"ERROR: {e}")
    bs = locate(a.say, a.word, wav, heard)
    if not bs: raise SystemExit(f"ERROR: 文の中に語が見つからない: {a.word}")
    return bs


def cmd_diag(a):
    x, sr, _ = read_wav(a.wav); bs = _bounds(a, a.wav)
    for i, b in enumerate(bs):
        n = len(a.pat) if a.pat else len(b) - 2 if not a.at else len(b) - 1
        n = max(1, min(n, len(b) - 1)); sh = shape(x, sr, b, n); print(f"[{i}] {describe(sh)}")
        if a.pat:
            why = judge(sh, a.pat, a.next); print("    判定:", "、".join(why) if why else "型に合っている（目安）")
    return 0


def _fix_one(x, sr, bs, pat, hz, mode, ratio, nth):
    regs, rep, y = [], [], x
    for i, b in enumerate(bs):
        if nth is not None and i != nth: continue
        y, reg, cur, tgt = reshape(y, sr, b, pat, hz, mode, ratio); regs.append(reg)
        rep.append({"at": [round(t, 3) for t in b], "before": [round(c) for c in cur], "target": [round(t) for t in tgt], "region": [round(reg[0] / sr, 3), round(reg[1] / sr, 3)]})
    return y, regs, rep


def cmd_fix(a):
    if not (a.pat or a.hz): raise SystemExit("ERROR: --pat か --hz が要る")
    x, sr, pcm = read_wav(a.wav); bs = _bounds(a, a.wav); hz = [float(v) for v in a.hz.split()] if a.hz else None
    y, regs, rep = _fix_one(x, sr, bs, a.pat, hz, a.mode, a.ratio, a.nth)
    write_wav(a.out, y, sr, pcm, regs)
    for r in rep: print(f"{os.path.basename(a.wav)}  {r['before']} → {r['target']} Hz  区間 {r['region'][0]}〜{r['region'][1]} 秒")
    return 0


def cmd_batch(a):
    """指定の JSON の項目を順に直す。同じ入力に項目がいくつあっても、直しを積み重ねて、入力ごとに 1 回だけ書く。
    形・判定・聞き比べは、全部の直しが入った声で作る（項目ごとに元の声から作り直すと、後の項目が前の直しを消す）。"""
    spec = json.load(open(a.spec, encoding="utf-8")); root = os.path.dirname(os.path.abspath(a.spec))
    outd = os.path.join(root, a.out or spec.get("out", "pitchfix_out")); report, state = [], {}
    for it in spec["items"]:
        src = os.path.abspath(os.path.join(root, it["in"])); dst = os.path.join(outd, os.path.basename(it["in"]))
        row = {"in": it["in"], "word": it.get("word"), "fixed": [], "error": None}; report.append(row)
        try:
            if src not in state:
                if any(s["dst"] == dst for s in state.values()): raise ValueError(f"出力のファイル名が、ほかの入力と重なる: {os.path.basename(dst)}")
                x, sr, pcm = read_wav(src); state[src] = {"x": x, "y": x, "sr": sr, "pcm": pcm, "regs": [], "dst": dst}
            s = state[src]
            if it.get("at"): bs = [[float(v) for v in it["at"]]]
            else: _check_len(it["word"], it.get("pat"), it.get("hz")); bs = locate(it["say"], it["word"], src, json.load(open(os.path.join(root, it["phones"]), encoding="utf-8")) if it.get("phones") else None)
            if not bs: raise ValueError("文の中に語が見つからない")
            pat, hz = it.get("pat"), it.get("hz"); n = len(hz) if hz else len(pat)
            y, regs, rep = _fix_one(s["y"], s["sr"], bs, pat, hz, it.get("mode", "set"), it.get("ratio", 1.22), it.get("nth"))
            s["y"] = y; s["regs"] += regs; want = pat or "".join("H" if v >= max(hz) * 0.9 else "L" for v in hz)
            row["fixed"] = rep; row["_"] = (src, n, want, it.get("next"))
        except (ValueError, SystemExit) as e:
            row["error"] = str(e).replace("ERROR: ", "")
    for s in state.values():
        if s["regs"]: write_wav(s["dst"], s["y"], s["sr"], s["pcm"], s["regs"])
    clips, sr0 = [], None
    for row in report:
        if "_" not in row: print(f"{row['in']}: {row['error']}"); continue
        src, n, want, nxt = row.pop("_"); s = state[src]; sr = s["sr"]
        if a.compare and sr0 is None: sr0 = sr
        for r in row["fixed"]:
            b = r["at"]; after = shape(s["y"], sr, b, n)
            r["shape_before"] = describe(shape(s["x"], sr, b, n)); r["shape_after"] = describe(after); r["judge_after"] = judge(after, want, nxt)
            if a.compare and sr == sr0:
                t0, t1 = max(0.0, r["region"][0] - 1.3), min(len(s["x"]) / sr, r["region"][1] + 0.9)
                clips += [s["x"][int(t0 * sr):int(t1 * sr)], s["y"][int(t0 * sr):int(t1 * sr)]]
        if a.compare and sr != sr0: row["compare"] = False        # 標本化周波数が違う声は、聞き比べに入れない（そのまま並べると速さと高さが変わる）。直した声は書いてある
        print(f"{row['in']}: " + "、".join(f"{r['before']}→{r['target']}" + ("（判定: " + "、".join(r["judge_after"]) + "）" if r["judge_after"] else "") for r in row["fixed"])
              + ("　※ 標本化周波数が違うので、聞き比べには入れていない" if row.get("compare") is False else ""))
    os.makedirs(outd, exist_ok=True); json.dump(report, open(os.path.join(outd, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.compare and clips:
        sil, parts = np.zeros(int(0.45 * sr0)), []
        for k, c in enumerate(clips): parts += [c, sil] + ([sil] if k % 2 else [])     # 元 → 直した後 → 長めの間
        write_wav(a.compare, np.concatenate(parts), sr0)
        print("聞き比べ:", a.compare, "（項目ごとに、元 → 直した後）")
    return 1 if any(r["error"] for r in report) else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="声の中の 1 語の高低を、あとから直す"); sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--say"); p.add_argument("--word"); p.add_argument("--at"); p.add_argument("--phones"); p.add_argument("--pat")
    d = sub.add_parser("diag"); d.add_argument("wav"); common(d); d.add_argument("--next", choices=["L", "H"]); d.set_defaults(fn=cmd_diag)
    f = sub.add_parser("fix"); f.add_argument("wav"); f.add_argument("out"); common(f); f.add_argument("--hz"); f.add_argument("--nth", type=int)
    f.add_argument("--mode", choices=["set", "scale"], default="set"); f.add_argument("--ratio", type=float, default=1.22); f.set_defaults(fn=cmd_fix)
    b = sub.add_parser("batch"); b.add_argument("spec"); b.add_argument("--out"); b.add_argument("--compare"); b.set_defaults(fn=cmd_batch)
    a = ap.parse_args(argv)
    if getattr(a, "pat", None) and set(a.pat) - {"L", "H"}: raise SystemExit("ERROR: --pat は L と H の並び（例: LH）")
    try:
        return a.fn(a)
    except ImportError as e:
        if "parselmouth" not in str(e): raise
        raise SystemExit("ERROR: parselmouth が無い（video-scene の setup.sh を引数なしで流すと入る）")
    except ValueError as e:
        raise SystemExit(f"ERROR: {e}")


if __name__ == "__main__":
    sys.exit(main())
