# MimePolice_v201 (C31): build status log

## 12:50 UTC, Dec 23 (T+0:25)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF, C31 brief + VO (44.43 s), COMPETITOR_DEEP_ANALYSIS, negative README.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/MimePolice_v201_PLAN.md` (13 shots / 51 framings, f1–2700, ~62% close-ups, MAIN ≈50% screen share).
- Blender 5.2.2 installed in the container. MAIN rig extracted from the C27 v201 package (`scripts/extract_rig.py`), hair/skin fix from C32 v201 (`scripts/hairfix.py`).
- Mime wardrobe as shader/attribute work (`scripts/mime_look.py`): white greasepaint face, black eye marks, Breton stripes on tee + forearms, white gloves, black trousers/shoes; beret prop (Child Of head).
- Assets: Sketchfab CC-BY (police hat, beret, VW Beetle, Canyon taxi, BMW E30, money set, traffic light, ...) + Poly Haven CC0 textures/props downloading.
- Supporting rigs (YOUNG, SECOND, OLDER, WOMAN) not yet on `claude/cast-nl-rigs` (branch not found at 12:45). Building set + MAIN shots first.
- No render timing measured yet.

## 13:35 UTC (T+1:10)
- Set built (`scripts/set.py`, ~30 s): colonial intersection with 40+ facades (procedural louvred-shutter windows, lit shop fronts,
  striped awnings, Spanish shop signs, iron balconies, bunting, cables), city hall with a stone balcony + banners, zebra (6 bars that
  rise into the chart), traffic lights, lamps, plants, cafe tables, fruit stall, background roof grid + domed church; client sky
  gradient #2CD3D9 -> #B8D8E0 for camera rays, Poly Haven pure-sky HDRI for light. Hero taxi baked from Sketchfab (CC-BY) with
  spinning wheels, open driver window, DA KRAS FILMS door decal, checker band.
- Film script (`film.py` -> `shots.py` -> `devices.py` -> `camera.py`, rebuild ~2 min): all 13 shots of the plan staged to the VO
  (f1-2700), multi-actor framework (`actors.py`), note hand-over baked to the finger bones, cap fling, 560-cap rain with a "≈2000"
  counter, invisible-box routine, leap + somersault, stop palm, horn mirror, tiptoe, strut, cards, the zebra-to-chart ending, 14
  highlight devices (compositor outlines/fills), red pins, red X, dotted path, lime ring, -50%+ readout; captions (fixed client style,
  46 chunks) and a 132-cue visible-source SFX mix (CC0 Freesound) ready.
- Three low-res staging review rounds (every 15th frame) fixed: black frames from cameras inside bodies/buildings/the taxi, the mime
  shader lost to a material-name collision, lamp/traffic-light lens blockers at MAIN's corner (corner moved), balcony iron rail
  blocking the mayor (now a stone parapet), black-speck caps (now white-topped, near-lens rain added), arm crossing the torso at
  the pocket, hand-to-mouth (removed), giant-hand macros (re-framed), a closed card crate (now open).
- **Supporting rigs still missing** (`claude/cast-nl-rigs` not on the remote at 13:23). SECOND/OLDER/YOUNG/WOMAN + 2 extras are
  MAIN-rig placeholders with costume recolours so staging/cameras can be finished; they will be swapped for the real cast rigs
  when READY.md lands. Nothing is rendered for delivery with placeholders.
- No final s/frame measured yet; staging stills render at ~1 s/frame (180x320, 4 spp).

## 14:15 UTC (T+1:50)
- Two more staging rounds fixed: duplicate frame-1 stances (the cop was parked off-set in S1-S3, leaving a floating arm),
  S2 hand-over macro now shows both hands + the note with the taxi behind, S7a/S8c/S9c/S12d/S13 camera paths moved out of the
  taxi, buildings and the parked car; card crate opened; chart framing shows the bar staircase; readout above the last bar.
- **Mirrored text found and fixed**: the north-side shop signs and "PALACIO MUNICIPAL" were mirrored (rotation sign). All
  frames rendered before the fix were discarded.
