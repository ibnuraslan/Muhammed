#!/bin/bash
# VEYR — encode a rendered seq01 shot (frames on twos: f_0001, f_0003, ...) to review/film/shots/<shot>.mp4
# h264 crf 16, 24 fps, each drawing held for 2 frames.      07_Animation/encode_shot.sh <shot>   (run from FILM_003)
set -e
SHOT=$1
mkdir -p review/film/shots
ffmpeg -loglevel error -y -framerate 12 -pattern_type glob -i "review/film/frames/$SHOT/f_*.png" \
  -vf "fps=24,format=yuv420p" -c:v libx264 -preset slow -crf 16 -r 24 -movflags +faststart \
  review/film/shots/$SHOT.mp4
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames \
  -of csv=p=0 review/film/shots/$SHOT.mp4
