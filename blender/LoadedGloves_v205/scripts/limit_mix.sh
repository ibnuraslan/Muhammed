#!/bin/bash
# v202: limit the mix to -6 dB peak (director review) and pad 2 s for the end card: limit_mix.sh IN.wav OUT.wav
ffmpeg -v error -y -i "$1" -af "alimiter=limit=0.46:attack=2:release=50:level=disabled,apad=pad_dur=2" -ar 48000 "$2"
