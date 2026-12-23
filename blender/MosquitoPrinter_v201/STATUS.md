# MosquitoPrinter_v201 (C26, next-level rebuild): build status log

## 13:15 UTC, Dec 23 (T+0:45)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF, the C26 brief + VO (35.88 s), COMPETITOR_DEEP_ANALYSIS, negative README, STYLE_BIBLE.
- Director plan written and audited (pass 2 PASS): `blender/director/plans/MosquitoPrinter_v201_PLAN.md` (13 shots, 31 set-ups, f1–2190, ~81% close-ups, MAIN 25%).
- C27/C32 pipeline fetched via gh api. MAIN rig extracted from the packed C27 file (`scripts/rig_extract.py`); C32 hair/skin fix (`hairfix.py`) reused.
- Blender 5.2.2 installed in the container (was missing).
- Assets: Sketchfab CC-BY via Objaverse (Aedes aegypti, microscope ×2, 3D printer, lab bench, tweezers, syringe, petri dishes, glassware,
  tube rack, pipette, monitor, lab stool, goggles) + Poly Haven CC0 (hospital_room HDRI, terrazzo/plaster/tile/metal/rubber/wood textures,
  desk lamp, plant, binder, magnifier, medical box, bottles, stool, drawer cabinet, cables, box, clocks, spray bottles).
  The first "mosquito" model was a mechanical sculpture (rejected); the Aedes model has real anatomy but no textures, so it is restyled.
- WOMAN rig: branch `claude/cast-nl-rigs` does not exist yet. Building sets and MAIN's shots first, will pull her when READY.md lands.
- No render timing measured yet.

## 13:55 UTC (T+1:25)
- Sets built (`scripts/set.py`, ~10 s): teal lab (two Sketchfab lab benches, microscope, monitor with live macro images, 25+ Poly Haven /
  Sketchfab props, window with #2CD3D9→#B8D8E0 sky), procedural micro-printer (aluminium frame, rods, steppers, belt, syringe carriage,
  blue luer tip, glass slide, DA KRAS FILMS plate), Aedes mosquito restyle (black/white bands, iridescent wings) on three macro stages:
  SKIN (hook bite on a pore/crease skin patch with arm hairs), SCOPE (backlit slide, specimen, slim procedural tweezers), CY (cyan studio:
  hollow chitin tube, resin shell with a keyed coat front, cut section, human hair, sand grain, woodpile lattice, brass FDM nozzle,
  half cross-section with the ink front), BORE (camera inside the lumen), LEAF (live mosquito on a sunlit leaf).
- Film (`scripts/film.py` → perf / props_anim / devices / camera, ~6 s): MAIN (lead scientist, blue nitrile-glove recolour on the hands)
  in 1b, 3a–c, 5c, 8b, 11b, 13b–c with face keys (22-key kit), blinks, idle noise, IK gestures (point, palms-up shrug, present);
  11 compositor rims/fills, 3 rings, 4 labels, bore dashes; 31 camera set-ups with hard cuts; NL-K grade.
- 4 test-sheet rounds (93 frames each: first/mid/last of every set-up) fixed: ghost frames at cuts (shutter now starts on the frame),
  GLB props losing their grounding offset (sunk monitor etc.), back-of-head framings (cameras moved over the bench), arm flung behind
  in the present gesture (re-staged), dark slab tweezers, mirrored label reflection in the slide, nozzle parts visible outside S11c,
  ink front growing the wrong way, popcorn sand grain, lamp arm crossing his face, off-arm hook mosquito (now ray-cast onto the forearm).
- Rig limb check (arm vs torso, arm vs arm, hands vs printer/bed/slide/monitor), every 2nd frame: 0 hits after fixing the present
  gesture (hand dipped into the printer base at 1147–1183 / 2105).
- WOMAN rig still not available (no `claude/cast-nl-rigs` branch). Her plan beats (point at screen, thumbs-up) are given to MAIN or dropped.
- **Preview render running since 13:35**: 540×960, every 2nd frame (1095 frames), 6 spp + OIDN, motion blur, 4 workers × 1 thread.
  Measured 45–68 s/frame per worker → ~16 s/frame overall → **ETA ≈ 18:30 UTC**. Captions (41 chunks + CC-BY credit line 26.5–31.5 s)
  and the SFX mix (63 cues, 26 CC0 Freesound clips, visible sources only) are ready.

