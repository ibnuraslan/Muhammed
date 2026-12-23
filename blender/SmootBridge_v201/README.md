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
beside the generic Art-Deco tower, + 1 LEG, lime level line toe = spire tip, ≈ 443 m → whip down, jaw drop, he kneels and slaps
the pavement beside a chalk "0" (loops to frame 1).

## Checks
(filled in below after the final preview)
