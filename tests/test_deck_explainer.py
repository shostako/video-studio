"""deck-explainer: 組版の決まり（数字と日本語の間の空白・制御文字・数式）と、動画の組み立て（場面の時刻・覆い）。"""
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

pytest.importorskip("PIL")
pytest.importorskip("matplotlib")
pptx = pytest.importorskip("pptx")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills/deck-explainer/scripts"
sys.path.insert(0, str(SCRIPTS))
import mixtext  # noqa: E402

needs_font = pytest.mark.skipif(mixtext.FR is None, reason="BIZ UDゴシックが無い")


@pytest.fixture(autouse=True, scope="module")
def _restore_imagedraw():
    """dvlib は読み込むと PIL の ImageDraw.text を差し替える。ほかのテストの絵に響かないよう、終わったら戻す"""
    from PIL import ImageDraw
    saved = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength
    yield
    ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength = saved


@pytest.mark.parametrize("src,want", [
    ("8 月", "8月"), ("約 60 体", "約60体"), ("第 2 幕", "第2幕"), ("100 %", "100 %"), ("50% の", "50%の"),
    ("長さ $X$ の列", "長さ$X$の列"), ("Claude の", "Claude の"), ("1,482 個", "1,482個"), ("v2 で", "v2で"),
])
def test_tidy(src, want):
    assert mixtext.tidy(src) == want


@pytest.mark.parametrize("s", ["$3\times 10$", "$\frac{1}{2}$", "$\beta$", "$\alpha$"])   # わざと非 raw（化けた形）
def test_control_chars_stop(s):
    with pytest.raises(mixtext.BadText):
        mixtext.parse(s)


def test_odd_dollar_stops():
    with pytest.raises(mixtext.BadText):
        mixtext.parse(r"値は $\sqrt{x} 程度")


def test_parse_kinds():
    assert mixtext.parse(r"段の数 $\sqrt{X}$ は") == [("t", "段の数 "), ("m", r"\sqrt{X}"), ("t", " は")]


