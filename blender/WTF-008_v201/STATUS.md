# WTF-008_v201 "A Sewing Needle Entered Her Body While She Slept": build status
Branch `claude/wtf-008-v201`. Nothing sent to the client. No paid renders.

## 00:05 UTC Dec 24 (T+0:35)
- VO: the first `WTF-008_VO.mp3` was the WTF-003 clamp script (flagged; the director removed it). The real VO (36.83 s) arrived and
  matches the script word for word (faster-whisper transcript in `timing/`). The film is built to it: f1–2300 @ 60 fps, no retime.
- Director plan: `blender/director/plans/WTF-008_PLAN.md` (audit pass 2 = PASS). Build simplifications taken from the plan's own
  fallbacks to meet the 4 h deadline: hard cuts instead of monitor portals; the existing CT gantry instead of a new C-arm (the X-ray
  angles show on the monitor with an angle dial); no hands in the macros (S9 grasper on the cross-section stage).
- Cast: WOMAN = patient (lead), MAIN = lead surgeon (scrubs recolour; on screen in S1b, S6a, S6c, S10b, background S7a), SECOND = radiographer (S7a).
  MAIN's cap and mask were dropped after the test sheet (the cap read as a helmet, the mask as a beard blob) and his gloves read as
  mittens, so they are off: his face and hands stay clean. Noted as a realism compromise.
- Sets: SUR-001 v201 hybrid OR (CT gantry, boom + vitals monitors), new living room (Poly Haven CC0 sofa, table, plant, pillows,
  basket, picture, lamp, wood floor, plaster), skin + abdomen cross-sections, the scope-view still, tray + ruler.
- Seating: she sits on the sofa seat (pelvis on the seat, thighs on the cushion, feet on the rug), then lies on her side along the
  cushions (pose swap on the cut). Checked from the side, front and top.
- Packed `WTF-008_v201_60fps.blend` 92.9 MB. Split render started (RENDER_READY.md): range 1 here, ~11 s/frame.

## 00:35 UTC Dec 24 (T+1:05)
- Style gate: `blender/style/style_check.py` FAIL 2/5 on the raw look → a compositor grade is now stored in the package
  (`WTF008_Grade`: saturation 1.30 (1.45 made skin orange), contrast +12, gamma 0.97, CPU compositor) so the client's render matches the preview: **PASS 5/5** (sat 0.307, vivid 0.19, contrast 0.21).
- Checks on the packed file: cast limb check (arm/hand vs torso/head/legs, left vs right, hands vs Hoop/Scope/Drape, every 6th frame,
  in frustum): **WOMAN 0, MAIN 0, SECOND 0 hits** (`checks/limb_*.json`).
- Seating check (`scripts/seat_check.py`, WOMAN body/clothes/hair vs sofa + pillows, >1.5 cm under the surface): the first build failed
  (trousers 180 verts into the seat while sitting; shirt/body up to 1300 verts while lying/rolling). Fixed: seat hip +4 cm, side-lying
  height re-measured, knees bent more, roll 28°→18°. Re-check result in `checks/seat_Woman.json` (remaining: a few hair-tip vertices
  resting into the throw pillow, and ≤3 cm knee contact into the soft seat cushion at the end of the roll).
- No helper sessions were started for WTF-008 (the director's earlier helpers sit PENDING; a message to the director session was refused
  by the platform), so all four ranges render here in sequence. To fit the time the preview uses 4 spp + OIDN without motion blur
  (the package keeps 96 spp + motion blur). Measured 4.5–7 s/frame → full preview ETA ≈ 01:55 UTC.

## 02:25 UTC Dec 24: preview done and watched
- All four ranges rendered in this session (no helpers were started): `segments/seg_*.mkv` (ffv1, 1150 frames @ 30 fps, 540×960).
- **Every frame watched** on contact pages (50 frames/page). Faults found and fixed by re-rendering only the affected frames:
  - S2 f255–319: MAIN's shoulder in the bottom-right corner (his off-set spot was next to the camera) → moved behind the camera.
  - S4b f713–881: torso-only framing (head cut off, a claw-looking hand in close-up) → re-framed over the coffee table, her face
    and the roll in frame.
  - S6c f1265–1331: MAIN's "worried" frown opened his mouth into a teeth-baring grimace → brows-only concern, smaller head turn.
  - The grade: saturation 1.45 made skin orange → 1.30 (everything re-rendered with it).
