# WTF-010_v205: "A Robot Powered by Living Muscle" (TRUE WTF sheet, Dec 23)

**Status: built and preview WATCHED start to finish (every preview frame, plus 0.2 s caption pages of the final MP4). NOT client-approved: director review first. Nothing has been sent to the client.**

## v205 (director final review of v204, Dec 29): changes
1. 4.0-5.25 s ("but instead of"): a hard reframe after the overhead robot shot. MAIN's face is in frame with the robot swimming at the
   front of the tank, held until f312. Then hard reframes onto the motor (f313) and back to MAIN + motor (f336); no headless passes.
2. 5.5-6.25 s: the "yellow-green rectangle" was the tank's side glass. Its fresnel gloss reflected his shirt. The glass is now clear
   (white transparency, gloss 0.06). The water body keeps only its top face, so the water tint never shows as a box from the side.
3. Mouth: no white teeth block. The teeth are ivory-grey and rough, and the mouth-open shapes are reduced to 35%.
- Re-rendered: 484 preview frames (changed cameras, every face frame, and the side views of the tank). The rest is the watched v204 render.

## v204 (director full audit of v203 + client rules of Dec 28): changes
1. No circles: the green rings are gone. The named subject's own outline glows neon (rim glow on its silhouette, original colours kept),
   fading in and out over 0.3 s: the robot, motor, tails, strips, frame posts, build-robot tails and button.
2. Hook: MAIN claps twice clearly (hands wide at f1, claps on f41 and f59), and the camera pushes in harder.
3. Headless shots: hard reframes at f88/89 and f374/375. The race is now a top-down shot on the water, with no torso behind.
4. Real water:
   - The robots swim at the surface, half submerged, in a tinted water body.
   - Geometry Nodes ripple the surface around each robot and draw a V wake behind it, scaled by its stroke.
   - Crest sheen makes the ripples read from above.
5. Acting:
   - B7: bigger leans, head turns and checks of the dish.
   - 21 s: the open palms keep moving, with a head shake.
   - Ending: he leans toward the tank, then claps twice as the robot wins.
6. No DA KRAS FILMS logo on the box or the mug.
7. No end card. The film ends on MAIN clapping with the camera moving, and the small one-line credit (0.008xH, 55% white, soft shadow,
   ~60 px from the bottom) sits over the last 2 s.
8. MAIN's hair reads near-black (darker base colour, less sheen).

## v203 (director review of v202, Dec 25 02:46): changes
- Eyes: MAIN's iris and pupil now read at medium distance. The procedural eye ramp has a larger iris (to 72% of the radius instead of 58%),
  a warmer mid-brown iris, a softer sclera, and a clear coat lowered from 1.0 to 0.15, so the bright walls no longer wash the iris out. Every frame that shows his head was re-rendered.
- Torso-only framings removed:
  - The B7 push-in to the dish (~19.3 s) is now a steep top-down with the bench behind.
  - The tweezer beat (22.8-25 s) is now a side macro from the left: tank and box behind, hand out of frame, only the tweezer tips enter.
  - The B10-to-tank move (~28.5 s) is now a hard reframe at f1707/1708 instead of a sweep past his torso.
- The robot fills the frame at 28.3-30 s: the camera follows it in a close top view (f1708-1795). A reframe at f1796 avoids the empty tank
  at the race start.
- (v203 only) a 2 s end card; removed in v204 by client rule (no end card, no logo card, ever). Every asset is CC0 (Poly Haven, Freesound), so the card credits them as CC0;
  there are no CC-BY assets. The card is also delivered as `WTF-010_v205_endcard_1080x1920.png` for the client's edit (it is not part of the
  .blend render range).
- Re-rendered: 597 preview frames (all face frames plus f1061-1269 and f1336-1849); the rest is the watched v202 render.

## v202 (director review of v201, Dec 24 21:15): changes
- f106-151: the tank's glass band no longer smears across MAIN. B2 now looks down into the open tank from above the rim, so there is no
  glass between the lens and the robot and no torso behind it. Both fin tails read clearly.
- B10 (f1643-1720): the camera pulls back so MAIN's face is in shot while he presses the logo-box button (the logo still reads).
- CC-BY end card: not needed. This film uses no CC-BY assets: Poly Haven models and Freesound SFX are all CC0, and the rest is procedural.
- Only the affected frames were re-rendered (f97-289, f1547-1749); everything else is the watched v201 render. v201 is kept untouched.

## Files
- `WTF-010_v205_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2085). See `SETTINGS.md`.
- `WTF-010_v205_VO.mp3`: the client's VO (identical to `blender/director/vo/WTF-010_VO.mp3`). `TIMING.md`: beat frames.
- `WTF-010_v205_preview.mp4` (540x960, 30 fps, 34.77 s, no end card) / `WTF-010_v205_2K.mp4` (1440x2560 upscale): VO, SFX and the fixed-style captions. Preview render: 3 spp + OIDN, no motion blur (the .blend keeps the final farm settings).
- `CREDITS.md`: Poly Haven CC0 models and Freesound CC0 SFX. `STATUS.md`: build log. `RENDER_READY.md`: split-render ranges.
- `scripts/`: `set.py` (lab set + story props) -> `film.py` (+ `base.py`, `char.py`, `camera.py`) rebuild the film in ~5 s from
  the rig file; `render_range.py` / `../render_range.sh` (preview segments), `captions.py`, `mix_sfx.py`, `assemble.sh`.
- Plan: `blender/director/plans/WTF-010_PLAN.md` (Visual Storytelling Director, audited).

## Story on screen
MAIN (lead scientist, blue latex gloves) claps -> the tiny soft robot in the tank starts swimming -> not a motor (a DC motor on the bench) ->
its two fin tails are driven by the living muscle strip on its back -> two muscle strips grown in a petri dish, joined on a white flexible
frame, contracting against each other -> a week time-lapse (clock spins, day-pad pages flip), the strips thicken -> hands off (open palms)
-> tweezers lay the trained strip on a new robot -> palm on the stimulator button, a cyan pulse runs down the cable, the field plates glow,
the robot turns -> it races past its pale untrained twin -> MAIN nods, hands rising to clap again (loop).

## Checks
| Check | Result |
|---|---|
| Cast-rig limb check (arm vs torso, L vs R arm, hands vs box and desk), every 6th frame | **0 hits** (`checks/rig_limb_check.json`) |
| style_check.py (15 frames across the film) | **PASS 4/5** (`checks/style_check.txt`) |
| Packed / factory-startup / camera / range / VO strip | PASS (no unpacked images, no libraries) |
| Watched | every one of the 1043 preview frames (contact pages during the render), plus 0.2 s pages of the final MP4 with captions (`checks/preview_contact_*.jpg`) |
| Audio | VO + 48 CC0 SFX cues on visible actions, no constant bed, peak -6.1 dBFS |
| Hook | f1 opens on MAIN mid-action (hands rising to clap), camera pushing in; bright frame |
| Credit line | none (every asset is CC0) |

## Render check: PASS
- Opened with `--factory-startup` from the packed file: no missing files, no libraries, all images and the VO packed, camera `FilmCam`,
  1080x1920 @ 100%, 60 fps, frames 1-2085, compositor on CPU.
- 3 test frames at full resolution (f1, f1043, f2085; 16 spp for the check): none black, empty or pink. Mean RGB about (125,153,127),
  (109,150,142), (109,148,140). Sheet: `checks/render_check_f1_f1043_f2085.jpg`. Measured ~150 s/frame at 16 spp on a 4-core CPU
  container; the farm settings (64 spp adaptive) will be slower per frame on CPU, so time them on the farm's test frame.
