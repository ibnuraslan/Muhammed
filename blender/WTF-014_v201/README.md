# WTF-014_v201: "A Second Skeleton Inside a Boy" (TRUE WTF set 2, Dec 23 sheet)

**Status: built, preview rendered and WATCHED start to finish (every preview frame on contact pages during the render, plus 0.2 s pages
of the final MP4 with captions). NOT client-approved: director review first. Nothing has been sent to the client.**

## Files
- `WTF-014_v201_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2110). See `SETTINGS.md`.
- `WTF-014_v201_VO.mp3`: the client's VO (= `blender/director/vo/WTF-014_VO.mp3`, 34.51 s). Word timings: `scripts/vo.words.json`.
- `WTF-014_v201_preview.mp4` (540x960, 30 fps, 35.0 s) / `WTF-014_v201_2K.mp4` (1440x2560 upscale): VO, SFX and fixed-style captions.
  Preview render: 3 spp + OIDN, no motion blur (the .blend keeps the farm settings).
- `CREDITS.md` (no third-party models; SFX CC0 in `sfx/SFX_CREDITS.md`), `STATUS.md` (build log), `RENDER_READY.md` (split ranges).
- `scripts/`: `gen_screens.py` (2D monitor graphics) -> `set.py` (room, CT, couch, boy, monitor wall, tray, mass) -> `film.py` (+ `camera.py`,
  `char.py`, `lib.py`; MAIN rig extracted with `extract_rig.py` from FortyFruitTree_v201) ; `render_range.py` / `../render_range.sh`,
  `captions.py`, `mix_sfx.py`, `assemble.sh`, `contact.py`, `rig_limb_check.py`.
- Plan: `blender/director/plans/WTF-014_PLAN.md` (Visual Storytelling Director, audited pass 2).

## Story on screen
Bright hook: the boy on the CT couch turns his head on the pillow -> MAIN (the doctor) leans over him -> the couch slides into the gantry, the ring
lights up -> whip to the monitor wall: the scan silhouette, the second (amber) skeleton lights in the abdomen on "skeleton" -> abdomen view, MAIN
points, the 14 cm bar draws, the mass rises out beside the intestines -> the tray: the closed half, the camera arcs to the cut half -> rings on
limb buds, hair, nails, spine on each word -> womb graphic, the small twin drifts in and is enclosed ("trapped") -> MAIN nods, turns, presses the
console with a flat palm -> DNA spins and becomes the tumour -> tooth / hair / limb / skeleton icons pop on each word -> whip back to the boy,
calm on the pillow, pushing in to frame 1's framing (loop).

## Checks
| Check | Result |
|---|---|
| Rig limb check (arm vs torso, L vs R, hands vs console / bench / bezel), every 6th frame | **0 hits** (`checks/rig_limb_check.json`) |
| style_check.py on the final preview | **PASS 4/5** (contrast 0.174 vs 0.185 is the low one) (`checks/style_check.txt`) |
| Audio | VO + 40 CC0 SFX cues on visible actions, no bed; peak **-6.1 dBFS** |
| Hook | f1: bright close-up of the boy turning his head, camera pushing; MAIN in frame by 1.1 s |
| Credit line | none (no CC-BY assets) |
| Logo | DA KRAS FILMS on the gantry front (f90-300) and the monitor bezel (most screen shots, e.g. f318-520) |
| Watched | every preview frame (contact pages) + the final MP4 at 0.2 s (`checks/final_mp4_0.2s_page*.jpg`) |

## Known, not fixed (deadline), for the director
- f1101-1121 (0.35 s) and f1533-1541 (0.15 s): camera passes over plain wall in a transition (tray -> face; face -> console).
- f1493-1525 (~0.5 s): MAIN's face reads stern with a few teeth showing as the camera nears (his face rig at that angle).
- f317-380: over-the-shoulder on the screen shows the back of MAIN's head for ~1 s (planned framing; his face follows at f394).
- f61-65: MAIN swings into frame headless for 3 preview frames; f2037-2041: blanket without the boy's head for ~0.2 s in the end whip.
- The boy has no facial expressions (unrigged studio mesh): head turns and blanket breathing only. No white coat on MAIN (simplify rule).

## Render check
Opened with `--factory-startup` from the packed file and rendered all 1055 preview frames from it (no missing files, camera FilmCam,
1080x1920 @ 100%, 60 fps, frames 1-2110). Full-resolution farm test frames were not timed (CPU busy with the preview); time them on the farm.
