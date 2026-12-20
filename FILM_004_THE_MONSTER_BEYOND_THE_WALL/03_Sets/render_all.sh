#!/bin/bash
# Final stills, one Blender process at a time: review/sets/shot_<id>.png at 1920x1080.
#   SAMPLES=32 ./render_all.sh            (from 03_Sets/)
cd "$(dirname "$0")"
export SAMPLES=${SAMPLES:-32} PCT=${PCT:-100}
for s in build_valley.py build_forest_road.py build_monument.py build_settlement.py; do
  ./run.sh $s 2>&1 | grep -E "RENDERED|Error|Traceback"
done
