#!/usr/bin/env bash
# After all 4 segments exist: lossless join -> frames, mix, captions, credit, 540 preview + 2K. usage: finish.sh WORKDIR
set -e; cd "$(dirname "$0")/.."; W=$1; mkdir -p $W
bash scripts/join_segments.sh $W/frames
python3 scripts/mix_sfx.py sfx WTF-004_v203_VO.mp3 $W/mix.wav
python3 scripts/captions.py WTF-004_v203_VO.words.json $W/caps > /dev/null
python3 scripts/credit_overlay.py $W/caps > /dev/null
bash scripts/assemble_preview.sh $W/frames $W/caps $W/mix.wav WTF-004_v203_preview.mp4 540
bash scripts/assemble_preview.sh $W/frames $W/caps $W/mix.wav WTF-004_v203_2K.mp4 1440
ls -la WTF-004_v203_preview.mp4 WTF-004_v203_2K.mp4
