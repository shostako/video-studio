"""reading_check.py — 声の読みを、字幕の読みと音素で比べる（読み・アクセントの自動検査の 2 段目）。

  vm voice <作業フォルダ> reading [行番号 ...]    （voice.py から呼ぶ）

  1. 基準の文: say の中で仮名に開いた語を字幕の漢字に戻した文（英字を仮名にした所・用語辞書どおりの開きは say のまま）。
     say を書いた人の誤り（色は→いろは）も、基準の側には入らない
  2. 基準の文を読み手の見本（pyopenjtalk、ojt.py）で音素にする。声は音素の CTC モデル（phonemes.py）で書き起こす
  3. 音素の並びを編集距離で突き合わせ、食い違いのある語を出す
     - misread  基準とも say の読みとも違う（漢字のまま 表 を おもて と読んだ）
     - minor    基準とも say とも違うが、違いが 1 音だけ（ぎょ→りょ）。書き起こしの誤りのことが多いので、数だけ出す
     - say      say の読みどおりだが、字幕の読み（見本）と違う（いろは と書いたので いろは と読んだ）。
                見本の読みが誤っている語（何人→なにニン）でも出るので、say が正しければその語を用語辞書に足す
用語辞書の語は、辞書の読みを基準にする（読みの割れる語は作業フォルダの辞書 config.voice.terms に、その動画での読みを書く）。
長音（えい・えー、おう・おー）、母音の長短、無声化、ゆう・いう は同じ音として扱う（norm）。
misread に「!」（聴いて確かめる）、say に「?」（say と見本のどちらの読みが正しいかを決める。耳は要らない）を付ける。
見本は読みの割れる漢字を取り違える（表→おもて、描く→えがく、札→さつ）。声が正しければ、その語を用語辞書に足すと次から出ない。
"""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "video-scene", "scripts"))
import say_lint as SL  # noqa: E402


def reference_text(text, say, terms=()):
    """読みの基準にする文。say が無ければ字幕（の空白を除いた物）。"""
    t, _ = SL._strip_spaces(text)
    if not say: return t
    s, _ = SL._strip_spaces(say)
    opens = [f for f in SL.lint_line(text, say, terms, use_reader=False) if f.kind == "open"]
    return SL._revert_opens(s, opens)[0] if opens else s


def _term_runs(nodes, want):
    """辞書の語に当たる見本の語の並び [(始め, 終わり, 辞書の語)]。1 つの語だけでなく、続いた語の連なりが辞書の語と同じ所も取る
    （リーマン予想 → リーマン・予想）。長い方を先に取り、取った所は重ねない（リーマン予想 の中の リーマン は取らない）。"""
    out, k = [], 0
    while k < len(nodes):
        hit = None
        if nodes[k]["start"] is not None:
            s_, j = "", k
            while j < len(nodes) and nodes[j]["start"] is not None and (j == k or nodes[j]["start"] == nodes[j - 1]["end"]):
                s_ += nodes[j]["string"]
                if s_ in want: hit = (j, s_)
                if not any(w.startswith(s_) for w in want): break
                j += 1
        if hit:
            j, w = hit
            out.append((nodes[k]["start"], nodes[j]["end"], w)); k = j + 1
        else:
            k += 1
    return out


def apply_terms(an, ref, terms, spans=False):
    """用語辞書の語は、辞書の読みを基準にする。見本の語（node）か、続いた語の連なりがまるごと辞書の語と同じ所だけを仮名に置き換えた文を返す
    （「行」を登録しても「行く」の 行 は置き換えない。「リーマン予想」は リーマン・予想 の 2 語にまたがっても置き換える）。置き換えが無ければ None。
    spans=True なら (文, [(置き換えた文の中の始め, 終わり, 辞書の語), ...]) を返す（高さの検査が、仮名にした所を辞書の語として扱うため）。"""
    if not terms: return (None, []) if spans else None
    want = {t.word: t.reading for t in terms}
    reps = _term_runs(an["nodes"], want)
    if not reps: return (None, []) if spans else None
    out, pos, k, where = [], 0, 0, []
    for a, b, w in reps:
        out.append(ref[pos:a]); k += a - pos
        r = want[w]; out.append(r); where.append((k, k + len(r), w)); k += len(r); pos = b
    text = "".join(out) + ref[pos:]
    return (text, where) if spans else text


