#!/bin/bash
# usage: OUT=dir ./run_sb.sh sb_p1.py P1-01 P1-02 ...   (one Blender process per shot)
source /root/render_env/env.sh
S=$1; shift
mkdir -p "$OUT/logs"
for sid in "$@"; do
  python3 "$S" "$sid" "$OUT" > "$OUT/logs/$sid.log" 2>&1
  echo "$sid $(grep -h '^LUMA' "$OUT/logs/$sid.log" | tail -1) $(grep -c Traceback "$OUT/logs/$sid.log")"
done
