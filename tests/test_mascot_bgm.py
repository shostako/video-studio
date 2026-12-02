"""vm bgm（BGM を重ねる）。数え方とフィルタの組み方は ffmpeg なしで、実際の重ねは ffmpeg があるときだけ試す。"""
import json
import math
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "video-mascot", "scripts")
sys.path.insert(0, SCRIPTS)
import bgm  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="ffmpeg が無い")


def test_music_gain_puts_music_below_narration():
    # ナレーション -13、曲 -12.3、20 低くする → 曲を -33 にするので -20.7 dB
    assert bgm.music_gain(-13.0, -12.3, -20) == pytest.approx(-20.7)
    assert bgm.music_gain(-16.0, -30.0, -20) == pytest.approx(-6.0)        # 小さい曲は上げる


@pytest.mark.parametrize("music,need,want", [
    (200, 100, (1, 0.0)),            # 曲の方が長い: くり返さない
    (196, 984, (6, 3.0)),            # 3 分 16 秒の曲で 16 分 24 秒: 6 回（つなぎ目 3 秒ずつ重なる）
    (10, 25, (3, 2.5)),              # 短い曲: つなぎ目は曲の 1/4。3 回でちょうど埋まる
])
def test_loop_plan(music, need, want):
    n, xf = bgm.loop_plan(music, need)
    assert (n, xf) == want
    if n > 1:
        assert n * music - (n - 1) * xf >= need                              # 埋まる


def test_music_graph_chains_crossfades_and_fades():
    g = bgm.music_graph(3, 3.0, 420, -20.7, 1.5, 4, True, skip=2.0)
    s = ";".join(g)
    assert s.count("acrossfade=d=3.000:c1=qsin:c2=qsin") == 2              # 3 回なら、つなぎ目は 2 つ。等パワーで重ねる
    assert "[1:a]atrim=start=2.000" in s and "[3:a]" in s                    # 曲は入力 1〜3、頭を飛ばす
    assert "volume=-20.70dB" in s and bgm.CARVE in s
    assert "afade=t=in:st=0:d=1.50" in s and "afade=t=out:st=416.000:d=4.00" in s
    assert g[-1].endswith("[bgm]")
    assert bgm.CARVE not in ";".join(bgm.music_graph(1, 0, 60, 0, 0, 0, carve=False))


def test_mix_graph_keeps_narration_and_can_duck():
    plain = ";".join(bgm.mix_graph())
    assert "apad" in plain and "amix=inputs=2:normalize=0:duration=shortest" in plain and "sidechaincompress" not in plain
    assert "volume" not in plain                                              # ナレーションの大きさは変えない
    assert "sidechaincompress" in ";".join(bgm.mix_graph(duck=6))


def _tone(path, freq, dur, video=False, stereo=False):
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if video:
        cmd += ["-f", "lavfi", "-i", f"color=c=gray:s=320x180:r=10:d={dur}"]
    cmd += ["-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=48000:duration={dur}"]
    cmd += (["-c:v", "libx264", "-pix_fmt", "yuv420p"] if video else []) + ["-ac", "2" if stereo else "1", "-c:a", "aac" if video else "pcm_s16le", str(path)]
    subprocess.run(cmd, check=True)


def _vhash(path):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", "-f", "md5", "-"],
                          capture_output=True, text=True, check=True).stdout


@needs_ffmpeg
def test_mix_keeps_video_and_sets_level(tmp_path, capsys):
    v, m, out = tmp_path / "v.mp4", tmp_path / "m.wav", tmp_path / "o.mp4"
    _tone(v, 440, 12, video=True)                       # ナレーションの代わりの音（モノラル）
    _tone(m, 220, 5, stereo=True)                       # 曲（5 秒。12 秒を埋めるのにくり返す）
    assert bgm.main([str(v), str(m), "--out", str(out), "--level", "-20", "--credit", "試しの曲 / 作者 / 出どころ"]) == 0
    assert _vhash(v) == _vhash(out)                     # 映像はそのまま
    info = json.load(open(tmp_path / "o.bgm.json", encoding="utf-8"))
    assert info["loops"] >= 2 and info["credit"].startswith("試しの曲") and info["level"] == -20
    assert info["bgm_lufs"] == pytest.approx(info["narration_lufs"] - 20, abs=0.11)
    assert abs(info["mix_lufs"] - info["narration_lufs"]) < 0.5        # 20 低い BGM を足しても、全体の大きさはほぼ変わらない
    assert info["mix_true_peak"] <= -1.0
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True).stdout)
    assert math.isclose(d, 12, abs_tol=0.3)
    with pytest.raises(SystemExit):
        bgm.main([str(v), str(m), "--out", str(v)])    # 元の動画には上書きしない


