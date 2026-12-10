#!/bin/bash
# scan_par.sh in.blend out.json [f0] [f1] : finger_scan.py over 4 parallel frame chunks, merged
IN=$1; OUT=$2; F0=${3:-1}; F1=${4:-1751}; D=$(dirname "$0")
N=4; L=$(( (F1 - F0 + N) / N )); pids=()
for i in $(seq 0 $((N-1))); do a=$((F0 + i*L)); b=$((a + L - 1)); [ $b -gt $F1 ] && b=$F1
  /opt/bin/blender -b "$IN" --python "$D/finger_scan.py" -- "$OUT.part$i" 1 $a $b > "$OUT.log$i" 2>&1 & pids+=($!); done
wait "${pids[@]}"
python3 -c "
import json,sys
r=[]
for i in range($N): r+=json.load(open('$OUT.part%d'%i))
json.dump(r,open('$OUT','w'))
ins=[x for x in r if x['d_mm']<0]; near=[x for x in r if 3<x['d_mm']<8]; ok=[x for x in r if 0<=x['d_mm']<=3]
print('SCAN %s: contact-ok %d INSIDE %d NEAR %d' % ('$OUT', len(ok), len(ins), len(near)))"