- Grade on 11 representative preview frames: luma 97 (90-120), p2 6.5 (lifted the black point a little), p98 201, SD 58,
  colourfulness 51, S 0.42; style_check PASS 4/5 (bright highlights 0.002 is the low metric).
- **Measured preview speed: ~8 s/frame at 4 threads (540x960, 6 spp + OIDN, motion blur), ~12 s/frame overall with 2x2
  workers in practice -> full 1350-frame preview ≈ 4.5 h of CPU.**
- Preview render started 14:13 on the 416 frames that show no placeholder character (frustum test `who_in_frame.py`):
  ETA ≈ 15:40 UTC. The remaining ~930 frames wait for the cast rigs (cast session still rigging WOMAN at 13:05).

## 15:08 UTC (T+2:43)
- Preview batch 1 finished: 416 placeholder-free frames (S3b-S4, S5d, S6c-S8, S9b, S10b, S13 chart + bow), 14:13-14:58,
  measured **12.9 s/frame overall** (2 workers x 2 threads, 540x960, 6 spp + OIDN + motion blur). Watched as they landed:
  crane start re-routed (traffic light + bunting in the lens), S10 start re-aimed, red X toned down (read pink).
- **WOMAN rig landed** on `claude/cast-nl-rigs` (READY.md, 14:56) and is in the film (`rigs.json`): jaywalker, the shamed
  walker and the card resident. Her shots exposed a lamp post at f1501-1530, a cropped crown in the blush macro and a too-tight
  cards-up framing: all re-framed. Arms kept below head height in her close shots (README limit 1).
- Batch 2 rendering now: the 59 frames that show only MAIN/WOMAN, plus the re-framed ranges. SECOND, OLDER and YOUNG are still
  being rigged by the cast session (SECOND rigged but not READY yet); ~870 frames wait for them.

## 16:05 UTC (T+3:40)
- Rig limb check (multi-actor, Mixamo groups, every 6th frame, all actors incl. placeholders) found 4 issues, all fixed:
  cop's arms touching at the pocket (f241: the note now goes to his right trouser pocket, outside the hip), MAIN's arms
  touching mid-somersault (f1147, hands wider), **MAIN's right arm through his torso while pressing the bar (f2551-2575)**
  (re-staged: he stands behind the bar, both palms on its top, face to camera; bars max 1.5 m so his head clears them),
  a graze at the hat tip (f2647). Ticket pad on the cop's belt removed (read as a white blob).
- Hand crops at 1080x1920 (MAIN: invisible box, ta-da, stop palm, mirror, chart, bow): defined glove fingers. The S12
  thumbs-down read as a flat palm at line distance -> replaced by a palm-down "slow down" pat (plan deviation, simplify rule).
- 125 restaged MAIN frames re-rendered (flip, chart press, bow). Preview frames on disk: 541 of 1350.
- Still waiting for SECOND / OLDER / YOUNG on `claude/cast-nl-rigs` (READY.md lists only WOMAN at 16:03).

## 16:50 UTC (T+4:25)
- OLDER (mayor) and SECOND (corrupt cop) rigs landed and are in the film: mayor = dark suit recolour of the cardigan (flat cap
  and glasses kept: they are part of his hair/face meshes), close-ups favour his right side (README limit 1), "idea" finger
  moved to his far hand (the near hand filled the lens), warm skin pulled to neutral (saturation 0.78); cop = navy recolour of
  the hoodie + joggers, black shoes, police cap on the head bone (lowered onto the hair).
- Extras dropped: every extra would have been a copy of a cast face (clone). S11 laughter comes from YOUNG in the taxi; the S12
  line is WOMAN (card) + MAIN (palm-pat). Plan deviation logged.
- Preview frames on disk: 641 / 1350 (all frames with MAIN/WOMAN/OLDER only). Next: the SECOND frames (S1-S5) as soon as the
  current batch ends, then YOUNG (~430 frames) when his rig lands (still not on the branch at 16:30).

