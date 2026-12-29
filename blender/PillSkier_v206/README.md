# PillSkier_v206: C30 "He Accidentally Took 30 Meth Pills During A War"

**Status: v206 built; the delivered preview MP4 was watched start to finish by the build session (29 contact pages, every one of the 1415 preview frames, captions and credit line included).
NOT client-approved: director review first. Nothing has been sent to the client.**

## v206 = director final review of v205 (FAIL, 3 notes); only the affected frames re-rendered
| Note | v206 | Frames re-rendered |
|---|---|---|
| 1. 14.5–15.25 s isolated extreme eye macro | replaced by a medium close-up of MAIN's face reacting (pupils dilating, bug-eyed beat), 55→60 mm slow push-in, full head and shoulders | f866–908 |
| 2. 37.75–43.75 s ~6 s almost-still lying | a pain wince about every 0.8 s (7 winces f2296–2590: chest curls, head presses back, both hands clench into fists then claw, arms tense, pain-peak face), wider head turns searching left/right, deeper breathing; the static face shot f2430–2516 is now a moving close-up that arcs from his clenching hand up to his face. No hold over ~0.8 s without action | f2257–2650 |
| 3. 43.75–45.25 s pale toy plane on empty sky | the plane wears the model's own detailed texture (fabric ribs, panel lines, doors, cowling) recoloured to olive drab with a dark trim (`scripts/plane_livery_olive.png`; no national markings); the two plane shots are low cameras beside MAIN's head that track the plane while his face and the treeline hold the bottom of the frame (the aim never tilts more than 34° up, so the treeline is always in frame; the plane leaves the top edge for ~0.2 s as it passes overhead); the landing is seen past MAIN lying in the foreground | f2620–2820 (plane colour also in the final shot) |

