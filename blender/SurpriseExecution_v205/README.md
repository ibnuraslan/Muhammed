# SurpriseExecution_v205 (_v5): C24 "He Used Logic To Prove He Couldn't Be Executed"

**Status: v5 = the client's credit rule on v204 (table below), on top of the v4/v3/v2 fixes. Fixed frames re-rendered only; the assembled preview watched start to finish
(contact pages every 0.25 s, plus every re-rendered frame). NOT client-approved. Nothing has been sent to the client.**
v201–v204 are kept untouched.

## v5 changes (client rejected the logo end card, Dec 28; MASTER_CHECKLIST.md)
| Client / director note | Change | Preview frames re-rendered |
|---|---|---|
| Remove the logo end card (white box, DA KRAS FILMS, credits) completely | end card deleted (`end_card.py` removed); the film is 54.5 s and ends on its final action shot | — |
| Checklist: no static ending, end on a character with the camera moving | final shot f3231–3270 restaged: push-in (50→55 mm) on MAIN's face (quiet realisation) instead of the stamped card; checked at full res (`checks/fullres_final_shot_f3269.jpg`) | 3231–3269 |
| CC-BY credit = ONE small line over the last 2 s | `scripts/credit_line.py` + `assemble_final.sh`: 0.008×H, white 55 %, soft shadow, 0.03125×H above the bottom, 52.5–54.5 s (`checks/credit_line_2K_crop.png`) | — (composited) |

## v4 fixes (director review of v203: faces only)
| Director note | Fix | Preview frames re-rendered |
|---|---|---|
| 0:19.0–19.75 ("be the day"): one eye squeezed shut, moustache/mouth skewed | the grin / executed / happy peaks (f1127–1176) replaced by neutral-concerned faces (brows_sad 0.2–0.3, frown ≤0.15) | 1111–1181 |
| 0:52.5–52.75 ("he had made it"): deformed moustache, dark blob on lip/chin | cause: the big look-back neck twist pulled the lower lip out under the moustache (not a shape key); head turn removed, camera nearer frontal | 3081–3211 |
| Check at full resolution | 1080×1920 stills of both shots checked before re-rendering: `checks/fullres_faces_0m19_0m52.jpg` | — |

## v3 fixes (director review of v202)
| Director note | Fix | Preview frames re-rendered |
|---|---|---|
| Yellow-green outline on the gavel 0:00.25–0:00.75 (hook) | gavel outline device removed | 13–85 |
| Cartoonish face (huge brows, warped mouth) at 0:01.25, 0:07.5–7.75, 0:16.5–17.0 | every face key of the beats in those close-ups scaled down: court close-ups (0:00.7–1.4, 0:07.2–8.0) to 35 %, cell close-ups (0:15.6–17.7) to 55 % | 13–85, 429–483, 935–991, 1029–1065 |
| Near-empty: empty blackboard ~0:37, bars only ~0:39, dashed-outline board ~0:39.5–40 | restaged with MAIN in frame: him lying on the cot under the board, under the window bars, and his face in the foreground of the dashed WED outline | 2189–2229, 2317–2401 |
| Near-empty: dashed-outline board (corridor cut-away, 0:48.2–49.1 in our timeline) | replaced by MAIN walking between the guards (face toned, teeth hidden; soft beat at f2888 ends the held regret brow) | 2889–2991 |

