#!/bin/bash
# Render all frames in 2 parallel chunks (resumable: existing frames are skipped).
cd "$(dirname "$0")"
N=$(python3 -c "print(int(round(35*12)))")
python3 build_scene.py --frames 1-210 > render/log_a.txt 2>&1 &
python3 build_scene.py --frames 211-$N > render/log_b.txt 2>&1 &
wait
echo done
