"""資料（pptx）の文字を検査する。組版の決まりに反する所を並べる。
  E（止める）: 数字と日本語の間の半角空白、制御文字（非 raw の文字列で化けた \\t・\\f など）、残った $（数式を組めていない）、
              「√」の字（根号は $\\sqrt{x}$ で組む）
  W（目で見る）: x^2・x_1 のような書き方、π(x)・ζ(s)・log x のような式らしい並び（$...$ で組むか確かめる）
使い方: decklint.py <資料.pptx> [--json]   E があれば終了コード 3"""
import json
import os
import re
import sys

from pptx import Presentation

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from mixtext import _CJK, _BAD  # noqa: E402

RULES = [
    ("E", "数字と日本語の間に空白", re.compile(r"[0-9%％] +" + _CJK + "|" + _CJK + r" +[0-9]")),
    ("E", "制御文字（LaTeX の命令を r\"...\" でない文字列に書いて化けた）", _BAD),
    ("E", "$ が残っている（数式を組めていない）", re.compile(r"\$")),
    ("E", "「√」の字（根号は $\\sqrt{x}$ で組む）", re.compile("√")),
    ("W", "^ か _ の式の書き方（$...$ で組むか確かめる）", re.compile(r"[A-Za-z0-9)][\^_][A-Za-z0-9{(]")),
    ("W", "式らしい並び（π(x)・ζ(s)・log x など。$...$ で組むか確かめる）",
     re.compile(r"[πζσΛλμφψΓΔΣ]\s?\(|\blog\s?[a-zA-Z]|\b[a-zA-Z]\s?[<>≤≥=]\s?[0-9a-zA-Z]")),
]


def _texts(shapes):
    for sh in shapes:
        if sh.shape_type == 6:                       # グループ
            yield from _texts(sh.shapes)
            continue
        if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                yield "".join(r.text for r in p.runs)
        if getattr(sh, "has_table", False) and sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    for p in c.text_frame.paragraphs:
                        yield "".join(r.text for r in p.runs)


def lint(path):
    out = []
    for n, slide in enumerate(Presentation(path).slides, 1):
        for t in _texts(slide.shapes):
            for lv, msg, rx in RULES:
                for m in rx.finditer(t):
                    a, b = max(m.start() - 8, 0), min(m.end() + 8, len(t))
                    out.append({"page": n, "level": lv, "rule": msg, "at": repr(t[a:b])[1:-1]})
    return out


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    res = lint(argv[0])
    if "--json" in argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res:
            print(f"{r['level']} p{r['page']:>2}  {r['rule']}:  …{r['at']}…")
        ne = sum(r["level"] == "E" for r in res)
        print(f"decklint: E {ne} 件、W {len(res) - ne} 件")
    return 3 if any(r["level"] == "E" for r in res) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
