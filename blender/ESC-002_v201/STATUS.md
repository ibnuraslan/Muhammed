# ESC-002_v201 "Turn One Year of Steel Into a 1 cm Wire": build status log

## 20:20 UTC, Dec 23 (T+0:15)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23 BRIEF + SCRIPTS (ESC-002), batch3_nl CAST_AND_BRIEF.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/ESC002_SteelWire_PLAN.md`
  (52.0 s, f1–3120; MAIN on screen ~62%, close-ups ~48%; logo on the spool flange 22.6–25.0 s and 50.5–52.0 s).
- No VO yet: timed from the script (2.7 words/s + 0.4 s per sentence break), see TIMING.md. Retime with
  `pipeline/retime_to_vo.py` when `blender/director/vo/ESC-002_VO.mp3` lands.
- Container had no Blender: installed 5.2.2 at /opt/blender. MAIN (Tripo 01a29ec3) extracted from the packed C27 file
  (`scripts/extract_rig.py`: animation cleared, IK/HandRot constraints stripped, rig helper constraints kept).
- C32 v201 pipeline fetched (hlib/char/hairfix/camera/devices/captions/mix_sfx/queue_render). Poly Haven CC0 assets fetched
  (foundry + stadium + sky HDRIs, metal/concrete textures, pliers, tape, tool chest, shelves, crate, lamp, cart, gloves, barrel).
- Next: sets (mill, wire die, orbit/Earth, stadium + pitch, bench), then the film script. No render timing yet.

## 21:15 UTC (T+1:10)
- Film builds from scripts in ~35 s: `sets.py` (mill, Earth/space, stadium + town, cart, spool, cutter) → `film.py`
  (MAIN performance) → `film_fx.py` (props, fans, devices, compositor labels, grade) → `film_cam.py` (one camera, 10 shots).
- 4 test-sheet rounds fixed: MAIN off-frame in the hook, pour leaving the ladle bottom (now from the lip), mirrored "1 cm"
  device, camera inside the spool/cart (black frames), cloud cards whitening the aerials, a black town pitch, a hub cap
  through the logo, a rack cheek in front of the logo, straight "mannequin" arms reaching the spool (pats moved to the coil side),
  the cart model facing backwards (measured by ray casts; turned 180°, seat/deck heights measured), a readable "AREA 9" print
  on the cart texture (painted out), teeth-baring grin (smile keys toned down), lime glow wash from the fan coils.
