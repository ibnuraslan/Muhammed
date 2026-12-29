# C31 MimePolice_v206 — "A City Replaced Traffic Police With Mimes" (v205 + director final review fixes)

Vertical 1080×1920, 60 fps, 45.0 s (frames 1–2700), Cycles, one continuous camera, timed to the client's VO (`C31_VO.mp3`, 44.43 s).
Director plan (passed its audit): `blender/director/plans/MimePolice_v203_PLAN.md`.

## Files
| File | What |
|---|---|
| `MimePolice_v206_60fps.blend.part_aa` + `.part_ab` | The packed render file, split for git (<100 MB a file). Rebuild with `cat`, check with `.sha256`, see SETTINGS.md |
| `MimePolice_v206_final_540x960_30fps.mp4` | **The final video** (watched frame by frame): rendered from the packed .blend, every 2nd frame, 12 spp + OIDN (batch-3 final spec), VO + SFX mix (peak −6.5 dBFS) + fixed-style captions, one small CC-BY line over the last 2 s (no end card); 45.0 s |
| `MimePolice_v206_2K_1440x2560.mp4` | 2K cut (81.4 MB, 45.0 s, CRF 19): the final frames upscaled (Lanczos + light unsharp), captions rebuilt at 1440 px, same mix and credit line |
| `SETTINGS.md` | Render settings, frame range, reassembly, measured render time |
| `CREDITS.md` | Cast rigs, set models, HDRI, fonts, every SFX (CC0 / CC-BY) |
| `STATUS.md` | Hourly build log (measured s/frame, ETA, faults found and fixed) |
| `scripts/` | Everything that builds the film from the set up: `set.py` → `film.py` (+ `actors.py`, `mime_look.py`, `shots.py`, `devices.py`, `camera.py`) → `package.py`/`slim.py`; audio `fetch_sfx.py`/`mix_sfx.py`; captions `captions.py`; checks `rig_limb_check.py`, `bpc_multi.py`, `who_in_frame.py`, `hand_crops.py`, `grade_metrics.py` |
| `tex/` | Generated textures (thumbs-down card, banknote, taxi decal, checker, ticket pad, chart title) |

## Cast (roles from `blender/briefs/batch3_nl/CAST_AND_BRIEF.md`)
- **MAIN** — the mime (lead): white greasepaint, black eye marks, red lips, Breton stripes, white gloves, beret.
- **SECOND** — the corrupt cop (navy uniform, cap).
- **OLDER** — the mayor (dark suit).
- **WOMAN** — the pedestrian (jaywalk / card line).
- **Taxi driver** — **stand-in**: YOUNG was not READY at delivery, so the driver is the base body in a cream shirt, shown
  only small through the cab window in wide shots; every close-up of him is staged faceless (hands, arm on the sill, grille).
  When the official YOUNG rig is READY: point `YOUNG` in `rigs.json` at it (collection `Young`), rebuild; the faceless camera
  override in `camera.py` switches off by itself, and only the driver frames need a re-render.

## Checks run on this version
style_check, grade metrics, rig limb check (all actors), clip scan, body_prop_cross (props + taxi seat for the driver),
hand crops at full resolution, and a frame-by-frame watch of the assembled preview. Details and results in STATUS.md.

## v202 changes (director review of v201, Dec 24)
- Stray glow outlines removed: cop's cap (f158–184), notes (f384–434), mayor (f506–534), MAIN on the jump (f1116–1158),
  the woman (f1597–1633), MAIN "exact thing" (f1759–1799).
- Near-empty road frames reframed: S12 camera stays on the braking taxi (f2329–2376); the S13 aerial holds until the chart
  title appears (cut moved f2471 → f2487).
- CC-BY credit line moved to a 2 s end card after the film (post-production; the render range stays 1–2700).
- Audio: SFX and bed 3 dB down, look-ahead limiter, peak −6.5 dBFS (was −4.8).
- Only the affected frames were re-rendered; everything else is identical to v201.
- Aerial-to-chart cut finally at f2481 (the chart frame no longer pops into the aerial); end-card credit at a readable size.
- HOOK (client rule): the opening (f1–119) is now one push-in, from the cop leaning into the taxi window to the bribe
  note: character on screen and camera moving from frame 1, no static object or graphic.