## 17:30 UTC (T+5:05) — BLOCKED ON YOUNG
- 795 / 1350 preview frames rendered and watched as they landed: every frame that does not show YOUNG. S4a "second bribe"
  re-framed (190-210 mm, lime outline on the fanned notes) and re-rendered.
- **Blocker:** the remaining 555 frames all show YOUNG (the taxi driver: S1 bribe hook, S3 wink, S8-S9 brake + horn, S11
  laugh, S12 speeding + mortified, S13 waiting at the light). `cast_nl/young/README.md` says **NOT READY — do not use in a
  film** (`wip/Young_rig_WIP.blend`: jacket fragments float by the hips, strings from sleeves to hips). The cast session is
  idle waiting for the director's answer to "Should I do another pass on YOUNG now?" (16:24). A direct message to the
  director session was refused by the platform from this session, so it is logged here.
- When `Young_rig.blend` is READY: plug it into `rigs.json` (collection `Young`), check his shots (seated in the taxi:
  he sits with hips flexed ~84°, his README limit 2 is about deep squats, to be checked), render the ~555 frames (~2 h),
  then watch the full preview, run the checks, package and push.

## 18:00 UTC (T+5:35) — still blocked on YOUNG
- YOUNG is still only `wip/Young_rig_WIP.blend` ("do not use in a film"). I tried two film-local repairs for his seated taxi
  poses and **rejected both** on renders: deleting over-stretched jacket faces left black holes in the jacket in his close-ups,
  and re-skinning the jacket from the body tore the sleeves off the arms. Not used; waiting for the official rig.
- **Package size problem (needs a director decision):** a trial package is 263 MB; with the extras removed and a size pass
  (`scripts/slim.py`: 2K textures for supporting cast, decimated hair/jeans/shoes, unused shape keys and build attributes
  dropped, lighter set meshes) it is ~172 MB. Each rigged cast member costs ~17-25 MB even then (≈225 k verts, 22 face keys),
  so five hero characters cannot fit one packed .blend under the 95 MB plain-git limit without visible loss. Plan unless told
  otherwise: keep ONE packed .blend for RenderStreet and store it in git as two <95 MB parts (`split -b 90M`) with a one-line
  reassembly command and a SHA-256 in README/SETTINGS.
- Done meanwhile: CREDITS.md, the on-screen CC-BY credit line (35-40 s, small, under the captions), packaging script wired
  to the size pass.

## 18:40 UTC (T+6:15)
- Bookkeeping bug found and fixed: real-rig body names (`WOMAN_Woman`, `OLDER_Older`) did not match the frame filter, so
  WOMAN's frames had never been queued. Frame lists are now built from normalised names: 364 more frames queued at 18:13.
- Continuity fixes from watching: the taxi stayed parked in S12's background before "speeding in" (now off-screen at the S12
  cut); the beetle's bumper reached WOMAN's path in S10 (stops 1.5 m earlier); WOMAN stood inside the card crate at the table
  (moved back, card picked from the near side, held by its stick).
- Package trial with the size pass verified frame-identical to the source on 7 close-ups (the trim keeps every driver-read
  shape key: a first try had lost WOMAN's jaw opening). 164 MB -> two git parts (see 18:00 note).
- Frames on disk 898 / 1350. YOUNG: still WIP only.

## 19:20 UTC (T+6:55)
- S12 restaged after watching: the line shot had become an empty storefront for >1 s once the extras were removed -> WOMAN
  walks with her card to MAIN (camera pans with her), the crate macro now frames her hand lifting the card, the cards-up shot
  is a 45-52 mm medium from the far lane (the speeding taxi crosses in front).
- 1016 / 1350 preview frames rendered (all non-YOUNG frames finish ≈19:40). 219 frames wait for YOUNG (still WIP at 19:18).

## 20:00 UTC (T+7:35)
- All 1115 non-YOUNG preview frames rendered and watched. Last fixes: the S12 taxi-window close-up drifted onto the rear window
  (camera now keyed every 6 frames with the decelerating taxi; those frames move to the YOUNG batch); the "-50%+" readout
  was cut by the frame edge in the bow (hidden after f2640, re-rendered).
- Checks on the current build: rig limb check (multi-actor) clean except the placeholder driver; clip_scan "self" counts are
  the known MPFB-heuristic false positives on these Mixamo rigs (as on C27), its "other" hits found the cop's palm inside
  the driver's hand during the note hand-over (f37-145) -> palm lowered under the note; body_prop_cross (cast-rig variant
  `scripts/bpc_multi.py`, taxi/crate/table/cars/stall/parapet/card) running.
