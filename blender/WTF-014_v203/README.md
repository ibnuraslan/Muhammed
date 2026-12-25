# WTF-014_v203: "A Second Skeleton Inside a Boy" (TRUE WTF set 2, Dec 23 sheet)

**Status: v203 = the director's v201 review fixes. Built, preview rendered and WATCHED start to finish (every preview frame on contact pages,
plus 0.2 s pages of the final MP4 with captions and end card). NOT client-approved: director review first. Nothing sent to the client.**

## v203 changes (director review of v202: FAIL small)
| Note | Fix |
|---|---|
| Full-screen monitor graphics > 1 s (twin in womb, rare tumor) | Each full-screen push now ~0.7 s (twins 22.6-23.4 s, tumour 29.2-29.8 s), then out to MAIN + the monitor in the room |
| ~5 s of tray mass with no character (12.5-17.5 s) | Two reverse two-shots from the bench's far end (13.6-14.4 s, 15.8-16.8 s): the cut mass in the foreground, MAIN reacting behind it; MAIN on screen at least every ~2 s |
| Everything else | Unchanged from v202 (only camera keys changed; f723-1134, 1291-1469, 1685-1879 re-rendered, the rest reused from v202) |

## v202 changes (kept)
| Note | Fix |
|---|---|
| Full-screen graphics > 1 s (body, womb, DNA/tumour) | Moving two-shots of the monitor in the room with MAIN reacting; full-screen only on key words: twins 22.6-23.4 s, tumour 29.0-30.0 s, skeleton 33.0-33.6 s (each ~0.6-1.0 s) |
| 18.75-19.75 s blank white blur | The tray -> MAIN move now passes the tray, bench and monitor (f1100-1135) |
| 25.5-27.0 s console only | Medium shot: MAIN, his arm and the console in one frame (f1534-1610) |
| No credit end card | 2 s end card at 35.18-37.17 s over the still-moving final push-in (film extended by 2 s). No CC-BY assets exist in this film, so it credits the CC0 SFX authors and the studio |
| MAIN's hair looked grey | Main_Hair darkened to his usual dark brown (multiply, lower specular, no coat) |
| (found while watching) MAIN's legs passed through the tall teal cabinet | Cabinet moved clear (x 2.85 -> 3.13); v201 has the same fault |

## Files
- `WTF-014_v203_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, frames 1-2230). See `SETTINGS.md`.
- `WTF-014_v203_VO.mp3`: the client's VO (= `blender/director/vo/WTF-014_VO.mp3`, 34.51 s). Word timings: `scripts/vo.words.json`.
- `WTF-014_v203_preview.mp4` (540x960, 30 fps, 37.17 s) / `WTF-014_v203_2K.mp4` (1440x2560 upscale): VO, SFX and fixed-style captions.
  Preview render: 3 spp + OIDN, no motion blur (the .blend keeps the farm settings).
- `CREDITS.md` (no third-party models; SFX CC0 in `sfx/SFX_CREDITS.md`), `STATUS.md` (build log), `RENDER_READY.md` (split ranges).
- `scripts/`: `gen_screens.py` (2D monitor graphics) -> `set.py` (room, CT, couch, boy, monitor wall, tray, mass) -> `film.py` (+ `camera.py`,
  `char.py`, `lib.py`; MAIN rig extracted with `extract_rig.py` from FortyFruitTree_v203) ; `render_range.py` / `../render_range.sh`,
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
| Rig limb check | animation unchanged from v201: **0 hits** (`checks/rig_limb_check_v201_same_animation.json`); cabinet crossing fixed by eye on every two-shot |
| style_check.py on the final preview | **PASS 5/5** (`checks/style_check.txt`) |
| Audio | VO + 40 CC0 SFX cues on visible actions, no bed; peak **-6.1 dBFS** |
| Hook | f1: bright close-up of the boy turning his head, camera pushing; MAIN in frame by 1.1 s |
| Credits | 2 s end card only (35.18-37.17 s); no CC-BY assets |
| Logo | DA KRAS FILMS on the gantry front (f90-300) and the monitor bezel (most screen shots, e.g. f318-520) |
| Watched | every preview frame (contact pages) + the final MP4 at 0.2 s (`checks/final_mp4_0.2s_page*.jpg`) |

## Known, not fixed, for the director
- f1495-1525 (~0.5 s): MAIN's face reads stern with a slightly open mouth as the camera nears (his face rig at that angle).
- f317-380: over-the-shoulder on the screen shows the back of MAIN's head for ~1 s (planned; his face follows at f394).
- Short whips cross plain wall for ~0.1 s each (f389-393, f1417-1425, f1739-1745, f2035-2041).
- The boy has no facial expressions (unrigged studio mesh): head turns and blanket breathing only. No white coat on MAIN.
- Captions and the end card are post overlays (`assemble.sh`), not part of the .blend render.

## Render check
Opened with `--factory-startup` from the packed file and rendered all 1055 preview frames from it (no missing files, camera FilmCam,
1080x1920 @ 100%, 60 fps, frames 1-2230). Full-resolution farm test frames were not timed (CPU busy with the preview); time them on the farm.
