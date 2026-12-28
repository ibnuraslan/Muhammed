# SmootBridge_v206 (_v6): C29 "A College Student Became A Unit Of Measurement" (Batch 3 next-level rebuild)

**Status: _v6, the director's full audit of v203 applied in one version (on top of the v4 credit rule and the v5 highlight / story-order rules). Watched. NOT client-approved.**
v201–v205 are kept untouched in their folders.

## v6: director full audit (times from the v203 preview)
| # | Note | Fix in v6 |
|---|---|---|
| 1 | Fake landmark 0:39–45: a generic blue tower | The real Empire State Building, built procedurally (`scripts/esb.py`): 5-storey podium, setbacks at floors 6/21/25/30, the shaft with recessed corners to floor 72, the 72–85 step-backs, the 86th-floor terrace, the octagonal mooring mast with its four wing buttresses, the 102nd-floor cap and the antenna; limestone piers, window columns with aluminium spandrels; 443 m. The Smoots are stacked against it. The generic tower model (and its CC-BY credit) is gone. |
| 2 | Flat HUD text overlays (1 SMOOT = 1.70 m, the 1…364.4 counter, years, TODAY, the map counter, 9…260 SMOOTS / +1 LEG / ≈443 m) | All removed. The numbers live on the bridge as painted marks (the "0" start mark, A's chalk lines, the painted 364.4 SMOOTS ± 1 EAR at the far end). The 3D leg bracket and level line at the top of the stack stay. |
| 3 | Rings around the feet and ear, glowing cyan bracket 0:08–9 | Rings removed (v5). The bracket is removed; the marks are the painted "0" and A's chalk line. |
| 4 | DA KRAS FILMS on the paint can | Plain paper label, no logo. |
| 5 | 0:33.75–36.75 flat map with a tiny figure | MAIN stands on a giant 3D city map, phone in his right hand (the route on its screen); a chain of real-size lying Smoots stretches along the route ahead of him; he looks up and points along it; the camera moves from over his shoulder to a high reveal. |
| 6 | 0:37.5–38 building only | MAIN at the stack base (v5). |
| 7 | Ending crouch, no credit | He stands tall, hands on hips, chin up, low push-in (2 s, f2701–2820). The one-line CC-BY credit covers exactly those last 2 s (t 45.0–47.0). The tower's outline stops at the cut into this shot. |

## v5 (kept): client rules (Dec 28): highlights and story order
| Rule | Before | v5 |
|---|---|---|
| No rings or circles; a subject's OWN outline glows while the VO names it, ~0.3 s fades | lime ring around MAIN's heels (0:13, "moved to that mark"); lime ring on his ear (0:17) | heel ring → MAIN's own outline (legs and feet) glows f764–812 during "moved to that mark". Ear ring removed: the VO never names the ear (the "± 1 EAR" chip stays). The chalk-line highlight at "where his feet ended" was a colour fill and is now an outline. Every outline (tape, Smoot, chalk, letters, stack, tower) fades over 18 frames (0.3 s). |
| Every shot matches the VO; nothing is shown before the VO introduces it | 0:28.4–30.0 the phone with the measuring app filled the frame on "eventually the unit became famous", before "google" (0:30.8); 0:37.6–38.1 the tower alone on "and according to", 7 s before "the empire state building" | 0:28.4–31.0 is one push-in on MAIN at the railing, who looks up into his face close-up ("became famous enough"); the phone shot starts on "google". The stack-base shot now starts at 0:37.6: MAIN at the base, "and according to the same scale". The tower is first named, and gets its outline, at 0:44.8; before that it is the background building in the stack shots. |
Re-rendered: 245–340, 360–426, 631–697, 764–812, 1040–1063, 1150–1236, 1705–1859, 2256–2423, 2693–2759.
Kept as-is (judgement): the hook (0:00–2) shows MAIN among "a group of students" (he is one of them; the HOOK rule wants a character
from frame 1).

## v4 (kept): client credit rule (Dec 28)
- The film never had a logo card, end card, white box or "DA KRAS FILMS" title. It ends on the final action shot: MAIN squatting
  at the stack base, camera moving (f2730–2820).
- The CC-BY credit is now ONE small line laid over that final shot only (t 45.48–47.0 s, f2730–2820; the shot is 1.5 s, so the
  line cannot run a full 2 s without crossing into the tower shot). Inter Medium at 0.008×H (15.4 px at 1920), white at 55 %
  opacity, soft shadow, ~60 px above the bottom edge. The full line is ~1,100 px wide at that size, so it is condensed
  horizontally to ~0.89 to fit in one line (all ten authors kept). Made by `scripts/credit.py`, composited by
  `scripts/assemble_preview.sh`, the same way as the captions (not inside the render).
- The render itself is unchanged from v3: same frames, same audio. The only change in the .blend is the output path
  (`//render/SmootBridge_v206_`).
- The paint-can prop still carries the DA KRAS FILMS label (S08 0:18.25–18.5, and beside MAIN at 0:38–39). It is a prop in the
  scene, not a card or title; flagged in case the director wants it blanked.

## Director v3 fixes
| Director note | Fix | Frames re-rendered |
|---|---|---|
| 0:39–0:45: the ground under the stack is a flat pixel-grid green plane | From f2256 the far bank switches (keyed) to a city: asphalt street grid with pale pavements, concrete blocks with some lawn, and 3,425 low buildings (glass, white, brick, stone). Earlier frames keep the original bank. | 2256–2729 |
| 0:13–0:15: the river reflects clouds | Glossy rays now see the aqua camera sky, not the cloudy lighting HDRI, so water (and every reflection) shows no clouds. I re-rendered every shot where the river is in view. | 122–193, 999–1021, 1260–1373, 1651–1704 (+ the stack range) |
Note: f781–901 (0:13–0:15 at 60 fps) shows no water; the clouds were visible in the river shots listed (S02, S09 end, S11, TODAY, the stack ride).

## Director review fixes (v2)
| Director note (time in the v201 preview) | Fix in v2 | Film frames re-rendered |
|---|---|---|
| Kneeling MAIN 0:00–0:02 and 0:46.25–47 | NATURAL POSTURE RULE: every kneel is now a heels-down squat (MAIN's slaps, waits and ending; A's tape, chalk and paint work) | 1–950, 1051–1373, 1500–1720, 2760–2820 |
| Glowing outlines on the students 0:00.5–1.25 | student outline flash removed | 29–75 |
| Translucent cyan ghost 0:25.25 and 0:27.5–28.25 | ghost cut; in the TODAY shot the real MAIN walks up the bridge to his railing spot | 1523–1711 |
| Near-empty frames 0:20–20.75 | S10 word shot now rises onto A painting behind the word (the can beside him) | 1181–1259 |
| 0:32.75 (blank blue) and 0:37.5–38 | the empty whips at f437, f1704, f1804, f1974 and f2255 are hard cuts (subject on both sides) | 433–443, 1799–1811, 1969–1981, 2250–2262 |
| Flat green ground 0:41.75–45.25 | procedural park ground (mottled lawn, dark tree crowns, pale paths) | 2405–2729 |
| Floating trousers 0:42.75–43.25 | the lone leg is replaced by a lime measuring bracket one leg long on top of the stack ("+ 1 LEG") | (in 2405–2729) |
| Audio peak −4 dB, 4 kHz hot | SFX and street bed −6 dB, 4 kHz dip −4 dB (Q 1.2), limiter at −6 dBFS: peak **−6.9 dBFS** | (audio) |
Also fixed while re-rendering: the camera was keyed as Euler angles and flipped to the twin solution mid-shot (f377, 435, 1449, 1451,
1518 rendered as streak frames); it is now keyed as quaternions. In S07 A no longer stands inside the low feet camera. A's free hand
rests on his knee while he chalks, and he stands back out of MAIN's face close-up. The year HUD sits low, clear of A's head.
Nothing has been sent to the client. Plan: `blender/director/plans/SmootBridge_v201_PLAN.md` (audited, pass 2).

## Files
- `SmootBridge_v206_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2820). See `SETTINGS.md`.
- `SmootBridge_v206_preview.mp4`: 540×960 30 fps preview with the VO, SFX and the fixed-style captions (every 2nd frame rendered).
- `SmootBridge_v206_2K.mp4`: 1440×2560 upscale of that preview (≤95 MB).
- `SmootBridge_v206_VO.mp3`: the client's VO. `CREDITS.md`: assets + SFX. `STATUS.md`: build log with timings.
- `checks/`: limb/arm/prop checks, style check, grade numbers, contact samples.
- `scripts/`: everything that rebuilds the film: `set.py` (bridge set) → `film.py` → `film_props.py` → `film_devices.py` →
  `film_camera.py`; `body.py` + `poses.py` (FK pose solver with arm IK and contact locks), `hands_face.py`, `rig_young.py`
  (YOUNG fallback rig), `extract_rig.py` (MAIN from the C27 file), `hairfix.py` (C32), captions, SFX mix, preview/range renderers,
  packaging, checks, contact pages.

## Cast
- **MAIN = Oliver Smoot (lead)**: Tripo 01a29ec3, the C27 rig (Mixamo skeleton, 22 face keys) + the C32 hair/skin fix; mustard tee.
  On screen live in all set-ups except S13's repaint close-ups (he walks to the railing in its TODAY shot), the S16 map interior and the S18 ride (his stacked copies).
- **YOUNG A / B (fellow students)**: Tripo 01a2a2e1 (existing export 01a2a2e3, no credits spent). The cast session's rig had not landed
  (`claude/cast-nl-rigs` did not exist), so a fallback rig was built (`scripts/rig_young.py`: MAIN's skeleton fitted by landmarks,
  weights transferred by nearest surface; pose sheet clean). B is recoloured (navy jacket, bottle-green sweater). No face keys on YOUNG.

## Story on screen (one camera, 19 set-ups, hard reframes only as whips)
Palm slap at the "0" line (hook) → the bridge into the distance with a lime measure line → A's tape measure buckles, MAIN laughs
"no" → MAIN points at himself → lies down ("1 SMOOT = 1.70 m" bracket) → A chalks the line at his head → push-up, stand, three steps,
heels on the line (ring) → lies again, second line → speed-ramped flop cycles with face close-ups, counter 2 → 364.4 SMOOTS ± 1 EAR
(ring on his ear) → DA KRAS FILMS paint can, A paints "SMOOTS" → the row of curb numbers lights up back to the start → laugh,
years 1958 → TODAY while A repaints the 350 mark (TODAY: MAIN walks up the bridge to the railing) → phone on the railing, unit dropdown → "smoot" →
a chain of tiny lying Smoots along a map route (≈ 12,400) → he stands as a ruler, steps aside, copies stack: 1 → 260 SMOOTS
beside the generic Art-Deco tower, + 1 LEG (lime leg bracket on top), lime level line = spire tip, ≈ 443 m → whip down, jaw drop, he squats and slaps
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

## v3 checks
- Watched the assembled v3 preview start to finish (12 contact pages, every frame, captions on; samples in `checks/v3/`).
- Packed file: factory-startup clean, 90.9 MB, all packed, output `//render/SmootBridge_v206_`. Package vs preview RMSE 0.6–1.1 %
  (f1301, f2551). Full-res test frame f2551 from the package: 101 s on 4 CPU cores, clean.
- Audio unchanged from v2 (peak −6.9 dBFS).

## v2 checks
- **Watched the assembled v2 preview start to finish** (every frame, captions on; 12 contact pages, samples in `checks/v2/`), plus every
  re-rendered range as it landed.
- Packed file (`--factory-startup`): 1080×1920, 60 fps, 1–2820, FilmCam, PNG → `//render/SmootBridge_v206_`, 0 libraries, all packed.
- Package vs preview RMSE 0.3–1.6 % (f1675, f2601). Full-res test frame f2601 from the package: 128 s on 4 CPU cores, clean.
- Rig keys: teleport holds (CONSTANT before a jump) survive the package's key thinning; the packed file matches the film at f2255/2256.
- Limb check on MAIN's new TODAY walk: 0 hits. Audio: peak −6.9 dBFS, 3–5.5 kHz share −4.2 dB vs v201.
- HOOK rule: the first 2 s are a moving 3D push-in onto MAIN's palm slap, with the students behind him (`checks/v2/hook_pushin.jpg`).

## Render check (v201): PASS
- Packed file opens with `--factory-startup`: 1080×1920 @ 100 %, 60 fps, frames 1–2820, camera FilmCam, PNG → `//render/`,
  0 libraries, 0 unpacked images/fonts, VO packed + in the sequencer.
- 3 full-resolution test frames from the packed file at the final settings (96 spp adaptive, OIDN, motion blur): f41 **270 s**,
  f1421 **275 s**, f2797 **416 s** on a 4-core cloud CPU; none black, empty or pink (`checks/fullres_test_frames.jpg`).
- Package vs preview (same preview settings): RMSE 0.5–3.4 % (`checks/package_vs_preview_rmse.txt`).

## Known limits (honest list for the director)
0. v2: the whips that remain (shot changes with subjects on both sides) still blur for 2–3 frames by design. The S17 tower reveal
   (37.6–38.1 s) shows the tower alone for 0.5 s before MAIN's stack shot. The park ground is a procedural grid (lawn blocks,
   paths, tree crowns), not a city map.
1. YOUNG is a fallback rig (no face keys, Tripo face); the cast session's rig never landed. Students act through body and hands.
2. MAIN's expressions are subtle by nature of this rig (heavy brows, big moustache hide the smile keys); laughs and grins read,
   the "wow" and determined beats read as serious more than caricature.
3. In face close-ups the fixed caption band (0.765 H) crosses his chin/moustache.
4. The tapping hand over the phone (S15) reads as a curled hand above the screen rather than a clear index-finger tap.
5. The S16 map world is soft (texture resolution at that altitude); the chain of tiny lying Smoots carries the beat.
6. The lime route line in the map and the level line toe→spire are thin at preview size.
7. Grade median luma 135 is slightly above the NL-K band (the client asked for bright frames).
8. The chalk/smoot spacing on screen uses MAIN's real lying length (1.89 m); the painted curb marks use 1.70 m per smoot.