## v203 change (director review of v202)
- The red glow outline on the foreground taxi ("drivers themselves", f2258–2296) is removed; only f2257–2297 re-rendered, everything else identical to v202.

## v204 change (client rule Dec 28: no logo/end card)
- (v204 was post-only; v205 has its own render file, below.)
- The 2 s end card is gone: the film ends on the final action shot (MAIN's bow), 45.0 s.
- CC-BY credit = ONE line over the last 2 s of the bow (43.0–45.0 s): Montserrat, white 55 %, soft shadow, ~60 px (at
  1920) from the bottom. Font ≈0.008×H rule: 17 px on the 2K; on the 540 it is 6 px, the largest that keeps the long
  credit on one line.

## v205 changes (director full audit of v203 + client rules Dec 28)
- No in-scene studio logo: the taxi door reads a fictional cab company ("TAXI SOL · 24 HORAS").
- No rings or circles anywhere (pin rings, the ring round MAIN, the steering-wheel ring, the rooftop pins all removed).
- Highlights = the subject's own silhouette glowing neon only while the VO names it, 0.3 s fades: the money ("some
  money"), the caps ("traffic officers"), the cards ("thumbs down signs"), the last bar ("by more than half"; it keeps
  its colour). The fills and other outlines are gone.
- STORY ORDER: the mime is not in the film before "he hired mimes" (18.2 s): his three early close-ups became the cop
  and the taxi pulling away ("avoid punishment"), the caps rain running on ("traffic officers") and the mayor's idea
  close-up holding ("completely different"). The mayor comes in on "that the mayor decided".
- "normal enforcement" shows the cop pocketing the bribe (no static dashboard insert); "instead of giving tickets"
  stays on the mime tearing a ticket (no flat pad with a red X); no floating HUD counter; no fallen caps lying in the
  street after the rain shot (the white discs); no glowing frame round the chart, and MAIN is in the chart shot.
- "the mimes would exaggerate": pushed in so MAIN copying her fills the frame; the "so ordinary people" shot reframed.
- PHYSICAL LOGIC: the car that brakes for the jaywalker is a blue sedan with a visible seated driver (EX1, the same
  seat set-up as the taxi driver: body_prop_cross 0 at f1560/1580/1600). The beetle's cabin was too small for any adult.
- Ending as v204: no end card, one small CC-BY line over the last 2 s of the bow (the camera pushes in on MAIN).

## v205 files (in blender/MimePolice_v205)
- Package md5 f14774cf345176cc997fbd2784b464d4; final 540 video and 2K cut (83.2 MB).

## v206 changes (director final review of v205)
- "almost 2,000 traffic officers": no flying-caps cloud. The cop and a second officer walk off down the street past a
  crate of handed-in caps; ONE subject highlighted (the cop's own outline, only on "traffic officers"). No caps left in
  the street.
- "and jaywalkers": no glowing strips on the crosswalk; the jaywalker herself gets the outline on that line.
- The mayor's scenes (8.0–18.2 s) play in his office: standing desk (his hands rest on it), window with sky, two city
  flags, wood panelling, ceiling, warm key light. Each office shot opens wide and pushes in. Back on the balcony for
  "he hired mimes".
- 17.0–18.2 s: his head stays up and the camera sits at eye level: his face is visible throughout.
- Re-rendered only f477–736, f780–1115, f1501–1562; everything else is identical to v205.

## v206 files
- `MimePolice_v206_60fps.blend.part_aa/ab` (+ `.sha256`): the packed render file, 187.8 MB, md5 8054d3bbe77060dc6ad32c51ab45000b
  (rejoined parts verified against it). Rejoin: `cat MimePolice_v206_60fps.blend.part_* > MimePolice_v206_60fps.blend`.
- `MimePolice_v206_final_540x960_30fps.mp4`: the final video (12 spp from the packed file, 45.0 s, peak -6.5 dBFS),
  watched at 4 fps against MASTER_CHECKLIST, plus every rendered frame of the three re-rendered ranges.
- `MimePolice_v206_2K_1440x2560.mp4`: 2K cut (81.4 MB, 45.0 s).
