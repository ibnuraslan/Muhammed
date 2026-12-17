#!/usr/bin/env bash
# One command: (fetch + trim kit if missing) -> mix cues.json over the VO with ducking ->
# master to -14 LUFS / <= -1 dBTP -> ../HighwayHouse_v102_MIX.wav + .mp3, exactly 2574/60 = 42.9 s.
# usage: bash make_mix.sh            (add --rebuild-kit after editing sfx_map.json)
set -euo pipefail
cd "$(dirname "$0")"
FILM=HighwayHouse_v102
VO=../../briefs/batch3/vo/C32_VO.mp3
TOTAL=42.9              # 2574 frames / 60 fps
NS=2059200              # 42.9 s * 48000
OUT=..
mkdir -p build

if [ "${1:-}" = "--rebuild-kit" ] || [ ! -f kit/SYNC.json ]; then
  bash fetch_lib.sh
  python3 build_kit.py
fi

cp -f "$VO" "$OUT/${FILM}_VO.mp3"

# 1) premix: SFX bus (+4 dB trim) ducked 8 dB while the VO speaks, then a guard keeps every spoken
#    400 ms window >= 7 dB VO-over-SFX (K-weighted); soft-limited
python3 mix.py cues.json build/premix.wav $TOTAL --vo "$VO" --sfx_db 4 --duck_db 8 --margin_db 7 --stems build

# 2) loudness: two-pass loudnorm aimed at -13.7 (lands at about -14.0 LUFS integrated), -1.5 dBTP ceiling (margin for MP3)
J=$(ffmpeg -hide_banner -nostats -i build/premix.wav \
      -af loudnorm=I=-13.7:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -hide_banner -v error -y -i build/premix.wav \
  -af "loudnorm=I=-13.7:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000,apad=whole_len=$NS,atrim=end_sample=$NS" \
  -ar 48000 -ac 2 -c:a pcm_s16le "$OUT/${FILM}_MIX.wav"

# 3) MP3 (320 kbps CBR, 48 kHz)
ffmpeg -hide_banner -v error -y -i "$OUT/${FILM}_MIX.wav" -c:a libmp3lame -b:a 320k -ar 48000 "$OUT/${FILM}_MIX.mp3"

# 4) report
python3 check_mix.py "$OUT/${FILM}_MIX.wav" "$OUT/${FILM}_MIX.mp3" build/stem_vo.wav build/stem_sfx.wav "${VO%.mp3}.words.json"
