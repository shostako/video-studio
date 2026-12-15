"""vm pitchfix（声の中の 1 語の高低を、あとから直す）。高さの関数と判定は純関数で、PSOLA は合成した声で確かめる。"""
import json, math, os, sys, wave

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "video-mascot", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "video-scene", "scripts"))
import pitchfix as PF  # noqa: E402

SR = 24000
STEPS = ((0.30, 200.0), (0.45, 260.0), (0.60, 200.0), (1.00, 160.0))     # この時刻まで、この高さ。0.30〜0.45 と 0.45〜0.60 が語の 2 拍（今は 高低）


def synth(path, steps=STEPS, sr=SR):
    """高さの決まった、声に似た音（倍音 12 本）を 16 ビットの wav に書く。→ 書いた標本"""
    n = int(steps[-1][0] * sr); t = np.arange(n) / sr; f0 = np.zeros(n); a = 0.0
    for b, hz in steps: f0[(t >= a) & (t < b)] = hz; a = b
    ph = 2 * np.pi * np.cumsum(f0) / sr; x = sum(np.sin(k * ph) / k for k in range(1, 13)) * 0.18
    pcm = np.clip(np.round(x * 32768), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    return pcm


def pcm_of(path):
    with wave.open(str(path)) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2")


def med(path, a, b):
    x, sr, _ = PF.read_wav(str(path)); ts, f0 = PF.track(x, sr); return PF._med(ts, f0, a, b)


def test_targets_swap_levels_and_widen_small_gaps():
    lo, hi = PF.targets([229.0, 181.0], "LH")
    assert lo < hi and math.isclose(lo * hi, 229.0 * 181.0, rel_tol=1e-9) and math.isclose(hi / lo, 229.0 / 181.0, rel_tol=1e-9)
    lo, hi = PF.targets([200.0, 191.0], "LH")                            # 今の差が小さいときは、比 1.22 まで広げる
    assert math.isclose(hi / lo, 1.22, rel_tol=1e-9)
    t3 = PF.targets([300.0, 300.0, 300.0], "LHH"); assert t3[0] < t3[1] == t3[2]
    with pytest.raises(ValueError): PF.targets([200.0, 200.0], "LHH")


def test_contour_set_holds_the_last_mora_and_falls_in_the_next():
    """set: 終わりの拍は終わりまで高いまま。下がるのは次の拍に入ってから（80 ms で元の高さへ戻る）。"""
    f = PF.contour([1.00, 1.10, 1.20], [200.0, 300.0], [300.0, 200.0])
    assert f(0.90, 250.0) == 250.0                                       # 語の前は元のまま
    assert math.isclose(f(1.05, 300.0), 200.0)                           # 1 拍目は低く
    assert math.isclose(f(1.15, 200.0), 300.0)                           # 2 拍目は高く
    assert math.isclose(f(1.19, 200.0), 300.0)                           # 拍の終わりまで高い
    assert math.isclose(f(1.24, 150.0), 225.0)                           # 次の拍の頭 80 ms の真ん中
    assert f(1.30, 150.0) == 150.0                                       # そのあとは元のまま
    assert f(1.15, 170.0) > 300.0 * (1 - PF.CLIP) - 1e-9                 # 拍の中の元の下がりは、6% までしか残さない


def test_contour_scale_keeps_the_fall_inside_a_mora():
    """scale: 倍率を掛けるだけなので、拍の中で下がっていれば下がったまま（これで直らない行があった）。"""
    f = PF.contour([1.00, 1.10, 1.20], [200.0, 300.0], [300.0, 200.0], mode="scale")
    assert f(1.17, 160.0) < f(1.14, 200.0) * 0.85


def test_fix_changes_only_the_word(tmp_path):
    pytest.importorskip("parselmouth")
    src, dst = tmp_path / "in.wav", tmp_path / "out.wav"; before = synth(src)
    assert PF.main(["fix", str(src), str(dst), "--at", "0.30 0.45 0.60", "--pat", "LH"]) == 0
    after = pcm_of(dst); assert len(after) == len(before)
    a, b = int((0.30 - PF.PRE) * SR), int((0.60 + PF.POST) * SR)
    assert np.array_equal(after[:a], before[:a]) and np.array_equal(after[b:], before[b:])     # 語の前後は 1 標本も変わらない
    assert not np.array_equal(after[a:b], before[a:b])
    m1, m2 = med(dst, 0.30, 0.45), med(dst, 0.45, 0.60)
    assert 12 * math.log2(m2 / m1) > 2.0                                 # 高低 → 低高
    assert abs(med(dst, 0.70, 0.95) - 160.0) < 3.0                       # 後ろの声の高さはそのまま


def test_fix_with_hz_puts_the_levels_where_asked(tmp_path):
    pytest.importorskip("parselmouth")
    src, dst = tmp_path / "in.wav", tmp_path / "out.wav"; synth(src)
    assert PF.main(["fix", str(src), str(dst), "--at", "0.30 0.45 0.60", "--hz", "170 250"]) == 0
    assert abs(med(dst, 0.30, 0.45) - 170.0) < 8.0 and abs(med(dst, 0.45, 0.60) - 250.0) < 10.0


def test_unmeasurable_mora_is_refused(tmp_path):
    pytest.importorskip("parselmouth")
    src = tmp_path / "in.wav"; synth(src, steps=((0.30, 200.0), (0.45, 260.0), (0.60, 0.0), (1.00, 160.0)))   # 2 拍目に声が無い
    with pytest.raises(SystemExit) as e: PF.main(["fix", str(src), str(tmp_path / "out.wav"), "--at", "0.30 0.45 0.60", "--pat", "LH"])
    assert "測れない" in str(e.value) and not (tmp_path / "out.wav").exists()


def test_batch_writes_outputs_report_and_compare(tmp_path):
    pytest.importorskip("parselmouth")
    synth(tmp_path / "a.wav"); synth(tmp_path / "b.wav", steps=((0.30, 200.0), (0.45, 260.0), (0.60, 0.0), (1.00, 160.0)))
    spec = {"out": "fixed", "items": [{"in": "a.wav", "at": [0.30, 0.45, 0.60, 0.75], "pat": "LH", "next": "L"}, {"in": "b.wav", "at": [0.30, 0.45, 0.60], "pat": "LH"}]}
    (tmp_path / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    assert PF.main(["batch", str(tmp_path / "spec.json"), "--compare", str(tmp_path / "cmp.wav")]) == 1       # 直せない項目があれば 1
    rep = json.loads((tmp_path / "fixed" / "report.json").read_text(encoding="utf-8"))
    assert rep[0]["error"] is None and rep[0]["fixed"][0]["judge_after"] == [] and "測れない" in rep[1]["error"]
    assert (tmp_path / "fixed" / "a.wav").exists() and not (tmp_path / "fixed" / "b.wav").exists() and (tmp_path / "cmp.wav").exists()


TWO = ((0.30, 200.0), (0.45, 260.0), (0.60, 200.0), (0.90, 160.0), (1.05, 260.0), (1.20, 200.0), (1.60, 160.0))     # 語が 2 つ（0.30〜0.60 と 0.90〜1.20）


def test_batch_keeps_every_fix_on_the_same_input(tmp_path):
    """同じ声に項目が 2 つあるとき、後の項目が前の直しを消さない（項目ごとに元の声から作り直すと消える。Codex の指摘 #150）。"""
    pytest.importorskip("parselmouth")
    synth(tmp_path / "a.wav", steps=TWO)
    spec = {"out": "fixed", "items": [{"in": "a.wav", "at": [0.30, 0.45, 0.60], "pat": "LH"}, {"in": "a.wav", "at": [0.90, 1.05, 1.20], "pat": "LH"}]}
    (tmp_path / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    assert PF.main(["batch", str(tmp_path / "spec.json"), "--compare", str(tmp_path / "cmp.wav")]) == 0
    out = tmp_path / "fixed" / "a.wav"
    assert med(out, 0.45, 0.60) > med(out, 0.30, 0.45) * 1.1 and med(out, 1.05, 1.20) > med(out, 0.90, 1.05) * 1.1      # 2 つとも低高になっている
    rep = json.loads((tmp_path / "fixed" / "report.json").read_text(encoding="utf-8")); assert [len(r["fixed"]) for r in rep] == [1, 1]
    before = pcm_of(tmp_path / "a.wav"); after = pcm_of(out); a0, b1 = int((0.30 - PF.PRE) * SR), int((1.20 + PF.POST) * SR)
    mid0, mid1 = int((0.60 + PF.POST) * SR), int((0.90 - PF.PRE) * SR)
    assert np.array_equal(after[:a0], before[:a0]) and np.array_equal(after[mid0:mid1], before[mid0:mid1]) and np.array_equal(after[b1:], before[b1:])


def test_batch_refuses_two_inputs_with_the_same_output_name(tmp_path):
    pytest.importorskip("parselmouth")
    (tmp_path / "p").mkdir(); (tmp_path / "q").mkdir(); synth(tmp_path / "p" / "x.wav"); synth(tmp_path / "q" / "x.wav")
    spec = {"out": "fixed", "items": [{"in": "p/x.wav", "at": [0.30, 0.45, 0.60], "pat": "LH"}, {"in": "q/x.wav", "at": [0.30, 0.45, 0.60], "pat": "LH"}]}
    (tmp_path / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    assert PF.main(["batch", str(tmp_path / "spec.json")]) == 1
    rep = json.loads((tmp_path / "fixed" / "report.json").read_text(encoding="utf-8")); assert rep[0]["error"] is None and "重なる" in rep[1]["error"]


def test_batch_with_mixed_sample_rates(tmp_path):
    """標本化周波数の違う声が混ざっても、直しは成功として書く。聞き比べには、最初の項目と同じ周波数の声だけを並べる（Codex の指摘 #150）。"""
    pytest.importorskip("parselmouth")
    synth(tmp_path / "a.wav"); synth(tmp_path / "b.wav", sr=16000)
    spec = {"out": "fixed", "items": [{"in": "a.wav", "at": [0.30, 0.45, 0.60], "pat": "LH"}, {"in": "b.wav", "at": [0.30, 0.45, 0.60], "pat": "LH"}]}
    (tmp_path / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    assert PF.main(["batch", str(tmp_path / "spec.json")]) == 0 and (tmp_path / "fixed" / "b.wav").exists()                # 聞き比べを作らないなら、何も言わない
    assert PF.main(["batch", str(tmp_path / "spec.json"), "--compare", str(tmp_path / "cmp.wav")]) == 0
    rep = json.loads((tmp_path / "fixed" / "report.json").read_text(encoding="utf-8"))
    assert rep[0]["error"] is None and rep[1]["error"] is None and "compare" not in rep[0] and rep[1]["compare"] is False
    with wave.open(str(tmp_path / "cmp.wav")) as w: sr, n = w.getframerate(), w.getnframes()
    assert sr == SR and n < int(SR * 2 * (1.0 + 0.45) + SR * 0.45 + SR)                                                     # 1 項目ぶん（元と直した後）だけ


def test_judge_agrees_with_what_was_heard():
    """2026-12-14 にユーザーが聞いた 26 本（「組」の元の声と、直した声）の形で、判定が耳と合うこと。
    この 26 本を見ながら判定を決めたので、ほかの語・ほかの声での成績ではない（下の 2 本が、決めた理由）。"""
    items = json.load(open(os.path.join(HERE, "fixtures", "pitchfix_kumi_20261214.json"), encoding="utf-8"))["items"]
    assert len(items) == 26
    bad = [(it["line"], it["take"]) for it in items if bool(PF.judge(it["shape"], it["pat"], it["next"])) != (it["ear"] == "NG")]
    assert bad == []


def _sh(word, late, nxt=None, head=None, prev=None, gap=None):
    rows = [{"hz": head if k == 0 and head else [v, v, v], "late": v, "early": v} for k, v in enumerate(late)]
    if nxt: rows.append({"hz": [nxt[0], nxt[0], nxt[1]], "late": nxt[1], "early": nxt[0]})
    return {"word": word, "moras": rows, "peak": None, "prev": prev, "gap": gap}


def test_judge_reads_the_next_mora_early_and_drops_octave_jumps():
    assert PF.judge(_sh(2, [182.0, 208.0], nxt=(138.0, 210.0)), "LH", "L") == []        # 助詞の終わりで上がっても（読点の前）、頭で下がっていれば良い
    assert PF.judge(_sh(2, [152.0, 171.0], nxt=(586.0, 586.0)), "LH", "L") == []        # 文末のかすれ声（1 オクターブ以上の飛び）は見ない
    assert PF.judge(_sh(2, [182.0, 208.0], nxt=(205.0, 205.0)), "LH", "L") != []        # 助詞で下がらない


def test_judge_head_against_the_voice_before_a_pause():
    """語の中で低高でも、間のあとの頭が前の声よりずっと高ければ知らせる（「これを、組の質という」）。間が無ければ言わない。"""
    hi = dict(head=[303.0, 316.0, 354.0], prev=216.0)
    assert any("前の声より高い" in w for w in PF.judge(_sh(2, [317.0, 370.0], gap=0.38, **hi), "LH"))
    assert PF.judge(_sh(2, [317.0, 370.0], gap=0.08, **hi), "LH") == []
    assert PF.judge(_sh(2, [224.0, 307.0], head=[215.0, 223.0, 271.0], prev=216.0, gap=0.38), "LH") == []


ojt_needed = pytest.mark.skipif(not __import__("ojt").available(), reason="pyopenjtalk-plus が無い")


@ojt_needed
def test_locate_finds_the_word_and_its_particle(tmp_path):
    import ojt
    say = "これを、組の質という。"; ra = ojt.analyze(say); heard, t = [], 0.2
    for m in ra["moras"]:
        for p in m["phs"]: heard.append([p, round(t, 3), round(t + 0.05, 3)]); t += 0.05
    wav = tmp_path / "s.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.zeros(int((t + 0.3) * SR), "<i2").tobytes())
    b = PF.locate(say, "組", str(wav), heard); assert len(b) == 1 and len(b[0]) == 4            # く・み の頭、み の終わり、次の拍（の）の終わり
    first = 0.2 + 0.05 * sum(len(m["phs"]) for m in ra["moras"][:3])                           # こ・れ・を のあと
    assert math.isclose(b[0][0], first, abs_tol=1e-6) and math.isclose(b[0][1] - b[0][0], 0.10, abs_tol=1e-6)
    assert len(PF.locate(say, "組の", str(wav), heard)[0]) == 5 and PF.locate(say, "山", str(wav), heard) == []


def _heard(ra, gaps=(), t=0.2):
    """見本の音素を 0.05 秒ずつ並べた書き起こし。gaps = {モーラの番号: その後ろの無音（秒）}"""
    gaps = dict(gaps); out = []
    for k, m in enumerate(ra["moras"]):
        for p in m["phs"]: out.append([p, round(t, 3), round(t + 0.05, 3)]); t += 0.05
        t += gaps.get(k, 0.0)
    return out, t


def _silent(path, sec):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.zeros(int(sec * SR), "<i2").tobytes())


@ojt_needed
def test_locate_stops_the_last_mora_at_the_end_of_speech(tmp_path):
    """語が文の終わりにあって、あとに無音が続くとき、最後の拍をファイルの終わりまで延ばさない（Codex の指摘 #150。
    延ばすと無音を測って「高さを測れない」になる。実際に「…いちばん高い組。」の行を、かすれ声と取り違えていた）。"""
    import ojt
    say = "これは組。"; ra = ojt.analyze(say); heard, t = _heard(ra); wav = tmp_path / "s.wav"; _silent(wav, t + 1.5)
    b = PF.locate(say, "組", str(wav), heard)[0]
    assert len(b) == 3 and math.isclose(b[2], t + PF.MARGIN, abs_tol=1e-6) and b[2] - b[1] < 0.2      # み は自分の音素の終わりまで。次の拍は無い


@ojt_needed
def test_locate_does_not_stretch_a_mora_over_a_pause(tmp_path):
    """語のあとに間（読点・句点）があるとき、最後の拍を次の拍の頭まで延ばさず、間のあとの拍を「次の拍」にしない。"""
    import ojt
    say = "高い組。二を足す。"; ra = ojt.analyze(say); wa = ojt.analyze("組"); n = len(wa["moras"])
    key = lambda m: tuple(p.lower() for p in m["phs"]); sp = [key(m) for m in ra["moras"]]; i = next(k for k in range(len(sp)) if sp[k:k + n] == [key(m) for m in wa["moras"]])
    heard, t = _heard(ra, gaps={i + n - 1: 0.6}); wav = tmp_path / "s.wav"; _silent(wav, t + 0.3)
    b = PF.locate(say, "組", str(wav), heard)[0]
    assert len(b) == 3 and b[2] - b[1] < 0.2
    heard2, t2 = _heard(ra); _silent(wav, t2 + 0.3)                                                      # 間が無ければ、次の拍まで続く
    assert len(PF.locate(say, "組", str(wav), heard2)[0]) == 4


@ojt_needed
def test_locate_ends_the_last_mora_where_the_voice_stops(tmp_path):
    """書き起こしの音素の終わりは、音の頭の近くで切れる（母音の終わりより早い）。最後の拍の終わりは、声が途切れる所にする。
    実際の声では、の の母音が 7.37 秒まで続くのに、音素の終わりは 7.29 秒だった。"""
    pytest.importorskip("parselmouth")
    import ojt
    say = "これは組。"; ra = ojt.analyze(say); heard, t = [], 0.2
    for m in ra["moras"]:
        for p in m["phs"]: heard.append([p, round(t, 3), round(t + 0.01, 3)]); t += 0.05      # 音素は 0.05 秒おき、終わりは頭の 0.01 秒あと
    wav = tmp_path / "v.wav"; synth(wav, steps=((0.20, 0.0), (0.80, 200.0), (2.00, 0.0)))     # 声は 0.20〜0.80 秒。あとは無音
    b = PF.locate(say, "組", str(wav), heard)[0]
    assert len(b) == 3 and 0.76 < b[2] < 0.84                                                # 音素の終わり（0.66）でも、ファイルの終わり（2.0）でもない



@ojt_needed
def test_target_count_must_match_the_word(tmp_path):
    """型の数が語の拍の数と違うと、次の助詞まで書き替える（多い）か、語の後ろの拍を直し残す（少ない）。直す前に止める。"""
    for pat, hz in (("LHH", None), ("L", None), (None, [200, 300, 300])):
        with pytest.raises(ValueError, match="拍の数"): PF._check_len("組", pat, hz)
    PF._check_len("組", "LH", None); PF._check_len("組の", None, [220, 315, 300])      # 次の拍まで直すときは、語に含める
    spec = tmp_path / "s.json"; _silent(tmp_path / "a.wav", 1.0)
    spec.write_text(json.dumps({"items": [{"in": "a.wav", "say": "これは組だ。", "word": "組", "pat": "LHH"}]}, ensure_ascii=False), encoding="utf-8")
    ns = type("A", (), {"spec": str(spec), "out": "o", "compare": None})()
    PF.cmd_batch(ns); rep = json.load(open(tmp_path / "o" / "report.json", encoding="utf-8"))
    assert "拍の数" in rep[0]["error"] and not rep[0]["fixed"] and not (tmp_path / "o" / "a.wav").exists()