- Rig limb check (cast rig, every 6th frame) round 1: fixed the spool/cart hits above; re-check runs on the render file.
- No VO yet: a clearly marked espeak **scratch VO** (`scripts/scratch_vo.py`, timed to the plan's beat starts) is used for the
  review preview only; captions (`scripts/captions.py`, 43 one-line chunks) and the SFX mix (`scripts/mix_sfx.py`, 86 cues +
  5 beds, CC0 Freesound, `scripts/sfx_credits.json`) are built on it. Retime when the client VO lands.
- **Preview render started 21:11**: 540×960, every 2nd frame (30 fps), 6 spp + OIDN, motion blur, 2 workers × 2 threads.
  Measured 13–17 s/frame per 4 threads → ≈8 s/frame overall; 1536 frames left → **ETA ≈ 01:00 UTC**.

## 21:55 UTC (T+1:50)
- Watching the preview as it renders (contact pages). Fixed and re-queued: the pull-back wide (MAIN half off the left edge,
  f121–245), the town wide (flat green → field patches, glowing outlines), the dive (skimmed the stand roof → enters over the
  pitch), the corner-flag beat (brown board flag → small yellow flag; ring raised to 1.22 m so the point reads; camera arcs).
  Limb check on the render file: 7 frames (fist into the cart roof; right arm carried over a stance jump) → fixed, re-check 0.
- Workers switched to the fixed file at 21:53; affected rendered frames cleared. ≈1500 frames left at ≈9 s → **ETA ≈ 01:45 UTC**.
- Packaging trial: 40 MB packed, factory-startup load OK, no libraries, nothing unpacked, frames 1–3120, scratch VO strip packed.

## 22:40 UTC (T+2:35)
- More review fixes from the contact pages: the pool close-up read as pink marble → its own molten material (dark crust,
  orange→amber, lower emission); MAIN's shirt bleached white in the corner-flag beat (he faces straight into the sun there) →
  face key and sun eased down for that beat only. Workers switched to the fixed file at 22:37; f121–329 and f1701–1805 cleared.
  ≈1430 frames left at ≈9 s → **ETA ≈ 02:00 UTC**.

## 23:30 UTC: CLIENT VO IN, RETIMED, RENDER READY (split rendering)
- VO checked: whisper transcript of `ESC-002_VO.mp3` matches the script word for word (129 words, speech 0.00–44.18 s).
- Retimed with sentence-level anchors (`scripts/make_anchors.py` → `scripts/ESC002.anchors.json`, warp 0.74–1.10×, no speed jumps):
  **film frames 1–2742** (45.7 s). The pre-VO preview render was stopped (obsolete timing).
- SEATING RULE applied (new client rule): the cart seat was faulty — MAIN sat facing away from the wheel, his hands sank into the
  seat and he drifted inside the cart while driving (interpolation). Fixed: the cart drives with its real front leading, the spool
  rack moved to the rear deck, MAIN faces the wheel with the pelvis on the cushion against the backrest, palms on the thighs, and is
  Child Of the cart for the whole seated range. Rig body-vs-cart check every 3rd seated frame = **0**; front/side/3/4 stills checked.
  NATURAL POSTURE RULE: no kneeling anywhere in the film.
- `RENDER_READY.md` + `render_range.sh` + packed `ESC-002_v201_60fps.blend` (40.3 MB, factory-startup clean, VO packed) pushed.
  Helpers: ranges 687–1371, 1373–2057, 2059–2742. **This session renders 1–685 (started 23:29).**
- Note: a direct reply to the director session was refused by the platform; status is logged here.

## 23:40 UTC
- Range 1 (f1–685) rendering here since 23:31: ≈15 s per preview frame overall (2 × 2 threads) → done ≈01:00 UTC.
- Render kit fixed and re-tested on the packed file (commit 8c74733; e32183c's range_render.py failed at start-up).
- Captions rebuilt on the client VO word timestamps (43 one-line chunks + the 5 s CC-BY line at end−10 s … end−5 s); SFX mix
  (86 cues + 5 beds) warped through the same anchors as the picture, padded to the full 45.7 s; `scripts/assemble_final.sh`
  ready (lossless concat → captions + mix → preview 540×960 and 2K 1440×2560).
- style_check on frames sampled across the packed VO file: **PASS 5/5**. Full-film rig limb check on the packed file running.

## 00:10 UTC, Dec 24
- Watched range 1 as it renders: the wire shot (VO f271–471) was faulty — the "race along the wire" ran into the capstan (a blurred
  grey cylinder filled the frame, then an orange blur) and the 1 cm macro was dominated by blurred rail bars with an illegible 3D label.
  Re-staged: a clean high 3/4 of the die → glowing tip → capstan (wire rising to the roof), and a steep 1 cm macro over the clean floor
  with a compositor label "1 cm THICK". Packed file updated (40.4 MB; the change is confined to f271–471 = range 1, so helper ranges
  rendered from the e32183c/8c74733 pack stay valid). Range 1 restarted 00:08, ETA ≈01:15 UTC.
- Full-film rig limb check on the packed VO file: only fingers 1–2 cm into the lever knob in f1–133 (the intended fist grip, checked
  visually); 0 elsewhere (seated range 0).
- No helper segments on the branch yet.

## 00:35 UTC
- Pre-watched the helper ranges from the packed file (every 20th frame): all beats read, labels land; one fault — the "one giant line"
  in space (VO f697–957) was mostly black frames (thin line, Earth sliver at the edge). Re-staged (Earth centre-left, the line runs out
  across the frame, cut ticks visible); packed file updated (change confined to f697–957). **I re-render f697–957 myself and splice
  it over the helper segment** (chained to start when range 1 finishes, ≈01:15 → ≈01:50).
- Range 1: 150/343 frames. No helper segments on the branch yet.

## 00:40 UTC
- Watched range 1 f101–485: pour, pool (now molten), re-staged wire shot and 1 cm macro read cleanly; one fault fixed — the move
  from the wire 3/4 into the macro passed through the safety rail (2 yellow blur frames, f381–383) → now a held reframe. Packed file
  updated again (change confined to f371–395, range 1); f371–395 re-render chained after range 1.
- Timeline: range 1 ≈01:35, fix ranges (f371–395 + f697–957 over the helper segment) ≈02:15, then concat + watch + 2K.
- **No helper segments on the branch yet (00:40).** Without ranges 687–2742 the preview cannot be completed by 03:04.

## 01:05 UTC
- Watched range 1 f211–571: pool, wire shot, macro, the look-down on MAIN and the sky/space transition read; one more fault fixed —
  the climb through the skylight brushed the roof truss and the yellow pulley (≈0.3 s of blur, f511–529) → routed 1 m clear.
  Packed file updated (change confined to f473–553); f371–395 + f473–553 re-render chained after range 1 (≈01:20).
- Range 1: 233/343 valid. Fix range f697–957 (over the helper segment) chained too. **Still no helper segments (01:05).**

## 01:30 UTC
- Range 1 (f1–685) rendered and watched end to end (contact pages): hook, pour, pool, wire shot, 1 cm macro, skylight climb, orbit
  pull-back with the thickening band and the counter → "3 BILLION KM". All read; the two fixed sub-ranges (f371–395, f473–553) and
  the space-line fix (f697–957) are rendering now (≈02:05). Then range 1 is encoded to `segments/seg_1_685.mkv` and pushed.
- **No helper segments on the branch at 01:25.** Rendering ranges 687–2742 here alone would take ≈4 h on this 4-core container,
  so the 03:04 deadline depends on the helpers.

## 02:00 UTC
- **Range 1 pushed:** `segments/seg_1_685.mkv` (343 frames, FFV1, 73 MB), watched end to end with the fixes spliced in.
- Bug found and fixed in `render_range.sh`: it encoded only the first frame (numbered pattern vs odd frames) → glob input; see
  RENDER_READY.md for the one-line re-encode if a helper already rendered.
- Still no helper segments (01:57). As insurance this session now renders the rest of range 2 (f687–695 + f959–1371; f697–957 is
  already done from the fix render), ≈02:45 UTC.

## 02:45 UTC: director rules (Dec 24) applied
1) No stray outlines: none in this film; the only glows are the plan's devices (fan coils, town-field outlines, lap trail).
2) Credit line moved to a 2 s end card appended by `assemble_final.sh` (no mid-film credit overlay any more).
3) Audio: VO and SFX buses mixed separately; SFX RMS set 6 dB under the VO RMS; master peak −6.5 dBFS (measured), no constant beds
   outside their visible sources.
