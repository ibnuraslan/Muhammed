#!/bin/bash
# collect_frames.sh OUTDIR : symlink every rendered preview frame (all segment frame folders) into one folder, report gaps
set -e
OUT=$1; HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$OUT"; rm -f "$OUT"/f_*.jpg
for f in "$HERE"/segments/frames_*/f_*.jpg; do ln -sf "$f" "$OUT/$(basename $f)"; done
python3 - "$OUT" <<'PY'
import os, sys
have = {int(f[2:6]) for f in os.listdir(sys.argv[1]) if f.startswith('f_')}
miss = [f for f in range(1, 1801, 2) if f not in have]
print('FRAMES', len(have), 'missing', len(miss), miss[:20])
PY
