# PillSkier_v201 (C30 "He Accidentally Took 30 Meth Pills During A War"): build status log

## 12:50 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, HQ_V2_BRIEF (captions + sky), the C30 brief, the C30 VO words (46.46 s),
  COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13) and the negative README.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/PillSkier_PLAN.md` (34 beats, f1–2820, ~55% close-ups,
  MAIN on screen ~96%).
- MAIN rig extracted from the packed C27 file (animation cleared, IK stripped); C32 hair/moustache fix (`scripts/hairfix.py`) to be applied.
- C27 render/caption/grade/package scripts reused. Blender 5.2.2 installed in this container.
- Assets: Poly Haven CC0 (pine_tree_01, fir_tree_01, fir/pine saplings, dead trunk, stump, mossy rocks, crate, ammo box, rifle,
  cigarette case, lantern, barrel stove, dry branches; snow_01/02, snow_field_aerial, knitted_fleece; snowy_forest/field/hillside HDRIs)
  + Sketchfab CC-BY via Objaverse (Piper PA-18 by helijah, skis by sara3dbear, landmine by AdamKozakGrafika, old backpack by TwilightFox).
- SECOND (squad mate) rig: `claude/cast-nl-rigs` does not exist yet, so the plan's fallback is used for now (hooded far figures, hidden-face rescuer).
- Next: MAIN winter costume (overlays/recolours), sets A/B/C, film script. No render timing measured yet.

## 13:35 UTC (T+1:05)
- MAIN in WWII winter gear, all overlays/recolours (no cloth sim): olive-mustard wool tunic (ShirtSwap, folds kept), dark olive undershirt sleeves
  and leather gloves by attribute masks on the skin material (clean cuff line along the forearm; R glove off for the pills), field-grey wool
  trousers, convex-hull leather boots (bone-parented, slides hidden), smooth knitted cap shell (ray-tested 6–8 mm clear of the hair, Head bone),
  CC-BY rucksack on Spine2. Turnaround/close checks done (fixed: brain-like cap, neck-pillow scarf removed, latex-looking gloves, broken boots).
- Ski rig: arm + leg IK targets parented to the root (root-local keys, clones reuse them), procedural period wooden skis on the foot targets,
  cane poles bone-parented in the pole fist; double-pole cycle checked from 2 angles (fixed: pole flip when parallel to the forearm).
- Sets (`scripts/set.py`): camp A (crate + DA KRAS FILMS stencil panel, ammo box, rifle, lantern, stove, snow berm with logs, firs), forest run B
  (480 m corridor, ~720 snow-dusted firs/saplings in 3 depth layers, rocks, stumps, logs), snowfield C; procedural snow (no tiling), camera-ray
  sky #2CD3D9 → #B8D8E0, camera + distance culling.
- Film (`scripts/film.py` + `film_world.py` + `film_devices.py` + `film_camera.py`, rebuilds in ~30 s): 34 beats on the VO, 29 camera runs,
  squad (3 white-smock clones, ghost-dissolve D1), enemy (3 dark clones, red outline, muzzle flashes, snow puffs), X-ray heart, 30 palm tablets
  (raycast onto the palm, lime fill + 1→30 readout), pupil dilation + cyan iris ring, dotted track, 0→60→250 mi counter, isolation ring,
  day→dusk→moonlit night→dawn sky, mine + red ring, keyed snow-geyser (PG), lying in snow, ski-plane (CC-BY Piper, plain paint, ski gear, logo),
  rescuer (flight-suit clone), grade (AgX MHC, S-curve, vignette, glare on emissives), camera-mounted soft fill.
- Test sheets: 3 rounds (87 + 68 + 38 frames at 216–270 px). Fixed so far: macro cameras inside his arm path, crate shadow on him, cropped logo,
  Cycles outlines rendering as solid shells (now backfacing-masked), counter last-value overlap, overhead "pinned to a wall" lying shots,
  motion-blur straddling camera jumps (run ends now CONSTANT), snowman-like blast mist, camera inside a fir, face crops on push-ins.
- Captions (49 chunks, fixed style) and SFX (153 CC0 Freesound cues, every one on a visible source; wind bed) are built.
- Next: last test round, then the 540×960 preview render (2 workers). Render speed at 216×384 6 spp: ~6 s/frame/worker; preview rate TBD.

## 15:30 UTC (T+3:00)
- Preview render (540×960, every 2nd frame = 30 fps, motion blur, OIDN) on film_r3: 279/1410 frames. Measured 30–40 s/frame per worker at 6 spp
  on the camp close-ups, so the remaining frames run at 4 spp: ~26 s/frame per worker = ~13 s/frame overall → **ETA ≈ 19:20 UTC**.
- Watched every rendered frame (f1–557) on contact pages. Faults found and fixed in the scripts (queued for one batched re-render of the
  changed ranges after the main pass):
  - f81–99 dark rock in front of the wide-shot lens → camp rocks kept out of the camera corridor (set rebuilt; frames ≥ f41 re-rendered).
  - f161–209 lid outline rendered as a filled lime blob (thin object) → tin-body outline only.
  - logo fully readable only f71–149 (1.3 s) → the wide arrives by f60 and holds to f152 (≥1.5 s); camera aimed higher (dark strip f81–99).
  - b4 f211–278 eye CU cropped the forehead/cap → full-face CU.
  - b5 f279–367 boot stamp: one boot, big black shadow area, camera grazing his trousers on the rise → re-staged from behind-right, clear arc.
  - b8 f467–567 giant hand filling the frame + fingertips through the tin wall → reach raised/back (fingertips on the tablets inside the rim),
    medium framing.
  Re-render queue: f41–119, 211–279, 279–367, 368–567.
- Limb check (cast-rig, every 6th frame, on film_r1): 0 hits in 470 frames. Final run on the packed file pending.
- SECOND: branch claude/cast-nl-rigs is now pushed, but READY.md lists only WOMAN and second/ has no rig .blend yet → masked squad/rescuer
  clones stay until SECOND is READY (polling; I'll swap him in when it lands). A direct message to the director session was refused by the
  platform, so this log carries the status.

## 16:55 UTC (T+4:25)
- Watched every preview frame through f1365 (film_r3). More faults found and fixed since 15:30: b8/b9 giant hand (medium framing), the "30"
  readout out of frame (now above the palm), b11 palm never reached the mouth (now head-bone sampled, palm to the lips), iris ring off-centre
  and glowing on the lid, b13 dark low shot with the head cropped (now hip-height full body), enemy shot tiny/empty (tighter lens + push),
  squad popping in 2 frames early, b16 empty high crane (now a high rear track down the corridor), X-ray one frame past its cut.
- **SECOND is in**: claude/cast-nl-rigs READY.md marks SECOND READY (limits: arms below shoulder height, open-mouth visemes ≤0.5).
  `scripts/second.py` appends his rig, recolours the hoodie to an off-white snow smock (hood kept) and the sneakers to dark boots,
  gives him skis/poles on leg-IK targets, the same double-pole cycle with his own timing, face beats within his limits, and a ghost-dissolve
  wrapper for "lost the rest of his men" (f1401). He replaces the nearest masked squad clone (2 masked unit members stay further back).
  Test renders checked (stride, poles in the fists, ghost, dissolve; ghost shadows turned off).
- A worker was killed by the kernel (out of memory) while I built/tested SECOND next to two render workers; no frames lost.
- film_r4 (all fixes + SECOND) is now the render file: 563 frames in the fixed ranges deleted and re-rendering, worker 2 starts at f1411.
  138 frames kept, ~1272 to render at ~15 s/frame overall (4 spp) → **ETA ≈ 22:00 UTC**. Then: watch the re-rendered ranges, checks, package.

## 20:10 UTC
- Director's new SEATING RULE (CAST_AND_BRIEF.md @23e87173) checked against C30: the film has **no seated frames on furniture** (no chair, sofa,
  stool or bench anywhere; MAIN stands at the crate, skis, lies in the snow and half-sits up on the snow; the rescuer crouches). Rule N/A;
  noted in README. Body-vs-prop checks still run on the skis/poles/tin/crate.
- Since 16:55: film_r5 (ground z-fight fix), r6 (night readable: luma 67–92), r7 (60→250 counter visible in the night CU). Watched every frame
  through f2039 on the current build; fixed the 0→60 counter timing, the crate's printed letters (back/side plates), b19 framing, night
  brightness, counter placement. 893/1410 frames on r7-consistent ranges; ~517 left → ETA ≈ 21:15 UTC, then checks + package.

## 23:40 UTC: delivered to the branch (director review pending; nothing sent to the client)
- Final file r12. Watched the assembled preview end to end (12 contact pages of all 1410 frames with captions) and fixed the last faults
  found there and by the checks: the 1→30 count now reaches 30 before the cut, the "wilderness" rear track keeps MAIN in frame, the
  rescuer no longer pops in (visible from the cut), no blank whip before the rescue, rescue reach shown from the side, and the reach into the
  tin re-staged (body_prop_cross found the fingers through the tin wall: now 0 crossings).
- Checks: style_check PASS 4/5; limb check 0 hits; body_prop_cross: hand/tin 0, boot soles ~1.5 cm into the planks (hidden, listed);
  package render check PASS (factory startup, all packed, 3 full-res frames clean). Seating rule N/A, natural-posture rule met.
- Pushed: PillSkier_v201_60fps.blend (94.8 MB), PillSkier_v201_preview.mp4 (540×960, VO+SFX+captions), PillSkier_v201_2K.mp4 (80 MB),
  VO, README/SETTINGS/CREDITS, checks, scripts.

## 2026-12-24 09:10 UTC: v202 (director review of v201: FAIL, 4 notes)
- New version folder PillSkier_v202 (v201 untouched). Fixes in film_camera.py / film.py: logo framing above the captions, closer skier wides,
  wider 3/4 face shot with the mouth closed in place of the eye macro, rescuer framed from behind then far.
- Packed blend rebuilt (94.8 MB, factory-startup check: frames 1–2820, 60 fps, 1080×1920, FilmCam, Cycles, 0 unpacked, 0 libs, VO).
- Re-rendering only the affected preview frames (f1–159, 1485–1585, 1690–1811, 2430–2525, 2716–2820; ~295 odd frames). Preview/2K follow.
- Note: replies to the director via send_message are refused by the platform (untrusted device); this log is the report.

## 2026-12-24 10:05 UTC
- Director follow-up: "apply my C30 fix order plus all the director rules (hook, outlines, end-card credits, -6 dB, no clouds)". No written
  definition found on any branch; applied as read (README "Director rules applied in v202"): hook already met (frame 1 hand flicks the lid);
  plane lime Fresnel rim f2651–2717 (only named object without a highlight); credits moved to a 2 s end card (END_CARD_1080x1920.png);
  SFX bus −6 dB, master peak −6.0 dBFS; no clouds in any sky (checked).
- Packed blend rebuilt with the plane rim (94.8 MB; factory-startup check PASS; rim node + keys present).
- Preview re-render of the affected ranges: 115/~295 frames at ~22–26 s/frame per worker (2 workers) + 34 rim frames → ETA ≈ 11:30 UTC.

## 2026-12-24 11:15 UTC
- All affected ranges rendered (292 frames + 33 rim frames). Watched the assembled v202 preview end to end (13 contact pages, every frame).
  Found and fixed two faults from that watch: (1) the new end wide looked away from the plane (empty snow, no logo) → cut at f2790 to a
  far high wide from the plane side (plane + logo in frame, rescuer tiny); (2) at 2.4 s the camp push-in still brought the logo plate onto the
  "sometimes given" caption → camera stays back (f118–159). Re-rendering f61–159 and f2757–2820, repackaging from the final build.

## 2026-12-24 11:30 UTC: v202 delivered to the branch (director review pending; nothing sent to the client)
- Final watch of the assembled v202 preview found one more fault: the full-res lying face (f2471) still showed white crescent eyes. Cause:
  the rig's blink shape at close range. Fix: no blink in that shot, no eyes-wide key, lips pressed; re-rendered f2431–2531.
- Final: PillSkier_v202_60fps.blend 94.8 MB (factory-startup check PASS, full-res f2471/f2801 clean), preview 540×960 49.1 s
  (VO, SFX −6 dB bus, captions, 2 s credits end card), 2K 80 MB. style_check PASS 4/5. Every frame of the delivered MP4 watched.
- Director reply via send_message is refused by the platform (untrusted device); this entry is the report.

## 2026-12-24 12:40 UTC: v203 started (director review of v202: FAIL, 5 notes)
- New folder PillSkier_v203 (v202 untouched). Fixes: tin outlines removed; enemy glow removed; ghost dissolves removed (squad drops back);
  rescuer = real SECOND cast rig (snow smock, face to camera, crouched, grips MAIN's hand), masked clone removed; end card measured 2.0 s
  (47.10–49.10 s) — the review's late timestamps run ~5 s early, so it stays as is.
- Packed blend rebuilt: 94.8 MB (SECOND's face mesh no longer decimated; hair/clothes 0.45).
- Re-rendering only f159–211, f1003–1045, f1387–1484, f2379–2429, f2717–2820 (~176 preview frames), ETA ≈ 13:30 UTC.

## 2026-12-24 13:45 UTC: v203 delivered to the branch (director review pending; nothing sent to the client)
- All 176 affected preview frames rendered and watched; the assembled v203 preview watched end to end (every frame).
- Final: PillSkier_v203_60fps.blend 94.8 MB (factory-startup check PASS; full-res f2761 rescuer face and f1031 enemies clean),
  preview 540×960 49.1 s, 2K 80 MB. style_check PASS 4/5. End card measured 2.0 s.
- Director reply via send_message is refused by the platform (untrusted device); this entry is the report.

## 2026-12-28 18:50 UTC: v204 (client rule Dec 28 + MASTER_CHECKLIST.md)
- End card removed; the film ends on the rescue shot (camera pushing in) at 47.0 s; one small CC-BY line (0.008×H, white 55 %, shadow,
  60 px from the bottom at 1920) over the final shot (45.30 s to the end; the shot is 1.72 s long).
- Checklist fixes: opening re-framed as a push-in on MAIN (head in frame throughout); plane rim glow removed; far static wide removed;
  wind loop removed (peak −6.0 dBFS, 4 kHz highpass mean −41 dB). Re-rendered f1–85, f2719–2820; plane frames f2651–2716 from v201.
- Every frame of the v204 preview watched. Packed blend 94.8 MB (factory-startup check PASS, no rim node). style_check: see checks/.
- Director reply via send_message is refused by the platform (untrusted device); this entry is the report.

## 2026-12-28 19:30 UTC: v205 (director full audit of v203, 8 notes, + no-logo rule + MASTER_CHECKLIST)
- Built: logos off (crate + plane), HUD counters off, rings off, chest badge off (acted instead), OLDER riflemen (real rigs), masked squad
  clones removed (SECOND closer), closer framings, lying acting, final walk-to-the-plane shot with the credit line.
- Packed blend 93.5 MB (factory-startup check PASS; no logo objects/images). Rendering ~944 affected preview frames (2 workers, ~24 s/frame
  each) → ETA ≈ 22:45 UTC. Then watch every frame, checks, preview + 2K, push.

## 2026-12-28 20:30 UTC
- Applied the client's Dec 28 HIGHLIGHT STYLE (own-outline edge glow only while the VO names the subject; no rings) and STORY ORDER rules
  (enemy cut on "enemy soldiers", plane hidden until "finally a plane", walk from "and carried him"). Re-render restarted from the final build
  (~964 preview frames, ETA ≈ 23:50 UTC). Packed blend 93.5 MB (check PASS).

## 2026-12-28 21:35 UTC
- v205 re-render: worker A done (2139-2820, 1907-2067, 869-903). Worker B on 1741-1811 then camp/opening ranges; worker C added for 641-723, 525-569, 81-159. ~800/982 frames done, ETA ~22:15 UTC.
- Next: merge with unchanged v204 frames, assemble preview + 2K, watch every frame, checks, push.

## 2026-12-28 22:40 UTC
- v205 render complete (982 re-rendered preview frames + unchanged v204 frames). Preview assembled and watched in full
  (29 contact pages, all 1415 frames with captions and the credit line).
- Watch found one rule break: on "but around 30 pills" the tablets turned fully lime (fill, colours changed). Fixed to the client's
  highlight style (tablet stays white, its own outline glows lime): film_devices.py TabletLime, rebuilt, f641–723 re-rendered,
  segment re-watched in the final preview.
- Checked the copper object in the final shot: SkiC_front (blast debris, snapped ski) — intended.
- Final checks: style_check PASS 4/5; audio peak −6.0 dBFS, 4 kHz HP −41.3 dB; package 93.5 MB, factory-startup PASS, full-res
  test frames f689/f2765 clean. Preview, 2K (79.8 MB) and packed blend pushed.

## 2026-12-29 10:20 UTC — v206 (director final review of v205: FAIL, 3 notes)
- Note 1 eye macro → face MCU 55–60 mm (f866–908). Note 2 lying → 7 winces with fists/claws/arms, wider head turns, deeper
  breathing, moving hand-to-face close-up (f2257–2650). Note 3 plane → olive textured livery from the model's own map, low tracking
  cameras with MAIN + treeline in frame (f2620–2820). Test frames checked; MAIN's arms in the ending verified unchanged.
- Re-render running (f867–907, f2257–2819, ~303 preview frames), ETA ~11:25 UTC.

## 2026-12-29 11:05 UTC — v206 complete
- Render done; preview + 2K (80.6 MB) assembled; packed blend 93.6 MB (factory-startup PASS, test frames f899/f2667 clean).
- Watched at 4 fps against MASTER_CHECKLIST start to finish + every frame of f867–907 and f2257–2819. style_check PASS 4/5;
  audio peak −6.0 dBFS, 4 kHz HP −41.3 dB. Pushed. Nothing sent to the client.
