#!/bin/bash
# frames dir -> final preview MP4: remove any burned-in frame stamp, contrast grade, captions, VO + SFX mix
set -e
F=$1; OUT=$2; SFX=$3; VO=$4; S=$(dirname "$0")
python3 $S/destamp.py $F
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$F/f_*.jpg" -vf "eq=contrast=1.32:brightness=-0.05:gamma=0.9:saturation=1.05" -c:v libx264 -crf 18 -pix_fmt yuv420p $F/graded.mp4
python3 $S/captions.py $F/graded.mp4 $F/captioned.mp4
python3 $S/mix_audio.py $F/captioned.mp4 $VO $SFX $OUT
