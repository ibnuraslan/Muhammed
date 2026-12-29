#!/bin/bash
# collect.sh OUT_DIR -> OUT_DIR/seg_1_2014.mkv: all 1007 preview frames (odd film frames 1..2013) in order.
# (v203) New renders come from segments/jpg_*.tar; the unchanged artery shots (A2 f495-699, A3 f777-865, S6 f1019-1509) are taken
# from the v201 lossless segments (v202 renders those frames identically; checked).
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; O=$(readlink -f $1); F=$O/frames; rm -rf $F; mkdir -p $F
# v203: start from the v202 frame tars, then the v203 renders override (later tars win)
V2=$HERE/../WTF-009_v202/segments
ORDER2="jpg_1_157 jpg_158_197 jpg_199_219 jpg_221_249 jpg_251_336 jpg_337_493 jpg_387_493 jpg_701_776 jpg_867_1018 jpg_1511_1761 jpg_1511_1699 jpg_1763_2014"
for n in $ORDER2; do t=$V2/$n.tar; if [ -f $t ]; then tar -xf $t -C $F; else echo "NO v202 $n"; fi; done
ORDER3="jpg_387_493 jpg_701_776 jpg_939_1080 jpg_1201_1290 jpg_1401_1460 jpg_1511_1761 jpg_1763_2014"
for n in $ORDER3; do t=$HERE/segments/$n.tar; if [ -f $t ]; then tar -xf $t -C $F; else echo "NO v203 $n"; fi; done
X=$(mktemp -d)
dec() { # seg start first last
  ffmpeg -v error -i $1 -start_number 0 $X/i_%04d.png
  for p in $X/i_*.png; do i=$(basename $p .png); i=$((10#${i#i_})); f=$(($2 + 2 * i)); [ $f -ge $3 ] && [ $f -le $4 ] && [ ! -f $F/f_$(printf %04d $f).jpg ] && ffmpeg -v error -y -i $p -q:v 2 $F/f_$(printf %04d $f).jpg; done
  rm -f $X/i_*.png; }
dec $HERE/../WTF-009_v201/segments/seg_1_503.mkv 1 495 503
dec $HERE/../WTF-009_v201/segments/seg_505_1007.mkv 505 505 699
dec $HERE/../WTF-009_v201/segments/seg_505_1007.mkv 505 777 865
dec $HERE/../WTF-009_v201/segments/seg_1009_1511.mkv 1009 1019 1509
rm -rf $X
N=$(ls $F/f_*.jpg | wc -l); echo "frames: $N (expect 1007)"
for f in $(seq 1 2 2013); do [ -f $F/f_$(printf %04d $f).jpg ] || echo "MISSING $f"; done | head
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$F/f_*.jpg" -c:v ffv1 -level 3 -pix_fmt yuv420p $O/seg_1_2014.mkv
echo "COLLECTED $O/seg_1_2014.mkv"
