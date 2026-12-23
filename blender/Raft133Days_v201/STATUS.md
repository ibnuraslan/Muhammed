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

## 14:08 UTC (T+1:36)
- First preview attempt stopped after 16 frames: the package step's JPEG recompression turned the textures packed in from v101 black
  (raft, shark, tin rendered as silhouettes). Recompression removed; the package (74.7 MB) now renders identically to the work file.
- Limb check (cast-rig, every 6th frame) round 1 found feet/shins sinking into the uneven logs at several stances, the overhead tin
  grazing his head, the shield forearm touching his chest in the flashback, his shins inside the deck tin at S44. Fixed: every raft stance
  now rests its lowest leg points on the log surface ray-cast under them; tin swing moved out to his right; shield forearm forward;
  tin moved. Round 2: 0 arm-in-body hits, 0 raft hits except one kneel→stand frame (fixed with an intermediate stance),
  remaining "body>ring" hits are torus false positives (checked in a side render: fists on the rim, arms clear).
- Captions (client's fixed style, 46 chunks) + CC-BY credit line (end−10 s → end−5 s) done; SFX mix: 90 cues on visible actions + sea bed.
- **Preview render restarted 14:06** from the exact package: 540×960, 30 fps, 6 spp + OIDN, motion blur, 4 workers × 1 thread.
  Measured ~38 s/frame per worker ≈ 9.5 s/frame overall → **ETA ≈ 17:10 UTC**.

## 15:04 UTC (T+2:32)
- Preview pass (restarted 14:31 after fixing: shark lying across the raft with half its body over the water → now along the raft facing him;
  MAIN standing on the tin → tin moved, stances re-placed; the line visible from the knife hand → line only while fishing; 3 sea speed-ups:
  no deformation blur on the sea, lighter sea tiles, preview light paths 3/1/1/2, 5 spp + OIDN). Measured **8.4 frames/min with 2 workers × 2 threads
  (≈7 s/frame overall, 14 s per frame per worker)**; 286/1165 frames done → **ETA ≈ 16:50 UTC**.
- Watched so far (contact sheets): f1–260 and f1165–1310. S04 bend was unreadable (wire hidden behind fingers/torch) → thicker wire,
  camera from his left; f1–225 will be re-rendered from the updated package after the main pass.
- Grade on the frames so far (NL-K, above the caption band): luma 108, p2 11, p98 210, SD 61, clip 0 %, colourfulness 59, S 0.49. style_check 5/5.

## 16:05 UTC (T+3:33)
- Preview: 483/1165 frames, 9 frames/min (≈6.7 s/frame overall, 2 workers × 2 threads) → **ETA ≈ 17:20 UTC**.
- Watched as they landed: f1–420, f1165–1900. Fixed and queued for re-render from the updated package: S07 (empty water + sun glint, bait fish
  unreadable → closer camera from the other side, ripples dimmed), S08 (face without the fish → wider side framing), lime speckle on outline
  devices during whips (every device now ends before the next whip), S36 top-down raft too small (crane 7 m), S38 item sweep (speckle + blurry
  log close-ups → the four items laid out together, one slow push).
- CREDITS.md and SETTINGS.md written; credit line names all 11 CC-BY authors.

## 17:25 UTC (T+4:53)
- Preview: 942/1165 frames; rate 8–9 frames/min (≈7 s/frame overall) → remaining 223 frames, **ETA ≈ 17:52 UTC**.
- More faults found by watching and fixed (ranges re-rendered from the updated package): S12 haul read as kneeling in the water (a wave crest
  over the deck → keyed local sea dip under the raft for that shot only, camera higher), S13 knife beat was a full-frame tuna (wider, higher),
  S15 showed only his back at the line (camera moved to the sea side of the line, facing him), S39–S41 catch chain was empty sky
  (closer two-item framing, MAIN beside the line), S38 outline speckle on the whip out (device shortened).

## 18:27 UTC (T+5:55)
- Main pass finished 17:48; the assembled preview (captions + SFX) was watched frame by frame (12 contact pages, all 1165 frames).
  That pass found: 3 black frames at the flashback entry (camera inside the ship hull → whip out beside the hull first), murky underwater
  stretches (bait fish and tuna lifted near the surface), cut strips buried in the logs, a head crop in S14, outline speckle on the S38 whip,
  the catch chain still mostly sky (MAIN now kneels under the line with the catches round his head), the camera passing through the life ring
  (S46–S47 kept on his left). Final limb check on the package: 0 arm-in-body hits; the fall-back legs tucked (foot vs shark fin).
- Re-rendering the 7 touched ranges (327 frames) from the final package: 933/1165 at 18:26, ~9 frames/min → **ETA ≈ 18:55 UTC**,
  then a final watch of the changed ranges, packaging into the repo, 2K, push.

## 19:00 UTC (T+6:30): package delivered to the branch (director review next; nothing sent to the client)
- All 1165 preview frames rendered from the final package; the changed ranges re-watched with captions (bait fish, tuna, strips, flashback
  entry, catch chain, ring). Assembled preview 540×960 30 fps 38.83 s with VO + 90 SFX cues + captions + CC-BY credit line (end−10 → end−5 s).
- `Raft133Days_v201_60fps.blend` 74.7 MB, factory-startup open OK, 0 unpacked images, no libraries, VO packed, frames 1–2330, 1080×1920 60 fps.
- Final-quality test frame 1301: 8 min 24 s on 4 cores, matches the preview frame.
- style_check PASS 5/5. NL-K grade: luma median 123, p2 17.8, p98 205, SD 50.5, colourfulness 61, S 0.55 (S slightly high, luma near the
  top of the range; documented in README, not changed so the package equals the watched preview).
- Limb check on the package: 0 arm-in-body hits (remaining flags explained in README).
- `Raft133Days_v201_2K.mp4` 1440×2560 upscale, 75.6 MB.

## 20:15 UTC: seating rule (CAST_AND_BRIEF.md, commit 23e87173)
- C23 has no chairs, sofas, stools or benches. Seated poses = sitting on the raft deck (heels S36–S38/S42–S43, knocked back S28).
- Body vs raft on the package: 0 crossings in every seated range. Front/side/3-4 stills at f1270, f1700, f2100 checked by eye
  (`checks/seating_front_side_34.jpg`). No re-render needed.

## FINAL (Dec 23 2026)
- The director session relayed that the client approved C23 as FINAL. No further changes. Package = commit 87155e6 content:
  `Raft133Days_v201_60fps.blend`, `Raft133Days_v201_preview.mp4`, `Raft133Days_v201_2K.mp4`.
- Client note for future films only: kneeling posture.