- Known weak points left (not faults): the opening 2.5 s is a slow push on the CT monitor (MAIN's face from 2.5 s); in S4b the needle
  is outside the frame while she rolls (it is shown in S4a and S5); in S9 the needle reads as dashes for ~0.5 s as it slides behind
  the port wall; S11 is a plain tray/ruler ending, no logo; MAIN has no cap/mask/gloves in the OR.
- Deliverables: `WTF-008_v201_preview.mp4` (540×960, 30 fps, VO + 38 synced SFX + captions + CC-BY line at end−10…end−5 s,
  14.3 MB) and `WTF-008_v201_2K.mp4` (1440×2560, lanczos + unsharp from the preview, 42.1 MB). Style gate on the preview: **PASS 5/5**.
- Package `WTF-008_v201_60fps.blend` (92.9 MB) is the exact file the preview frames came from (preview settings in render_range.sh:
  4 spp, no motion blur; the package renders at 96 spp + motion blur, 1080×1920, f1–2300).
- Not sent to the client. `briefs/FINAL_PACKAGES.md` left for the director to update.

## 02:45 UTC Dec 24: director review → v2 (post only, no re-render)
- CC-BY credit line removed from 27.5–33 s; it now shows only on the end card = the final tray/ruler shot (f2201–2300, 36.67–38.33 s).
  NOTE: this replaces the LESSONS_LEARNED client rule (credit end−10…end−5 s, last 5 s clean) on the director's instruction.
- Slow digital push-in (+10 %, ffmpeg zoompan) on the static ruler ending, 36.75 s → end.
- `WTF-008_v201_preview_v2.mp4` (14.3 MB) + `WTF-008_v201_2K_v2.mp4` (42.2 MB). Same segments, VO/SFX mix and captions as v1.
  The ending push is in post only (the .blend's final shot keeps its own slow camera arc).

## 03:25 UTC Dec 24: client rejected the opening → v3 (re-rendered f1–575 only)
- 0–8 s rebuilt as a 3D hook (no full-screen flat CT graphic any more):
  - f1–90 (0–1.5 s): MAIN looking down at the patient snaps his head to the monitor, shocked (surprise → disbelief → wide eyes), fast push-in.
  - f91–150 (1.5–2.5 s): 1 s insert: the 4 cm CT on the boom monitor across the room, the patient in the foreground, camera moving.
  - f151–254 (2.5–4.2 s): push from her abdomen up to her worried face on the CT table (MAIN moved out of this frame).
  - f255–400: gantry rolls over her (unchanged).
  - f401–460 (6.7–7.7 s): day 1 / day 2 on the room monitor, camera moving, arrow on "moved"; f461–566: MAIN's reaction close-up.
- Surgical light domes kept out of the monitor inserts (camera moved right and lower; a sliver remains for ~2 frames at f91/f401).
- SFX re-cued: cloth on the head snap (f14), UI pop on the 4 cm insert (f91).
- Every new frame watched (288). `WTF-008_v201_preview_v3.mp4` (16.3 MB) + `WTF-008_v201_2K_v3.mp4` (47.3 MB), keeping the v2
  end card (credit on the final shot only) and the ruler push-in. Style gate PASS 5/5. Package `WTF-008_v201_60fps.blend` updated (92.9 MB).

## 04:05 UTC Dec 24: director review of v3 → v4 (re-rendered only the affected frames, 358)
- 20.0–21.0 s: the scope-view monitor insert trimmed to 1 s (f1181–1240); MAIN's frown starts at f1241.
- 25.0–27.3 s: the X-ray beat is no longer a full-frame monitor: f1500–1560 the monitor in the room (patient in the foreground,
  camera moving), f1561–1600 MAIN's reaction close-up, f1601–1640 the FOUND frame in the room again (each ≤1 s).
- 35.5–38.3 s: the ruler ending is a real 3D ~35° orbit + push (the v2 post zoom removed); MAIN's push in S10b is stronger.
- Bug fixed: the needle "neon" was keyed on the SUR set's shared `Steel` material (table rails glowed yellow, the needles never did);
  it now keys the needles' own material (`Steel.001`), so the needles glow on the key words (S4a, S5, S8, S9, S11).
- SFX: the 90° X-ray pop (f1568) removed (its monitor is no longer on screen then). Audio peak −7.6 dB.
- Every re-rendered frame watched. `WTF-008_v201_preview_v4.mp4` (17.0 MB) + `WTF-008_v201_2K_v4.mp4` (49.3 MB). Package updated.

## Dec 28: client credit rule → v5 (re-composite only, no re-render)
- No logo card / end card / white box / title in this film (there never was one); it ends on the needle + ruler action shot (f2201–2300).
- CC-BY credit restyled per MASTER_CHECKLIST "Credits": one line, font 0.008×H, white @ 55 % opacity, soft shadow, ~60 px (at 1920)
  above the bottom edge, over the final action shot only (1.67 s, the whole final shot; it is shorter than 2 s).
- Audio checks (MASTER_CHECKLIST): peak −7.6 dB (≤ −6), 4 kHz high-pass mean −42.8 dB (< −40). Physical logic: nothing floats or
  half-sinks; the needle rests on the cushion/tray, the drape lies on her, the gantry runs on its rails.
- `WTF-008_v201_preview_v5.mp4` (17.0 MB) + `WTF-008_v201_2K_v5.mp4` (49.3 MB). The .blend is unchanged (the credit is a post overlay).

## Dec 28: Dec 28 client rules (highlights, story order) + director full audit → v7 (re-rendered only the affected frames)
- Highlights: no circles/rings/dials/arrows/HUD labels anywhere; the monitor images carry only a small header ("ABDOMEN CT",
  "X-RAY" + angle). Movement on the day-1/day-2 compare is shown by the day-2 needle lighting up, not by text.
  The subject's own outline glows (rim, its own colours kept) only while the VO names it, ~0.3 s fades: needle (S5, S8 "located it",
  S9 "removed the needle"), colon ("beside her colon"), colon + intestines ("in her intestines"). The fat highlight was dropped.
- Story order: every shot follows the VO; nothing appears before the VO introduces it.
- Audit 1 (repeated static MAIN close-up): six different MAIN beats now, each a new angle and action: head snap (0–1.5 s),
  low 3/4 lean + frown (7.7–9.4 s), low profile frown (20.7–22.2 s), pointing at the X-ray (26.0–26.7 s), side close-up (28.4–29.2 s),
  holding the scope / tool (31.2–31.9 s, 33.5–34.1 s), relief at her side (ending).
- Audit 2: on "rolled onto the needle" she rolls from her back onto her side over the hoop (13.0–14.0 s), then winces.
- Audit 3: the scope goes down through the trocar into the draped abdomen in MAIN's hands, then the room monitor shows the view.
- Audit 4: cross-section stretches cut back to the character every ≤2 s; the removal keeps the fat/skin in frame the whole time.
- Audit 5: the scope view on the monitor is rebuilt (`scripts/lap_v8.py`): smooth glossy bowel loops across the whole view (no cut
  tube ends), the yellow fat pad and a grasper probing: it reads as "camera inside, searching, no needle".
- Audit 6: the film ends on the character: MAIN at her bedside, she wakes, relief/smile, camera moving; the CC-BY line over the last 2 s.
- Audit 7: "NEEDLE MOVED LOWER"-type labels removed (highlight only).
- Found while watching v7 and fixed: the needle broke into pieces while it was drawn up (the wavy fat face sliced it): it now sits
  1.2 cm in front of the cut face from f1940 on.
- Every re-rendered frame watched (contact pages), then the assembled film at 4 fps start to finish. Style gate PASS 5/5
  (contrast 0.206). Audio peak −7.6 dB, 4 kHz high-pass mean −42.8 dB.
- `WTF-008_v201_preview_v7.mp4` (19.0 MB) + `WTF-008_v201_2K_v7.mp4` (54.8 MB). Package `WTF-008_v201_60fps.blend` 91.7 MB.
- Known residuals: her hair rests into the sofa cushion/pillow while lying (≤2–3 cm cloth contact with the cushion, no visible
  pass-through in the renders); the 1 s supine hold before the roll.

## Dec 29: director final review of v7 (FAIL: "rolled onto the needle" did not read) → v8 (re-rendered f677–881 only)
- 11.9–14.7 s rebuilt (`scripts/patch_v8.py`, applied to the packed package; S4b in anim.py/camera.py is superseded by it):
  - f713–745: macro of the embroidery hoop lying on the seat cushion, the needle stuck upright in its fabric, her sleeping body behind.
  - f746–838: low medium shot: she lies on her back with the hoop + needle on the cushion in front of her belly, then rolls from her back
    onto her side, onto it (her end pose moved 4 cm forward so her belly lands right on the hoop).
  - f839–881: close-up: the jab: her eyes snap open (f849), pained brows/frown; small "pop" SFX at f846. Eyes closed again at the cut.
  - The needle now stays in the hoop in S4a (it used to drop onto the cushion at f680–694), so both shots match. It is drawn 1.2 mm thick
    in S4b (was hair-thin at preview scale).
- Every re-rendered frame watched, then the assembled film at 4 fps. Style gate PASS 5/5; audio peak −7.6 dB, 4 kHz HP mean −42.8 dB.
- `WTF-008_v201_preview_v8.mp4` (19.0 MB) + `WTF-008_v201_2K_v8.mp4` (54.9 MB). Package 91.7 MB.