## 14:55 UTC (T+2:25)
- Watching preview frames as they land (contact pages). Found and fixed in the scripts:
  - 1b (f41–64): forearm mosquito read as a white comb, first frames mostly shirt blur → darker forearm copy, camera backed off.
  - 5a/5b (f591–760): the tube did not wobble or bend (Simple Deform failed) → shape keys "Sway" (±4 cm at the tip) and "Kink"
    (40° at the crack on "fragile"); 5b reframed wider so the bend reads.
  - 8b / 13c: MAIN cut by the right frame edge → reframed; brows lifted in proud/grin (read stern).
  - 11b (f1661–1740): face pushed out of the right edge, monitor and point gesture never in frame → wider framing on face + screen.
- Queue switched to the fixed file at 14:34: the 174 frames already rendered in those ranges were deleted and are re-rendering; the
  rest are kept. Rate 4.6 frames/min (4 workers × 1 thread, ~52 s/frame each, ~13 s/frame overall). 201/1095 done → **ETA ≈ 18:10 UTC**.
- WOMAN: director says she must not be dropped; `claude/cast-nl-rigs` is polled every 20 min. When she lands, her colleague beats go back
  in (3b lean + point, 3c two-shot nod, 5c glance, 8b laptop nod, 11b thumbs-up, 13c thumbs-up on "printer") and only those shots re-render.

