# LicensedIdentity v101 — build status (for the director)

My send_message replies to session_01XfwPSmLbHQF2WV66wM8mt5 are refused ("elevated_session_untrusted_device"),
so status lives here and is pushed to `claude/licensed-identity-v001`.

## 09:58 UTC — acknowledged all three director messages
- Extras build (Tripo cast GLBs) KILLED. main_rigged_v1 / salesperson_rigged_v1 / Tripo cast DROPPED.
- Batch 3 method confirmed (BulletHitTwice CREDITS: MPFB2 system assets). Cast is now MakeHuman/MPFB2 (CC0):
  LEAD (afro01 hair tinted black, casualsuit06 tee→mustard, jeans→grey, shoes02 grey), DBL (same phenotype/face,
  elegantsuit01 charcoal, short02 slick), EMP (elegantsuit01 navy), G1/G2 (casualsuit01 navy uniform), STRANGER (female).
  Recolour only, no new garment shapes, no cloth sim. Studio rig controls (anim_lib.make_human_ctrl, hand_poses limits).
- Turnarounds (idle + action pose, 4 views): `review/cast_turnaround_*.jpg` — no tears, no limb/cloth intersections.
- Deliverable = final preview 540×960 30 fps with VO + fixed captions, watched with watch_pages.sh; .blend 1080×1920/60.
- Folder `blender/LicensedIdentity_v101/`.

## VO check (whisper word timestamps + silencedetect), `review/LicensedIdentity_VO.words.json`
Plan markers are right through line 19; **from line 20 on they are ~2 s early** (line 19 runs 54.32–58.49 s,
line 20 starts 59.02 s). Speech ends 101.65 s → no silent 2.5 s logo tail; the logo reads during line 39.
Corrected line-start frames are in `scripts/li.py` (LINE_S).

## 11:35 UTC — film built, full preview rendering
- All 21 shots built (`scripts/s02_film.py` + `f_sets.py`, `f_shots_a.py`, `f_shots_b.py`), one camera, 8 portal flashes.
  Sets: booth, ECHOSELF office (S2, S11–S20), street (billboard/arcade/café), apartment, bank CCTV, rally phone video.
- Fixed before rendering (from 1-per-second check sheets): Poly Haven textures missing, actors sliding between sets,
  camera inside LEAD (S11 whip, S16), crossed hands on the tablet grip, mirrored holo panels, visibility keys overwriting
  each other, MakeHuman logo print on the tees (readable brand), teeth-baring "smile" (now closed-mouth smile).
- Sky: Standard view + "Medium High Contrast" hits #2CD3D9 / #B8D8E0 exactly (AgX cannot reach #2CD3D9: red ≥147).
- **Measured preview speed (first 30 frames, 540×960, 4 spp + OIDN): 5.2 s/frame booth, 8.6 s/frame office (1 process);
  2 processes in parallel: 5.8 s/frame aggregate.** 3,057 preview frames (30 fps) → ETA for the full preview ≈ 16:20 UTC.
- Preview frames done: 117 / 3057 (film frames 1–6113 at step 2).
- Known open items: faces read through MPFB face-bone nudges (anger/shock strong, smiles subtle); LEAD's hair is short02
  (MPFB's only curly hair, afro01, rendered as a blocky helmet — a listed reject); walks are the studio procedural
  planted-foot walk (anim_lib.Human.walk), not CMU mocap.

## 12:06 UTC — preview restarted on the fixed build
- Fixed after watching the first rendered pages: holo head copies spawned over LEAD's face (now a halo above head height,
  eyes included, back faces transparent); booth softbox panels removed and booth light −45 %; S12 tablet moved within EMP's
  reach (he now taps the rows), LEAD's palms off the tablet, camera high from the side; stray phone screen plane in LEAD's hand
  (child visibility now clipped to its parent); S16 restaged (LEAD steps clear of the kiosk, front camera), G1/G2 moved out of
  the S16/S17 lens; per-set render culling (only the active set is synced per frame).
