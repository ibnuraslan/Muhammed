#!/bin/bash
# final_preview.sh: merge the rendered preview frame folders (later folders override earlier ones, so the re-rendered
# ranges win; v202 reuses the v201 frames where MAIN is off screen and the camera is unchanged), make one lossless 30 fps master, then the captioned preview with the VO+SFX mix and a 2K upscale.
set -e
cd "$(dirname "$0")/.."
T=$(mktemp -d)
for d in ../WTF-022_v201/frames_1_1050 ../WTF-022_v201/frames_1051_2100 ../WTF-022_v201/frames_1069_1303 ../WTF-022_v201/frames_1304_1461 frames_v202; do
  [ -d $d ] && for f in $d/f_*.jpg; do ln -sf "$(readlink -f $f)" $T/$(basename $f); done
done
i=0; L=$(mktemp -d); for f in $(ls $T/f_*.jpg | sort); do i=$((i+1)); ln -s "$(readlink -f $f)" $L/s_$(printf %05d $i).jpg; done
echo "frames: $i (expect 1050)"
mkdir -p segments
ffmpeg -v error -y -framerate 30 -i $L/s_%05d.jpg -c:v ffv1 -level 3 -pix_fmt yuv444p segments/master_540.mkv
python3 scripts/mix_sfx.py vo/WTF-022_VO.mp3 /tmp/wtf022_mix.wav
python3 scripts/captions.py vo/words.json /tmp/wtf022_caps > /dev/null
scripts/assemble.sh WTF-022_v202_preview.mp4 /tmp/wtf022_caps /tmp/wtf022_mix.wav 540 18 -- segments/master_540.mkv
scripts/assemble.sh WTF-022_v202_2K.mp4 /tmp/wtf022_caps /tmp/wtf022_mix.wav 1440 20 -- segments/master_540.mkv
rm -rf $T $L; ls -la WTF-022_v202_preview.mp4 WTF-022_v202_2K.mp4
