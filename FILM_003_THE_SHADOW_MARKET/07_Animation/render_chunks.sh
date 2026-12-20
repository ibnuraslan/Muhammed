#!/bin/bash
# VEYR — render a seq01 shot in short Blender runs (software EEVEE leaks GPU buffers and segfaults after ~9 frames
# in one process).  One Blender process at a time; frames already on disk are skipped, so it can be re-run to resume.
#   07_Animation/render_chunks.sh <shot> [--test] [--pct N] [--step S] [--chunk N]   (final 1920x1080 = --pct 150)     (run from FILM_003)
set -u
SHOT=$1; shift
TEST=""; PCT=100; STEP=2; CHUNK=8
while [ $# -gt 0 ]; do case $1 in
  --test) TEST="--test";; --pct) PCT=$2; shift;; --step) STEP=$2; shift;; --chunk) CHUNK=$2; shift;;
esac; shift; done
declare -A SEC=([030]=6 [040]=5 [050]=6 [060]=3 [070]=3.5 [080]=3.5 [090]=3.5 [100]=3.5)
N=$(python3 -c "print(int(round(${SEC[$SHOT]}*24)))")
if [ -n "$TEST" ]; then OUT=review/film/_tests/${SHOT}_; else OUT=review/film/frames/$SHOT/f_; fi
mkdir -p review/film/_logs
f=1
while [ $f -le $N ]; do
  last=$((f + STEP * (CHUNK - 1))); [ $last -gt $N ] && last=$N
  todo=0
  for ((g=f; g<=last; g+=STEP)); do [ -f "$(printf '%s%04d.png' "$OUT" $g)" ] || todo=1; done
  if [ $todo = 1 ]; then
    for try in 1 2 3; do
      blender -b -P 07_Animation/seq01_lower.py -- $SHOT $TEST --pct $PCT --frames $f-$last --step $STEP \
        > review/film/_logs/${SHOT}_${f}.log 2>&1
      miss=0; for ((g=f; g<=last; g+=STEP)); do [ -f "$(printf '%s%04d.png' "$OUT" $g)" ] || miss=1; done
      [ $miss = 0 ] && break
      echo "chunk $f-$last retry $try"; 
      # resume inside the chunk from the first missing frame
      for ((g=f; g<=last; g+=STEP)); do [ -f "$(printf '%s%04d.png' "$OUT" $g)" ] || { f=$g; break; }; done
    done
    echo "$SHOT frames $f-$last done $(date +%T)"
  fi
  f=$((last + STEP))
done
