# FIC-005 "The Museum That Displays Things Before They Exist" v201: build status

Script: blender/briefs/sheet_dec23/SCRIPTS.md (FIC-005, 137 words). Brief: sheet_dec23/BRIEF.md + batch3_nl/CAST_AND_BRIEF.md.
Plan: blender/director/plans/FIC005_MuseumFuture_PLAN.md (audited, pass 2 PASS).

## 20:40 UTC, Dec 23
- No VO yet: timed from the script (2.7 words/s + 0.4 s per sentence break, VO start 0.30 s) → `TIMING.json`; speech ends 58.24 s,
  film f1–3570 @ 60 fps. Retime with retime_to_vo.py when blender/director/vo/FIC-005_VO.mp3 lands.
- Cast: MAIN = the museum employee (lead, ~74% screen). His staff tee carries a stitched name; I use **LEO** (the cast sheet's name
  for MAIN, 01_LEO_HARTLEY) instead of the plan's placeholder "SAM". OLDER = curator. SECOND (recoloured) = paramedic. YOUNG is not
  ready on cast-nl-rigs, so visitors use WOMAN/SECOND/MAIN-copy extras.
- Rigs pulled: MAIN (extracted from the packed C27 file, with the C32 hair fix), OLDER, WOMAN, SECOND (claude/cast-nl-rigs).
- Sets: `scripts/set_museum.py`: skylit gallery hall (teal plaster, terrazzo, plinth vitrines, phone 2041 / newspaper / trophy,
  Poly Haven statues and plants, logo banners), the frosted locked case, the empty case, the day screen, alarms, the collapsing display
  tower and the sunny back lot with the burn barrel. Texts: `scripts/make_ui.py`. First set test renders look right.
- Blender 5.2.2 was not installed in this container; installed it to /opt/blender.
- Next: the performance + camera stages, then test sheets, then the 540×960 preview. No render timing yet.

## 23:05 UTC, Dec 23
- Full film builds end to end in ~6 min (`scripts/film.py`: f_setup → f_perf → f_cam → f_final): 15 shots, 27 camera framings
  with short whip joins, 12 baked visitors, 6 animated actors (Leo, curator, paramedic ×2, two runners).
- Three test-sheet rounds (first/middle/last frame of every framing) found and fixed: stale pivot parenting (trophy cup, display
  tower and door were off-screen), mirrored day screens and posters, the chest stitch decal sitting at the hip, glass shards
  standing upright, inverted head-turn sign, the paramedic hoodie not recoloured, limbs flung on stance jumps (hold keys added),
  a visitor's hand in the phone close-up, framings that showed only a wall (f1040, f1356, f2347, f3118, f3352).
- SFX: 22 CC0 Freesound clips, ~70 cues tied to visible actions (`scripts/mix_sfx.py`). Captions: 52 chunks of 2–4 words in the
  client style (pseudo word timings from the script until the VO lands).
- **Preview render started 22:50 UTC** (540×960, odd frames = 30 fps, 4 spp + OIDN). Measured **9–10 s/frame** with the checks
  sharing the CPU → 1785 frames ≈ **4.7 h, ETA ≈ 03:40 UTC**.
- Checks running: rig_limb_check (Main/Older/Second), body_prop_cross.

## 23:20 UTC, Dec 23 (clock check: the entry labelled 23:05 was pushed earlier, at about 22:30)
- **VO received** (blender/director/vo/FIC-005_VO.mp3, 51.49 s). Transcribed with faster-whisper: it matches the script word for
  word. The old preview pass (script timing, 59.5 s) was stopped.
- **Retimed** with retime_to_vo.py through 20 sentence anchors (`anchors_vo.json`; script frame 19 → VO frame 1). Film is now
  **f1–3138** (52.3 s). Speed ratios per sentence: mostly 0.85–1.07. The fire/run stretch plays at ~1.6× (ratio 0.59–0.68) because
  the VO is fast there, and the Thursday time-lapse (camera only) stretches to 1.5×. A test sheet on the retimed file is clean.
