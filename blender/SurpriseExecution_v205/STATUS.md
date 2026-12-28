# SurpriseExecution_v201 (C24): build status log

## 12:50 UTC, Dec 23 (T+0:20)
- Read CLAUDE.md, LESSONS_LEARNED, CAST_AND_BRIEF (batch3_nl), HQ_V2_BRIEF (captions/sky), the C24 brief + VO (54.06 s, 150 words),
  COMPETITOR_DEEP_ANALYSIS (NL-*, F1–F13), negative README.
- Director plan written and audited (AUDIT: PASS): `blender/director/plans/SurpriseExecution_v201_PLAN.md`
  (75 set-ups, f1–3270, MAIN ≈77% on screen, ≈62% close-ups).
- Blender 5.2.2 installed (missing in this container). C27 pipeline scripts + the C32 hair/skin fix fetched; MAIN rig (Grafter)
  available from the packed C27 file.
- Cast: OLDER (judge) and SECOND (guards) rigs are NOT on `claude/cast-nl-rigs` yet (branch does not exist). Their existing
  GLB exports were downloaded (no credits spent) as a fallback. Sets + MAIN shots are built first.
- No render timing measured yet.

## 13:25 UTC (T+0:55)
- Sets built (`scripts/set.py`): courtroom (oak wainscot + judge panelling, raised bench with brass rail, nameplate, seal, two
  banners, gavel + sound block, books, jug, mic, files, defendant table/chair, bar rail, public benches, windows), cell (two-tone
  teal walls, barred front with a hinged door, Sketchfab metal cot + mattress/pillow/blanket, steel toilet/sink, shelf with tray/cup/
  spoon/books, high barred window, tally marks, pipes, vent, lamp) with the CALENDAR board (DA KRAS FILMS header, MON–FRI cards),
  and a 26 m corridor (brick, neighbouring cells, fluorescent strips, notice board, extinguisher, camera, numbers).
- Cast: `claude/cast-nl-rigs` still does not exist, so OLDER and SECOND were rigged here (`scripts/rig_support.py`: MAIN's Mixamo
  skeleton fitted to the Tripo GLB, bone heat on a voxel proxy, 0 unweighted verts; pose sheet checked). Judge costume
  (`judge_fix.py`): baked flat cap recoloured black (a removal attempt read as a helmet, so it was dropped), black robe shell skinned
  to the rig with a V opening that shows his scarf. Guards: hoodie recoloured navy/slate + brass badge.
- Film script complete (`film.py` → `perf.py` → `cam.py`, rebuilds in ~30 s): judge's gavel slams (Child Of his fist), MAIN's
  court/cot/board/lying/escort performance with ~150 face beats, guards' entrance + sleeve grips, calendar devices (ignite, lime/red,
  moon bands, FRI shatter, THU/WED/TUE/MON burns with embers, WED re-form, SURPRISE stamp), 71 camera set-ups with whips.
- First test sheet rendering now (one frame per set-up, 270×480: ~8 s/frame per 2-thread worker).