- YOUNG: still WIP at 19:59. Everything else is ready; on READY: build, YOUNG shot check, ~250 frames (~55 min), full watch,
  final checks, package (2 parts), push.

## 20:15 UTC (T+7:50)
- body_prop_cross (cast-rig variant) found 3 real crossings, all fixed: MAIN's foot inside the fruit stall at his corner
  (corner moved 0.8 m west; S3-S7 cameras follow), the mayor's thighs through the cafe table set's chairs (the card crate now
  stands on two stacked plastic crates), and WOMAN's card flipping upside down / forearm through it when raised (one fist
  orientation throughout, card always above the hand; hand crops checked at 1080x1920).
- Re-rendering every affected frame: 572 frames (S3-S7 corner shots, S12), ETA ≈ 22:20 UTC. YOUNG still WIP (229 frames).

## 21:00 UTC (T+8:35)
- Re-render of the S3-S7 corner shots and S12 in progress: 823 / 1350 frames on disk, ETA ≈ 22:15 UTC. Watched as they land
  (S3 mime witness, S4a second bribe, S5d cap rain look-up, S6 mayor idea, S6c invisible box): clean.
- YOUNG: still `wip/` only (20:56). Measured preview speed holds at ~13 s/frame (2x2 workers).

## 22:05 UTC (T+9:40)
- **All 1121 non-YOUNG preview frames are final** (S3-S7 + S12 re-rendered after the prop fixes; the mayor's idea close-up
  eased so his cap is never cut). One render pass lost two workers to the container memory limit (4 Blender workers with
  5 rigs each); stale lock files from killed workers had silently skipped 12 frames — found and rendered. Max 2-3 workers now.
- For a full-length director review cut, the 229 driver frames are being rendered with the PLACEHOLDER driver (MAIN-rig copy
  in a cream shirt) into a separate folder; they are never for delivery and get replaced when YOUNG is READY.
- YOUNG: still `wip/` only at 22:06.

