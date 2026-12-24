#!/bin/bash
# finish_audio.sh IN.wav OUT.wav : director v2 master: gentle 4 kHz dip, true-peak-safe limiter at -6 dBFS
set -e
ffmpeg -v error -y -i "$1" -af "equalizer=f=4000:t=q:w=1.2:g=-4,alimiter=limit=0.45:attack=3:release=60:level=disabled,volume=1.0" -ar 48000 -c:a pcm_s16le "$2"
ffmpeg -hide_banner -i "$2" -af "volumedetect" -f null - 2>&1 | grep -E "max_volume|mean_volume"