- Captions re-cut to the VO word timings (52 chunks, 2–4 words). SFX cues warped through the same anchors and mixed under the VO.
- Packed `FIC-005_v201_60fps.blend`: **195.7 MB → pushed with Git LFS** (over the 95 MB plain-git size). Three HD cast rigs with face
  keys plus 12 visitors. Lossless slimming done (unused shape keys pruned, 4K → 2048 textures, JPEG, runner meshes shared and
  decimated). Getting under 95 MB would need decimating the hero characters, which I did not do. It opens with factory startup
  with no warnings.
- **Split rendering:** `render_range.sh` + `RENDER_READY.md` pushed. Range 1 (1–785) is rendering here: 153/785 done at 5.7–9 s/frame.
  This session's renderer continues through all ranges as a fallback.

## 23:57 UTC, Dec 23
- Range 1 preview (VO timing) watched f1–470 on contact pages, every frame. Hook, pull-back, logo banner (sharp from about f60) and
  the phone "2041" beat are clean.
- Fault fixed: the newspaper headline was cropped ("VAR DECLARE") because the text overflowed the texture, and the highlight outline
  showed as stray cyan lines across the page. The texture is regenerated, the outline removed and the framing re-centred
  (`build_vo2`). f403–577 are re-rendering from the fixed build. The pushed .blend gets re-packaged with this fix (it is in range 1
  only, so the helper ranges 2–4 are unaffected).
- Render: 323/785 range-1 frames, 5.7–9 s/frame.
- helper R3 done (seg_1571_2353.mkv, 392 frames, Git LFS; eye check: f1775 = wall/door only, no character; f2257 = flat opaque flame cards + blurry grey smudges on wall/window, worth a look)
helper R4 done
helper R2 done (seg_787_1569.mkv, 392 frames, Git LFS; eye check f931/f1163/f1273 clean (f1163 = deliberate sign close-up). NOTE: rendered from the build-3 .blend, started before build 4 (camera Euler fix) landed at 00:34; re-render R2 if the Euler fix touches f787-1569)

## 01:30 UTC, Dec 24
- Helper segments R2, R3 and R4 are in (merged, Git LFS). I watched every frame of all three; they were rendered from the first
  VO package. Faults found and fixed (build 6 package pushed):
  - one-frame whip flashes at every camera join (sharp random frames without motion blur) → joins are now clean hard cuts;
  - an Euler-angle flip in the camera keys that the retime interpolated through (e.g. f593 showed a visitor's legs) → camera keys
    made angle-compatible (`fix_cam_euler.py`, and in `f_cam.py`);
  - newspaper headline cropped in the texture; the edge-on highlight outlines;
  - S4 "Nobody knows": Leo faced away → he now shrugs to camera with the curator behind him;
  - the S5 over-the-shoulder push hid the case behind his head → camera moved to his right;
  - the tee drop / lighter framing was too tight (only arm and hip) → medium shot with face, hand and barrel;
  - the laugh low angle put his forearm in front of the lens → wider, lower lens;
  - hard rectangular edges on the fire cards → soft edge falloff in the flame shader;
  - his run path cut through the display tower → routed around it;
  - the kneel and blood bloom were shot from behind → camera on his front.
- Re-rendering only the changed frames from the build 6 package: 418 frames (every camera change over 3°, plus S4, the fire and
  the fall ranges), at about 7 s/frame. Range 1: 287/393 here.
- Then: splice into the segments, assemble with VO, SFX and captions, watch the whole cut again, make the 2K and push.

## 02:05 UTC, Dec 24
- Range 1 rendered here from the package (`segments/seg_1_785.mkv`) and watched in full: clean.
- Fix frames: 199/418 (build 6), plus 42 frames for an S4 camera move that passed too close to Leo's head (now a hard cut,
  build 7, rendering). ETA for all frames ≈ 02:31 UTC. Then the cut is assembled (VO + SFX + captions), watched again in full,
  and the 2K and preview pushed.
- Package re-made from build 7 (the exact file behind the preview).

## 02:35 UTC, Dec 24: preview + 2K done
- All four ranges spliced (range 1 here, R2–R4 helpers, plus 460 re-rendered fix frames from builds 6–7). Assembled with the VO,
  SFX and captions: `FIC-005_v201_preview.mp4` (52.3 s, 23 MB) and `FIC-005_v201_2K.mp4` (1440×2560, 73 MB).
