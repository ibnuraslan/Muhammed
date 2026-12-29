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

## 01:14 UTC (T+1:44)
- Preview frames watched as they land (contact sheets per ~50 frames). Faults found on the real frames and fixed (r9-r13):
  - S4: MAIN's hands sank into his thighs (limb check: 191/452 points; OR seat values) -> stool values (limb check 0);
    his head pitched to his lap -> eyes on her eye. S4 restaged: her face CU, cut to behind her shoulder onto him.
  - S2: in the mirror her arms hung straight (mannequin) -> she leans in with both palms flat on the vanity counter
    (counter height ray-cast, 0.864 m); the window no longer shows in the mirror.
  - S5: the camera arc drifted the slit and the worm's head out of frame, and the extraction camera looked 1.5 m below the
    eye (empty backdrop) -> camera re-aimed between the slit and the worm, then on the worm as it comes out.
  - S7: the fly hovered 5.6 cm above the skin -> it lands with its feet on the skin; camera keeps it in frame.
- Limb check (`limb_check_cast.py`, every 6th frame): remaining hits are hands resting on her own thighs while seated and
  sleeve-to-torso contact with her arms down (4-10 points, the known class from CantBlink), none visible as a fault.
- Rendering: ranges 1-449 done, 451-899 and 901-1349 nearly, 1351-1800 next; fix ranges 455-499 + 1001-1131 queued.
  ETA all preview frames ~01:55 UTC.

## 02:25 UTC (T+2:55): preview complete, watched, pushed
- All 900 preview frames rendered (this session alone: no helper segments arrived). Last fix rounds (r14–r16): ruler glow no longer
  flashes black (pops on lit), MAIN's dish reaction no longer reads angry/teeth (head up, brows up), the travel arc to the UK stays
  in frame, his head stays in frame as the camera rises from the globe.
- Assembled `WTF007_v201_preview.mp4` (540×960, 30 fps, VO + 56 SFX cues + captions + CC-BY credit 20–25 s) and
  `WTF007_v201_2K.mp4` (1440×2560 upscale). Watched start to finish: 18 pages × 50 frames (every frame), no remaining fault
  except the small items in README "Known limits".
- style_check PASS 5/5; grade near the NL-K band (luma 123, SD 45.7); seat check 0; limb check: no visible fault.
- Full-resolution render check: see README "Render cost".

## 02:55 UTC: v202 (director review round 1)
- Outlines off at f150–188 (eye), f344–392 and f714–757 (worm); 65 preview frames re-rendered from WTF007_v202_60fps.blend, watched.
- Audio peak limited: max_volume −6.8 dB (was −5 dB).
- Credit line kept at end−10…end−5 s (client rule); the 2 s end-card request is flagged to the director for confirmation.

## 03:3x UTC: v203 (director review round 2)
- Credit line removed from mid-film; 2 s end card with the CC-BY credit appended (preview/2K 32.0 s). Same .blend as v202.
- Re-composited from the watched frames (the 65 v202 frames re-rendered from the v203 file); checked the 0:20–0:26 range (no
  credit), the film-to-card cut (no caption on the card), the card in the 2K, audio peak -6.8 dB.

## Dec 25 ~03:10 UTC: v204 (director review round 3)
- MAIN's hair near-black without silver sheen (hair material: dark ramp, sheen 0, specular 0.28). Test close-ups f845/f1401/f475
  compared against v203: the grey temples and silver highlights are gone.
- Re-rendered all MAIN-hair frames (f455–499, f823–871, f1385–1533) + the v202 outline frames; preview + 2K re-composited (32 s).

## Dec 28: v205 (client rule Dec 28 + MASTER_CHECKLIST)
- End card removed; the film ends at 30.0 s on the final shot. Small CC-BY line (0.008×H, white 55 %, soft shadow, ~60 px from the
  bottom) over 28.0–30.0 s only. All highlight outlines off (frames with outlines re-rendered). Room-tone bed removed.
- 4 fps checklist review of the full preview passed; audio peak −6.8 dB, hiss metric −45 dB; style_check 5/5.

## Dec 28 18:40 UTC: v206 (client rules Dec 28: no circles/rings, story order)
- Removed the Nigeria disc, the travelling dot and the year rings; the doctor first appears on "Doctors"; the fly arrives on
  "through the bite"; needle/incision and larvae/glide re-timed; SFX re-timed. Rebuilt from scripts, changed ranges re-rendered.
- Director full audit (9 items) folded into v206: hook push-in + hand to the eye, mirror ECU of her real face/eye with the worm
  (S2/S3 and the single final shot), Nigeria own-outline neon, no rings, medical poster instead of the logo, no end card (ends on
  her face in the mirror, credit over the final shot's last 2 s), cutaway worm inside the skin. Rebuilt (r19), changed ranges re-rendered.

## Dec 29: v207 (director final review of v206)
- Extraction macro cut into beats of 1.33 s or less, intercut with the doctor at work and her reaction; cutaway cut into beats of
  2 s or less, intercut with the doctor explaining and her reaction. Re-rendered f601–757, f951–1253; SFX re-timed.
