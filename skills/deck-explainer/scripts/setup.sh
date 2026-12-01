#!/usr/bin/env bash
# setup.sh — deck-explainer の道具を入れる（機体ごとに初回だけ。何度実行してもよい）
#   setup.sh          足りないものを入れる（Python の部品だけ。LibreOffice・poppler・字形は入れ方を出す）
#   setup.sh --check  確かめるだけ。足りなければ終了コード 1
# 要るもの: video-scene の Python（~/.local/share/video-scene/venv）に python-pptx と matplotlib、
#           LibreOffice（soffice）、poppler-utils（pdftoppm）、ffmpeg、BIZ UDゴシック（BIZ-UDGothicR.ttc・B.ttc）。
#           声は video-mascot の vm voice で作る（video-mascot の setup.sh）。
set -uo pipefail
VS_HOME="${VIDEO_SCENE_HOME:-$HOME/.local/share/video-scene}"; PY="$VS_HOME/venv/bin/python"
[ -x "$PY" ] || [ ! -x "$VS_HOME/venv/Scripts/python.exe" ] || PY="$VS_HOME/venv/Scripts/python.exe"
CHECK=0; [ "${1-}" = "--check" ] && CHECK=1; ok=1; say() { printf '%s\n' "$*"; }

if [ -x "$PY" ]; then say "ok   video-scene の Python ($PY)"
else say "NG   video-scene の Python が無い（~/.claude/skills/video-scene/scripts/setup.sh を先に）"; exit 1; fi
for mod in "pptx:python-pptx>=1.0" "matplotlib:matplotlib>=3.8" "numpy:numpy" "PIL:pillow"; do
  m="${mod%%:*}"; pkg="${mod#*:}"
  if "$PY" -c "import $m" 2>/dev/null; then say "ok   $pkg"
  elif [ $CHECK -eq 1 ]; then say "NG   $pkg が無い"; ok=0
  else say "..   $pkg を入れる"; "$PY" -m pip install -q "$pkg" && say "ok   $pkg" || { say "NG   $pkg を入れられない"; ok=0; }; fi
done
for t in soffice pdftoppm ffmpeg ffprobe; do
  if command -v "$t" >/dev/null 2>&1; then say "ok   $t"
  else
    case "$t" in
      soffice) say "NG   LibreOffice が無い（Ubuntu: sudo apt install libreoffice-impress）" ;;
      pdftoppm) say "NG   pdftoppm が無い（Ubuntu: sudo apt install poppler-utils）" ;;
      *) say "NG   $t が無い（video-scene の setup.sh）" ;;
    esac
    ok=0
  fi
done
# 字形: mixtext（数式まじりの文字）と LibreOffice の両方が BIZ UDゴシックを使う。LibreOffice は fc-list で見える物しか使えない
F="$(fc-list : file family 2>/dev/null | grep "BIZ UDPGothic" | head -1 | cut -d: -f1)"
if [ -n "$F" ]; then say "ok   BIZ UDゴシック ($F)"
else
  say "NG   BIZ UDゴシックが無い。Ubuntu: sudo apt install fonts-morisawa-bizud-gothic"
  say "     （または Google Fonts の BIZ UDGothic / BIZ UDPGothic を ~/.local/share/fonts に置いて fc-cache -f。"
  say "      別の場所なら DECK_FONT_R・DECK_FONT_B で .ttc を指す）"
  ok=0
fi
[ $ok -eq 1 ] && say "deck-explainer: 準備 OK" || { say "deck-explainer: 足りない物がある"; exit 1; }