def test_math_has_room_for_radical():
    """根号の横棒が切れない: 数式の画像の上端の行に字があり、基準線の上の高さが画像の高さ以下"""
    im, up, down = mixtext.math(r"\sqrt{X}", 40, (0, 0, 0))
    a = np.asarray(im)[..., 3]
    assert a[: max(3, a.shape[0] // 8)].max() > 0          # 上の方に横棒がある
    assert up + down == im.size[1] and up > 0


@needs_font
def test_box_line_height_fits_math():
    """行の高さは数式の高さに合わせる。分数の行の画像は、ふつうの行より高い"""
    plain = mixtext.box(["あいう"], 800, 24, (0, 0, 0), scale=1.0)
    frac = mixtext.box([r"あ $\frac{1}{2}$ う"], 800, 24, (0, 0, 0), scale=1.0)
    assert frac.size[1] > plain.size[1]
    a = np.asarray(frac)[..., 3]
    rows = np.nonzero(a.max(1))[0]
    assert rows[0] > 0 and rows[-1] < a.shape[0] - 1          # 上下で切れていない


@needs_font
def test_box_kinsoku_no_overflow():
    """行頭に置けない字（」や、）を前の字と一緒に次の行へ送り、右にはみ出さない"""
    w = 200
    one = mixtext.box(["あ" * 8], w, 24, (0, 0, 0), scale=1.0)
    im = mixtext.box(["あ" * 8 + "」です"], w, 24, (0, 0, 0), scale=1.0)
    a = np.asarray(im)[..., 3]
    assert im.size[0] == w and a[:, w - 3:].max() == 0             # 右の端に字がかかっていない
    assert im.size[1] > one.size[1]                                # 2 行になった


def _deck(tmp_path, fn):
    import deckkit as K
    p = K.new_deck()
    s = K.blank(p)
    fn(K, s)
    out = tmp_path / "d.pptx"
    p.save(out)
    return out


def test_deckkit_tidies_and_lint_clean(tmp_path):
    import decklint
    out = _deck(tmp_path, lambda K, s: K.text(s, K.Inches(1), K.Inches(1), K.Inches(8), K.Inches(1),
                                              [[("8 月に 2 人", {}), (" 650", {"size": 30}), (" 個", {})]]))
    runs = [r.text for sh in pptx.Presentation(out).slides[0].shapes for r in sh.text_frame.paragraphs[0].runs]
    assert "".join(runs) == "8月に2人650個"
    assert decklint.lint(str(out)) == []


def test_deckkit_stops_on_control_chars(tmp_path):
    with pytest.raises(mixtext.BadText):
        _deck(tmp_path, lambda K, s: K.text(s, 0, 0, K.Inches(4), K.Inches(1), "3\times 10"))   # 非 raw の \t


@needs_font
def test_deckkit_math_becomes_picture(tmp_path):
    import decklint
    out = _deck(tmp_path, lambda K, s: K.text(s, 0, 0, K.Inches(8), K.Inches(1), r"段の数は $\sqrt{X}$"))
    shapes = list(pptx.Presentation(out).slides[0].shapes)
    assert len(shapes) == 1 and shapes[0].shape_type == 13       # 絵
    assert decklint.lint(str(out)) == []


def test_decklint_finds_raw_problems(tmp_path):
    import decklint
    p = pptx.Presentation()
    s = p.slides.add_slide(p.slide_layouts[6])
    tb = s.shapes.add_textbox(0, 0, 100, 100)
    tb.text_frame.text = "2 人で √X 段、残り $x$"
    out = tmp_path / "raw.pptx"
    p.save(out)
    rules = {r["rule"][:6] for r in decklint.lint(str(out)) if r["level"] == "E"}
    assert any(r.startswith("数字と日本語") for r in rules)
    assert any(r.startswith("「√」") for r in rules)
    assert any(r.startswith("$ が残") for r in rules)


def test_noautospace_patch(tmp_path):
    import noautospace
    src = tmp_path / "a.odp"
    with zipfile.ZipFile(src, "w") as z:
        z.writestr("mimetype", "application/vnd.oasis.opendocument.presentation")
        z.writestr("content.xml", '<a><style:paragraph-properties fo:x="1"/>'
                                  '<style:paragraph-properties style:text-autospace="ideograph-alpha"/></a>')
        z.writestr("styles.xml", "<b/>")
    n = noautospace.patch_odp(src, tmp_path / "b.odp")
    s = zipfile.ZipFile(tmp_path / "b.odp").read("content.xml").decode()
    assert n == 2 and "ideograph-alpha" not in s and s.count('text-autospace="none"') == 2
    assert zipfile.ZipFile(tmp_path / "b.odp").infolist()[0].compress_type == zipfile.ZIP_STORED


# ---------------------------------------------------------------- 動画の組み立て
def _work(tmp_path, slides, dur=2.0):
    w = tmp_path / "work"
    (w / "voice").mkdir(parents=True)
    json.dump({"lines": [{"start": i * dur, "dur": dur * 0.8} for i in range(len(slides))]}, open(w / "voice/timing.json", "w"))
    json.dump(slides, open(w / "slides.json", "w"))
    pages = tmp_path / "pages"
    pages.mkdir()
    for n, col in [(1, (200, 200, 200)), (2, (246, 246, 246)), (3, (90, 90, 90))]:
        im = Image.new("RGB", (1920, 1080), col)
        if n == 2:
            im.paste((0, 0, 0), (100, 300, 900, 400))               # 覆う所の字（黒い帯）
            im.paste((0, 0, 0), (1000, 500, 1800, 510))             # 横の線
        im.save(pages / f"s-{n:02d}.png")
    return w, pages


def _review(args, env=None, cwd=None):
    return subprocess.run([sys.executable, str(SCRIPTS / "review.py"), *args], capture_output=True, text=True, timeout=120,
                          env={**os.environ, **(env or {})}, cwd=cwd)


def _video(tmp_path, scenes_src, slides=("1", "2", "2", "3")):
    import deckvid
    w, pages = _work(tmp_path, list(slides))
    sc = tmp_path / "scenes.py"
    sc.write_text(scenes_src, encoding="utf-8")
    return deckvid.Video(str(w), str(pages), str(sc))


def test_segments_and_last_page(tmp_path):
    V = _video(tmp_path, "PRE, TAIL, END = 1.0, 1.5, 3.0\nLAST_PAGE = '1'\n")
    keys = [(s["key"], round(s["t0"], 2), round(s["t1"], 2)) for s in V.seg]
    # 行 i は 2i 秒に始まり 1.6 秒。場面は行の 0.5 秒前に替わる
    assert keys == [("1", 0.0, 2.5), ("2", 2.5, 6.5), ("3", 6.5, 10.1), ("1", 10.1, 13.1)]


def test_cover_reveals_on_line(tmp_path):
    V = _video(tmp_path, "from dvlib import *\nPRE = 1.0\nCOVERS = {'2': [((100, 300, 900, 400), 2)]}\n")
    # 場面 2 の 2 行目は 4+1=5 秒に始まる。既定で 0.15 秒前から 0.35 秒かけて外す
    before = V.frame(4.0)[350, 500]
    after = V.frame(5.5)[350, 500]
    assert tuple(before) == (246, 246, 246) and tuple(after) == (0, 0, 0)


def test_cells_cover_keeps_rule(tmp_path):
    V = _video(tmp_path, "COVERS = {'2': [((1000, 480, 1800, 530, 'cells'), 2)]}\nPRE = 1.0\n")
    f = V.frame(4.0)
    assert tuple(f[502, 1400]) == (0, 0, 0)                        # 横の線は残る


def test_check_covers_flags_cut_line(tmp_path):
    V = _video(tmp_path, "COVERS = {'2': [((1200, 480, 1500, 530), 2)]}\n")   # 線を途中で切る
    assert V.check_covers() == 3
    V2 = _video(tmp_path / "b", "COVERS = {'2': [((90, 290, 910, 410), 2)]}\n")
    assert V2.check_covers() == 0


def test_scene_line_numbers(tmp_path):
    _video(tmp_path, "")
    import dvlib
    S = dvlib.Scene("2")
    assert (S.n, S.ls(1), S.ls(-1), S.le(2)) == (2, 3.2, 5.2, 6.8)
    assert S.ls(3) > 100                                           # 無い行の時刻は来ない


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg が無い")
def test_render_short_mp4(tmp_path):
    w, pages = _work(tmp_path, ["1", "2"], dur=1.0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "2",
                    str(w / "voice/master.wav")], check=True)
    out = tmp_path / "o.mp4"
    _review(["skip", str(w), "組み立ての試験。事実は載せていない"])
    r = subprocess.run([sys.executable, str(SCRIPTS / "deckvid.py"), str(w), str(pages), "-", str(out), "--margin", "496"],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr
    assert out.stat().st_size > 1000


def test_voice_gate_blocks_until_approved(tmp_path):
    w, pages = _work(tmp_path, ["1", "2"], dur=1.0)
    (w / "voice/master.wav").write_bytes(b"RIFF0000")
    json.dump({"voice": {"review": "all"}}, open(w / "config.json", "w"))
    r = subprocess.run([sys.executable, str(SCRIPTS / "deckvid.py"), str(w), str(pages), "-", str(tmp_path / "o.mp4")],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 7 and "--draft" in r.stderr


def test_revisited_page_gets_its_own_timing(tmp_path):
    """同じページに戻ってきた区間は、その区間の行の時刻で覆いを外す（最初の区間の時刻を使わない）"""
    V = _video(tmp_path, "from dvlib import *\nPRE = 1.0\nCOVERS = {'2': [((100, 300, 900, 400), 2)]}\n",
               slides=("2", "2", "1", "2", "2"))
    # 行 i は 2i+1 秒に始まる。2 回目の区間の 2 行目は 9 秒。最初の区間の 2 行目（3 秒）では外れない
    assert tuple(V.frame(7.5)[350, 500]) == (246, 246, 246)
    assert tuple(V.frame(9.5)[350, 500]) == (0, 0, 0)
    import dvlib
    assert dvlib.Scene("2", 3).n == 2 and dvlib.Scene("2").n == 2


@needs_font
def test_math_box_tidies_run_boundaries(tmp_path):
    """数式を含む文字の箱でも、run の切れ目の数字と日本語の間の空白を取る（絵になるので decklint では見つけられない）"""
    import deckkit as K
    seen = []
    orig = K.mixtext.box
    K.mixtext.box = lambda paras, *a, **k: (seen.append(paras), orig(paras, *a, **k))[1]
    try:
        _deck(tmp_path, lambda K, s: K.text(s, 0, 0, K.Inches(8), K.Inches(1),
                                            [[("2", {}), (" 人で $x$", {}), (" の", {"bold": True})]]))
    finally:
        K.mixtext.box = orig
    assert [t for t, _ in seen[0][0]] == ["2", "人で $x$", "の"]


@needs_font
def test_math_box_honors_newlines(tmp_path):
    """数式を含む文字の改行は、その場で行を改める（同じ行に重ねない・Pillow に改行を渡さない）"""
    one = mixtext.box([r"一行目 $x$"], 800, 24, (0, 0, 0), scale=1.0)
    two = mixtext.box(["一行目\n" + r"二行目 $x$"], 800, 24, (0, 0, 0), scale=1.0)
    assert two.size[1] > one.size[1] * 1.6
    import deckkit as K
    _deck(tmp_path, lambda K, s: K.text(s, 0, 0, K.Inches(8), K.Inches(2), "first\n" + r"second $x$"))


# ---------------------------------------------------------------- 語の時刻
def _words_video(tmp_path, scenes_src, stale=False, words=True):
    import deckvid
    w, pages = _work(tmp_path, ["1", "2", "2", "3"])
    (w / "voice/master.wav").write_bytes(b"RIFF0000")
    if words:
        # 行 1（2〜3.6 秒）で「練習問題、計算」と読む。行 2（4〜5.6 秒）は「補題」が「歩題」と聞き取られた
        json.dump([["練習", 2.2, 2.6], ["問題、", 2.6, 3.0], ["計算", 3.2, 3.5], ["歩題", 4.4, 4.8]],
                  open(w / "voice/master.words.json", "w"), ensure_ascii=False)
        t = os.path.getmtime(w / "voice/master.wav") + (-100 if stale else 100)
        os.utime(w / "voice/master.words.json", (t, t))
    sc = tmp_path / "scenes.py"
    sc.write_text(scenes_src, encoding="utf-8")
    return deckvid.Video(str(w), str(pages), str(sc))


WORD_SCENES = '''from dvlib import *
PRE = 1.0
def post(img, t, S):
    for k, key in ((1, "計算"), (2, "補題")):
        if t >= S.word(k, key):
            img[10:20, 10 + 20 * k:20 + 20 * k] = (255, 0, 0)
    return img
POST = {"2": post}
'''


def test_word_time_and_missing(tmp_path):
    import dvlib
    V = _words_video(tmp_path, WORD_SCENES)
    S = dvlib.Scene("2")
    assert S.word(1, "練習") == pytest.approx(3.2) and S.word(1, "計算") == pytest.approx(4.2)   # 聞き取りの時刻 + PRE
    assert S.word(2, "補題") == S.ls(2)                    # 聞き取りに無い語は、行の始まり
    assert tuple(V.frame(4.1)[15, 35]) != (255, 0, 0) and tuple(V.frame(4.3)[15, 35]) == (255, 0, 0)
    assert V.check_words() == 3 and dvlib.MISSING == [("2", 2, "補題", 2)]
    assert "歩題" in dvlib.heard(S.i0 + 1)


def test_stale_words_stop(tmp_path):
    import dvlib
    V = _words_video(tmp_path, WORD_SCENES, stale=True)
    with pytest.raises(dvlib.StaleWords):
        V.frame(4.3)
    V2 = _words_video(tmp_path / "b", WORD_SCENES, words=False)
    with pytest.raises(dvlib.StaleWords):
        V2.frame(4.3)


def test_no_word_use_needs_no_words_file(tmp_path):
    V = _video(tmp_path, "COVERS = {'2': [((100, 300, 900, 400), 2)]}\n")     # S.word を使わなければ、記録が無くても動く
    assert V.frame(4.0).shape == (1080, 1920, 3) and V.check_words() == 0


def test_check_words_revisited_scene_and_dropped_line(tmp_path, capsys):
    """戻ってきた場面の 2 回目の区間の見つからない語は、その区間の聞き取りで出す。聞き取りが行ごと落ちていても止まらない"""
    import deckvid, dvlib
    w, pages = _work(tmp_path, ["2", "1", "2", "2"])
    (w / "voice/master.wav").write_bytes(b"RIFF0000")
    # 行 0（0〜1.6 秒）は「一回目」、行 2（4〜5.6 秒）は「二回目」。行 3（6〜7.6 秒）は聞き取りが落とした
    json.dump([["一回目", 0.2, 1.0], ["二回目", 4.2, 5.0]], open(w / "voice/master.words.json", "w"), ensure_ascii=False)
    t = os.path.getmtime(w / "voice/master.wav") + 100
    os.utime(w / "voice/master.words.json", (t, t))
    sc = tmp_path / "scenes.py"
    sc.write_text("from dvlib import *\ndef post(img, t, S):\n    S.word(1, '補題'); S.word(2, '補題')\n    return img\nPOST = {'2': post}\n", encoding="utf-8")
    V = deckvid.Video(str(w), str(pages), str(sc))
    assert V.check_words() == 3
    assert ("2", 1, "補題", 0) in dvlib.MISSING and ("2", 1, "補題", 2) in dvlib.MISSING and ("2", 2, "補題", 3) in dvlib.MISSING
    out = capsys.readouterr().out
    assert "一回目" in out and "二回目" in out and "この行は聞き取りに無い" in out
    assert dvlib.heard(3) == "" and dvlib.word_time(3, "") is None


def test_find_font_looks_into_subfolders(tmp_path, monkeypatch):
    """字形は ~/.local/share/fonts のサブフォルダからも探す（fc-list と同じ）"""
    d = tmp_path / ".local/share/fonts/bizud"
    d.mkdir(parents=True)
    (d / "BIZUDPGothic-Regular.ttf").write_bytes(b"x")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("DECK_FONT_R", raising=False)
    got = mixtext._find_font("DECK_FONT_R", ("BIZ-UDGothicR.ttc", "BIZUDPGothic-Regular.ttf"))
    assert got == str(d / "BIZUDPGothic-Regular.ttf")


def _ink_gap(tex, size=100):
    """数式の絵で、最後の字の手前の空き（画素）"""
    mixtext._mc.clear(); mixtext._parser._parse_cached.cache_clear()
    a = np.asarray(mixtext.math(tex, size, (0, 0, 0))[0])[..., 3] > 60
    xs = np.nonzero(a.any(0))[0]
    gaps = [xs[i + 1] - xs[i] - 1 for i in range(len(xs) - 1) if xs[i + 1] - xs[i] > 1]
    return gaps[-1] if gaps else 0


def test_superscript_is_tightened_but_integral_is_untouched():
    """r² の r と 2 の間を詰める。積分記号の添え字は既定のまま"""
    M = pytest.importorskip("matplotlib._mathtext")
    assert mixtext.TIGHT is True
    tight = {t: _ink_gap(t) for t in ("r^2", "x^2")}
    tight_int = np.asarray(mixtext.math(r"\int_0^1", 100, (0, 0, 0))[0]).copy()
    saved = mixtext.SUP_DELTA, mixtext.SUP_SLANT
    mixtext.SUP_DELTA, mixtext.SUP_SLANT = M.ComputerModernFontConstants.delta, M.ComputerModernFontConstants.delta_slanted
    try:
        default = {t: _ink_gap(t) for t in ("r^2", "x^2")}
        mixtext._mc.clear(); mixtext._parser._parse_cached.cache_clear()
        default_int = np.asarray(mixtext.math(r"\int_0^1", 100, (0, 0, 0))[0]).copy()
    finally:
        mixtext.SUP_DELTA, mixtext.SUP_SLANT = saved
        mixtext._mc.clear(); mixtext._parser._parse_cached.cache_clear()
    # 既定の空きは matplotlib の版で違う（3.11 は 18 px、3.10 以前は 12 px）。どの版でも 3/4 以下に詰まり、同じ幅に収まる
    assert tight["r^2"] <= default["r^2"] * 0.75 and tight["x^2"] < default["x^2"]
    assert 4 <= tight["r^2"] <= 12                             # 詰めすぎて字が付かない・空きすぎない
    assert tight_int.shape == default_int.shape and (tight_int == default_int).all()


# ---------------------------------------------------------------- 第三者の確かめ（review.py）
@pytest.mark.parametrize("src,want", [
    ("2020年の3,400万から、2億5千万へ", [2020, 3400e4, 2e8, 5e7]),
    ("約９割、0.07点、90%", [9, 0.07, 90]),
    ("3つの段階を2人で。GPT-5 と Wan2.2", []),                          # 1 桁の整数と、英字に続く数字は数えない
    (r"答えは $\pi \approx 3.14$ で、16等分する", [16]),                    # 数式の中は数えない
])
def test_review_numbers(src, want):
    import review
    assert [v for _, v in review.numbers(src)] == want


def test_review_missing_numbers_names_the_place():
    import review
    pages = [{"n": 1, "text": "262人に聞いた", "pics": []}]
    miss = review.missing_numbers(pages, ["2013年の竜王戦だった。", "回答は262人。"], "- 262 人 | 回答の数 | 調査の報告 | https://example.org")
    assert [(w, t) for w, t, _ in miss] == [("L1", "2013")]


def _fact_deck(tmp_path, title="2013年に始まった", body="回答は262人"):
    import deckkit as K
    p = K.new_deck()
    s = K.blank(p)
    K.header(s, title, None, 1)
    K.text(s, K.Inches(1), K.Inches(2), K.Inches(8), K.Inches(1), body)
    out = tmp_path / "fact.pptx"
    p.save(out)
    return out


@needs_font
def test_review_reads_title_math_and_skips_page_number(tmp_path):
    import review
    out = _fact_deck(tmp_path, r"答えは $S=\pi r^2$", "本文")
    pg = review.read_deck(str(out))[0]
    assert pg["title"] == r"答えは $S=\pi r^2$"                         # 画像にした数式入りのタイトルも、元の文字で読める
    assert pg["text"].splitlines() == [r"答えは $S=\pi r^2$", "本文"]     # ページ番号の「1」は入らない
    r = _review(["titles", str(out)])
    assert r.returncode == 0 and "P1" in r.stdout and "$S=" in r.stdout


FAKE = ("import json,sys; p=sys.stdin.read(); "
        "print(json.dumps({'findings':[{'where':'L2','kind':'誤り','problem':'年が違う','fix':'2013年の竜王戦だった。','urls':['https://example.org']}]"
        " if '2012年の竜王戦' in p else [], 'flow':'通る','missing':[],'summary':'ok'}, ensure_ascii=False))")


def test_review_gate_and_settle(tmp_path):
    """確かめる前は完成を書き出せない（終了コード 8）。指摘を閉じ、直した行を確かめ直すまで止まる"""
    w, pages = _work(tmp_path, ["1", "2"], dur=1.0)
    (w / "voice/master.wav").write_bytes(b"RIFF0000")
    cfg = {"voice": {"lines": [{"text": "回答は262人。"}, {"text": "2012年の竜王戦だった。"}]}}
    json.dump(cfg, open(w / "config.json", "w"), ensure_ascii=False)
    deck = _fact_deck(tmp_path)
    vid = [sys.executable, str(SCRIPTS / "deckvid.py"), str(w), str(pages), "-", str(tmp_path / "o.mp4")]
    r = subprocess.run(vid, capture_output=True, text=True, timeout=120)
    assert r.returncode == 8 and "review.py" in r.stderr                  # まだ確かめていない

    env = {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{FAKE}\""}
    r = _review(["codex", str(w), "--deck", str(deck), "--no-images"], env)
    assert r.returncode != 0 and "出典の控えが無い" in r.stderr           # 控えが無ければ確かめに出さない
    (w / "sources.md").write_text("- 262 人 | 回答の数 | 報告 | https://example.org\n- 2013 | 竜王戦の年 | 報道 | https://example.org\n",
                                  encoding="utf-8")
    r = _review(["codex", str(w), "--deck", str(deck), "--no-images"], env)
    assert r.returncode == 3 and "#1 L2 [誤り]" in r.stdout and "2012" in r.stdout    # 指摘 1 件と、控えに無い数字（2012）
    prompt = (w / "review/run-01/prompt.md").read_text(encoding="utf-8")
    assert "P1  2013年に始まった" in prompt and "L2. [場面 2] 2012年の竜王戦だった。" in prompt and "- 262 人" in prompt

    cfg["voice"]["lines"][1]["text"] = "2013年の竜王戦だった。"            # 文案どおりに直す
    json.dump(cfg, open(w / "config.json", "w"), ensure_ascii=False)
    r = _review(["settle", str(w), "1", "--note", "文案どおりに直した"])
    assert r.returncode == 3 and "確かめていない行 1 行（2）" in r.stdout   # 指摘は閉じたが、直した行はまだ確かめていない
    r = _review(["settle", str(w), "--lines", "2"])
    assert r.returncode != 0 and "--note" in r.stderr                      # 理由なしでは受け入れない
    r = _review(["codex", str(w), "--only-changed", "--no-images"], env)
    assert r.returncode == 0 and "確かめは済んでいる" in r.stdout
    p2 = (w / "review/run-02/prompt.md").read_text(encoding="utf-8")       # 前の回の指摘と扱いを、次の回の依頼文に載せる
    assert "## 前の回までの指摘" in p2 and "- #1 L2 [誤り] 年が違う → 扱い: 文案どおりに直した" in p2
    assert "前の回までの指摘" not in prompt                                 # 1 回目には無い
    assert "台本の行: 2。" in (w / "review/run-02/prompt.md").read_text(encoding="utf-8")
    import review
    assert review.problem(str(w)) is None                                  # 止まり所が開く

    cfg["voice"]["lines"].append({"text": "あとから足した行。"})            # あとから足した行は、また止まる
    json.dump(cfg, open(w / "config.json", "w"), ensure_ascii=False)
    json.dump(["1", "2", "2"], open(w / "slides.json", "w"))                # 足した行の場面と時刻も書く
    json.dump({"lines": [{"start": i * 1.0, "dur": 0.8} for i in range(3)]}, open(w / "voice/timing.json", "w"))
    assert "確かめていない行 1 行（3）" in review.problem(str(w))
    r = subprocess.run(vid, capture_output=True, text=True, timeout=120)
    assert r.returncode == 8 and "確かめていない行" in r.stderr
    r = _review(["skip", str(w), "試験"])
    assert r.returncode == 0 and "省いた" in r.stdout


def test_review_parses_answer_with_fences():
    import review
    d = review._parse('前置き\n```json\n{"findings": [], "flow": "", "missing": [], "summary": "ok"}\n```\n')
    assert d["summary"] == "ok" and review._parse("読めない答え") is None


def test_review_relative_dir_gives_reviewer_absolute_paths(tmp_path):
    """作業フォルダを相対パスで渡しても、確かめる役に渡すパス（答えの形・絵）は役の居場所から開ける"""
    (tmp_path / "w").mkdir()
    (tmp_path / "w/sources.md").write_text("- なし\n", encoding="utf-8")
    (tmp_path / "s.txt").write_text("数字の無い行。\n", encoding="utf-8")
    Image.new("RGB", (1920, 1080), "white").save(tmp_path / "extra.png")
    fake = ("import json,os; ims=os.environ['DECK_REVIEW_IMAGES'].split(chr(10)); "
            "ok=os.path.exists(os.environ['DECK_REVIEW_SCHEMA']) and all(os.path.exists(i) for i in ims) and len(ims)==1; "
            "print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'paths ok' if ok else 'paths broken'}))")
    r = _review(["codex", "w", "--script", "s.txt", "--image", "extra.png"], {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""},
                cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.load(open(tmp_path / "w/review/factcheck.json"))["runs"][0]["summary"] == "paths ok"


def test_review_page_hash_sees_arrow_direction(tmp_path):
    """字の無い図形（矢印）の向きを変えただけでも、ページは変わったと見る"""
    import review
    from pptx.util import Inches

    def deck(name, flip):
        p = pptx.Presentation()
        s = p.slides.add_slide(p.slide_layouts[6])
        s.shapes.add_textbox(Inches(1), Inches(1), Inches(3), Inches(1)).text_frame.text = "原因と結果"
        a, b = (Inches(1), Inches(5)) if not flip else (Inches(5), Inches(1))
        c = s.shapes.add_connector(1, a, Inches(3), b, Inches(3))
        c.line.width = Inches(0.05)
        p.save(tmp_path / name)
        return review.read_deck(str(tmp_path / name))[0]

    a, a2, b = deck("a.pptx", False), deck("a2.pptx", False), deck("b.pptx", True)
    assert a["text"] == b["text"] and review.page_hash(a) == review.page_hash(a2) != review.page_hash(b)


def test_review_prefers_config_script_over_old_file(tmp_path):
    """--script で確かめたあと、config.json に台本が入ったら、止まり所は config.json の台本を見る"""
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- なし\n", encoding="utf-8")
    (tmp_path / "s.txt").write_text("はじめの行。\n", encoding="utf-8")
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    r = _review(["codex", str(w), "--script", str(tmp_path / "s.txt")], {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""})
    assert r.returncode == 0 and review.problem(str(w)) is None
    json.dump({"voice": {"lines": [{"text": "はじめの行。"}, {"text": "確かめていない行。"}]}}, open(w / "config.json", "w"),
              ensure_ascii=False)
    assert "確かめていない行 1 行（2）" in review.problem(str(w))


def test_review_blocks_when_sources_or_deck_goes_missing(tmp_path):
    """確かめたあとで出典の控えや資料が消えたら、比べられないので通さない。渡し直せば戻る"""
    import review
    w = tmp_path / "w"
    w.mkdir()
    src = tmp_path / "sources.md"
    src.write_text("- 262 人 | 回答の数 | 報告 | https://example.org\n", encoding="utf-8")
    deck = _fact_deck(tmp_path, "回答は262人", "本文")
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    r = _review(["codex", str(w), "--deck", str(deck), "--sources", str(src), "--no-images"],
                {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""})
    assert r.returncode == 0 and review.problem(str(w)) is None
    moved = tmp_path / "moved.md"
    src.rename(moved)
    assert "出典の控えが見つからない" in review.problem(str(w))
    assert _review(["sources", str(w), "--sources", str(moved)]).returncode == 0 and review.problem(str(w)) is None
    deck.unlink()
    assert "資料が見つからない" in review.problem(str(w))


def test_review_page_hash_sees_picture_rotation(tmp_path):
    """同じ絵を回しただけ（絵のデータは同じ）でも、ページは変わったと見る"""
    import review
    from pptx.util import Inches
    Image.new("RGB", (200, 80), "black").save(tmp_path / "arrow.png")

    def deck(name, rot):
        p = pptx.Presentation()
        s = p.slides.add_slide(p.slide_layouts[6])
        pic = s.shapes.add_picture(str(tmp_path / "arrow.png"), Inches(1), Inches(1))
        pic.rotation = rot
        p.save(tmp_path / name)
        return review.read_deck(str(tmp_path / name))[0]

    a, a2, b = deck("a.pptx", 0), deck("a2.pptx", 0), deck("b.pptx", 180)
    assert review.page_hash(a) == review.page_hash(a2) != review.page_hash(b)


def test_review_page_hash_sees_chart_values(tmp_path):
    """グラフの数値だけを変えても、ページは変わったと見る（数値は図形とは別の部品にある）"""
    import review
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.util import Inches

    def deck(name, v):
        p = pptx.Presentation()
        s = p.slides.add_slide(p.slide_layouts[6])
        cd = CategoryChartData()
        cd.categories = ["前", "後"]
        cd.add_series("質", (1.0, v))
        s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(1), Inches(6), Inches(4), cd)
        p.save(tmp_path / name)
        return review.read_deck(str(tmp_path / name))[0]

    a, a2, b = deck("a.pptx", 2.0), deck("a2.pptx", 2.0), deck("b.pptx", 3.0)
    assert review.page_hash(a) == review.page_hash(a2) != review.page_hash(b)


def test_review_page_hash_sees_group_rotation(tmp_path):
    """グループごと回した図（回転はグループの側に付く）でも、ページは変わったと見る"""
    import review
    from pptx.util import Inches

    def deck(name, rot):
        p = pptx.Presentation()
        s = p.slides.add_slide(p.slide_layouts[6])
        g = s.shapes.add_group_shape()
        g.shapes.add_connector(1, Inches(1), Inches(3), Inches(5), Inches(3))
        g.rotation = rot
        p.save(tmp_path / name)
        return review.read_deck(str(tmp_path / name))[0]

    a, a2, b = deck("a.pptx", 0), deck("a2.pptx", 0), deck("b.pptx", 180)
    assert review.page_hash(a) == review.page_hash(a2) != review.page_hash(b)


def test_review_source_ledger_change_needs_recheck(tmp_path):
    """確かめのあとで出典の控えに行を足したら、その行を確かめるまで通さない（数字を足すだけで照合を通させない）"""
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- 262 人 | 回答の数 | 報告 | https://example.org\n", encoding="utf-8")
    json.dump({"voice": {"lines": [{"text": "回答は262人。"}, {"text": "2013年の竜王戦だった。"}]}}, open(w / "config.json", "w"),
              ensure_ascii=False)
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    env = {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""}
    assert _review(["codex", str(w)], env).returncode == 3
    assert "出典の控えに無い数字 1 個" in review.problem(str(w))
    with open(w / "sources.md", "a", encoding="utf-8") as f:
        f.write("- 2013 | 竜王戦の年 | 関係の無いページ | https://example.org/unrelated\n")
    assert "足した・変えた出典の控え 1 行" in review.problem(str(w))        # 数字は控えに入ったが、足した行はまだ確かめていない
    r = _review(["codex", str(w), "--only-changed"], env)
    assert r.returncode == 0 and "- 2013 | 竜王戦の年" in (w / "review/run-02/prompt.md").read_text(encoding="utf-8").split("足した・変えた行")[1]
    assert review.problem(str(w)) is None
    with open(w / "sources.md", "a", encoding="utf-8") as f:
        f.write("（書式の直し）\n")
    assert review.problem(str(w)) is not None
    assert _review(["settle", str(w), "--sources", "--note", "書式を直しただけ"]).returncode == 0


def test_review_rejects_page_images_older_than_deck(tmp_path):
    """資料を直したあと、絵を作り直さずに確かめに出すと止まる（役が古い図を見て、新しい資料が確かめ済みになるのを防ぐ）"""
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- 262 人、2013 | 回答の数、年 | 報告 | https://example.org\n", encoding="utf-8")
    deck = _fact_deck(tmp_path, "2013年に始まった", "回答は262人")
    pages = tmp_path / "pg"
    pages.mkdir()
    Image.new("RGB", (1920, 1080), "white").save(pages / "s-01.png")
    json.dump({"pages": [review.page_hash(p) for p in review.read_deck(str(deck))],
               "png": [review.file_hash(str(pages / "s-01.png"))]}, open(pages / "pages.stamp.json", "w"))
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    env = {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""}
    assert _review(["codex", str(w), "--deck", str(deck), "--pages", str(pages)], env).returncode == 0
    deck2 = _fact_deck(tmp_path, "2013年に始まった", "回答は262人だった")            # 資料を直したが、絵はそのまま
    r = _review(["codex", str(w), "--deck", str(deck2), "--pages", str(pages), "--only-changed"], env)
    assert r.returncode != 0 and "pages.py を流し直して" in r.stderr
    assert "確かめていないページ 1 枚" in review.problem(str(w))                  # 確かめ済みにはなっていない


def test_review_gate_checks_the_pages_being_exported(tmp_path):
    """書き出しに使うページの絵が、確かめた資料の物でなければ止まる（台本だけ確かめた・別の資料の絵・あとで差し替えた絵）"""
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- 262 人、2013 | 回答の数、年 | 報告 | https://example.org\n", encoding="utf-8")
    json.dump({"voice": {"lines": [{"text": "回答は262人。"}]}}, open(w / "config.json", "w"), ensure_ascii=False)
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    env = {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""}
    deck = _fact_deck(tmp_path, "2013年に始まった", "回答は262人")
    pages = tmp_path / "pg"
    pages.mkdir()
    Image.new("RGB", (1920, 1080), "white").save(pages / "s-01.png")

    def stamp(d):
        json.dump({"pages": [review.page_hash(p) for p in review.read_deck(str(d))],
                   "png": [review.file_hash(str(pages / "s-01.png"))]}, open(pages / "pages.stamp.json", "w"))

    assert _review(["codex", str(w)], env).returncode == 0                 # 台本だけを確かめた（資料は渡していない）
    assert review.problem(str(w)) is None
    assert "記録が無い" in review.problem(str(w), str(pages))               # 絵の出どころが分からない
    stamp(deck)
    assert "確かめていない資料から作ったページの絵 1 枚" in review.problem(str(w), str(pages))
    assert _review(["codex", str(w), "--deck", str(deck), "--pages", str(pages), "--only-changed"], env).returncode == 0
    assert review.problem(str(w), str(pages)) is None                       # 資料も確かめたので通る
    Image.new("RGB", (1920, 1080), "gray").save(pages / "s-02.png")         # 記録に無い絵を足した
    assert "記録に無いページの絵 1 枚（2）" in review.problem(str(w), str(pages))
    (pages / "s-02.png").unlink()
    Image.new("RGB", (1920, 1080), "black").save(pages / "s-01.png")        # 絵をあとで差し替えた
    assert "変わったページの絵 1 枚" in review.problem(str(w), str(pages))
    deck2 = _fact_deck(tmp_path, "2013年に始まった", "回答は262人だった")
    json.dump({"pages": [review.page_hash(p) for p in review.read_deck(str(deck2))],
               "png": ["0" * 16]}, open(pages / "pages.stamp.json", "w"))    # 資料の指紋は合うが、絵は記録と違う
    r = _review(["codex", str(w), "--deck", str(deck2), "--pages", str(pages), "--only-changed"], env)
    assert r.returncode != 0 and "pages.py を流し直して" in r.stderr           # 差し替えた絵は、確かめにも出せない


def test_review_page_hash_sees_background_and_master(tmp_path):
    """背景の絵やマスターに置いた物を変えても、ページは変わったと見る"""
    import review
    from pptx.util import Inches
    Image.new("RGB", (64, 36), "white").save(tmp_path / "w.png")
    Image.new("RGB", (64, 36), "black").save(tmp_path / "k.png")

    def deck(name, bg=None, master_text=None):
        p = pptx.Presentation()
        s = p.slides.add_slide(p.slide_layouts[6])
        s.shapes.add_textbox(Inches(1), Inches(1), Inches(3), Inches(1)).text_frame.text = "本文"
        if bg:                                               # 背景を絵で塗る
            rid = s.part.relate_to(s.part.package.get_or_add_image_part(str(tmp_path / bg)), "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
            from lxml import etree
            ns = "xmlns:p='http://schemas.openxmlformats.org/presentationml/2006/main' xmlns:a='http://schemas.openxmlformats.org/drawingml/2006/main' xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships'"
            s._element.cSld.insert(0, etree.fromstring(f"<p:bg {ns}><p:bgPr><a:blipFill><a:blip r:embed='{rid}'/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>"))
        if master_text:
            p.slide_master.placeholders[0].text_frame.text = master_text       # マスターの箱の文字を変える
        p.save(tmp_path / name)
        return review.page_hash(review.read_deck(str(tmp_path / name))[0])

    assert deck("a.pptx", "w.png") == deck("a2.pptx", "w.png") != deck("b.pptx", "k.png")
    assert deck("c.pptx") != deck("d.pptx", master_text="社外秘")


def test_review_scene_reassignment_needs_recheck(tmp_path):
    """行の文が同じでも、見せる場面の割り当て（slides.json）を入れ替えたら、その行は確かめ直す"""
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- なし\n", encoding="utf-8")
    json.dump({"voice": {"lines": [{"text": "はじめの行。"}, {"text": "次の行。"}, {"text": "三つ目の行。"}]}}, open(w / "config.json", "w"),
              ensure_ascii=False)
    json.dump(["1", "2", "2"], open(w / "slides.json", "w"))
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    assert _review(["codex", str(w)], {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""}).returncode == 0
    assert review.problem(str(w)) is None
    json.dump(["2", "1", "2"], open(w / "slides.json", "w"))
    assert "確かめていない行 2 行（1, 2）" in review.problem(str(w))


def test_review_scene_to_page_mapping_change_needs_recheck(tmp_path):
    """行も場面の名前も同じでも、場面とページの対応（pages.json）を入れ替えたら、別の図と組むことになるので確かめ直す"""
    import deckkit as K
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- なし\n", encoding="utf-8")
    json.dump({"voice": {"lines": [{"text": "猫の話。"}, {"text": "犬の話。"}]}}, open(w / "config.json", "w"), ensure_ascii=False)
    json.dump(["cats", "dogs"], open(w / "slides.json", "w"))
    p = K.new_deck()
    for t in ("猫", "犬"):
        K.header(K.blank(p), t, None, None)
    deck = tmp_path / "two.pptx"
    p.save(deck)
    pages = tmp_path / "pg"
    pages.mkdir()
    for n in (1, 2):
        Image.new("RGB", (1920, 1080), (n * 80,) * 3).save(pages / f"s-{n:02d}.png")
    json.dump({"pages": [review.page_hash(x) for x in review.read_deck(str(deck))],
               "png": [review.file_hash(str(pages / f"s-{n:02d}.png")) for n in (1, 2)]}, open(pages / "pages.stamp.json", "w"))
    json.dump(["cats", "dogs"], open(pages / "pages.json", "w"))
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    env = {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""}
    assert _review(["codex", str(w), "--deck", str(deck), "--pages", str(pages)], env).returncode == 0
    assert review.problem(str(w), str(pages)) is None
    json.dump(["dogs", "cats"], open(pages / "pages.json", "w"))            # 名前とページの対応だけを入れ替えた
    assert "確かめていない行 2 行（1, 2）" in review.problem(str(w), str(pages))
    assert _review(["codex", str(w), "--pages", str(pages), "--only-changed"], env).returncode == 0
    assert review.problem(str(w), str(pages)) is None
    prompt = (w / "review/run-02/prompt.md").read_text(encoding="utf-8")
    assert "L1. [場面 cats → P2] 猫の話。" in prompt and "P1（資料の 1 ページ目）" in prompt    # 組み合わせと、組むページの絵を渡す
    # 並べ替えた資料から作った絵で書き出す（pages.json は無し、場面は番号）: 行と組むページが変わるので止まる
    json.dump(["1", "2"], open(w / "slides.json", "w"))
    (pages / "pages.json").unlink()
    assert _review(["codex", str(w), "--pages", str(pages), "--only-changed"], env).returncode == 0
    assert review.problem(str(w), str(pages)) is None
    st = json.load(open(pages / "pages.stamp.json"))
    st["pages"].reverse()
    json.dump(st, open(pages / "pages.stamp.json", "w"))
    assert "確かめていない行 2 行（1, 2）" in review.problem(str(w), str(pages))


def test_review_settle_and_gate_resolve_scene_names_the_same_way(tmp_path):
    """名前つきの場面: ページの置き場を渡さない settle と、置き場を渡す止まり所が、同じ pages.json（資料の隣）に行き着く"""
    import deckkit as K
    import review
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- なし\n", encoding="utf-8")
    json.dump({"voice": {"lines": [{"text": "猫の話。"}, {"text": "犬の話。"}]}}, open(w / "config.json", "w"), ensure_ascii=False)
    json.dump(["cats", "dogs"], open(w / "slides.json", "w"))
    p = K.new_deck()
    for t in ("猫", "犬"):
        K.header(K.blank(p), t, None, None)
    deck = w / "two.pptx"
    p.save(deck)
    json.dump(["cats", "dogs"], open(w / "pages.json", "w"))                # build が資料の隣に書く表
    pages = tmp_path / "pg"
    pages.mkdir()
    for n in (1, 2):
        Image.new("RGB", (1920, 1080), (n * 80,) * 3).save(pages / f"s-{n:02d}.png")
    json.dump({"pages": [review.page_hash(x) for x in review.read_deck(str(deck))],
               "png": [review.file_hash(str(pages / f"s-{n:02d}.png")) for n in (1, 2)]}, open(pages / "pages.stamp.json", "w"))
    shutil.copy(w / "pages.json", pages / "pages.json")
    fake = "import json; print(json.dumps({'findings':[],'flow':'','missing':[],'summary':'ok'}))"
    env = {"DECK_REVIEW_CMD": f"{sys.executable} -c \"{fake}\""}
    assert _review(["codex", str(w), "--deck", str(deck), "--no-images"], env).returncode == 0   # 置き場を覚えない確かめ方
    assert review.problem(str(w)) is None
    assert review.problem(str(w), str(pages)) is None                       # 置き場を渡しても同じ行の指紋になる
    (pages / "pages.json").unlink()                                         # 置き場の表を消すと、書き出しは名前を引けない
    assert "確かめていない行 2 行（1, 2）" in review.problem(str(w), str(pages))   # 資料の隣の表では通さない（書き出しと同じ引き方）


def test_review_passes_effort_to_codex_and_records_what_ran(tmp_path):
    """codex に推論の強さを渡し、実際に動いたモデルと強さ（Codex の記録の先頭）を確かめの記録に残す"""
    w = tmp_path / "w"
    w.mkdir()
    (w / "sources.md").write_text("- なし\n", encoding="utf-8")
    (tmp_path / "s.txt").write_text("数字の無い行。\n", encoding="utf-8")
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    fake = bin_ / "codex"                                   # 引数を見て、Codex の記録の先頭と同じ形の行を出す偽物
    fake.write_text(f"""#!{sys.executable}
import json, re, sys
a = sys.argv[1:]
eff = next((re.search(r'model_reasoning_effort="(.*)"', a[i + 1]).group(1) for i, x in enumerate(a) if x == "-c"), "none")
model = a[a.index("-m") + 1] if "-m" in a else "default-model"
print("OpenAI Codex vX\\n--------\\nmodel: " + model + "\\nreasoning effort: " + eff)
json.dump({{"findings": [], "flow": "", "missing": [], "summary": "ok"}}, open(a[a.index("-o") + 1], "w"))
""", encoding="utf-8")
    fake.chmod(0o755)
    env = {"PATH": str(bin_) + os.pathsep + os.environ["PATH"], "DECK_REVIEW_CMD": "", "DECK_REVIEW_EFFORT": "", "DECK_REVIEW_MODEL": ""}
    r = _review(["codex", str(w), "--script", str(tmp_path / "s.txt")], env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "codex（default-model、推論の強さ medium）" in r.stdout          # 既定は medium
    (tmp_path / "s.txt").write_text("数字の無い行。\nもう 1 行。\n", encoding="utf-8")
    r = _review(["codex", str(w), "--only-changed"], {**env, "DECK_REVIEW_EFFORT": "high", "DECK_REVIEW_MODEL": "m-x"})
    assert r.returncode == 0 and "codex（m-x、推論の強さ high）" in r.stdout
    by = [x["by"] for x in json.load(open(w / "review/factcheck.json"))["runs"]]
    assert by == ["codex（default-model、推論の強さ medium）", "codex（m-x、推論の強さ high）"]