## 22:30 UTC (T+10:05) — full-length watch done (review cut with placeholder driver)
- Assembled a complete 44.9 s review cut (1350 frames, VO + 132-cue SFX mix + fixed-style captions + CC-BY line), driver =
  placeholder, and watched every frame on contact pages generated from the MP4. Faults found and fixed (all re-staged and
  verified on stills): mayor's head tipping into the lens in the "idea" CU; the mayor's pointing hand at the lens ("he hired
  mimes", now from his side); S8c taxi out of frame + a lamp post in the lens (camera raised on the kerb); a lamp post at the
  start of the jaywalk track; "everyone nearby" showed her alone (now the driver laughing + slapping the door, then MAIN
  presenting the zebra); the speeding-taxi approach was mostly sky; S13 plaza crane missed MAIN and brushed an awning; MAIN
  hidden behind the bar in the chart press.
- Re-rendering 227 non-YOUNG frames now (ETA ≈ 23:20). 225 frames wait for YOUNG.

## 23:20 UTC (T+10:55) — deadline mode (finals by ≈02:00)
- Director note received: NATURAL POSTURE + SEATING rules, finals within 3 h. No kneeling or crouch-to-ground poses exist
  in this film; the only seated figure is the taxi driver (seat check queued on the final file).
- YOUNG is still not READY, so the driver ships as a **stand-in** (the MAIN-rig base body in a cream shirt, no mime look),
  with every close-up re-staged faceless: S2 money hand-over is a high macro on the hands, S9 horn is a low grille shot,
  S11 door slap is the arm on the sill. He is only seen small, through the window, in wide shots. When the official YOUNG
  rig is READY it plugs into `rigs.json` and the faceless override switches off by itself (`camera.py`).
- Rendering the 225 driver frames (2 workers, measured 17–23 s/frame per worker → ETA ≈ 23:55). Package built: 164.3 MB.
- Final 1080×1920 96 spp: measured 410.7 s/frame on 4 CPU threads (frame 841).

## 23:56 UTC (T+11:31) — SEATING RULE applied to the driver
- body_prop_cross on the driver vs the taxi found him sitting THROUGH the bench (hips inside the backrest, thighs in the
  cushion, feet through the floor and visible under the car, knees in the steering wheel, head in the headliner). Mapped
  the cab (cushion top z 0.68, backrest face x 0.24, roof 1.51, floor 0.33, door panel y 0.66) and re-seated him:
  pelvis on the cushion, back clear of the backrest, shins slanted to the pedals, the stand-in scaled 0.78 to fit the cab,
  steering wheel raised 5 cm, seat moved toward the door so his arm still reaches the cop. Left arm now exits over the
  sill before the door slap. Frame 1393: 0 crossings; full-film run at step 8 (before the last two tweaks): 0 except the
  door-slap arm, fixed and re-checked (0). Front / side / 3-4 cut-away stills checked by eye.
- Re-rendering the 225 driver frames now (2 workers, ETA ≈ 00:30); final full-film seat check running alongside.
- 23:57 Director message said YOUNG is READY. Checked the source: `claude/cast-nl-rigs` head 1f16b95 (16:23 UTC), READY.md
  still lists YOUNG **NOT READY** (jacket fused to jeans, tears); only `wip/Young_rig_WIP.blend` exists. Not switching; the
  stand-in stays. A reply to the director was refused by the platform, so it is recorded here.

## 00:28 UTC (T+12:03) — DELIVERED to the branch
- All 1350 preview frames rendered (driver frames re-rendered after the re-seat). Final full-film body_prop_cross of the
  driver vs the taxi (step 6): **0 crossing frames**. Package rebuilt from the final scene (164.3 MB, two parts + sha256,
  verified by re-joining) and two driver frames rendered from the packed file to confirm it matches.
- Preview assembled (VO + 132-cue SFX + captions + CC-BY line) and **watched frame by frame** (27 contact pages, 1348
  frames from the MP4): no faults found; driver close-ups faceless, hand-over meets, arm exits over the sill.
- 2K: 1440×2560 30 fps, CRF 19 → 85.7 MB (≤95 MB).
- Measured: preview 12–23 s/frame per 2-thread worker; final 410.7 s/frame on 4 threads.
- Known limit: the taxi driver is a stand-in (YOUNG still NOT READY on claude/cast-nl-rigs and absent from main); swap
  path in README.

## 00:40 UTC — client OK'd the stand-in driver; director confirmed (YOUNG not ready). Finalising.
- Final video: 540×960 30 fps from the **packed** .blend (md5 8857459c…), 12 spp + OIDN, every 2nd frame (the batch-3
  final spec), then the SFX mix + captions + CC-BY line. Measured 23–25 s/frame per 2-thread worker (2 workers) →
  1350 frames, ETA ≈ 05:00 UTC. Added to FINAL_PACKAGES.md as C31 READY.
- 01:37 UTC: final 540 render 301/1350 frames (measured 5.3 frames/min with 2 workers ≈ 22.7 s/frame per worker); ETA ≈ 04:55 UTC.

# v202 STATUS
## 02:20 UTC — director FAIL on v201 (outlines, credit line, empty road, audio peak). Fixes in v202 (README). Package v202 md5 11053c01785debaf0c8d4101981c369f. Final 540 (12 spp) restarted from the v202 package with the 78 affected frames removed: 396/1350 kept, ETA ≈ 05:20 UTC.
- 02:55 UTC — HOOK rule: opening f1–119 rebuilt as one push-in (cop + driver arm + note; driver face never in frame), stills checked. Package v202 rebuilt, md5 0b04cb6bea54061596d0dca6b52f6e81; frames 1–119 re-rendering. 522/1350 final frames kept; ETA ≈ 05:40 UTC.
- 03:51 UTC — final 540: 775/1350 (measured 4.6 frames/min, 2 workers ≈ 26 s/frame each); ETA ≈ 05:55 UTC.
- 04:46 UTC — final 540: 1068/1350 (5.3 frames/min); ETA ≈ 05:40 UTC.
- 05:41 UTC — full watch of the v202 final found 2 own faults: unreadable end-card credit (font now H*0.021) and the chart frame popping into the aerial f2481–2486 (cut moved to f2481). Package rebuilt (md5 d2611ede83fada926e1965cf45c006ec, 2 parts + sha256); f2377–2510 re-rendering.
- 05:56 UTC — **v202 DELIVERED**: final 540x960 30fps (12 spp, from the packed v202 .blend) assembled with the new mix (peak −6.5 dBFS), captions and the 2 s end card (47.0 s), changed ranges watched again after the full watch; 2K 82.9 MB. FINAL_PACKAGES C31 now points at v202.

# v203
- 09:01 UTC — director: v202 nearly passes, one fault (red outline on the foreground taxi 0:37.6–0:38.3). taxi_rim removed, package md5 ae6a57dd93616b90fa915824dea995d7, f2257–2297 re-rendered at 12 spp, re-assembled (47.0 s, peak −6.5 dBFS), range watched: clean. 2K 82.7 MB.

# v204
- 18:22 UTC Dec 28 — client rule: no end card / logo; credit one small line over the last 2 s of the final shot. Re-composited only (no render change): end card removed, credit re-drawn per spec, 45.0 s, peak −6.5 dBFS; ending checked at 540 and 2K. Physical-logic check: the beetle (S10, f1540–1681) brakes with no visible driver — flagged, not yet fixed.

# v205
- 18:59 UTC Dec 28 — director full audit (12 points) + client rules (no rings, VO-timed outline highlights, story order, physical logic, no logo). All applied (README), stills checked per changed shot. Package md5 9d021d9e2e981e06ad8b073ec9d3acba (187.8 MB, EX1 kept as the sedan driver). FULL final 540 re-render running (2 workers, measured 23–26 s/frame each) → ETA ≈ 23:30 UTC.
- 19:54 UTC — final 540: 268/1350 (4.6 frames/min, 2 workers ≈ 26 s/frame each); ETA ≈ 23:50 UTC.
- 20:49 UTC — final 540: 487/1350; ETA ≈ 23:50 UTC.
- 21:45 UTC — final 540: 699/1350; ETA ≈ 23:50 UTC.
- 22:40 UTC — final 540: 936/1350; ETA ≈ 23:55 UTC.
- 23:35 UTC — final 540: 1203/1350; ETA ≈ 00:15 UTC.
- 00:23 UTC Dec 29 — full render done (1350/1350), watched at 4 fps against the checklist: two own fixes (hold on the cop at 0:05 'avoid punishment'; floating -50% readout dropped, the bar outline stays). Package md5 f14774cf345176cc997fbd2784b464d4; f297–373 and f2591–2651 re-rendering.
- 00:32 UTC — **v205 DELIVERED**: package (2 parts + sha256, verified), final 540 video (45.0 s, peak -6.5 dBFS) and 2K (83.2 MB); FINAL_PACKAGES -> v205.

# v206
- 10:30 UTC Dec 29 — director final review (4 points) fixed, stills checked per shot. Package md5 8054d3bbe77060dc6ad32c51ab45000b; 329 frames re-rendering (ETA ≈ 11:45 UTC).
- 11:43 UTC — re-render done (1350/1350 frames, no locks left). Final 540 and 2K assembled (45.0 s, peak -6.5 dBFS, 2K 81.4 MB).
  Watched at 4 fps against the checklist plus every rendered frame of f477–736, f781–1115 and f1501–1562: pass.
- 11:50 UTC — **v206 DELIVERED**: package (2 parts + sha256; rejoined md5 8054d3bbe77060dc6ad32c51ab45000b verified), final 540 video, 2K; FINAL_PACKAGES -> v206.