@needs_ffmpeg
def test_compare_lists_every_music_and_level(tmp_path, capsys):
    v, m1, m2, out = tmp_path / "v.mp4", tmp_path / "a.wav", tmp_path / "b.wav", tmp_path / "cmp.mp3"
    _tone(v, 440, 10, video=True)
    _tone(m1, 220, 4, stereo=True)
    _tone(m2, 330, 4, stereo=True)
    assert bgm.main([str(v), "--compare", str(m1), str(m2), "--out", str(out), "--from", "2", "--len", "3", "--levels=-24,-16"]) == 0
    md = open(tmp_path / "cmp.md", encoding="utf-8").read()
    assert md.count("| a.wav |") == 2 and md.count("| b.wav |") == 2 and "| 4 |" in md
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True).stdout)
    assert math.isclose(d, 4 * 3.8, abs_tol=0.5)       # 4 通り ×（3 秒＋0.8 秒の間）


@needs_ffmpeg
def test_compare_and_mix_use_the_same_music_gain(tmp_path, monkeypatch):
    """途中で大きさの変わる曲でも、聞き比べと本番で、同じ --level に同じ音量が掛かる（測る範囲をそろえる）"""
    v, m = tmp_path / "v.mp4", tmp_path / "m.wav"
    _tone(v, 440, 8, video=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=48000:duration=6",
                    "-af", "volume='if(lt(t,3),0.1,1.0)':eval=frame", "-ac", "2", str(m)], check=True)   # 前半は小さく、後半は大きい曲
    gains = []
    real = bgm.music_gain
    monkeypatch.setattr(bgm, "music_gain", lambda n, mi, lv: gains.append(round(real(n, mi, lv), 2)) or real(n, mi, lv))
    assert bgm.main([str(v), "--compare", str(m), "--out", str(tmp_path / "c.mp3"), "--from", "0", "--len", "2", "--levels=-20"]) == 0
    assert bgm.main([str(v), str(m), "--out", str(tmp_path / "o.mp4"), "--level", "-20"]) == 0
    assert len(gains) == 2 and gains[0] == gains[1]


@needs_ffmpeg
def test_bgm_keeps_playing_after_narration_ends(tmp_path):
    """ナレーションの音が動画より先に終わっても、BGM は動画の終わりまで流れて消えていく"""
    v, m, out = tmp_path / "v.mp4", tmp_path / "m.wav", tmp_path / "o.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180:r=10:d=10",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=5",        # 音は 5 秒、絵は 10 秒
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-ac", "1", "-c:a", "aac", str(v)], check=True)
    _tone(m, 220, 20, stereo=True)
    assert bgm.main([str(v), str(m), "--out", str(out), "--level", "-10", "--fade-out", "1"]) == 0
    d = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True).stdout)
    assert d > 9.5                                                           # 音が動画の終わりまである
    assert bgm.loudness(str(out), ss=6, t=2)[0] > -60                        # ナレーションが終わったあとも BGM が鳴っている


def test_to_stereo_downmixes_instead_of_dropping_channels():
    assert bgm.to_stereo(1) == "pan=stereo|c0=c0|c1=c0"                     # モノラルは左右に同じ音
    assert "pan=" not in bgm.to_stereo(6) and "stereo" in bgm.to_stereo(6)   # 5.1 は混ぜてまとめる（先頭 2 つだけを取らない）
    assert bgm.to_stereo(6) in ";".join(bgm.mix_graph(ch=6))


@needs_ffmpeg
def test_center_channel_narration_survives(tmp_path):
    """5.1 の真ん中だけに声がある動画でも、声が落ちない"""
    v, m, out = tmp_path / "v.mp4", tmp_path / "m.wav", tmp_path / "o.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180:r=10:d=6",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=6",
                    "-filter_complex", "[1:a]pan=5.1|FC=c0[a]", "-map", "0:v", "-map", "[a]",   # 真ん中（FC）だけに音
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(v)], check=True)
    _tone(m, 220, 10, stereo=True)
    assert bgm.channels(str(v)) == 6
    assert bgm.main([str(v), str(m), "--out", str(out), "--level", "-30", "--no-carve"]) == 0
    info = json.load(open(tmp_path / "o.bgm.json", encoding="utf-8"))
    assert info["narration_lufs"] > -40                                       # 声を測れている
    assert abs(info["mix_lufs"] - info["narration_lufs"]) < 1.0              # 重ねたあとにも声が残っている（BGM は 30 低い）
