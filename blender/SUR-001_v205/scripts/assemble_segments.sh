#!/bin/bash
# assemble_segments.sh SEG_DIR CAPS_DIR AUDIO.wav OUT.mp4 [W=540]
# Concatenates segments/seg_A_B.mkv in film order (lossless ffv1), overlays the fixed-style captions, then the ONE-line CC-BY
# credit (CAPS_DIR/W/credit.png, make_credit.py) over the LAST 2 s of the final shot, and muxes the VO+SFX mix trimmed to the
# film. Client rule (Dec 28): NO end card / logo card, ever; the film ends on the final action shot.
# W=1440 makes the 2K upscale (lanczos + light unsharp).
set -e
SEG=$1; CAP=$2; AUD=$3; OUT=$4; W=${5:-540}
T=$(mktemp -d); L=$T/list.txt
for f in $(cd $SEG && ls seg_*.mkv | sort -t_ -k2,2n | sed "s|^|$SEG/|"); do echo "file '$(readlink -f $f)'" >> $L; done
INP=""; for p in $(ls $CAP/$W/c_*.png | sort); do INP="$INP -i $p"; done
NC=$(ls $CAP/$W/c_*.png | wc -l)
# GRADE: ffmpeg emulation of the compositor post grade in the .blend (HueSat sat 1.25 / value 1.07, BrightContrast +6),
# fitted on 5 test frames rendered both ways; applied to the film only, before the captions. GRADE=null disables it.
GRADE=${GRADE:-eq=saturation=1.60:contrast=1.10:brightness=-0.04:gamma=1.03}
sed "1s/\[0:v\]null\[v0\]/[0:v]$GRADE[v0]/" $CAP/filter_$W.txt > $T/filter.txt
CRF=18; [ "$W" = "1440" ] && CRF=${CRF2K:-20}
ffmpeg -v error -y -f concat -safe 0 -i $L $INP -filter_complex_script $T/filter.txt -map "[v$NC]" -c:v ffv1 -level 3 -pix_fmt yuv420p -r 30 $T/film.mkv
NF=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $T/film.mkv)
D=$(python3 -c "print(round($NF / 30, 4))"); C0=$(python3 -c "print(round($NF / 30 - 2, 4))"); F0=$(python3 -c "print(round($NF / 30 - 0.4, 4))")
ffmpeg -v error -y -i $T/film.mkv -loop 1 -framerate 30 -i $CAP/$W/credit.png -i $AUD \
  -filter_complex "[0:v][1:v]overlay=0:0:enable='gte(t,$C0)':shortest=1,format=yuv420p[v];[2:a]atrim=0:$D,afade=t=out:st=$F0:d=0.4[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf $CRF -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -t $D $OUT
echo "film $NF frames = $D s; credit from $C0 s"
rm -rf $T; echo "ASSEMBLED $OUT"
