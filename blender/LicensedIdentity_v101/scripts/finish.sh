#!/bin/bash
# finish.sh PREVIEW_DIR WORDS.json VO.mp3 OUTDIR
# 1) captioned 540x960 30 fps preview MP4 with VO  2) 2K (1440x2560) lanczos+unsharp upscale, captions drawn AFTER scaling (<=95 MB)
set -e
P=${1%/}; W=$2; VO=$3; O=${4%/}; H=$(dirname "$0"); FONT=$H/../../assets/fonts/Montserrat-ExtraBold.ttf
mkdir -p "$O"
rm -rf "$O/cap540" "$O/up2k" "$O/cap2k" "$O/clean"
# DELOGO=1: frames rendered with the preview.py frame-number stamp (bottom-left box, 540x960) -> remove it before
# anything else (the client preview never shows a burn-in). New renders use PREVIEW_STAMP=0 and need no pass.
if [ "${DELOGO:-0}" = "1" ]; then
  mkdir -p "$O/clean"
  ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$P/f_*.jpg" -vf "delogo=x=1:y=928:w=148:h=31" -q:v 2 -start_number 0 "$O/clean/c_%05d.jpg"
  python3 - "$P" "$O/clean" <<'PY'
import os, sys
src = sorted(f for f in os.listdir(sys.argv[1]) if f.startswith("f_") and f.endswith(".jpg"))
cl = sorted(f for f in os.listdir(sys.argv[2]) if f.startswith("c_"))
assert len(src) == len(cl)
for a, b in zip(src, cl): os.rename(os.path.join(sys.argv[2], b), os.path.join(sys.argv[2], a))
PY
  P="$O/clean"
fi
python3 "$H/captions.py" "$W" "$P" "$O/cap540" "$FONT" 2
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$O/cap540/f_*.jpg" -i "$VO" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "$O/LicensedIdentity_v101_preview_540x960.mp4"
mkdir -p "$O/up2k"
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$P/f_*.jpg" -vf "scale=1440:2560:flags=lanczos,unsharp=5:5:0.8:5:5:0.0" -q:v 2 -start_number 0 "$O/up2k/u_%05d.jpg"
# rename to film frame numbers so captions.py can time them
python3 - "$P" "$O/up2k" <<'PY'
import os, sys
src = sorted(f for f in os.listdir(sys.argv[1]) if f.startswith("f_") and f.endswith(".jpg"))
up = sorted(f for f in os.listdir(sys.argv[2]) if f.startswith("u_"))
for a, b in zip(src, up): os.rename(os.path.join(sys.argv[2], b), os.path.join(sys.argv[2], a))
PY
python3 "$H/captions.py" "$W" "$O/up2k" "$O/cap2k" "$FONT" 2
for crf in 20 22 24 26 28; do
  ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$O/cap2k/f_*.jpg" -i "$VO" -c:v libx264 -crf $crf -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "$O/LicensedIdentity_v101_2K_1440x2560.mp4"
  sz=$(stat -c %s "$O/LicensedIdentity_v101_2K_1440x2560.mp4"); echo "2K crf $crf -> $((sz/1048576)) MB"
  [ $sz -le 99614720 ] && break
done
rm -rf "$O/up2k" "$O/clean"
echo FINISH_DONE
