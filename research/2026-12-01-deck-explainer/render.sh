#!/bin/bash
# render.sh <pptx> <outdir> : PDF→PNG→3列の一覧
set -e
mkdir -p "$2"; rm -f "$2"/*.png "$2"/*.pdf
cp "$1" "$2/d.pptx"; cd "$2"
timeout 180 soffice --headless --convert-to pdf d.pptx >/dev/null 2>&1
pdftoppm -png -r 60 d.pdf s
python3 - <<PY
from PIL import Image; import glob
fs=sorted(glob.glob('s-*.png')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size
g=Image.new('RGB',(w*3,h*((len(ims)+2)//3)),'white')
for i,im in enumerate(ims): g.paste(im,((i%3)*w,(i//3)*h))
g.save('grid.png'); print(len(ims))
PY