def tokens(an):
    """見本の音素の並び [(音素, 語の番号)]。"""
    return [(p, m["node"]) for m in an["moras"] for p in m["phs"]]


def norm(ps):
    """比べるための音素の並び。書き起こしと見本の書き方の揺れをそろえる。ps は (音素, 札) の並びで、札（語の番号や声の位置）は持ち回る。
    - えい→ええ、おう→おお（長音の書き方）。続く同じ母音は 1 つに（長短は見ない。モデルは語末の「ティ」を「ティー」と出す）
    - ゆう→いう（「という」「言う」）、い＋や行の y を落とす（内圧 naiatsu と naiyatsu）"""
    ps = list(ps); out = []
    k = 0
    while k < len(ps):
        if [p for p, _ in ps[k:k + 3]] == ["y", "u", "u"]: out += [("i", ps[k][1]), ("u", ps[k + 2][1])]; k += 3; continue
        p, tag = ps[k]
        if p == "y" and out and out[-1][0] == "i" and k + 1 < len(ps) and ps[k + 1][0] in ("a", "u", "o"): k += 1; continue
        if out and ((p == "i" and out[-1][0] == "e") or (p == "u" and out[-1][0] == "o")): p = out[-1][0]
        if out and p in ("a", "i", "u", "e", "o") and p == out[-1][0]: k += 1; continue
        out.append((p, tag)); k += 1
    return out


def align(a, b):
    """編集距離で並べる。返り値は (i か None, j か None) の並び。"""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    i, j, out = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]): out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1: out.append((i - 1, None)); i -= 1
        else: out.append((None, j - 1)); j -= 1
    return out[::-1]


def _bad_tokens(pairs, a, b):
    """食い違いに関わる a の位置の集合と、挿入された b の位置をどの a に付けたか（{a の位置: [b の位置, ...]}）。
    挿入は次の a の位置（無ければ前）に付ける。"""
    bad, ins, pend, last = set(), {}, [], None
    for i, j in pairs:
        if i is None: pend.append(j); continue
        if j is None or a[i] != b[j] or pend: bad.add(i)
        if pend: ins.setdefault(i, []).extend(pend)
        pend = []; last = i
    if pend and last is not None: bad.add(last); ins.setdefault(last, []).extend(pend)
    return bad, ins