- Watched the final preview start to finish (every frame, contact pages): no seams, stray frames or flashes. Style gate PASS 5/5.
- Package = build 14 (the exact source of every re-rendered frame). Known limits are listed in README.md.
- Not sent to the client.

## 02:50 UTC, Dec 24: NATURAL POSTURE RULE applied
- The director's rules (brief commit 2369d772) reached this session late. SEATING RULE: this film has no chairs, sofas, stools or
  benches (Leo lies on the stretcher only), so nothing to change. NATURAL POSTURE RULE: Leo used to drop to one knee after the cut,
  and the script doesn't call for kneeling. He now staggers and hunches standing (knees slightly bent, bent at the hips, hands
  braced at his thighs). Build 8: f2499–2559 re-rendered and spliced, preview + 2K re-encoded, and that section watched frame by
  frame (seams clean). Package = build 8.

## 03:28 UTC, Dec 24: director rules for all films applied
- Outlines: the phone, patch and stitch highlight frames were removed; the only one left is the end-label payoff the plan calls for.
- Credit line: none needed (CC0 assets only).
- Audio: mix peak -6.1 dBFS; SFX about 9.5 dB under the VO (90th-percentile window RMS) with peaks under the VO; noise floor -61 dB, no hiss.
- Sky: the camera now sees a clean aqua gradient (no clouds) while the HDRI still lights the scene. Sky is visible only in a corner
  of the time-lapse (f1707–1731), which was re-rendered.
- Re-rendered and spliced: f289–387, f1383–1503, f1705–1733; preview + 2K re-encoded; those ranges watched frame by frame.
  Style gate PASS. Package = build 10.

## 03:48 UTC, Dec 24: HOOK rule applied
- The opening was Leo's face at the case with a barely moving camera. It is now a clear push-in from a wider 3D angle onto his
  face over the first 0.7 s, then the pull-back to the hall (camera moving the whole first 2 s, character on screen throughout).
- Info inserts kept to 1 s or less: the "DO NOT OPEN UNTIL THURSDAY" label now cuts to Leo's reading face after about 0.85 s; the
  TUESDAY screen is about 0.5 s.
- Re-rendered f1–95 and f1115–1167, spliced, re-encoded, those ranges watched frame by frame. Style gate PASS. Package = build 11.

## 03:02 UTC, Dec 25
- Director check (no empty frames, no static ending, end-card credits): this film has no credit line (CC0 assets only, so no end card
  is needed). The blank e-ink label read as an almost empty frame for ~2 s, so it is now a lit e-ink panel framed with the shirt.
  The last ~1.2 s eased to a near-stop, so the ending is now a steady pull-back from the EXHIBIT ACQUIRED case with the curator
  beside it, moving to the last frame. The curator's arm stuck out (hands keyed before his move) and is fixed.
- Re-rendering f2669–3137 from build 14 (~27 min), then the cut is re-assembled, watched and pushed.

## 03:28 UTC, Dec 25: final (build 14)
- f2669–3137 re-rendered, spliced, preview + 2K re-encoded, and the whole ending watched frame by frame: the lit e-ink label with the
  shirt, the label flickering by itself, EXHIBIT ACQUIRED, then a steady pull-back to the last frame. No static or empty frames.
- All director rules: hook push-in; one highlight only (end label); no credit line needed; audio peak -6 dBFS with SFX under the VO;
  aqua cloudless sky; no kneeling; info inserts 1 s or less. Style gate PASS. Package = build 14.

## 18:25 UTC, Dec 28: client rule (Dec 28) + MASTER CHECKLIST
- No logo card, end card, white box or DA KRAS FILMS title: none in this film. The logo stays only on the in-scene hall banners.
  The film ends on the final action shot (the EXHIBIT ACQUIRED case, camera pulling back, curator stepping in).
- Credit line added: one line, 0.008×H, white at 55% opacity, soft shadow, ~60 px (at 1920) above the bottom, over the last 2 s
  only ("Assets: Poly Haven (CC0) · Sound: Freesound (CC0)"; no CC-BY assets in this film).
