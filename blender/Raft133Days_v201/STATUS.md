# Raft133Days_v201 (C23): build status log

Branch `claude/raft-133-v201`. Brief: `blender/briefs/batch3_nl/CAST_AND_BRIEF.md`. Plan: `blender/director/plans/Raft133Days_v201_PLAN.md`.
Nothing has been sent to the client.

## 12:50 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, the C23 brief section, HQ_V2 caption/sky rules, the batch3_nl cast brief.
- Director plan written and self-audited (PASS on pass 2): 47 set-ups, frames 1–2330 to the client VO (38.69 s), MAIN = castaway, 100 % screen share, 58 % close-ups.
- MAIN rig extracted from the C27 package (`claude/c27-fortyfruit-v201`), bone constraints/drivers kept, IK stripped, C32 hair/moustache fix applied (`scripts/extract_rig.py`).
- Free assets reused from the v101 package (CC-BY Sketchfab, credited): torch, small fish, tuna, gulls, shark, cargo ship, fishing boat, raft, jerry can, knife.
- Blender 5.2.2 installed. No render timing measured yet. Next: raft/ocean set, then shots.

## 13:42 UTC (T+1:10)
- Set (`scripts/set.py`): Ocean modifier sea (foam layer, 280 m tile + far sea), turquoise deep floor, tinted CC0 pure-sky HDRI seen by the camera
  (NL-S: no flat gradient; measured top #36A9B7, horizon pale aqua under AgX), log raft with posts + drying line + rope coil, gentle keyed bob.
- Film (`scripts/film*.py`, rebuilds in ~1.5 min): MAIN castaway (faded/dirt-overlay tee + stubble mask; clean tee in the flashback), 47 set-ups
  on one camera, IK hands with grip points measured from the posed finger bones (`scripts/hands.py`), props held by bone parenting
  (torch, spring→hook shape keys, line on hooks, knife, strips, gull, tin, eaten strip, life ring), animals (bait fish, tuna, gull, shark),
  splashes, torpedo wake + fireball on the hull, sinking ship, DAY counter (camera-facing), rescue boat with the DA KRAS FILMS board.
- Three test-sheet rounds (one frame per set-up) fixed: waves swamping the raft, copied animals bound to the hidden original armature,
  cameras inside/too close to the body, IK/spine channels drifting across hard stance jumps, held props losing their scale,
  the ship keyed off its flashback position, a mirrored counter, a too-strong flashback tint, pale fire.
- Packed test package 41 MB. **Preview render started 13:38**: 540×960, every 2nd frame (30 fps), 8 spp + OIDN, motion blur, 2 workers × 2 threads.
  Measured 21–29 s/frame per worker ≈ 12 s/frame overall → 1165 frames, **ETA ≈ 17:35 UTC**. Watching frames as they land.