def check_line(text, say, heard, terms=()):
    """1 行の検査。heard は音素の並び（phonemes.hear の phones の 1 つ目の要素）。返り値は食い違いの並び。
    各要素: {kind, word, want（基準の音素）, got（声の音素）, h_span（声の音素の位置の範囲。heard の添字）,
            ref_span（基準の文の中の文字の範囲。基準の文は reference_text のあと apply_terms した物）}"""
    import ojt
    ref = reference_text(text, say, terms)
    ra = ojt.analyze(ref)
    ref2 = apply_terms(ra, ref, terms)
    if ref2: ref, ra = ref2, ojt.analyze(ref2)
    rt = norm(tokens(ra)); hh = norm([(p, j) for j, p in enumerate(heard)])
    rn, hn = [p for p, _ in rt], [p for p, _ in hh]
    pairs = align(rn, hn)
    bad, ins = _bad_tokens(pairs, rn, hn)
    if not bad: return []
    s_ = SL._strip_spaces(say)[0] if say else None
    sa = ojt.analyze(s_) if say and s_ != ref else None
    ops = SL._align(ref, s_) if sa else None
    if sa:
        st = norm(tokens(sa)); sn = [p for p, _ in st]
        spairs = align(sn, hn); sbad, sins = _bad_tokens(spairs, sn, hn)
        s_h = {i: j for i, j in spairs if i is not None}
    h_of = {i: j for i, j in pairs if i is not None}
    # 食い違いの語を、続く語ごとにまとめる
    nodes = sorted({rt[i][1] for i in bad})
    groups = []
    for k in nodes:
        if groups and k == groups[-1][-1] + 1: groups[-1].append(k)
        else: groups.append([k])
    out = []
    for g in groups:
        idx = [i for i, (_, k) in enumerate(rt) if k in g]
        hs = [h_of[i] for i in idx if h_of.get(i) is not None] + [j for i in idx for j in ins.get(i, [])]   # 語の前後に入った音も含める
        h_span = list(range(min(hs), max(hs) + 1)) if hs else []
        word = "".join(ra["nodes"][k]["string"] for k in g)
        want = " ".join(rn[i] for i in idx)
        got = " ".join(hn[j] for j in h_span)
        kind = "misread"
        if sa and h_span:
            # 「?」にするのは、語に当たる say の区間の音素と、声の音素が丸ごと同じときだけ（say の一部を落とした声は「!」）
            a_ = min(ra["nodes"][k]["start"] for k in g if ra["nodes"][k]["start"] is not None)
            b_ = max(ra["nodes"][k]["end"] for k in g if ra["nodes"][k]["end"] is not None)
            x, y = SL._t2s(ops, a_, False), SL._t2s(ops, b_, True)
            if x is not None and y is not None and y > x:
                _, _, sk = ojt.region(sa, x, y)
                T = [i for i, (_, k) in enumerate(st) if k in sk]
                # say の区間の音素が 1 つ残らず声と同じ（落ちも違いも挿入も無い）で、食い違いの声がその区間に収まる
                if T and not any(i in sbad for i in T) and set(h_span) <= {s_h[i] for i in T}: kind = "say"
        if kind == "misread":
            # 1 音だけの違い（ぎょ→りょ、つ→ず）は、書き起こしの誤りのことが多い（2026-11-15 に聞いた 5 か所は全部読みが正しかった）。
            # 本当の誤読は語の音がまるごと変わる（表→よもて）ので、2 音以上違うときだけ「!」にする
            ed = sum(1 for i, j in align(want.split(), got.split()) if i is None or j is None or want.split()[i] != got.split()[j])
            if ed < 2: kind = "minor"
        span = (hh[h_span[0]][1], hh[h_span[-1]][1]) if h_span else None
        cs = [ra["nodes"][k] for k in g if ra["nodes"][k]["start"] is not None]
        ref_span = (min(n["start"] for n in cs), max(n["end"] for n in cs)) if cs else None
        out.append({"kind": kind, "word": word, "want": want, "got": got, "h_span": span, "ref_span": ref_span})
    return out


def report(lines, phones, terms=()):
    """行番号 → 声の音素 [[音素, 始め, 終わり], ...] を受け取り、行ごとに検査して出す。「!」の数を返す。"""
    hard = soft = minor = 0
    for n, ph in phones.items():
        l = lines[n - 1]
        for r in check_line(l.get("text", ""), l.get("say"), [p for p, _, _ in ph], terms):
            t = f"{ph[r['h_span'][0]][1]:.2f}〜{ph[r['h_span'][1]][2]:.2f} 秒" if r["h_span"] else "声に無い"
            if r["kind"] == "minor":
                minor += 1; continue
            if r["kind"] == "misread":
                hard += 1; print(f"! 行{n}: {r['word']} の読みが違う（{t}）。字幕の読み [{r['want']}]、声 [{r['got']}]", flush=True)
            else:
                soft += 1; print(f"? 行{n}: {r['word']} は say の読みで読んだ（{t}）。字幕の読み [{r['want']}]、声 [{r['got']}]。say が正しければ用語辞書に足す", flush=True)
    print(f"読みの検査（{len(phones)} 行）: 「!」{hard} 件、「?」{soft} 件" + (f"、1 音だけの違い {minor} 件（書き起こしの誤りのことが多いので出さない）" if minor else ""), flush=True)
    if hard:
        print("  「!」は声を聴いて確かめる。見本が読みの割れる漢字を取り違えた所（表→おもて、描く→えがく）もある。"
              "誤読なら、その行を作り直すか、言い換える（仮名に開くと高さが崩れやすい。vm voice lint）", flush=True)
    return hard
