#!/bin/bash
# Builds the film soundtrack: river + wind ambience, low drone, coin clinks, dialogue.
set -e
cd "$(dirname "$0")"
D=31
ffmpeg -v error -y \
 -f lavfi -i "anoisesrc=d=$D:c=brown:a=0.5:r=44100" \
 -f lavfi -i "anoisesrc=d=$D:c=pink:a=0.25:r=44100" \
 -f lavfi -i "sine=f=55:d=$D:r=44100" -f lavfi -i "sine=f=82.4:d=$D:r=44100" -f lavfi -i "sine=f=110.6:d=$D:r=44100" \
 -f lavfi -i "sine=f=2900:d=0.6:r=44100" -f lavfi -i "sine=f=4350:d=0.5:r=44100" \
 -i lines/l1.wav -i lines/l2.wav -i lines/l3.wav -i lines/l4.wav -i lines/l5.wav -i lines/l6.wav \
 -filter_complex "
 [0]lowpass=f=500,highpass=f=60,tremolo=f=0.3:d=0.4,volume=0.9[river];
 [1]bandpass=f=900:width_type=o:w=2,tremolo=f=0.13:d=0.7,volume=0.35[wind];
 [2][3][4]amix=inputs=3:normalize=0,volume=0.10,tremolo=f=0.1:d=0.5,afade=t=in:d=4,afade=t=out:st=27:d=4[drone];
 [5][6]amix=inputs=2:normalize=0,afade=t=out:st=0:d=0.35,volume=0.35,asplit=3[c1][c2][c3];
 [c1]adelay=13800|13800[k1];[c2]adelay=14200|14200,volume=0.6[k2];[c3]adelay=14550|14550,volume=0.35[k3];
 [7]adelay=4000|4000[d1];[8]adelay=7000|7000[d2];[9]adelay=14000|14000[d3];
 [10]adelay=16000|16000[d4];[11]adelay=20400|20400[d5];[12]adelay=23800|23800[d6];
 [river][wind][drone][k1][k2][k3][d1][d2][d3][d4][d5][d6]amix=inputs=12:normalize=0:duration=first,
 afade=t=in:d=1.5,afade=t=out:st=28.5:d=2.5,alimiter=limit=0.9[a]" \
 -map "[a]" -ac 2 -c:a pcm_s16le soundtrack.wav
echo wrote soundtrack.wav
