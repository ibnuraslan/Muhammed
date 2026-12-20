#!/bin/bash
# Final render queue for seq01, one shot per Blender process (keeps RAM < ~5 GB per shot, CPU EEVEE).
#   07_Animation/render_queue.sh [shots...]      default: all of seq01
# Logs: review/film/_logs/<shot>.log
cd "$(dirname "$0")/.."
B=$(ls -d /opt/blender/*/blender | head -1)
L=review/film/_logs; mkdir -p $L
SHOTS=${@:-"010 040 070 080 090 100 060 030 050 020"}
for s in $SHOTS; do
  t0=$(date +%s)
  case $s in
    010) $B -b -P 07_Animation/seq01_lantern.py -- --samples 16 > $L/$s.log 2>&1 ;;
    020) find review/sets_final/_city_frames -size 0 -delete 2>/dev/null
         SAMPLES=8 VTILE=16 NOSAVE=1 $B -b -P 03_Sets/city_gen.py -- anim --pct 100 > $L/$s.log 2>&1 ;;
    030|050|060) $B -b -P 07_Animation/seq01_lower.py -- $s --samples 8 > $L/$s.log 2>&1 ;;
    *) $B -b -P 07_Animation/seq01_lower.py -- $s --samples 12 > $L/$s.log 2>&1 ;;
  esac
  echo "$s $(( $(date +%s) - t0 ))s $(grep -c '^FRAME' $L/$s.log) frames $(grep -m1 Traceback $L/$s.log)" >> $L/queue.txt
done
echo QUEUE_DONE >> $L/queue.txt
