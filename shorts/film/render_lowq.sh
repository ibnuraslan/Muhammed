#!/bin/bash
# Fast low-quality preview render (360x640, upscaled at assembly).
cd "$(dirname "$0")"
python3 build_scene.py --lowq --out render_lowq --frames 1-186 > render_lowq/log_a.txt 2>&1 &
python3 build_scene.py --lowq --out render_lowq --frames 187-372 > render_lowq/log_b.txt 2>&1 &
wait
echo done
