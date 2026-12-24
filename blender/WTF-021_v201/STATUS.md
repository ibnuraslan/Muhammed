# WTF-021_v201 "Levitating Objects With Sound": build status

## 09:47 UTC Dec 24 (T+0:55)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23 BRIEF + batch3_nl CAST_AND_BRIEF, the WTF2 script, the client VO (32.52 s).
- Director plan (fast mode) written and audited (pass 2 PASS): `blender/director/plans/WTF-021_PLAN.md`. VO word timestamps
  transcribed (`blender/director/vo/WTF-021_VO.words.json`, 89 words); the film is built to them (no retime).
- Built from scratch (`scripts/`): set.py (teal acoustics lab, Poly Haven CC0 desk/props/textures, 16×16 = 256-transducer phased
  array with the DA KRAS FILMS label, 1.6 cm EPS bead, laptop with the logo sticker, 50 cm ruler, motor rail + obstacle block,
  emissive beam devices), film.py + perf.py + camera.py (MAIN = the C27/C32 Grafter rig, one camera through ~50 framings).
- Deviations from the plan (studio rules win): the obstacle is an OPAQUE anodised block (no see-through acrylic); no compositor
  outlines (the 5.2 compositor needs a GPU context here; highlight devices are in-render: rings, node discs, pulses, arrows,
  transducer ripple); no dial turn, no pointing, no palms-up and no air-tracing (each read as a hand touching the ball in the
  flipbook) — MAIN keeps both palms on the bench, types, presses one key and fist-pumps with the hand away from the ball.
- Reviewed: 3 still sheets + two full 10 fps flipbooks (every 6th frame) of the whole film; faults found and fixed (head-turn
  sign, cropped heads, a ruler floating 27 cm high, the parked block in front of the lens, ball crossing his mouth in the hook,
  hands reading as touching the ball). Packed file verified with factory startup.
- Split render started (RENDER_READY.md). Measured 16.9 s/preview frame (4 threads). ETA preview ≈ 10:45–11:00 UTC if 3 helpers run.

## 11:45 UTC (T+2:53)
- Split render: this session + 3 helper sessions I started (the director session could not be messaged from here: device-trust
  rule). A 4th helper was refused by a session limit and archived. Segments: seg_1_259 + seg_261_518 (here), seg_519_1036,
  seg_1037_1554, seg_1555_2070 (helpers), plus replacement segments for re-framed spans (seg_519_781, seg_1297_1419, seg_447_553,
  seg_555_661). `scripts/splice.py` applies the base segments first and the smaller replacements over them, keyed by film frame,
  and checks all 1035 odd frames are present.
- Watched every frame of every range (contact pages at full preview cadence) and fixed, each with a targeted re-render of only the
  changed span (the rebuild is deterministic; untouched frames were verified bone-for-bone and camera-for-camera identical):
  1. hook (0.9–2.1 s): the bead lined up with his hanging right hand / forearm → both palms on the bench, bead kept centred;
  2. 3.6–4.3 s: MAIN cut at the right edge in the typing side view → re-framed;
  3. 8.6–9.6 s: torso with the head out of frame → steeper top-down over the array;
  4. 11.2–11.9 s: the ruler right in front of the lens → camera moved to the front-right;
  5. 22.9–23.3 s: the open-hand sweep put his palm beside the bead (read as touching) → gesture removed.
- Rig limb check (arm/hand vs torso/head/legs, left vs right arm, hands vs worktop/laptop/array/block, every 6th frame): 0 hits.
- style_check on the preview: PASS 5/5. Audio peak after AAC: −7.0 dBFS.
- Measured: 15 s per preview frame of wall time with two 2-thread workers on the 4-core box (≈4 frames/min).

## 12:05 UTC (T+3:13) — final
- All segments spliced (1035/1035 frames), preview + 2K assembled with the VO, SFX and captions; every frame of the final cut
  watched on caption pages; both joins of the last fix are seamless. Packed .blend carries the VO and the SFX stem strips.
- Full-res test frames f1, f1001, f2061 from the packed file: clean (≈105 s each at 16 spp, 4 threads).
- Known limits are listed in README.md. Not client-approved; nothing sent to the client.