4) **Aqua no-cloud sky: NOT met.** The world uses a partly-cloudy sky HDRI (mill skylight, the climb, the stadium); changing it needs a
   full re-render of every sky frame, not possible before 03:04. Flagged for the next pass.
- Range 2 (f687–1371) rendering here: 299/343. Still no helper segments on the branch.

## 02:58 UTC
- **Range 2 pushed:** `segments/seg_687_1371.mkv` (343 frames; f697–957 = the re-staged space line). Watched.
- CLIENT HOOK RULE applied: the opening had MAIN on screen only for ≈0.8 s before a ladle close-up → now a push-in on MAIN at the lever
  with the pour for the first 2 s, rising to the ladle with MAIN still in frame (checked on test frames). Packed file updated
  (change confined to f1–131); the opening is re-rendering now (≈03:15) and will replace those frames in seg_1_685.
- Known limits logged for review: aqua no-cloud sky rule not met (cloudy HDRI); in the "360 m" beat MAIN sits at the left frame edge.

## 03:15 UTC: PARTIAL preview pushed (first half only; NOT a delivery)
- Opening re-rendered for the client HOOK rule (push-in on MAIN + the pour for the first 2 s) and spliced into `segments/seg_1_685.mkv`
  (new frames converge pixel-exactly with the old ones by f161).