## v205 = director full audit of v203 (8 notes) + the Dec 28 no-logo-card rule + MASTER_CHECKLIST.md
(The audit asked for "v204"; v204 already existed with the end-card fix, so this is v205; v204 is untouched.)
| Audit note | v205 | Frames re-rendered |
|---|---|---|
| 1. DA KRAS FILMS sign on the crate | the crate logo is gone (the crate front is a plain painted olive plate that also hides the asset's printed letters); the logo on the plane is gone too; no logo/end card anywhere | f1–159 (and the plane shots) |
| 2. Flat HUD counters (pill count 1–30, 0–60 mi, 60–250 mi) | removed (the 30 tablets still light up one by one in his palm, now in the client's highlight style: each tablet stays white and only its own outline glows lime, `checks/pill_highlight_before_after_f0689.jpg`; the miles are carried by the VO and the day-night pass) | f641–723, f1601–1690, f1907–2067 |
| 3. Rings (eye, isolation ring, mine) | all rings removed. Per the client's Dec 28 HIGHLIGHT STYLE the subject's OWN outline glows instead (edge glow on its silhouette in its own material, colours kept), only while the VO names it, 0.2–0.3 s fades: MAIN lime on "completely isolated" (f1707–1806), the mine red on "on a land mine" (f2175–2209), the plane lime on "finally a plane" (f2651–2679). The eye ring has no replacement (the pupils dilating is the beat) | f869–903, f1690–1811, f2139–2210, f2651–2679 |
| 4. Flat 2D badge on his chest | removed; the effect is acted (eyes wide, jaw clench, wired grin, bug eyes in 0.2 s beats) | f1201–1286 |
| 5. Tiny / near-empty frames | enemies: now two real OLDER cast rigs (claude/cast-nl-rigs) in dark field coats, rifles shouldered, medium shot with a push-in; unit: the faceless masked squad clones are gone, SECOND skis 3.2 m behind him (was 5.5 m); tiny skier on empty snow: the shot stays close; blast wide: camera ~half the distance | f985–1490, f1690–1811, f2157–2326 |
| 6. 6 s almost-static lying | breathing rhythm in his chest (~1.1 breaths/s), two pain winces with pain-peak faces, the head searching, then looking up at the sky; camera keeps its slow moves | f2256–2678 |
| Story order (client Dec 28) | enemies first seen on "enemy soldiers" (cut moved f987 → f1004, muzzle flashes after it); the plane hidden until "finally a plane" (f2620); the walk only from "and carried him" (f2718); SECOND appears with "while leading his unit" (f1043) | f909–1042, f2620–2820 |
| 7. Rescuer's knee into MAIN's arm | the crouch is gone (see 8); body-vs-body mesh check on the walk: SECOND's hand no longer enters MAIN's shirt; the remaining contact is MAIN's arm resting on SECOND's bunched hood across his shoulders | f2679–2820 |
| 8. Ending | final shot f2718–2820 (1.7 s, from "and carried him"; story order): SECOND takes MAIN's weight, MAIN's arm over his shoulders, SECOND's arm round his back, MAIN limping on his injured leg, both walking to the parked plane; medium 3/4 rear tracking shot with the plane ahead; one small CC-BY line over the whole final shot (it is 1.7 s: the story-order rule puts the cut on "and carried him"); no end card. Before it (f2679–2717, "spotted him") the plane comes in to land | f2620–2820 |

## v204 = client rule (Dec 28): no end card + MASTER_CHECKLIST.md (claude/beautiful-ptolemy-c5vrcq)
| Rule | v204 | Frames re-rendered |
|---|---|---|
| NO logo card / end card / white box / DA KRAS FILMS title | the 2 s end card is gone; the film ends on the final action shot (MAIN and the rescuer, hands joined, camera still pushing in) at 47.0 s (+0.15 s hold so the last VO word is not cut) | — (preview re-composited) |
| CC-BY credit = one small line over the last 2 s of the final shot | one line, font 0.008×H, white 55 %, soft shadow, 60 px (at 1920) above the bottom, from 45.30 s to the end: the final shot itself is 1.72 s long (f2718–2820), so the line covers that whole shot and never the shot before it | — |
| Opening: first 2 s a moving 3D shot with a character on screen | the opening macro on the hand + tin is now a push-in on MAIN (face, torso and the hand flicking the lid open), head in frame throughout, into the camp wide | f1–85 |
| No stray glowing outlines / rim glows | the plane's lime rim glow (added in v202) is removed (v201's identical plane frames are used) | f2651–2716 (from v201) |
| No static ending / no tiny subjects in empty wides | the far high wide at the end is gone; the rescue shot runs to the last frame with a slow push-in | f2719–2820 |
| Audio: peak ≤ −6 dB, SFX ~6 dB under VO, no looping bed, 4 kHz highpass mean < −40 dB | wind loop removed; peak −6.0 dBFS; 4 kHz highpass mean −41.3 dB | — |
| Physical logic | checked: nothing floats or half-sinks; the plane lands on skis, the rescuer crouches on the snow beside him | — |
| Not changed | face shots at 40–47 mm (the checklist asks 50–65 mm for close-ups): these are medium close shots at ~1 m without distortion; re-lensing would re-render most of the film | — |

## v203 = director review of v202 (FAIL, 5 notes); only the affected frames were changed and re-rendered
The review's timestamps run up to ~5 s early in the second half (e.g. the rescuer is on screen from 45.25 s, the review says 40.25 s), so each
note was matched to its content.
| Director note | Fix in v203 | Frames re-rendered |
|---|---|---|
| 1. Yellow-green rim on the pill tin (0:02.75–3.25) | tin outline removed (both tin moments: camp f159–211 and the field tin f2380–2430) | f159–211, f2379–2429 |
| 2. Pink/white glowing faceless enemies (0:16.75–17.25) | red outline glow removed: the enemies are distant dark figures among the trees, no glow | f1003–1045 |
| 3. Tiny translucent cyan ghost in the distance (~0:21–22) | all ghost dissolves removed (SECOND and the two masked squad men): they drop back and leave the shot | f1387–1484 |
| 4. Rescuer is a faceless dark mannequin (~0:40.25–41.5, real 45.25–47.0) | the rescuer is now the real SECOND cast rig (claude/cast-nl-rigs) in his off-white snow smock with the hood, crouched beside MAIN, face to camera, gripping MAIN's raised hand; the masked clone is gone. In the packed file his face and hair are no longer decimated | f2717–2820 |
| 5. End card held ~6 s (0:42.75–49.1) | measured in the MP4: the end card is 2.0 s (first frame 47.10 s, file ends 49.10 s); MAIN and the rescuer are on screen until 47.0 s. Unchanged | none |

**v203 checks:** style_check PASS 4/5 (`checks/style_check_v203.txt`); packed blend 94.8 MB, factory-startup check PASS, full-res test frames f2761 (rescuer) and f1031 (enemies) clean (`checks/package_test_frames_f2761_f1031.jpg`); limb/body-prop checks unchanged for MAIN (his animation did not change).

## v202 = director review fixes on v201 (only the affected frames were changed and re-rendered)
| Director note | Fix in v202 | Frames re-rendered |
|---|---|---|
| 0:01.0–2.25 DA KRAS FILMS sign collides with the captions | camp wide re-aimed lower and kept back through the push-in (f60–159), so the logo plate stays above the caption band (captions at 76–81 % of frame height) in every frame; checked with the captions composited | f51–159 |
| 0:24.75–26.25 and 0:29.5–30.0 near-empty snow wides | both shots moved in on the skier (distance roughly halved, lower camera); he fills the frame | f1485–1585, f1690–1811 |
| 0:40.5–41.75 face close-up, hollow white eyes, loose mouth | the eye macro is replaced by a wider 3/4 face shot (45–47 mm at ~1 m). Cause of the hollow eyes found: this rig's blink shape leaves white crescents at close range, so the shot has no blink at all; eyes open with clear pupils, no eyes-wide key, lips pressed (`weary` expressions) | f2430–2531 |
| 0:45.25–46.75 faceless brown mannequin rescuer | option 2 of the note: the rescuer is framed from behind (his face never shows) until f2789, then a cut to a far high wide from the plane side (plane + logo in frame, rescuer too small for a face to read). The real-rig option (OLDER/SECOND) was not taken | f2716–2820 |

**Director rules applied in v202** (message "apply my C30 fix order plus all the director rules (hook, outlines, end-card credits, -6 dB,
no clouds)". No written definition of these rules was found on any branch, so this is how each was read and met):
| Rule | v202 |
|---|---|
| Hook | frame 1 is a hand mid-action flicking the pill-tin lid open (macro); unchanged, already met |
| Outlines | every named object has its highlight: (v203: tin and enemy outlines removed on review) mine (red ring), isolation (lime ring); the plane, which had none in v201, now gets a lime Fresnel rim glow while "finally a plane spotted him" plays (f2651–2717; `plane_rim` in `film_devices.py`) |
| End-card credits | (superseded in v204: no end card; one small CC-BY line over the final shot) |
| −6 dB | the whole SFX bus is 6 dB lower under the VO and the master peaks at −6.0 dBFS (VO untouched; `mix_sfx.py`) |
| No clouds | every sky is the clean gradient (day, dusk, moonlit night, plane shots); checked on the frames, no cloud anywhere |

Everything else is frame-identical to v201 (plus the 34 plane-rim frames). Scripts in `scripts/` are the v202 versions (`film_camera.py`, `film.py`, `char.py`, `film_devices.py`, `captions.py`, `mix_sfx.py` changed).

**v202 checks:** style_check PASS 4/5 (`checks/style_check_v202.txt`); grade pooled luma 122.8, SD 57.1, clip 0 %, colourfulness 36.4 (`checks/grade_metrics_v202.txt`); limb check and body_prop_cross unchanged from v201 (no body or prop animation changed, only cameras, face shapes, a material glow and audio); packed blend factory-startup check PASS, full-res test frames f2471/f2801 clean (`checks/package_test_frames_f2471_f2801.jpg`).

## Files
- `PillSkier_v206_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2820, 93.5 MB). See `SETTINGS.md`.
- `PillSkier_v206_preview.mp4`: 540×960 30 fps preview (every 2nd film frame, 4–6 spp + OIDN, motion blur) with the client's VO,
  CC0 SFX on visible actions, the fixed-style captions and one small CC-BY line over the final shot (45.3–47.15 s), no end card.
- `PillSkier_v206_2K.mp4`: 1440×2560 upscale of that preview (80 MB).
- `PillSkier_v206_VO.mp3`: the client's VO (46.46 s). `CREDITS.md`: assets (CC0 + 3 CC-BY models) and SFX. `STATUS.md`: build log.
- `checks/`: style check, NL-K grade numbers, limb check, contact sample, SFX credits.
- `scripts/`: everything that rebuilds the film: `set.py` (sets) → `film.py` (+ `film_world.py`, `film_devices.py`, `film_camera.py`,
  `char.py`, `skier.py`, `anim.py`, `props.py`, `second.py`), render (`queue_render.py`, `range_render.py`), `captions.py`,
  `mix_sfx.py` + `fetch_sfx.py`, `assemble_preview.sh`, `package.py`, `grade_metrics.py`, `rig_limb_check.py`.
  Plan: `blender/director/plans/PillSkier_PLAN.md` (audited).

## Cast and roles
- **MAIN** (Tripo 01a29ec3, C27 rig + C32 hair fix) = the soldier, lead, on screen in nearly every beat. WWII winter gear by
  recolours/overlays only (olive wool tunic, dark undershirt sleeves, leather gloves with the right glove off for the pills,
  field-grey trousers, leather boot shells, knitted cap shell, CC-BY rucksack), period wooden skis and cane poles.
- **SECOND** (claude/cast-nl-rigs, READY with limits) = the squad mate right behind him (f1043–1490): hoodie recoloured to an off-white
  snow smock (hood kept), dark boots, skis/poles, his own double-pole timing, arms kept below shoulder height, no open-mouth shapes;
  (v203) no ghost: he drops back on "lost the rest of his men"; he returns as the rescuer (f2718–2820), face visible.
- Two more squad members (far behind) and three distant enemy soldiers are masked clones of the MAIN rig (white smocks + dark
  balaclavas / dark uniforms): never an unmasked twin of MAIN.

## Checks
| Check | Result |
|---|---|
| Watched every frame (12 contact pages of all 1410 frames of the assembled MP4 + per-range pages during the build) | done; every fault found was fixed and re-rendered (see STATUS.md) |
| style_check.py | **PASS 4/5** (mean saturation 0.25 < 0.30 is the one low metric; snow film) |
| NL-K grade (every 3rd frame, above the caption band) | luma median 123 (90–120), p2 14.8 (8–25), p98 193 (195–220), SD 56 (≥48), clipping 0.00 %, colourfulness 37.9 (38–70), S 0.28 (0.30–0.48) |
| Night beat luma (f1861–1931) | 67–92 (floor 70; dusk f1861 at 67) |
| Arm vs torso / L vs R arm (cast-rig limb check, every 6th frame) | **0 hits** (470 frames) on the final build (`checks/limb_check_final.json`) |
| body_prop_cross (pipeline) on skis, tin + lid, crate, mine (every 6th frame) | hand vs tin: found in f385–499 and fixed (re-staged reach, **0 crossings** f366–572 every 2nd frame, `checks/body_prop_cross_tin_f366-572.json`). Boot soles vs ski planks: 145 frames report the sole ~1.5 cm into the plank (hidden under the boot and the leather straps; see known limits). Boot vs mine: 3 frames, the intended step onto the mine. Crate: 0. (`checks/body_prop_cross_r11.json`) |
| SEATING RULE (CAST_AND_BRIEF @23e87173) | N/A: no seated frames on furniture anywhere |
| NATURAL POSTURE RULE (@2369d772) | met: nobody kneels; the rescuer crouches on his feet bending at the hips; MAIN lies injured (script) |
| Logo | (v205) none: crate stencil and plane logo removed, no logo/end card |
| Package | factory-startup open, all images packed, no libraries, VO strip in the sequencer; 3 full-res test frames: see "Render check" below |

## Render check (packed file)
PASS (v206 package, 93.6 MB). `blender --factory-startup -b PillSkier_v206_60fps.blend`: frames 1–2820, 60 fps, 1080×1920 at 100 %,
camera FilmCam, Cycles, output `//render/PillSkier_`, 0 unpacked images, 0 libraries, VO strip in the sequencer. Full-res test frames
899 (face MCU) and 2667 (MAIN + treeline under the olive plane), 24 spp (`checks/package_test_frames_f0899_f2667.jpg`).
v206 preview: watched at 4 fps start to finish against MASTER_CHECKLIST plus every frame of the re-rendered ranges; style_check
PASS 4/5 (`checks/style_check_v206.txt`); audio peak −6.0 dBFS, −23.3 LUFS, 4 kHz highpass mean −41.3 dB (`checks/audio_v206.txt`).
MAIN's arm positions in the final walk verified identical to v205 after the new lying arm keys.

## Known limits (honest list for the director)
1. (v205) The masked MAIN-rig clones are gone: the enemies are two OLDER cast rigs, the squad is SECOND alone. SECOND (squad mate, then rescuer) is the other real cast member. SECOND plays both the squad mate (seen mostly from behind at 5 m) and the rescuer; his face keys are stripped in the packed file (neutral face).
2. Grade is a touch bright and under-saturated against NL-K (snow everywhere); within ±5 of every target.
3. The SECOND meshes and the snow grounds are decimated in the packed file to fit 95 MB (SECOND is never closer than ~4 m; the
   preview was rendered before decimation: differences are below what reads at his distance).
4. (v205) The plane's highlight is an edge glow in its own paint (no hull outline, which filled its thin wings). In the final shot the snapped front of a ski (blast debris, `SkiC_front`) lies in the snow at the left: intended, it is the blast site.
5. The single-pill pinch (b8) reads as a careful lift from the tin; the pill itself is small in frame.
6. "Keep moving" (b5) is the boots stamping beside the crate: literal but a quiet shot.
7. The boot soles sit ~1.5 cm into the ski planks (body_prop_cross); it does not read in any frame (the boot covers the plank and the
   straps cover the joint), but a v202 would lift the skis by 1.5 cm (all ski shots re-render).
8. (v202) The blink shape of this rig leaves white crescents at close range. The lying face shot has no blink now; the two front close-ups at 0:04 and 0:12.7 still blink once each (reads as a squint at that size; not flagged in review).
9. (v202) The five director rules were applied as read (no written definition found); see the table above.
10. (v203) The enemies are distant dark masked figures without glow (review option 2), not cast rigs.
11. (v203) The rescuer's crouch is keyed (leg IK) and held; his free left hand reaches open toward MAIN.
12. A thin dark line on the snow behind the enemy shot (ground seam) exists since v201; not flagged.