- MAIN's hair read dark brown and slightly clay-like in lit close-ups → darkened and desaturated (`scripts/darkhair.py`, near-black
  in tests). Sky colours set to the checklist values (#2CD3D9 edges, #B8D8E0 glow). Audio check: 4 kHz high-pass mean -42.4 dB (pass).
- Re-rendering every frame where Leo's head is on screen (798) plus the sky corner frames: 812 frames, ~7 s/frame, ETA ~1.6 h.
  The new preview + 2K + package go up in one push to spare the repo quota (GitHub warned it is near the limit).

## 19:55 UTC, Dec 28: director full audit + Dec 28 client rules (build 25, rendering)
1. Rings: the phone hologram rings and the end-label frame are removed. The phone's own silhouette glows neon (rim emission) only on
   "a phone from 2041", with 0.3 s fades; the EXHIBIT ACQUIRED panel brightens itself as the VO names it.
2. Logo/title: the banners now read "MUSEUM OF TOMORROW" (fictional). No studio logo or title anywhere, no end card.
3. Object-only stretch: a visitor (WOMAN rig) tours the exhibits, with reaction cuts at most 2 s apart (phone → her face; newspaper
   case in the room with her reading → close insert → her face; trophy → her face → plaque). Each insert is 1–2 s.
4. Label insert kept at about 0.85 s and widened so Leo stands in shot.
5. "blood-covered shirt": cut to Leo's horrified face in the middle of the insert.
6. The smash: a closer angle on the impact, 128 frosted shards falling into the case.
7. Paramedic in a navy uniform with reflective chest/arm bands, clearly pulling the shirt off and away from Leo.
8. Ending: on the curator's face (knowing smile), camera pushing in. One small credit line over the last 2 s (assembly).
9. MAIN's hair is near-black (darkhair). 10. Audio peak -6.1 dBFS.
- STORY ORDER: Leo first appears on "One employee notices" (the visitor carries the opening and "Nobody knows"); the curator first
  appears when the VO names him. Sky: checklist aqua.
- Rendering 1207 changed frames (~3 h); 192 dark-hair frames from the earlier pass reused.

## 00:40 UTC, Dec 29: build 28, final package, full 4 fps watch-through done
- All 1207 audit frames rendered, plus the newspaper beat re-rendered from build 27 (insert reads "WAR DECLARED", reaction shows her face).
- Watched the full preview at 4 fps (209 frames, 6 contact pages). One fault found and fixed: the EXHIBIT ACQUIRED shot ended with a fast
  pan away past the frosted case (~0.25 s flash) before the curator. That key now stays on the label, so it is a clean cut to the curator (34 frames re-rendered).
- The "exhibit acquired" caption is drawn high (H×0.17), so it no longer covers the label's own EXHIBIT ACQUIRED text.
- package.py fixes: (1) the scene end frame was forced to 3570 (pre-retime length). It is now 3138, so a farm job no longer renders ~7 s past the VO.
  The build 14 .blend pushed earlier had this fault. (2) WOMAN is an animated actor now, so her objects are kept (the slim pass used to delete Woman_*).
- Checks: style gate PASS 5/5; audio peak -6.3 dBFS; phone rim glows only on "a phone from 2041"; banners read MUSEUM OF TOMORROW; one small
  credit line over the last 2 s; package opens with --factory-startup, frames 1–3138, all images packed, WOMAN renders (f541 test).
- Deliverables pushed: FIC-005_v201_preview.mp4, FIC-005_v201_2K.mp4, FIC-005_v201_60fps.blend (216.9 MB, LFS). Nothing sent to the client.

## 11:15 UTC, Dec 29: v202 started (director final review of build 28: NOT PASSED, 7 items)
- New folder FIC-005_v202 (v201 untouched). All 7 items checked against the build first; all confirmed (audio: 4 kHz HP mean -37.3 dB).
- Build 31 has all fixes (see README "What changed"). Test frames checked for each item. Rendering 1133 changed odd frames (~3.2 h).
