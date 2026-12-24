# WTF007_v201 STATUS (WTF-007 "A Live Worm Was Crawling Under Her Eye")

## 23:58 UTC (T+0:30)
- VO `blender/director/vo/WTF-007_VO.mp3` checked by ear (faster-whisper transcript): it matches the WTF-007 script word for word.
  29.88 s; speech 0.00-29.60 s -> film f1-1800 @60 fps.
- Director plan: `blender/director/plans/WTF-007_PLAN.md` (visual-storytelling-director, audit PASS on pass 2).
- Build adaptations (time: 4 h hard deadline, 4-CPU container), all keeping the plan's beats, frames, cast roles and devices:
  - Eye macros use our proven 10x macro-eye model (CantBlink_v201) instead of a new head-bone eye insert (plan fallback 1);
    the switches between bathroom / clinic / macro happen on the closed lid (blink swap) or at a hard reframe.
  - Clinic = the CantBlink exam room with its seat-checked armchair (WOMAN) and stool (MAIN); no slit-lamp asset, so MAIN
    examines her leaning in from the stool (hands on his thighs). Tools in the macro are tips only, shafts leave the frame on
    his side (plan fallback).
  - Logo = the clinic wall screen behind the two-shot (upright, never in the mirror).
- Cast: WOMAN = patient; MAIN = the eye doctor (mustard tee) in S4, S6, S8, S9.
- New assets: CC-BY vanity (Sketchfab via Objaverse), CC0 Musca fly scan, Poly Haven CC0 tiles/plant/vase/basket, NASA Blue
  Marble (public domain) for the globe. See CREDITS.md.
- Next: blocking preview, fixes, then the split-render package.

## 00:16 UTC (T+0:46)
- Build r8 packaged (`WTF007_v201_60fps.blend`, 85.3 MB, factory-startup clean, 0 missing images, VO packed).
- Blocking passes r1-r7 (270-360 px, every 12-24 frames, watched) fixed: cropped forehead (S1), empty-wall arc (S2), plant in
  the mirror shot, she now looks INTO the mirror, two-shots that could not hold both people in a vertical frame (restaged as
  over-the-shoulder shots: MAIN's face with the window behind, her face with the logo panel behind), worm curves with
  spiky silhouettes (bezier handles did not follow keyed points -> NURBS), camera rising into the empty backdrop after the
  extraction, black wedge in the dish shots (desk notepads, hidden), back-of-head framings of MAIN (front wall added, cameras
  moved to the desk side), the unlit ruler-glow strip, her arm IK left on in S12.
- Render cost cut from ~13 to ~5 s/frame (4 cores) without changing the look much: compositor Fog Glow removed, SSS Burley.
- Seat check (`checks/seat_check.json`, every 12th seated frame, packed file): 0 body-seat crossings.
- Split render: RENDER_READY.md + render_range.sh pushed. No helper segments yet, so this session renders all four ranges
  (2 workers x 2 threads, ~10 s/frame/worker). **ETA preview frames ~01:35 UTC**, then assemble, watch every frame, fix, 2K.
