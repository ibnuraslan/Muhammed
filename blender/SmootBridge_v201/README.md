# SmootBridge_v201: C29 "A College Student Became A Unit Of Measurement" (Batch 3 next-level rebuild)

**Status: built; preview watched start to finish by the build session. NOT client-approved. Director review first.**
Nothing has been sent to the client. Plan: `blender/director/plans/SmootBridge_v201_PLAN.md` (audited, pass 2).

## Files
- `SmootBridge_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2820). See `SETTINGS.md`.
- `SmootBridge_v201_preview.mp4`: 540×960 30 fps preview with the VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `SmootBridge_v201_2K.mp4`: 1440×2560 upscale of that preview (≤95 MB).
- `SmootBridge_v201_VO.mp3`: the client's VO. `CREDITS.md`: assets + SFX. `STATUS.md`: build log with timings.
- `checks/`: limb/arm/prop checks, style check, grade numbers, contact samples.
- `scripts/`: everything that rebuilds the film: `set.py` (bridge set) → `film.py` → `film_props.py` → `film_devices.py` →
  `film_camera.py`; `body.py` + `poses.py` (FK pose solver with arm IK and contact locks), `hands_face.py`, `rig_young.py`
  (YOUNG fallback rig), `extract_rig.py` (MAIN from the C27 file), `hairfix.py` (C32), captions, SFX mix, preview/range renderers,
  packaging, checks, contact pages.

## Cast
- **MAIN = Oliver Smoot (lead)**: Tripo 01a29ec3, the C27 rig (Mixamo skeleton, 22 face keys) + the C32 hair/skin fix; mustard tee.
  On screen live in all set-ups except S13 (he is the cyan ghost there), the S16 map interior and the S18 ride (his stacked copies).
- **YOUNG A / B (fellow students)**: Tripo 01a2a2e1 (existing export 01a2a2e3, no credits spent). The cast session's rig had not landed
  (`claude/cast-nl-rigs` did not exist), so a fallback rig was built (`scripts/rig_young.py`: MAIN's skeleton fitted by landmarks,
  weights transferred by nearest surface; pose sheet clean). B is recoloured (navy jacket, bottle-green sweater). No face keys on YOUNG.

## Story on screen (one camera, 19 set-ups, hard reframes only as whips)
Palm slap at the "0" line (hook) → the bridge into the distance with a lime measure line → A's tape measure buckles, MAIN laughs
"no" → MAIN points at himself → lies down ("1 SMOOT = 1.70 m" bracket) → A chalks the line at his head → push-up, stand, three steps,
heels on the line (ring) → lies again, second line → speed-ramped flop cycles with face close-ups, counter 2 → 364.4 SMOOTS ± 1 EAR
(ring on his ear) → DA KRAS FILMS paint can, A paints "SMOOTS" → the row of curb numbers lights up back to the start → laugh,
years 1958 → TODAY while A repaints the 350 mark (MAIN as a cyan ghost) → phone on the railing, unit dropdown → "smoot" →
a chain of tiny lying Smoots along a map route (≈ 12,400) → he stands as a ruler, steps aside, copies stack: 1 → 260 SMOOTS
beside the generic Art-Deco tower, + 1 LEG, lime level line toe = spire tip, ≈ 443 m → whip down, jaw drop, he squats and slaps
the pavement beside a chalk "0" (loops to frame 1).

## Natural posture rule (director, CAST_AND_BRIEF.md 2369d772): applied
No one kneels to work, wait or talk. MAIN's slaps (S01/S19) and waits, and A's tape, chalk and paint work, are heels-down squats
bending at the hips; free hands rest on the knee or hang outside the thighs. MAIN stands for the S04 thumb gesture. The only
knee contact left is MAIN's routine lie-down (stand → hands and knees → prone → push-up → stand). That is how a person gets
down to lie flat, and the script asks for it ("he lay down"). Squats were checked from front, side and 3/4 (`checks/posture/`).

## Checks (on the final preview / packed file)
| Check | Result |
|---|---|
| Watched every frame of the assembled preview (24 contact pages, captions on) + every rendered range during the build | done; all faults found were fixed and re-rendered (STATUS.md lists them with frames) |
| Limb / arm / prop check (Mixamo-rig check from C32, generalised: 3 characters, every 6th frame, 9 props, cross-character) | MAIN **0** self hits, **0** prop hits; no cross-character overlap except a 6-vertex graze on the f901 whip frame; YOUNG only at/below its rest-pose baseline (the transferred weights give ~119/92 arm-vs-leg hits in the rest pose itself). `checks/limb_check_final.json` |
| clip_scan / limb_check / body_prop_cross (pipeline, MPFB bone names) | not applicable to the Mixamo cast rigs (they find no MPFB character); replaced by the check above, as in C27/C32 |
| style_check.py | **PASS 5/5** (`checks/style_check.txt`) |
| NL-K grade (all 1410 frames) | luma median 135 (target 90–120, a little bright), p2 18, p98 207, SD 49, colourfulness 62, S 0.34 (`checks/grade_metrics.txt`) |
| Package | 90 MB, factory-startup load clean, everything packed (images, fonts, VO), no libraries (`checks/factory_startup_check.txt`) |
| Package vs preview | frames re-rendered from the packed file at preview settings: RMSE 0.5–3.4 % (`checks/package_vs_preview_rmse.txt`) |
| Logo | DA KRAS FILMS paint-can label: S10 close-up f1100–1130 (dip) + beside MAIN at the stack base f2290–2402 and f2730–2820 |

## Render check: PASS
- Packed file opens with `--factory-startup`: 1080×1920 @ 100 %, 60 fps, frames 1–2820, camera FilmCam, PNG → `//render/`,
  0 libraries, 0 unpacked images/fonts, VO packed + in the sequencer.
- 3 full-resolution test frames from the packed file at the final settings (96 spp adaptive, OIDN, motion blur): f41 **270 s**,
  f1421 **275 s**, f2797 **416 s** on a 4-core cloud CPU; none black, empty or pink (`checks/fullres_test_frames.jpg`).
- Package vs preview (same preview settings): RMSE 0.5–3.4 % (`checks/package_vs_preview_rmse.txt`).

## Known limits (honest list for the director)
1. YOUNG is a fallback rig (no face keys, Tripo face); the cast session's rig never landed. Students act through body and hands.
2. MAIN's expressions are subtle by nature of this rig (heavy brows, big moustache hide the smile keys); laughs and grins read,
   the "wow" and determined beats read as serious more than caricature.
3. In face close-ups the fixed caption band (0.765 H) crosses his chin/moustache.
4. The tapping hand over the phone (S15) reads as a curled hand above the screen rather than a clear index-finger tap.
5. The S16 map world is soft (texture resolution at that altitude); the chain of tiny lying Smoots carries the beat.
6. The lime route line in the map and the level line toe→spire are thin at preview size.
7. Grade median luma 135 is slightly above the NL-K band (the client asked for bright frames).
8. The chalk/smoot spacing on screen uses MAIN's real lying length (1.89 m); the painted curb marks use 1.70 m per smoot.
