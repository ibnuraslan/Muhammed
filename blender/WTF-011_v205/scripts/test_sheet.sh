#!/bin/bash
# sheet.sh BLEND OUTDIR W SPP frames(comma)  -> 2 workers, then a labelled contact sheet OUTDIR/sheet.jpg
BL=$1; OUT=$2; W=$3; SPP=$4; FR=$5
B=/opt/blender/blender-5.2.2-linux-x64/blender; S=/home/user/Muhammed/blender/WTF-011_v201/scripts
rm -rf $OUT; mkdir -p $OUT
IFS=',' read -ra A <<< "$FR"; n=${#A[@]}; h=$(( (n+1)/2 ))
a=$(IFS=,; echo "${A[*]:0:$h}"); b=$(IFS=,; echo "${A[*]:$h}")
TS_THREADS=2 $B -b $BL --python $S/fastprev.py --python $S/testsheet.py -- $OUT $W $SPP $a > $OUT/w0.log 2>&1 &
[ -n "$b" ] && TS_THREADS=2 $B -b $BL --python $S/fastprev.py --python $S/testsheet.py -- $OUT $W $SPP $b > $OUT/w1.log 2>&1 &
wait
python3 - $OUT <<'PY'
import sys, glob, os
from PIL import Image, ImageDraw
d = sys.argv[1]; fs = sorted(glob.glob(d + '/f*.jpg')); ims = [Image.open(f) for f in fs]
w, h = ims[0].size; cols = 10; rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * h), (0, 0, 0)); D = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * w, (i // cols) * h; S.paste(im, (x, y)); D.rectangle([x, y, x + 46, y + 14], fill=(0, 0, 0)); D.text((x + 2, y + 1), os.path.basename(f)[1:5], fill=(255, 255, 0))
S.save(d + '/sheet.jpg', quality=85); print('SHEET', len(ims))
PY