## 13:58 UTC (T+1:28)  (entry first pushed with a wrong 14:55 label; corrected)
- Three test-sheet rounds (71 + 33 + 10 + 7 frames) fixed: the court chair faced backwards (its carved back covered MAIN's face),
  the gavel model carried its own base (grip computed on the wrong part; now the head strikes the block and the fist holds the
  handle), the judge's fused fingers read as a claw up close → gavel macros framed on the head/block with the hand out of frame,
  cards rendered white (now cyan with dark ink), guards' faces caught by the hoodie recolour mask (now garment zone only), a fake
  sun-shaft slab read as a ghost sheet (removed), the two-hand "conductor" gesture spread the arms (now one finger up), the
  open-arms "ta-da" read as a T-pose (now both fists up, elbows bent), pointing beats re-shot as wides from the corner (no giant
  FG hand), a front camera that sat in the wall, the hands macro (replaced by a face shot), exposure −0.45, lights −35%.
- Captions (fixed client style, 54 chunks of 2–4 words, widest 434 px @540) and 23 CC0 Freesound SFX clips ready; SFX cue list on
  visible actions only (gavel, taps, card flicks/zaps, shatter + shards, burns, springs, pillow, door clang, boots, grabs, steps,
  stamp, whips).
- **Preview render started 13:52**: 540×960, every 2nd frame (30 fps), 5 spp + OIDN, motion blur, 1 worker × 4 threads (two
  workers do not fit in memory: 6.6–7.4 GB each). Measured **9–11 s/frame** on the court → 1635 frames → **ETA ≈ 18:45 UTC**.
  Frames are watched in chunks as they land; fixes are re-rendered by range and spliced.

## 14:52 UTC (T+2:22)
- Preview pass running (worker restarted twice on fixed builds; finished frames are kept, only affected frames cleared):
  - court: judge shot moved close (MCU from the bench front, the nameplate reads), the centre bench post that cut the nameplate
    removed, the week strip raised above the judge's chair (it hid behind it), gavel outline starts after the strike;
  - the judge's "one condition" finger dropped (his fused fingers read as a claw up close): his palm presses on the bench instead;
  - **camera Euler flips** found by a scan (11 frames: 44, 45, 207, 212, 312, 455, 476, 1737, 1742, 1990, 2021): the camera now keys
    quaternions with hemisphere continuity, so no motion-blur spin can happen; those frames re-render.
- Watched frames 1–300 (contact pages): clean after the fixes above.
- Measured 12.0 s/frame render (14.7 s wall incl. load/compositor) → ~1500 frames left → **ETA ≈ 21:00 UTC** for the full pass.

## 15:55 UTC (T+3:25)
- Watched frames 1–714 (contact pages). Fixed and queued for re-render: the judge's 1h gavel lift brought his fist and the gavel up
  to his ear (now a small tap on the block), a whip-in that swept past his sleeve (direction flipped), MAIN's seated "finger up"
  raised the fist above his head (target lowered for the seated pose).
- **Grade measured on the preview frames** (grade_metrics.py, above the caption band): court luma 101 / p2 15 / SD 55 /
  colourfulness 50 (on target); **cell was washed out** (luma 150, p2 40, S 0.24). Fix: upper cell walls a deeper teal, and a
  keyed per-set exposure (court −0.45, cell/corridor −1.80). Test frames now: luma 112, p2 26, SD 54, colourfulness 56.
- Worker restarted 15:54 on the fixed build; the 227 court frames already watched are kept (court look unchanged), cell frames
  re-render. 1408 frames left × 14.7 s → **ETA ≈ 21:40 UTC**.

## 16:25 UTC (T+3:55)
- Limb/contact checks run on the build (rig_limb_check.py, extended to all four characters and to the guards' hands vs MAIN):
  - MAIN's arms hung through the mattress while he sat up (2508–2577; 5,000+ verts) → hands go belly → knees now.
  - Guards' grip hands sank 2+ cm into MAIN's sleeves during the escort (B ~100 verts every frame) → contact moved to the sleeve
    surface; re-check: B max 36 verts at single frames during the lift, escort clean.
  - **The cell→corridor jump (f2724/2725) let the guards' roots and grip targets interpolate across the jump** (they would have flown
    through 1–3 frames) → hard keys on both frames; verified frame by frame.
  - The guards' own arm-vs-hip hits are constant in their rest pose (the baggy hoodie cuffs overlap the hips): false positives.
- Watched 527–715 with the new grade (teal reads, faces modelled). MAIN's seated "finger up" now in front of his shoulder.
- Worker on build p6 since 16:20; 358/1635 frames done (court + early cell). Measured 14.7 s/frame wall → **ETA ≈ 21:40 UTC**.

## 17:29 UTC (T+4:59)
- Watched 716–1170. Fixed: the 2i "eyes ECU" was a blurred nose (now a normal face CU), the FRI alarm shot was a card filling the
  frame (now FRI + THU on the board), lime/red card states were too faint (emission ×3), and **MAIN's face went dark whenever he faced
  the board** (all cell lights were behind him): a keyed warm key + cool fill from the board side, on only while he faces it
  (f945–2022), checked on test frames.
- Worker restarted on build p9; frames 951–2030 cleared and re-rendering. 475/1635 frames valid.
  At 14.7 s/frame → **ETA ≈ 22:10 UTC**. Each fix only re-renders its own range.

## 18:00 UTC (T+5:30)
- **Face skin measured too bright** on the preview (face V 0.78–0.89 vs NL-K 0.55–0.70, the "bleached face" fault): MAIN's skin
  albedo ×0.6 (warm), the board-side face light and the court key trimmed. Test frames now read as natural tanned skin with
  modelling (V 0.72–0.80 on the red-dominant measure, visibly no longer white).
- Because that changes every shot with his face, all such frames were cleared; the 245 frames without MAIN (gavel macros, judge
  shots, week strip, card inserts) are kept. **Preview pass restarted 17:59** on build p10 at 4 spp + OIDN (was 5) to recover time:
  1390 frames × ~12.5 s → **ETA ≈ 22:50 UTC**.
- Packaging (`scripts/package.py`) fixed and trial-run on the build: **91.4 MB** packed (was 180 MB). A real bug was caught here:
  GLB textures have empty file paths, so the old name-based dedupe would have merged the judge's and guards' normal/roughness maps
  into one basecolor; now hash-based. Two guards share one mesh (object-level colours), supporting meshes halved, book covers 512 px.

## 19:00 UTC (T+6:30)
- Pass on build p10 (4 spp): film frames 1–1147 done (≈ 10.5–12 s/frame). Watched 1–890 again with the new skin: faces read as
  natural tanned skin, modelled by the key; the "surprise" caricature peak lands; no new faults.
- README drafted. ~1060 frames left × ~10.5 s → **ETA ≈ 22:05 UTC**; then splice check, captions + SFX mix, full watch of the
  assembled preview, final checks on the packed file, 2K upscale, push.

## 19:55 UTC (T+7:25)
- Watched 891–1646 on build p10: clean except the 2v "shrug" (1551–1603), which read as his near arm crossing his body with a
  clawed hand at the lens → re-staged as a face beat (smug head tilt, hands at his sides); range re-rendering on build p11.
- Pass at film frame ~1693 of 3270 (≈ 10–12 s/frame). **ETA ≈ 22:30 UTC** for the last frame, then the full watch + delivery steps.

## 20:47 UTC (T+8:17)
- Watched 1545–2010 on builds p11–p13. Fixed: 2y raised fist at the frame edge (dropped; a nod), 3b camera behind his head (the back of
  his head filled the lower half) → moved off his eye-line. Burns, embers, the "five empty slots" wide and the face beats read.
- Pass at film frame ~2225 of 3270. ~520 frames left (incl. the re-rendered ranges) × ~10.5 s → **ETA ≈ 22:20 UTC**.

## 21:12 UTC (T+8:42)
- Watched 2011–2390. Fixed: lying down, his arm swung straight up while the hands blended to his belly (now on the belly at once);
  the pillow face close-ups showed the eyes as white crescents (closed-lid shapes with the eyeball showing) → those three set-ups
  (3h, 3k, 4c) are now medium shots from above with the face clearly readable and eyes closed; 4a tilted from the window onto a plain
  wall (empty frame) → it stays on the window. Ranges re-rendering on build p15.
- Pass at film frame ~2400 of 3270 (≈10.5 s/frame). **ETA ≈ 22:45 UTC**.

## 21:57 UTC (T+9:27)
- Watched 2419–2760. Fixed: in the corridor march one guard's arm crept across the other (his IK influence ramped toward the
  door push over 2,400 frames; the guards' IK on/off states are now held), 4g cropped the guards' heads (now a wider front shot:
  both guards whole, hands on MAIN's arms), and in 5a the 30 mm lens cut the guards' heads at the frame edges so they read as
  headless (5a/5g now 21–24 mm, all three whole).
- Pass on build p17; 1369/1635 frames valid. **ETA ≈ 23:00 UTC** (incl. re-renders), then assembly + final watch + checks + package.

## 23:40 UTC (T+11:10): preview complete and watched, package pushed (director review pending)
- All 1635 preview frames rendered and watched (contact pages of every frame; every fixed range re-watched). Late fixes:
  5f/5k look-backs showed an all-white eye from the far side (camera moved to the side he looks to); **NATURAL POSTURE / SEATING
  rules applied**: no kneeling in this film; seat check found the judge sunk 1,585 verts into his chair and his forearms in the bench
  top → raised onto the seat, fist lifted; re-check 0. MAIN's seats (court chair, cot) 0.
- Final: style_check PASS 4/5; grade luma 91 / p2 17 / p98 193 / SD 51 / colourfulness 49; packed 91.4 MB (render-checked against the
  preview); 2K 55 MB. Nothing sent to the client.

## 23:45 UTC: SEATING RULE stills
- Front / side / 3-4 stills of every seated set-up (MAIN in the court chair f300, MAIN on the cot edge f700 and f2560, the judge f107)
  checked by eye: pelvis on the seat, back in front of the backrest (never inside it), chair fronts face the sitter, feet on the floor.
  `checks/seated_front_side_34.jpg`. Together with the seat check (0 crossings), nothing to re-render.

## 00:40 UTC Dec 24: director review FAIL → v202 fixes
- Fixes in build p20 (scripts in `SurpriseExecution_v202/scripts`): whips cut to 0.43× and the gavel-macro whips removed (near-empty
  frames 0:00.5 / 0:42.25 / 0:53.0); THU/NIGHT band framed above the caption band; guards staggered, red guard outline removed;
  shock face toned (no white eye disc); 4i pulled back to 50 mm; gavel outline device removed (green blob); SFX re-mixed, peak -6.5 dB.
- Re-rendering ONLY the affected 459 preview frames (camera diff p19→p20 + changed ranges) at **≈9.7 s/frame → ETA ≈ 02:00 UTC**,
  then watch, assemble, checks, package, push as v202.

## 09:20 UTC: container restarted; director "resume: fix order + rules (hook, outlines, end-card credits, -6 dB, no clouds)"
- The container restart killed the re-render; it restarted from the top of the 459-frame list (≈10–13 s/frame → **ETA ≈ 10:40 UTC**).
- Rules check: HOOK: frame 1 is the judge's hand mid-swing with the gavel, then a push-in onto the strike (f1–f40) ✔.
  OUTLINES: none on any character (guard rim removed); thin outlines remain only on named objects (gavel strike, cards, door, stamp) ✔.
  END-CARD CREDITS: new 2 s end card (logo + CC-BY credit line), the only place the credit appears (`scripts/end_card.py`).
  −6 dB: mix peak −6.5 dBFS ✔. NO CLOUDS: no sky texture anywhere; the cell window is a flat pale-blue emission ✔.

## 11:20 UTC: v202 delivered (pushed)
- 459 + 96 + 36 preview frames re-rendered (≈10–12 s/frame, 4 threads); every re-rendered frame watched, then the assembled MP4
  watched on contact pages every 0.25 s (captions, sync, end card). Extra faults found and fixed: cropped THU header, brow lump at
  51.7 s, white tooth blocks in the two corridor look-backs.
- Checks: style_check PASS 4/5; grade luma 92 / p2 18 / p98 195 / SD 51 / colourfulness 51 / S 0.33; audio peak −6.5 dBFS;
  packed .blend 91.4 MB, factory-startup render of f741/f2961/f3175 matches the preview (mean diff 0.7–2.2 / 255); 2K 56 MB.

## 11:50 UTC: director review of v202 FAIL → v203 (re-render only affected frames)
- Gavel outline in the hook removed (f13–85). MAIN's faces toned to natural values: the beats in the 0:00.7–1.4 and 0:07.2–8.0
  court close-ups at 35 %, the 0:15.6–17.7 cell close-ups at 55 % (brow and mouth keys).
- Near-empty shots reframed onto MAIN: empty board (f2191–2228) and the dashed WED outline (f2359–2400) now have MAIN lying on the
  cot in the foreground; the window bars (f2319–2358) show him on the cot below them; the corridor cut-away to the empty dashed board
  (f2893–2950) is now MAIN walking between the guards (teeth hidden from f2890).
- ≈190 preview frames re-rendering at ≈11 s/frame → ETA ≈ 12:30 UTC.

## 13:40 UTC: v203 delivered (pushed)
- 209 + 52 + 33 preview frames re-rendered (≈11 s/frame); every re-rendered frame watched; assembled MP4 checked at every director
  timestamp. Extra fix found on the watch: the new corridor shot inherited a held "regret" brow → soft beat added and toned.
- Checks: style_check PASS 4/5; grade luma 93 / p2 18 / p98 195 / SD 51 / colourfulness 51 / S 0.34; audio peak −6.5 dBFS;
  packed .blend 91.4 MB, factory-startup renders of f25/f451/f2201/f2921 match the preview (mean diff 0.8–2.7 / 255); 2K 56 MB.

## 14:20 UTC: director review of v203 FAIL (faces only) → v204
- 0:19.0–19.75 close-up: the executed/happy peaks (one eye squeezed, skewed mouth) replaced by neutral-concerned faces.
- 0:52.5–52.75: the mouth warp came from the big look-back neck twist (it pulled the lower lip out under the moustache); the head
  turn is removed and the camera is nearer frontal. Checked at full resolution (1080×1920) before re-rendering.
- Re-rendering only f1135–1181 and f3081–3211 (≈90 preview frames).

## 22:00 UTC: v204 delivered (pushed)
- f1111–1181 and f3081–3211 re-rendered (≈110 preview frames) and watched; the assembled MP4 checked at 0:19.0–19.75 and
  0:52.5–52.75. Extra fix on the watch: the grin beat at f1127 still ramped into the first frames of the 0:19 close-up → concerned.
- Checks: style_check PASS 4/5; grade unchanged (luma 93 / p2 18 / SD 51 / colourfulness 51); audio peak −6.5 dBFS; packed .blend
  91.4 MB, factory-startup renders of f1143/f3171 match the preview (mean diff 1.0–1.5 / 255); 2K 56 MB.

## 18:45 UTC Dec 28: CLIENT REJECTED the logo end card → v205
- End card removed completely (no logo card, no white box, no title). Film = 54.5 s, VO ends 54.06 s.
- MASTER_CHECKLIST ("end on a character, camera moving"): the final shot f3231–3270 is now a push-in on MAIN's face instead of
  the stamped card; 20 preview frames re-rendered and watched, checked at full res.
- CC-BY credit: ONE line over the last 2 s (0.008×H, white 55 %, soft shadow, 60 px above the bottom at 1920).
- Checks: style_check PASS 4/5; audio peak −6.5 dBFS, 4 kHz high-pass mean −44.3 dB; packed .blend 91.4 MB, factory-startup
  render of f3251 matches the preview (mean diff 0.8 / 255); preview 22 MB, 2K 56 MB.
