#!/bin/bash
# Render every base shot of a part, one Blender process per shot (sets are cached after the first build).
#   SCRATCH=<dir> OUT=<dir> ./run_part.sh 1 [only-these-ids...]
P=$1; shift
cd "$(dirname "$0")"
IDS="$@"
if [ -z "$IDS" ]; then
  IDS=$(python3 -c "
import json; d=json.load(open('../shots/shots.json'))['$P']['rows']
src=open('sb_p$P.py').read()
print(' '.join(r['id'] for r in d if r['kind']!='2D' and (not r['id'][-1].isalpha() or ('def '+r['id'].replace('-','_')+'(') in src)))")
fi
for id in $IDS; do
  python sb.py $id > "$OUT/log_$id.txt" 2>&1
  grep -E "^LUMA|^SHOT|^CLIP|Error|Traceback" "$OUT/log_$id.txt" | tr '\n' ' '; echo
done
