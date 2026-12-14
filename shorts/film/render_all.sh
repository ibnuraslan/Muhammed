#!/bin/bash
# Render all frames in 2 parallel chunks (resumable: existing frames are skipped).
cd "$(dirname "$0")"
python3 build_scene.py --frames 1-186 > render/log_a.txt 2>&1 &
python3 build_scene.py --frames 187-372 > render/log_b.txt 2>&1 &
wait
echo done