- Packaging pipeline tested: packed .blend = 68 MB (≤95 MB) with textures slimmed to ≤1024 px JPEG/8-bit PNG.
- Preview restarted again 12:19 UTC after the style-gate fixes (office orange/teal grade, +38 % asset saturation, street relit; S5 phone shot restaged). ETA ≈ 17:15 UTC at 5.8 s/frame.
- Known: S16 phone/license/passport screens face LEAD (viewer reads his reaction, not the UI); smiles are subtle.

## 16:10 UTC — watching the preview as it renders (1,802 / 3,057 preview frames)
Faults found by watching and fixed in the scripts (each verified on stills; those ranges re-render after the main pass):
S1 camera rise through a holo head + white-floor frame · S2 camera through EMP's head, LEAD out of frame, 12 white/blur
frames into the billboard · S5 camera through a tree trunk, ~1 s empty frames, illegible phone (now a top-down insert) ·
S6 orbit opened on LEAD's back · S8 grey/black frames entering the apartment (boolean facade), camera through LEAD's arm,
blurred thumbnail · S9 bank floor blown out, MATCH box on empty floor · S13 black frames (camera inside EMP), arms flaring
on the tablet drop · S14 LEAD turned AWAY from the scanner, guard's back filling the lens · S15 camera through LEAD's torso
twice, "FINGERPRINT INVALID" cropped to read "VALID" · S16 license card invisible in the pinch · S20 tablet sliding by itself
(EMP now slides it by hand).
Re-render list: frames 1–1398, 1656–1960, 3260–4500. ETA: main pass ≈18:10 UTC, re-renders ≈20:30 UTC (5.8 s/frame).

## 16:38 UTC — status (answer to the director's request; send_message is still refused)
- 2,064 / 3,057 preview frames done + 1,470 queued re-renders (1–1398, 1656–1960, 3260–4500) = 2,064 / 4,527 total; measured 6.5 s/frame aggregate (8.1 s over the last 35 min while fixes were test-rendered).
- ETA: rendering complete ≈21:05 UTC (2,463 frames × 6.5 s); watched preview + checks + captioned/2K MP4s + packed .blend pushed ≈21:50 UTC.

## 18:08 UTC — status
- Fixed while watching: S19 opening (camera now on the escort, not only the double); S21 stranger missing for the first second and hologram head intersecting her face (now beside her face). S18–S20 also changed, so all of 3261–6113 is re-rendering on the current build (prev4).
- Frames: 399/1,530 (range 1: 1–3059) + 2/1,427 (range 2: 3261–6113) + S12 block 3061–3259 kept = ~500/3,057 final frames; measured 5.7 s/frame aggregate over the last hour (631 frames/h, 2 processes).
- ETA: rendering complete ≈22:20 UTC (~2,630 frames × 5.7 s); watched preview + checks + MP4s + packed .blend pushed ≈23:05 UTC.

## 18:50 UTC — chair fault (director's client note) — send_message still refused, answer here
- Cause: the office chair model faces -Y at rotation 0. The visitor chair (LEAD) and EMP's chair were both rotated the wrong way, so the backrest sat between the sitter and the desk. The 3 background desk chairs had the same fault.
- Fix: chairs rotated to face the desk and moved 0.15 m closer. LEAD, EMP and DBL now sit with their backs against the backrest, facing the desk/laptop. Checked on test stills at frames 380, 440, 520 and 600.
- Hair: left unchanged, per the correction.
- Frames affected, all in the re-render list:
  - S2: 329–712.
  - Office shots: 2510–5963 (EMP seated; background chairs in frame; DBL seated 5790–5963).
- The 2511–6113 re-render started at 18:48 on the fixed build. 329–712 re-renders after range 1 reaches 2509.
- body_prop_cross (chairs, desk, stool) is running on every seated frame: 1–328, 329–712, 2510–5000, 5643–5963, 5964–6113. Results will be added here.

