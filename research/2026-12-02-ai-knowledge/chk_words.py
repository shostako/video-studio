import sys, os
sys.path.insert(0, os.path.expanduser(os.environ.get("DECK_SCRIPTS") or "~/.claude/skills/deck-explainer/scripts"))
import deckvid, figs2
V = deckvid.Video(sys.argv[1], os.environ.get("AIK_PAGES", "v/pages"), "scenes.py")
for sg in V.seg:
    if sg["key"] in figs2.FIGS:
        S = V.scene(sg)
        for k in range(1, S.n + 1):
            figs2.FIGS[sg["key"]](S.le(k) - 0.05, S)
print("見つからない語:", len(figs2.MISS))
for m in figs2.MISS: print(m)
S = [V.scene(sg) for sg in V.seg if sg["key"] == "14b"][0]
for key in ("演習", "文献", "予想", "途中"):                      # 梯子の下の段。読まれる順に時刻が並ぶこと
    wt = figs2.word_time(S, 2, key)
    print(key, "見つからない" if wt is None else round(wt - S.ls(2), 2))
sys.exit(1 if figs2.MISS else 0)