## v2 fixes (director review of v201 + director rules)
| Director note | Fix | Preview frames re-rendered |
|---|---|---|
| 0:12.25–12.5 caption over the blue NIGHT label | THU shot reframed: the whole card with its header, NIGHT label at ~45% height, clear above the caption band | 713–771 |
| Near-empty frames 0:00.5, 0:42.25, 0:53.0 | whips cut to 0.43× and the gavel-macro whips removed; every shot change lands on a subject | camera diff (437 frames) |
| 0:40.5–40.75 four duplicate guards + red rim outline | guards staggered (different depth, offset and head yaw); guard outline device removed | 2427–2504 |
| 0:42.0 white disc over his eye | eyes-wide keys replaced while he sits up | 2505–2544 |
| 0:44.0–44.5 distorted brow in the ECU | 4i pulled back to 50–52 mm, shock face toned down | 2631–2690 |
| 0:48.0 green blob on the gavel | gavel outline device on the tap removed | 2841–2892 |
| SFX peak ≤ −6 dB | mix normalised: **peak −6.5 dBFS** (measured on the preview MP4) | — |
| HOOK rule | frame 1 = the judge's hand mid-swing with the gavel, push-in onto the strike | — |
| OUTLINES | no outline on any character; thin outlines only on named objects (gavel strike, cards, door, stamp) | — |
| END-CARD CREDITS (v2; replaced in v5) | v2 added a 2 s logo end card; the client rejected it, so v5 removed it and the credit is one small line over the last 2 s | — |
| NO CLOUDS | no sky texture anywhere (the cell window is a flat pale-blue emission) | — |
| Found on our own watch | cropped "THU" header; brow lump at 51.7 s (softer face); white tooth block in both corridor look-backs at 49.25 s and 52.7–53.0 s (the teeth are separate meshes that ignore the lip keys: hidden in those two close-ups) | 2943–3013, 3081–3211 |
## Files
- `SurpriseExecution_v205_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames **1–3270**). See `SETTINGS.md`.
- `SurpriseExecution_v205_preview.mp4`: 540×960 30 fps preview with the client VO, SFX and the fixed-style captions (every 2nd frame), 54.5 s, no end card
- `SurpriseExecution_v205_2K.mp4`: 1440×2560 upscale of that preview (≤95 MB).
- `SurpriseExecution_v205_VO.mp3`: the client VO. `CREDITS.md`: assets + sounds. `STATUS.md`: build log.
- `checks/`: grade numbers, style check, limb/contact checks, contact sample.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` (cast, wardrobe, lights, calendar devices) → `perf.py`
  (performance) → `cam.py` (camera, compositor devices, grade, render settings). Cast prep: `extract_main.py` (MAIN from the C27
  package), `rig_support.py` (rigs OLDER/SECOND with MAIN's skeleton), `judge_fix.py` (black cap + robe). Preview: `queue_render.py`,
  `range_render.py`, `captions.py`, `mix_sfx.py`, `assemble_preview.sh`; checks: `rig_limb_check.py`, `grade_metrics.py`; `package.py`.
- Plan: `blender/director/plans/SurpriseExecution_v201_PLAN.md` (audited).

## Cast and roles (MAIN rule)
- **MAIN = the prisoner (lead)**, prison-orange tee + trousers (texture recolour), on screen ≈ 75% of the film.
- OLDER = the judge: black cap (his baked flat cap recoloured), black robe shell skinned to his rig, gavel in his fist.
- SECOND ×2 = the guards: navy / slate uniform (hoodie recolour) + brass badge; they grip MAIN's upper arms on the sleeves.
- The cast session's rigs (`claude/cast-nl-rigs`) did not exist during this build, so OLDER/SECOND were rigged here from their
  existing GLB exports (no Tripo credits spent). Their faces have no shape keys (fixed expression), so they act with head/body and
  are kept at medium distance; swapping in the cast session's rigs later only needs `film.py` to append those collections.

## Checks (on the final build / preview)
| Check | Result |
|---|---|
| Watched every frame (contact pages of all 1635 preview frames, every fixed range re-watched after its re-render; captions/sync checked on the assembled MP4) | done; 20+ faults found and fixed during the pass (see STATUS.md) |
| style_check.py (preview MP4) | **PASS 4/5** on the v5 preview (sat 0.38, vivid 27%, contrast 0.21, highlights 0.4%, brightness 0.39; teal-sky metric low: interiors) |
| NL-K grade (every 6th frame, above the caption band) | v5: luma 93 (90–120), p2 18 (8–25), p98 195 (195–220), SD 51 (≥48), colourfulness 51 (38–70), S 0.34 |
| Seat check (SEATING RULE): MAIN vs court chair + cot, judge vs his chair + bench | **0** crossings (MAIN, f1–900); judge 0 after the fix (he had sat 1,585 verts into the seat) |
| Limb/contact check (cast-rig, `rig_limb_check.py`): MAIN arms vs torso/legs/other arm | 0 arm-vs-body hits; head sinks ~2 cm into the soft pillow while lying (intended soft contact); legs pass the mattress edge for ~6 frames while he sits up (f2509–2515, out of frame: face MCU) |
| Guards' hands vs MAIN | guard A max 4 verts; guard B up to 48 verts (≈2 cm into the sleeve = a firm grip) during the escort |
| Natural posture rule | no kneeling anywhere; seated poses on real seats; lying on the cot |
| clip_scan.py / limb_check.py / body_prop_cross.py (pipeline, MPFB-era) | not applicable: they look for MPFB bone names and find no character on these Mixamo rigs; replaced by the cast-rig checks above (as in C27) |
| Packed file | 91.4 MB, all textures packed (hash dedupe; supporting meshes halved; guards share one mesh) |

## Known limits (honest list for the director)
1. OLDER/SECOND were rigged in this session (the cast rigs were not available): no face shape keys, fused fingers. They are kept at
   medium distance; the judge's gavel macros frame the gavel head and block with his hand out of frame.
2. The judge keeps his (recoloured black) flat cap: removing the baked cap read as a helmet, so it stayed.
3. MAIN's skin was darkened (albedo ×0.6) to fix bleached faces; on the red-dominant V measure faces read 0.72–0.80 (target ≤0.70),
   visually natural tan with modelling.
4. Simplified vs the plan: no two-hand shrug / conductor / hands-behind-head gestures (they read as crossed or flung arms); the 2a/2b
   "drop onto the cot" is a sit already in place; the lie-down is cut by a whip (he is already lying, then settles).
5. Guards grip with one hand each (the inner hand), not two (the outer hand would cross his own body).
6. Teeth show between the lips in some mid-CUs (open-mouth visemes under the moustache).