## 19:35 UTC — chair seating: fixed and verified (send_message still refused)
- body_prop_cross on S2 (329–712) found more than the backrest. Hips sat 8 cm into the cushion (the chair seat was 0.525 m, above the character's 0.52 m knee height). Calves hit the front rail; the employee's shins hit the desk's low panel; fingertips dipped into the desk top.
- Fixes:
  - Desk chairs scaled to a real seat height: visitor chair 0.45 m, employee chair 0.41 m (the employee's knees are lower).
  - Sit heights re-measured; feet placed in front of the knees.
  - Desk hands raised and flattened; a lifted in-between key added on the reach to the tablet (frames 625–640).
- body_prop_cross was itself counting MPFB helper geometry and the skin under the clothes, which never renders. It now skips vertices the render's MASK modifiers remove (`blender/pipeline/body_prop_cross.py`).
- Result for S2, 329–712 (chairs + desk, LEAD + EMP, every 2nd frame; 621–712 every frame): **0 visible crossings**. Stills 385/450/520/600 checked: back against the backrest, facing the desk/laptop.
- Hair: left unchanged, per the correction.
- Re-render on this build (prev6): 329–712, 785–889, 2511–6113. Range 1 (old build) keeps only 1–327, 715–783 and 891–2509.
- body_prop_cross is now running on the other seated ranges: S1 stool, S8/S10 sofa, S11–S17 and S20 office chairs, S21 stool.
- ETA: rendering complete ≈23:40 UTC (~2,640 frames left × 5.7 s); watched preview + package ≈00:30 UTC.

## Sofa scenes S8 / S10 (after the container restart)
- The container restarted and stopped the renders. Frames already rendered were kept, and the renders resumed.
- body_prop_cross on the sofa scenes (S8 1656–1810, S10 2162–2509) failed. The sofa had the same fault as the chairs: it was rotated 180°, so LEAD sat on the backrest.
- Fixes:
  - Sofa turned to face the room, depth 0.85, moved so his knees clear the seat front; sit height re-measured.
  - Stand-up at 2500 moved between the sofa and the coffee table (his knees used to swing into the laptop lid).
  - LEAD's arms at 2500: a comment I added earlier had commented out `arms_idle`, so his arms stretched sideways toward the office set. Fixed.
  - Laptop UI moved onto the recessed screen glass. It used to cover the bezel and part of the keyboard in close-ups.
- body_prop_cross results:

| Range | Visible crossings |
|---|---|
| S1 stool, 1–328 | 0 |
| S2 chairs/desk, 329–712 | 0 |
| S8 sofa/table/laptop, 1656–1810 | 0 |
| S10 sofa/table/laptop, 2162–2509 (2440–2509 every frame) | 0 |

- Still running: S11–S17, S20, S21.
- Renders:
  - prev3 (old build): frames 1–327, 715–783, 891–1355
  - prev6 (chair fix): 329–712, 785–889, 2511–6113
  - prev7 (sofa fix): 1357–2509

## 22:00 UTC — every seated range clean; final render running
- body_prop_cross (all props near the actors, the masked geometry excluded):

| Scene | Frames | Visible crossings |
|---|---|---|
| S1 stool | 1–330 | 0 |
| S2 chairs/desk | 329–712 | 0 |
| S8 sofa/table/laptop | 1656–1810 | 0 |
| S10 sofa/table/laptop | 2162–2509 | 0 |
| S11–S14 chairs/desk | 2510–3600 (every 2nd frame) | 0 |
| S11–S19 chairs/desk | 2510–5963 (every 4th frame) | 0 apart from the EMP thigh graze, since fixed |
| S20 chairs/desk | 5643–5963 | 0 |
| S21 stool | 5964–6113 (every frame) | 0 |

- New fixes in this round:
  - `scripts/s03_desk_clamp.py`, a pass on the saved film: no fingertip below the office desk top. It measures every office frame, then keys a smoothed lift on every frame of each affected stretch; 3 passes. The relaxed/flat hand poses drooped the fingers 8–13 cm into the desk.
  - S20: the employee's standing spot was on the desk edge. He now walks around the corner to the desk's side, and the tablet ends within reach of him and of the seated double.
  - S14: LEAD steps back while turning (his leg brushed the desk).
  - The employee's chair is wider and his seat 1.5 cm higher (thigh grazed the cushion).
  - S21: the booth stool is scaled to the stranger's height behind the portal flash (her knees hung 30 cm below the seat).
- Final assembly:

| Source | Frames | Build |
|---|---|---|
| prev3 | 1–327, 715–783, 891–1355 | old build; those shots are unchanged |
| prev6 | 329–712, 785–889 | chair fix; S2 checked 0 crossings |
| prev7 | 1357–2509 | sofa fix |
| prev8 | 2511–6113 | final build; 2 processes, started 21:59 |

- ETA: prev8 done ≈01:00 UTC; watched preview + checks + MP4s + package ≈02:00 UTC.

## 22:02 UTC — status (director request; send_message is still refused)
- Final preview = 3,057 frames at 30 fps (every 2nd frame of 1–6113). Done: 1,528. Left: 1,773 + S12 block (included in prev8).

| Source | Frames | Status |
|---|---|---|
| prev3 | 1–327, 715–783, 891–1355 | done, 397 frames |
| prev6 | 329–712, 785–889 | done, 245 frames |
| prev7 | 1357–2509 | done, 577 frames |
| prev8 a | 2511–4311 | rendering, 15/901 done |
| prev8 b | 4313–6113 | rendering, 14/901 done |

- Measured since the restart (prev8, 2 processes × 2 threads, film_checks at nice 19 alongside): 8.4 s/frame per process = 4.3 s/frame aggregate. The earlier office pass ran at 5.7 s aggregate, so I plan with 5 s.
- ETA: prev8 complete ≈00:30 UTC (1,773 × 5 s ≈ 2.5 h). Assembly + full watch (watch_pages) + style/clip/limb checks + captions/2K + package ≈01:30 UTC.
- Next status ≈22:30 UTC, then every 30 min.

## 22:50 UTC — FIRST HALF preview pushed: `review/first_half_preview.mp4`
- Frames 1–2509 (S1–S10): 540×960, 30 fps, 41.8 s, VO trimmed to length, fixed-style captions (same `captions.py` + ffmpeg step as `finish.sh`). Assembled from prev3 (1–327, 713–783, 891–1355), prev6 (329–712, 785–889), prev7 (1357–2509). Built at nice 15; prev8 kept rendering.
- Watched in full: all 1,255 frames on 13 contact pages, in order with the captions.
- Known faults in this cut (fixed in the scripts for the final, unless marked open):

| Scene | Frames | Fault | Status |
|---|---|---|---|
| S2 | ~649–669 | LEAD's pointing arm passes through the lens during the push onto the tablet (~0.35 s) | camera fix next |
| S5 | ~1101–1111, ~1145–1163 | camera grazes LEAD's arm, then rises through his trousers around the phone insert | camera fix next |
| S4/S5 | 961–1029, 1121–1128 | LEAD's feet slide when he stops/turns | fixed with stepping turns; re-render pending |
| S9 bank | 1812–1855 | DBL's feet slide | step-fix; re-render pending |
| S9 bank | — | DBL's duffel reads as a black log dragging on the floor | open |
| S9 rally | — | the sign pole runs in front of the victim's face | open |
| S7 end | 1613–1655 | ~0.7 s pan over an empty facade | minor |

- Seating fixes (chairs, sofa, desk) are in this cut: S2 and S8/S10 checked 0 body/prop crossings.

## 22:55 UTC — director review of the first half: all 5 notes handled (send_message still refused)

| # | Note | Fix | Re-render |
|---|---|---|---|
| 1 | White frame ~f300–330 | That is the portal flash at the 329 cut, which was a fully opaque white plane for 4 frames. It is now a bright dissolve (emission over transparency, keyed 0.5 → 0.8 → 0.45): no frame is ever fully white. Same for every portal cut. | ±3 frames at each cut: 329, 713, 1656, 1811, 1961, 2162, 2510, 5964 |
| 2 | "Frame NNNN" burn-in | `preview.py` gets `PREVIEW_STAMP=0` (all new renders: no stamp). Frames already rendered: `finish.sh DELOGO=1` removes the stamp box before captions (checked on f1701: clean). The client preview will have no burn-in. | none |
| 3 | f1049 tree trunk blocks LEAD | The middle street tree (x 213.5) is removed; it also crowded S4. | S4/S5 891–1235 |
| 4 | f1229 head cropped | S5 1215/f1 camera keys aim higher with a wider lens. | 1200–1235 |
| 5 | S8 fingers on the keyboard | Checked: body_prop_cross S8/S10 with the laptop = 0 visible crossings; 540 stills at 1745/1790/2190/2240 show fingertips on the keys, none inside. | none |

- Also in the fix list (my own watch): S2 arm in the lens 640–712; S5 camera through LEAD 1090–1180; S9 duffel grab + rally pole; foot slides via `s04_step_fix`; the guards walking into the escort (5250–5330).
- Rebuild + film_checks + step fix are running now. Then only the affected ranges re-render (list to follow). prev8 continues: 609/1,802.

## 23:14 UTC — status
- prev8 (2511–6113, final build before the director's notes): 834 of 1,802 frames. 805 frames in 72 min = 5.4 s/frame aggregate (2 processes; the rebuild and checks run alongside). Done ≈00:40 UTC.
- Rebuild with all fixes done; desk clamp done. Full film_checks (slides) running, then the step fix and a verification check (≈00:00 UTC).
- After that: re-render only the affected ranges on the fixed build (S2 640–712, S4/S5 891–1235, S9 1811–2161, portal ±3 at the cuts, and the step-fix and escort spans in 3600–5800). About 700 frames ≈ 1 h with both processes, after prev8.
- ETA watched full preview + checks + MP4s + package: ≈02:30 UTC.

## 23:40 UTC — fixed build verified; targeted re-renders queued
- film_checks on the fixed build (all 6113 frames):
  - DOUBLE: 0 (closest 0.888 m)
  - ESCORT: 0
  - SLIDE: LEAD 2, DBL 4 single-frame landings of 7–12 mm; EMP, G1, G2 and STRANGER 0. Before: hundreds of events, up to 425 mm.
- Stills checked on the fixed build:
  - 1050: tree gone, LEAD clear
  - 1229: head in frame
  - 1900: DBL carries the navy bag
  - 2050: the rally pole runs at her side, clear of her face
  - 5290: guards walking in
- Portal flash: the first dissolve (peak 0.8) still clipped to white, so it was lowered to peak 0.55 with emission 1.0. Frame 328 is now a light grey haze (2 preview frames), not white.
- prev9 (fixed build) re-renders 325–333, 641–1659, 1807–2165, 2507–2513, 3597–3641, 4659–4707, 5247–5333, 5757–5793 and 5959–5969 (≈810 frames). It starts automatically when prev8 finishes (2 processes; a 3rd OOMs).
- prev8: 962/1,802 at 23:24, done ≈00:40. prev9 done ≈01:50. Then assembly + full watch + style/clip/limb checks + finish.sh (DELOGO=1) + package ≈02:45 UTC.

## 23:55 UTC — status
- prev8: 1,459 of 1,802 frames. 497 frames in the last 31 min = 3.7 s/frame aggregate. Done ≈00:16 UTC.
- prev9 (≈810 frames, fixed build) starts automatically after prev8: ≈50 min at 3.7 s, done ≈01:10 UTC.
- ETA watched full preview + checks + MP4s + package: ≈02:00 UTC.

## 00:30 UTC — second half watched (prev8, 2511–6113, all 1,802 frames); new faults found and fixed in the scripts
- Root cause found: the walk end-ease in `Actor.walk` (li.py) had a discontinuity (+1 ramp). Every walk jumped forward where it started to decelerate, and the character arrived early. At 2672 LEAD's body jumped 0.7 m while his IK foot stayed behind, so his leg stretched like a grey tube across the desk (2671–2697). Fixed (continuous trapezoid ease). `film_checks.py` now also has a JUMP test: a root moving 0.12–4 m in one frame. The SLIDE test had skipped these as "teleports".
- Faults found and fixed:

| Scene | Frames | Fault | Fix |
|---|---|---|---|
| S12 | ~2760–3259 | ~9 s of an almost static top-down shot over LEAD's back | restaged: from his right-front (3/4 face + the terms icons), drifting to the icons, then onto his face |
| S14 | 3790–3916 | the IDENTITY NOT RECOGNIZED panel was cut off at the frame edges | scaled 0.62, lowered |
| S20 end | 5935–5963 | the push into the tablet ended in a white blur | it now stops 14 cm from the screen |

- Noted, not changed: S13 (3260–3510) and S16 (4170–4600) are long holds with a slow camera; the character keeps moving.
- Because the walk timing changed, the re-render list is now computed exactly: a per-frame signature (camera + every actor's root/hands/feet/head + visibility) of each old render build is compared with the new build, and every frame that differs re-renders. The tree, flash and panel spans are added by hand.
- Rebuild + checks running now. New ETA follows the diff (≈00:50).

## 01:06 UTC — all checks pass on the fixed build; exact re-render running
- film_checks on the fixed build (all 6113 frames):
  - DOUBLE: 0 (closest 0.889 m)
  - ESCORT: 0
  - JUMP: 0 for every actor
  - SLIDE: only single-frame step landings ≤13 mm (LEAD 3, DBL 6, G1 3, G2 3)
- The new JUMP test also caught S5 (1056–1101): LEAD crossed 8.5 m in 84 frames (a 7 m/s sprint). The walk now starts at 1016, after the S4 victory pose (fist kept to 1012).
- Re-render list computed, not guessed: per-frame signatures of the old render builds vs the new build, counting only actors in shot. Thresholds: camera 6 mm; root/head/feet 1 cm; hands/fingers 2 cm. Plus the tree, flash and panel spans. Result: 1,735 frames in 41 spans → prev10 (2 processes, 913 + 822 frames).
- ETA: prev10 ≈03:00 UTC. Then assembly + full watch + style/clip/limb checks + finish.sh (captions, 2K, DELOGO) + package ≈04:15 UTC.

## 01:35 UTC — status
- prev10: 531 of 1,735 frames. 3.4 s/frame aggregate over the last 30 min. Done ≈02:45 UTC.
- ETA watched full preview + checks + MP4s + package: ≈04:00 UTC.

## 02:06 UTC — status
- prev10: 1,068 of 1,735 frames (3.5 s/frame aggregate). Done ≈02:45 UTC; then 1139–1157 (S5 tilt fix, ~1 min).
- ETA watched full preview + checks + MP4s + package: ≈04:00 UTC.

## 02:35 UTC — status
- prev10: 1,296 of 1,735 frames; done ≈03:00 UTC. Then S5 1139–1157 (tilt fix) and S12 2761–3259 (restaged camera, verified on stills 2800–3250: LEAD's face, then EMP + icons, then back to LEAD) ≈03:10 UTC.
- Then assembly + full watch + checks + finish.sh + package ≈04:15 UTC.

## 03:30 UTC — full assembled preview watched (all 3,057 frames, with captions)
- Assembled from prev3/6/7/8 + the exact re-renders prev10/11/12: no missing frames. Stamp removed (DELOGO), captions burned.
- Fixes found while watching the full cut:
  - Blurred close-ups at the end of S2 (≈700–711) and S20 (≈5935–5963), and a soft S21. Depth-of-field focus was only keyed in S17/S19, so it sat at 2.5–6 m in 0.15–1.4 m close-ups.
  - New `scripts/s06_focus_follow.py`: focus follows the camera target in 640–712 and 5643–6113. Re-render prev13 (272 frames, ≈12 min).
- Still not changed (noted): S13 (3260–3510) is a ~4 s hold on LEAD bent over the tablet with a slow camera; a dome strut crosses the lens for 2 frames in S21.
- Next: re-assemble → watch S2/S20/S21 again → final 540 + 2K MP4s, style_check / clip_scan / limb_check, package (already running) → push ≈04:15 UTC.

## 04:35 UTC — FULL CUT pushed: `review/full_cut_v1.mp4`
- 540×960, 30 fps, 101.9 s (3,056 frames), client VO, fixed-style captions, no frame stamp. Includes the prev13 focus fix (S2/S20/S21 close-ups sharp).
- Watched start to end (all 3,057 frames on contact pages, with captions). style_check: PASS 5/5.
- film_checks on the final build:
  - DOUBLE: 0 (closest 0.889 m)
  - ESCORT (5 mm): 0
  - JUMP: 0
  - SLIDE: only single-frame landings ≤13 mm
- body_prop_cross on every seated range: 0 visible.
- **Known, being fixed next:** clip_scan (2 cm depth) flags hands/forearms inside a body in 14 spans:
  - LEAD's own torso: 1219–1231, 1429–1495, 1513–1579, 2317–2329, 2395–2431, 2473, 3475–3511, 3583–3619, 4171–4417 (mostly arms crossed or resting against the belly: forearm sinking into the tee)
  - G1: 3643–3661
  - G2: 4147–4153, 5113–5251 (own body); 5407–5515 (G2's palm on LEAD's back sinks in during the escort)
  - DBL: 5131–5149
  - Fix: push the hand targets out of the body, then re-render only those spans.
- Packed `LicensedIdentity_v101_60fps.blend` (72 MB) opens with --factory-startup, 0 unpacked files, VO packed. Full-res test frames 1700 and 5950 are sharp; 196 s and 17 s per frame on 4 CPU threads. Not pushed yet; it gets the clip fixes first.

## 05:35 UTC — client notes on full_cut_v1: in progress (send_message still refused)
- **S16 restaged as LEAD's POV** (over his right shoulder, camera follows the item in his hands, frames 4144–4612):
  1. phone in his open palm, "ACCOUNT UNAVAILABLE" readable;
  2. license held up facing the camera; its photo is now a different man (G1 portrait; NO MATCH stamp moved onto the text so the photo stays clear);
  3. passport in his left palm. New hinged passport (back cover + data page, cover on a hinge, animated 165° page turn 4536–4572, right hand following the cover edge) opens onto the photo of a different man (G2).
  - Props attached with Child Of the wrist at the grip pose (`hold()`; new `roll` / `face_to` options so every printed face is upright for the viewer).
  - body_prop_cross hands vs phone/license/passport/cover: 0 except 2 single frames of the right hand at 4548/4562 (being cleared now); final check runs on every frame.
  - DOF: f-stop opens to f/16 for close targets so props in hand are sharp.
- **S17 arm:** the idle-arm pole bent his right arm out behind his back. New `Actor.arms_side()` (elbow out and slightly back); his arms rise in shock as the double walks out (4775–4840), then drop.
- **Everywhere:** limb_check over the whole film found ARMBACK in 5077–5577 (S18/S19): LEAD's left arm 25–49 cm behind his back. Cause: arm keys written after `walk()` used the END of the escort path. New `Actor.at_frame()`: his arms follow his body every 4 frames. S18 no longer has drifting T-pose arms; there is a protest gesture instead.
- Director notes (grey frame, S2 lap close-up, S5 phone insert, S18 arms, S21 holo) and the 14 clip_scan spans (`s07_clip_fix`) are in the same build.
- Next: rebuild (running) → full-res S16 stills for review → limb_check + clip_scan re-check → exact re-render list → full_cut_v2.

## 06:25 UTC — S16 full-res stills for review: `review/s16_fullres/` (1080×1920)
- 4300 phone "ACCOUNT UNAVAILABLE"; 4420 license held up (photo = a different man, NO MATCH on the text); 4548 passport cover turning; 4590 passport open on a different man's photo.
- body_prop_cross, hands vs phone/license/passport/cover, every frame 4144–4668: **0**. To get there the right hand lifts the cover to vertical, then lets go and the cover falls open; the hand goes to his side at 4568.
- Honest note: the license is held up in front of his fingers (fingers underneath, touching nothing inside), not pinched with the thumb on top. Gripping it with the thumb on the card face put the thumb through the card at every angle I tried.
- Re-render running (prev14): 1,382 frames in 17 spans from an exact signature diff vs the build behind full_cut_v1, plus S16 and the S21 holo. ETA ≈07:40 UTC → assemble, watch, full_cut_v2 ≈08:10 UTC.
- limb_check + clip_scan re-check on the new build running alongside (low priority).

## 07:28 UTC — status
- limb_check + clip_scan re-check on the fixed build: clip_scan 14 spans → 2 single frames (1123, 2497); limb_check ARMBACK 196 → 6 frames. The worst ARMBODY (LEAD S14 turn 3621–3645, G2 5337) came from on-the-spot turns not moving the arms; `Actor.turn` now carries the arms. That build changes 133 more frames (3573–3667, 5143–5263, 5299–5345) → prev15, queued after prev14.
- prev14: 731/1,382 frames. Done ≈08:15, prev15 ≈08:25, then assemble + watch + full_cut_v2 ≈08:50 UTC.

## 07:57 UTC — status
- prev14: 1,151/1,382 (13.8 frames/min with 2 processes). Done ≈08:15; prev15 (133 frames) ≈08:25; full_cut_v2 ≈08:50 UTC.

## 08:45 UTC — director review of the S16 stills
- License: new ID faces built with MPFB (`scripts/s01b_idfaces.py`): two men of LEAD's age and skin tone with different face shape and hair. They're used for the license (dark slicked hair, fuller face) and the passport (light brown fringe, thin face). The read is "not him", not race.
- License text: the glitch slices are removed. Name and DOB are clean; NO MATCH stamp on the text column only.
- License grip: `grip_card()` places the card between the measured thumb tip (on the printed face) and the curled fingers (behind), pose `hold_flat_object`. Child Of the wrist at the grip frame.
- Passport: fingers on the cover edges. body_prop_cross hands vs passport/cover = 0 (the right hand lifts the cover to vertical and lets go).
- S16 camera: opens from his right side (it used to start inside his shirt), glides between items (no dip to the pocket), rises over his head before turning to the elevator.
- prev14 + prev15 (1,515 frames) done. Remaining for full_cut_v2: re-render S16 (≈262 frames) on this build → assemble → watch → push.

## 10:05 UTC — license grip done
- `scripts/s08_card_fit.py` searches the card placement in the wrist's space: no hand edge crosses the card, thumb tip on the front face. body_prop_cross S16 (phone, license, passport, cover; every frame 4144–4668): **0**. Full-res stills `review/s16_fullres/license_f_4360/4420/4470.jpg`: thumb on the front edge, fingers behind, new face, clean text.
- S16 re-render running (prev16, 266 frames, ≈20 min) → assemble → watch → full_cut_v2.

## 11:33 UTC — FULL CUT v2 PUSHED: `review/full_cut_v2.mp4`
- 540×960, 30 fps, 101.9 s (3,056 frames), client VO, fixed-style captions, no frame stamp.
- In v2 (client + director notes on v1):
  - S16 POV: phone ACCOUNT UNAVAILABLE; license pinched (thumb front, fingers behind, new face of his age and skin tone, clean text); passport opening on a different man.
  - S16 hands vs phone/license/passport/cover: 0 crossings.
  - S17/S19 arms natural (arms_side / at_frame); S18 protest gesture.
  - Grey frame at 0:05 gone; S2 lap close-up and S5 table-top frame reframed; S21 holo clear of her face.
  - clip_scan 14 spans → 2 single frames; limb_check ARMBACK 196 → 6.
  - S20 end push stops at 30 cm (page readable).
- Watched start to end before push.
- Known, for v3:
  - S16 exit (≈4612–4640, 0.5 s): the camera grazes LEAD's head turning to the elevator. A new exit was tried; it was not clean (passport through his body), so it was reverted per the director.
  - S12: he leans far over the desk, so mostly the top of his head is visible.
  - S21: ~2 frames of dome strut in the lens.
- Next: 2K MP4 + packed .blend from this build.

## 15:15 UTC — FINAL package = full_cut_v2 (director: v3 cancelled, "finished as it is")
- Scripts are back at the v2 state (commit dc5652a); no v3 changes are in the package.
- `LicensedIdentity_v101_preview_540x960.mp4` = `review/full_cut_v2.mp4` (540×960, 30 fps, 101.9 s, VO, captions).
- `LicensedIdentity_v101_2K_1440x2560.mp4`: 2K upscale of exactly that cut (lanczos + unsharp, captions drawn after scaling), 3,056 frames, 91 MB (crf 24). Spot-checked against the 540 at 6/30/60/90 s.
- `LicensedIdentity_v101_60fps.blend`: packed, 69 MB, built from the v2 scripts + post passes. Opens with --factory-startup, 0 unpacked images, VO packed. Full-res test frames 1700 (180 s) and 5950 (71 s) render clean.
- SETTINGS.md (render check filled in), CREDITS.md, README.md (checks + known issues), beats.json.
