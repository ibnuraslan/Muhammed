#!/bin/bash
# Soundtrack for the 35 s storyboard: river + wind, low drone, rope creaks, coin, splash, boat, dialogue.
set -e
cd "$(dirname "$0")"
D=35
ffmpeg -v error -y \
 -f lavfi -i "anoisesrc=d=$D:c=brown:a=0.5:r=44100" \
 -f lavfi -i "anoisesrc=d=$D:c=pink:a=0.25:r=44100" \
 -f lavfi -i "sine=f=55:d=$D:r=44100" -f lavfi -i "sine=f=82.4:d=$D:r=44100" -f lavfi -i "sine=f=110.6:d=$D:r=44100" \
 -f lavfi -i "sine=f=2900:d=0.6:r=44100" -f lavfi -i "sine=f=4350:d=0.5:r=44100" \
 -f lavfi -i "anoisesrc=d=0.6:c=white:a=0.8:r=44100" \
 -f lavfi -i "anoisesrc=d=1.2:c=brown:a=0.7:r=44100" \
 -i lines/l1.wav -i lines/l2.wav -i lines/l3.wav -i lines/l4.wav -i lines/l5.wav -i lines/l6.wav \
 -filter_complex "
 [0]lowpass=f=500,highpass=f=60,tremolo=f=0.3:d=0.4,volume=0.9[river];
 [1]bandpass=f=900:width_type=o:w=2,tremolo=f=0.13:d=0.7,volume=0.35[wind];
 [2][3][4]amix=inputs=3:normalize=0,volume=0.10,tremolo=f=0.1:d=0.5,afade=t=in:d=4,afade=t=out:st=31:d=4[drone];
 [5][6]amix=inputs=2:normalize=0,afade=t=out:st=0:d=0.35,volume=0.35,asplit=4[c1][c2][c3][c4];
 [c1]adelay=14500|14500,volume=0.25[k0];[c2]adelay=15300|15300[k1];[c3]adelay=15600|15600,volume=0.6[k2];
 [c4]adelay=16000|16000,volume=0.3,atempo=0.5[k3];
 [7]highpass=f=800,lowpass=f=6000,afade=t=out:st=0:d=0.6,volume=0.9,adelay=26970|26970[spl];
 [8]lowpass=f=300,tremolo=f=6:d=0.8,afade=t=in:d=0.2,afade=t=out:st=0.4:d=0.8,volume=1.2,asplit=2[b1][b2];
 [b1]adelay=30100|30100[boat1];[b2]adelay=31000|31000,volume=0.7[boat2];
 [9]adelay=4200|4200[d1];[10]adelay=7300|7300[d2];[11]adelay=16400|16400[d3];
 [12]adelay=18900|18900[d4];[13]adelay=22750|22750[d5];[14]adelay=27500|27500[d6];
 [river][wind][drone][k0][k1][k2][k3][spl][boat1][boat2][d1][d2][d3][d4][d5][d6]amix=inputs=16:normalize=0:duration=first,
 afade=t=in:d=1.5,afade=t=out:st=32.5:d=2.5,alimiter=limit=0.9[a]" \
 -map "[a]" -ac 2 -c:a pcm_s16le soundtrack.wav
echo wrote soundtrack.wav
