# HighwayHouse_v201 (C32, from-scratch rebuild): build status log

## 09:00 UTC, Dec 23 (T+0:10)
- Read CLAUDE.md, LESSONS_LEARNED, HQ_V2_BRIEF, the C32 brief + VO (42.37 s), COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13), negative README.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/HighwayHouse_v201_PLAN.md` (14 shots / 52 framings, f1–2543, ~57% close-ups).
- C27 pipeline fetched (scripts, compositor devices, grade, render/caption/SFX scripts). The Grafter rig extracted from the packed
  C27 file (animation cleared, IK constraints stripped, recentred on the hips). Hair fix prototyped: strand bump + roughness/colour
  variation on Main_Hair and on the moustache/brow pixels of Main_Skin, plus skin SSS (C27 director fault 3).
- Assets downloaded: Sketchfab CC-BY (Hyundai excavator, wheel loader, road roller, lorry, BMW E30, Volvo 240 pair, VAZ-2103,
  10-car pack, station wagon, rural house) + Poly Haven CC0 (asphalt, concrete, plaster, floor, grass textures; dusk + day HDRIs;
  28 interior/road props).
- Next: sets (EXT highway ring + house, pipe tunnel, kitchen), then the film script. No render timing measured yet.

## 10:16 UTC (T+1:26)
- Sets built (`scripts/set.py`): elevated 6-lane highway lens (two 3-lane carriageways on embankments, concrete retaining walls,
  lane paint, W-beam rails, sodium lamps) around the house on its island; 22.6 m concrete pipe tunnel under the south carriageway
  (bevelled collars, warm strip lights, headwalls); service lane; brick terrace + porch ledge; kitchen interior (teal plaster,
  worn floor, 30+ Poly Haven props, dish rack with 6 plates, the framed photo of the house in fields).
- Film (`scripts/film.py` → `props_fx.py` → `shots.py` → `devices.py` → `camera.py`, rebuilds in ~50 s): blue-hour hook with
  light-streak lanes + logo truck, day survey stage, construction time-lapse (embankment rises, asphalt revealed behind the
  roller, loader buries the torn cheque), 42 traffic cars that flood in at "traffic started", day→blue-hour blend, kitchen truck
  with the DA KRAS FILMS trailer, dish rattle, the photo falls, packing, the drive away with the cyan ghost cheque.
- Devices: house/pipe/home/photo/road-ring outlines (compositor by object index), lime $ counter ($1,000→$200,000+), red survey
  dashes, red ring on the first car, cyan vibration rings (dishes + table), ghost cheque (D1/D5, rejoins + dissolves upward).
- 3 test-sheet rounds (56, 42, 128 frames) fixed: blank whip frames, camera inside his shoulder (OTS shots), unreachable hands
  (developer, rail pat, pipe rim), pipe visible before it was built, car seat in the back row, hands left behind during walks
  (arm stretched out while carrying the box), legs/IK keys drifting across shots, visible area lights, mirrored counter text.
- Grade (43 test frames at 216×384, above the caption band): luma ~93, p2 16, p98 205, SD 47–48, colourfulness 45–49, S 0.34.
- **Preview render started 10:10**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur, 2 workers × 2 threads.
  Measured 29 s/frame per worker → 14.5 s/frame overall; 1272 frames → **ETA ≈ 15:20 UTC**. Captions (fixed style, 40 chunks)
  and the SFX mix (99 CC0 Freesound cues on visible actions + traffic bed) are ready.

## 11:20 UTC (T+2:30)
- Preview pass 1: 326/1272 frames (film f1–~330 and f1273–~1590). Rate 24 s/frame per worker → ~12 s/frame overall
  (2 workers × 2 threads) → **ETA ≈ 14:40 UTC** for the full pass.
- Watched every rendered frame so far (contact pages). Faults found, fixed in the scripts, to be re-rendered and spliced after pass 1:
  - f107–121: the whip after the face close-up landed on the over-bright glazed porch (near-blank beige frames) → now a
    push-down onto the trembling mug; porch/house night glow reduced (also f1580–1646).
  - f1371–1380, f1431–1441, f1519–1521: camera interpolated through the roof / parapet between two set-ups (grey blur frames) →
    the camera solver now splits a shot at every hard reframe and holds, so it never travels through geometry.
- Rig limb check (new `scripts/rig_limb_check.py`, Mixamo bone groups, every 6th frame): hits found and fixed —
  hands into the head (hands-on-head, f2005–2065), hands overlapping under the box (f2101–2131), frame-holding hands too close
  (f1891–1981, f2065–2089), toes under the pipe walkway (f1015–1141). Re-check runs on the final file.
- Captions (fixed style), SFX mix (99 cues) and CREDITS.md are ready.

## 13:15 UTC (T+4:25)
- Preview: 624/1272 frames valid. Workers were switched to the fixed file twice (12:09, 13:14); frames whose camera, pose or
  props changed were found by diffing per-frame camera/bone/prop states between the old and new file (322 frames) and cleared,
  plus the night-lit ranges (f1–121, f1581–1645) and the kitchen (f1647–2162, faces were bleached by the night key light).
- New faults found while watching and fixed: a red tail-lamp sphere floating beside the truck model (its bounds include
  mirrors) → no generic lamps on the truck; 11 affected frames cleared.
- Watched so far (every rendered frame, contact pages): hook dive, offer (hand slides the cheque, $1,000→$200,000+ counter),
  refusal (no palm, tear with both halves in his fists), time-lapse (outline on the house, embankment rising, roller laying
  asphalt), porch pat + thumbs-up, traffic flooding in with the red ring, wheels macro, mug on the terrace edge.
- Rate ≈ 24 s/frame per worker (≈12 s/frame overall). 648 left → **ETA ≈ 15:30 UTC**, then the gap fill, checks and package.

## 14:22 UTC (T+5:32)
- Preview: 744/1272 valid frames. Watched since 13:15: hook re-render (house glow fixed), S5 walk to the pipe, pipe crouch walk +
  face in the pipe, dusk on the terrace edge, kitchen opening.
- Kitchen faces were still pale (key + bulb + window fill too strong at night) and the left hand hovered above the head in
  "hands on head" → night face key, kitchen bulb (160→70 W), window fill (120→60 W) reduced, hands placed on the hair;
  checked on test frames 1703/2021; the 169 kitchen frames already rendered were cleared and are rendering from the fixed file.
- Rate ≈ 24 s/frame per worker (≈12 s overall). 528 left → **ETA ≈ 16:15 UTC**, then gap fill, checks, captions/SFX, package.

## 16:40 UTC (T+7:50)
- Preview pass complete (1272/1272) at 16:20 and assembled (VO + 99 SFX cues + captions); watching it found more faults, now
  being re-rendered (215 frames, ETA ≈ 17:25 UTC):
  - S14 driving close-up blurred: the camera was keyed every 12 frames while the car accelerated, so it drifted against the
    car → keyed every 2 frames (face sharp; checked at f2401).
  - Ghost cheque read as a blank cyan card: Euler flips in its matrix keys smeared it inside motion blur → placed in the
    focus plane above the window, facing the lens, no object motion blur on matrix-keyed props; "$200,000" reads (f2465).
  - Euler flips in the camera itself (f125, f2045, f2053 = full-frame smear) → the camera is keyed as quaternions.
  - The box/photo smeared away on the frame before the kitchen→outside jump (f2097) → held there.
  - **Crossed forearms** in the kitchen pickup/packing beats (f1891–2089): those hand targets were in world X while he faced +Y,
    so each hand went to the opposite side → mirrored; top views at f1915/2067/2080 show the hands on their own sides.
    Also a key added so the hands come down from his head on their own sides (f2064).
- Final rig limb check and the pipeline checks (clip_scan, limb_check, body_prop_cross) are running on the fixed file.

## 18:32 UTC (T+9:42)
- The full preview from the 16:20–18:00 passes was watched as contact pages (all 26 pages, 1272 frames). Staging,
  hands, devices and transitions read; the remaining fault was the grade on faces: **face-skin V 0.85–0.92** on most
  face shots (NL-K target 0.55–0.70; F9 fails above 0.72) = the "waxy, overexposed" look the client rejected before.
- Fix: skin albedo scaled ×0.66 (main rig + developer arm), face key 40→18 W (day), rim 28→16 W, day sky 0.55→0.9, exposure
  0.78→0.85. Test frames 81/401/1283/1455/1695/1861: skin V 0.57–0.69, faces modelled by light.
- Also fixed after watching: the photo-into-box macro (arm filled the lens → high side angle onto the photo), the
  over-the-shoulder photo shot (shoulder filled half the frame → camera raised).
- **Full clean re-render started 18:31** from the final file (so the preview matches the .blend exactly): 1272 frames at
  ≈12 s/frame overall → **ETA ≈ 22:45 UTC**. Packaging is ready: `package.py` gives a 94 MB packed file; packed-file test
  renders match the preview (RMSE 0.6–1.9 %).
- Checks on the fixed file: rig limb check (arm/hand vs torso/head/legs, left vs right arm, every 6th frame) = 1 frame left
  (f1051, 5 toe vertices 2 cm into the pipe walkway, not visible). Pipeline clip_scan flags "self" hits on every frame (its
  MPFB group heuristics misread this rig, as in C27); limb_check finds no MPFB character; body_prop_cross: fingers in the
  cheque (it is gripped), feet on the pipe walkway, hips on the kitchen chair, hands on the box — all intended contacts.

## 19:22 UTC
- Final clean re-render: 270/1272 frames since 18:31. Measured ≈ 23–25 s/frame per worker (2 workers × 2 threads) ≈ 12 s/frame
  overall → **ETA ≈ 22:45 UTC**. Watched the new frames as they land (hook, offer, porch, traffic, terrace): faces now modelled
  (skin V 0.55–0.69), no staging regressions. Packed file rebuilt from the final scene: 94.2 MB.

## 20:13 UTC
- Final re-render: 519/1272 frames (≈24 s/frame per worker, ≈12 s overall) → **ETA ≈ 22:45 UTC**. New frames watched
  (refusal, tear, dusk terrace, kitchen opening): clean.

## 21:05 UTC
- Final re-render: 792/1272 frames (≈24 s/frame per worker, ≈12 s overall) → **ETA ≈ 22:40 UTC**. Watched the new frames
  (time-lapse, empty road + look-up, dish rattle, photo fall, crouch pickup): clean.

## 21:53 UTC
- Final re-render: 1059/1272 frames (≈12 s/frame overall) → **ETA ≈ 22:40 UTC**; then assembly, last watch pass, checks, push.

## 22:45 UTC: final preview complete, package pushed (director review pending)
- Final clean render finished 22:28 (1272/1272, ≈12 s/frame overall). Assembled with VO + SFX + captions + CC-BY credit line;
  2K upscale 84 MB. All 26 contact pages watched: no regressions; faces read; the ending keeps him visible and lit by day.
- Grade (424 frames): luma 102, p2 21, p98 211, SD 48.7, colourfulness 47, S 0.32 → all NL-K targets met. style_check PASS 5/5.
- Packed file 94 MB; 6 frames rendered from it match the preview (RMSE 0.7–2.0 %). Known limits are listed in README.md.
- Nothing was sent to the client.

## Dec 24 00:00 UTC — audio fix (client order, no re-render)
- Removed the repeated "Glitch Whoosh" swish (47 cues from f2 to f2492, a bright 7.8 kHz snip: the scissors-like loop).
  All remaining SFX −6 dB. VO untouched (VO component identical to 1 LSB; limiter never engaged).
- Measured: SFX bus peak −8.56 → −14.56 dBFS (−6.0 dB), RMS −30.5 → −37.0 dBFS; at the whoosh times the 6–12 kHz band
  drops a median 22.5 dB. Delivered audio −21.7 → −22.6 LUFS, peak −5.3 → −6.0 dBFS. Spectrogram: `checks/audiofix_spectrogram.png`.
- Remuxed onto the existing preview and 2K with `-c:v copy` (video bitstreams byte-identical): `*_audiofix.mp4`.
  The .blend has the matching packed SFX stem on channel 2.
- The S9–S14 seating/carry re-render was stopped on the director's order; those fixes are not in these files (see the note below).
- Nothing was sent to the client.
- Note: seating/posture fixes were prepared and checked but are not built into the delivered .blend or MP4s:
  chair at 0.8 scale, car at 1.12, pelvis on the seat surfaces, box-carry and frame grips. body_prop_cross on the fixed
  build: 0 visible crossings on plinth, chair, table, box and frame, and car leg crossings all hidden by the bodywork.
  They are held back so the scripts match the shipped file. Ready to apply on request (needs re-render of f1485–2543).
- Dec 24: the client chose the audio fix only. The _audiofix files are the delivery; the seating patch stays pending.

## Dec 28 — credit rule (client, no re-render)
- C32 never had a logo, end card or title card. The only change is the CC-BY credit: it was two caption-sized lines from
  end−10 s to end−5 s; it is now ONE small line (≈0.008×H, Inter SemiBold so the full credit fits at 85 % width, white @ 55 %,
  soft shadow, 60 px from the bottom at 1920 scale) over the last 2 s of the final driving shot (S14, f2423–2543).
- Re-composited from the original preview frames with the audiofix mix: `*_nocard.mp4` (preview 19.6 MB, 2K 83.7 MB).
  Checked: frames outside the two credit windows are pixel-identical to the audiofix files. The caption overlays are byte-identical.
- Physical-logic note (checklist, Dec 28): the hero car drives forward with him visibly at the wheel. The background traffic
  cars have no drivers behind their glass; fixing that needs a re-render, which was not done.
- Nothing was sent to the client.