- `ESC-002_v201_preview_PARTIAL_f1-1371.mp4` (540×960, 24.9 s = film f1–1371 + the 2 s credit end card) and
  `ESC-002_v201_2K_PARTIAL_f1-1371.mp4` (1440×2560 upscale), with the client VO (cut at 22.9 s), SFX (−6 dB under the VO, −6.5 dB
  peak) and the fixed-style captions. Every source frame watched; assembled video checked at 2 fps (captions on their beats, seamless
  join, end card); style_check **PASS 5/5**.
- **Missing: f1373–2742 (ranges 3–4).** No helper segments reached the branch. The full preview + 2K follow as soon as those
  segments exist (`scripts/assemble_final.sh segments/ CAPS MIX.wav OUT`); this session can render them itself in ≈4 h.
- Known limits: aqua no-cloud sky rule not met (cloudy HDRI); "360 m" beat has MAIN at the left frame edge; the line-in-space holds a
  similar framing for ≈3.5 s (slow drift).

## 03:45 UTC
- Second half (f1373–2742) rendering here since 03:15 (no helper segments arrived). Watched the first frames: crane over the stand
  roof + town reveal read. Fixed the 80,000 km / ×2 shot (VO f2059–2393): the chain was a hair-line and the camera nearly static for
  2.5 s, and the counter blinked out between values → thicker brighter chain, a ~95° orbit, hard counter swaps. Packed file updated
  (change confined to that shot); range 4 restarted from f2059 on it. ETA for the full film ≈06:00 UTC, then watch + assemble + push.

## 04:45 UTC
- Watched second-half frames f1373–1629 and f2059–2407: flag beat, climb to the aerial, the orbit with the twice-around chain and the
  dive back read. Fixed: the lap trail ("wrap it around a football field") was invisible from the aerial (thin, on the white touchline)
  → thick lime-glowing trail that visibly draws around the pitch. Packed file updated; every rendered frame showing the trail cleared
  (f1547–2057, f2405–2742) and both workers restarted. 260/685 second-half frames valid → ETA ≈06:20 UTC, then watch + assemble + push.

## 05:48 UTC
- Watched f1613–1665 (the lap now visibly draws round the pitch) and f2405–2597 (dive back, MAIN beside the spool, "360 m LEFT").
  Fault: with the thicker glowing trail, the near-ground shots showed a big glowing band across the ground at the cart (director
  rule 1: no stray glows) → the trail is shown only while it is laid and the loop closes (hidden after the brake). Packed file updated;
  affected frames (f1679–2057, f2405–2742) cleared, workers restarted. 321/685 valid → ETA ≈07:05 UTC.

## 07:30 UTC: FULL preview + 2K pushed (director review pending)
- Second half rendered here (no helper segments arrived); all four segments complete (343+343+343+342 = 1371 preview frames).
- Watched every frame of the second half (contact pages) and the assembled full video at 2 fps (captions on their beats, joins clean,
  end card). Fixes during the second half: visible chain + orbit + hard counter swaps (80,000 km beat), lap trail visible only while
  it is laid.
- `ESC-002_v201_preview.mp4` (47.7 s = 45.7 s film + 2 s credit end card) and `ESC-002_v201_2K.mp4` (72 MB). style_check PASS 5/5,
  audio peak −6.5 dBFS. README/SETTINGS written; FINAL_PACKAGES.md: ESC-002 ON HOLD (director review; aqua-sky rule not met).
  The PARTIAL files were removed.