## 15:50 UTC (T+3:20)
- **WOMAN landed** (`claude/cast-nl-rigs`, READY 15:01): `scripts/woman.py` appends `Woman_rig.blend` (path in env `WOMAN_RIG`), her IK
  targets unparented and keyed in world space; A-pose rest → her hands are always IK-keyed down/relaxed when idle; arms stay below head
  height (README limit). Beats back in: 3b lean + points at the tube on the monitor (MAIN leans in instead of pointing), 3c turns to MAIN
  and nods (two-shot), 5c beside him glancing monitor → him, 8b left of the printer looks + nods + smile-lean, 11b beside him at the
  monitor leans in, nods, smiles (MAIN's point removed there: it threw a giant hand at the lens), 13c smiles and presents the printer
  with an open palm on "printer". Cameras 3b, 5c, 8b, 11b, 13c reframed as two-shots (test sheets checked).
- Rig limb checks every 2nd frame: MAIN 0 hits; WOMAN (vs own torso/arms, MAIN's body, printer, monitor) 0 hits.
- Queue switched to the WOMAN file at 15:27 (frames of her shots and the new S2b lift rim deleted and re-rendering). 3 workers now
  (each 3.8 GB with both rigs; 4 would exceed the 16 GB limit). 298/1095 done, ~3.3 frames/min → **ETA ≈ 19:50 UTC**.

## 16:50 UTC (T+4:20)
- Kept watching every landed frame. New fixes:
  - 3a (f156–215): face slid out of the left edge while he leaned back → re-targeted on his head (second nudge for f169–215 queued).
  - 3b (f216–290): WOMAN pointed with her back/hair to camera → split: OTS monitor insert f216–247 (lime ring now 236–247 on "useful"),
    then a reverse over-the-bench two-shot of both faces f248–290.
  - 6b (f891–950): the probe tapped the air 1 cm from the tube → probe flipped; its tip now touches the coat at f910 (checked).
  - 10b (f1471–1570): sand grain read as popcorn → faceted jittered quartz polyhedron with bevelled facets, frosted bump.
  - S2b: second cyan rim on the lifted tube (rendered, reads).
- Queue switched to each fixed file (frames of the changed ranges deleted, the rest kept). 3 workers (one with 2 threads, all 4 cores;
  3.8 GB each). 349/1095 at 16:42, ~4.2 frames/min → **ETA ≈ 19:45 UTC**.

## 17:48 UTC (T+5:18)
- Watching continues. More fixes (each re-rendered and re-checked on its contact page):
  - 3a: MAIN's head turned away from the over-bench camera (back of head) → head kept toward camera in 3a, face 3/4 in frame (ok).
  - 3b: WOMAN's pointing arm came at the lens in the reverse angle → her point is now f238–246 (in the OTS insert, ring 236–247),
    and f248–290 is a face single of WOMAN (smile, wonder) from her front-right (ok).
  - 7a: needle and tube tiny at the frame edges → pulled back so both read from the first frame (ok).
  - 11c: "mosquito tube" / "normal nozzle" labels too large for the framing (cut at the edge) → resized and re-placed.
- 528/1095 frames at 17:47, ~4.8 frames/min (3 workers, all 4 cores) → **ETA ≈ 19:45 UTC**.

## 18:08 UTC (T+5:38): grade fix → full preview re-render
- style_check on the 571 frames rendered so far: **FAIL 3/5** (contrast 0.130 < 0.185, highlights 0.002 < 0.003); NL-K pooled: luma 126,
  p2 40, p98 190, SD 34 (flat, lifted blacks). The grade had to change, so every preview frame has to be re-rendered to match the .blend.
- Colour-management Curves turned out to act before the display transform (tested), so finished JPGs cannot be regraded to match.
  New method: the preview is rendered as **linear half-float EXR** (`scripts/exr_render.py`) and converted with the film's own view
  settings (`scripts/exr_to_jpg.py`, verified against a direct render: 1.1 levels mean difference). Future grade tweaks = no re-render.
- Grade search on 28 sample frames (every shot): **AgX – High Contrast, exposure −1.0, compositor saturation 0.92** →
  style_check **PASS 5/5** (contrast 0.191, highlights 0.011) and NL-K all in range: luma 119, p2 16.9, p98 212, SD 51.7,
  colourfulness 63.7, S 0.47, V 0.56. Checked by eye: skin natural, cyan stages stay cyan.
- Full EXR preview pass started 18:06 (3 workers / 4 cores, ~4.6 frames/min) → **ETA ≈ 22:00 UTC**. All shot fixes from the
  watch rounds are in this pass. The old-grade frames (watched) are kept only for reference.

## 19:08 UTC (T+6:38)
- EXR preview pass: 264/1095 frames (started 18:06), measured ~4.3 frames/min overall (~50 s/frame per worker, 3 workers on 4 cores)
  → **ETA ≈ 22:20 UTC**. Converted frames f1–211 watched (match the watched old-grade versions, new grade, 3a face in frame).

## 20:08 UTC (T+7:38)
- EXR preview pass: 503/1095. Fixed during the pass (re-rendered, checked): f215 head motion-blur at the 3a→3b cut (pose now held
  through the cut), 11a/13a print-head zig-zag smear (smooth raster sweeps). Rate ~4.3 frames/min → **ETA ≈ 22:30 UTC**.

## 21:05 UTC (T+8:35)
- EXR preview pass: 718/1095. Fixed during the pass: 11b (WOMAN hidden behind MAIN's head, monitor never in frame) → split into an
  over-the-shoulder shot of the lattice on the monitor (f1661–1699) and a face shot of MAIN with WOMAN beside him (f1700–1740); both
  checked on test frames and in the pass. Watched so far in the final grade: f1–647, 745–1185, 1467–1695.
- ~4.5 frames/min → **ETA ≈ 22:30 UTC**, then the full watch (watch_pages), captions/SFX assembly, style_check, packing, 2K.

## 22:08 UTC (T+9:38)
- EXR pass 983/1095. Fixed during the pass: 9b ink column skewed by a taper deform (removed; clean front now), S9b tube rim
  shimmered on the transparent cut walls (dropped), 13b opening expression read angry (now curious → wonder). SFX mix updated for
  the new cuts (64 cues). ETA ≈ 22:35 UTC, then the full watch, assembly, style gate, packing, push.

## 22:38 UTC (T+10:08): EXR pass complete; full watch of the assembled preview
- All 1095 frames rendered (22:32), converted with the film's view settings, assembled with VO + SFX + captions: 540×960, 30 fps, 36.5 s.
- Watched all 11 contact pages (every frame, with captions). Faults found and being re-rendered (94 frames):
  - 11b face shot (f1701–1739): WOMAN's hair right behind MAIN's chin (merging heads) → she steps out of that shot.
  - S12 (f1871–1939): a mosquito leg swept past the lens as a dark blur → camera path kept further from the legs.
  - 13c (f2101–2189): MAIN cut by the right frame edge → two-shot recentred (checked on test frames).
  - Credit line too long for 540 px (clipped at both edges) → shortened (364 px wide), captions rebuilt.
- Everything else on the pages passes: hands with arms, no limbs through bodies/props, faces readable, no blank/blurred stretches,
  no holds over 2 s without motion, captions one line in the fixed style.

## 23:30 UTC (T+11:00): delivered to the branch
- Last fixes after the full watch: S12 cut at f1920 to the proboscis close-up (no leg past the lens), 11b face shot without WOMAN,
  13c recentred, credit line shortened. Final preview re-assembled and the changed ranges re-watched.
- style_check on the final preview: PASS 4/5; NL-K numbers in README.
- Packed .blend 93.1 MB (set/prop maps 1K, HDRI 1K, never-seen soil decimated, 4 unused face keys removed); factory-startup render
  of 4 frames matches the watched preview. 2K (1440×2560) 39 MB. VO padded to 36.5 s.
- Natural posture rule (Dec 24): checked, no kneeling/squatting in the film.
- Nothing has been sent to the client.
