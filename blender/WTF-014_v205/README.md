# WTF-014_v205: "A Second Skeleton Inside a Boy" (TRUE WTF set 2)

**Status: v205 = client rule (Dec 28) + director full audit of v203 + MASTER_CHECKLIST. Built, preview rendered and WATCHED: every preview
frame on contact pages, plus the final MP4 at 4 fps (`checks/final_mp4_4fps_page*.jpg`). NOT client-approved: director review first.
Nothing has been sent to the client.**

## Files
- `WTF-014_v205_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, **frames 1-2170**, 36.15 s). See `SETTINGS.md`.
- `WTF-014_v205_VO.mp3`: the client's VO (34.51 s). Word timings: `scripts/vo.words.json`.
- `WTF-014_v205_preview.mp4` (540x960, 30 fps, 36.17 s) / `WTF-014_v205_2K.mp4` (1440x2560): VO, SFX, captions and the ONE small credit line
  over the last 2 s (captions and the credit line are post overlays from `scripts/assemble.sh`, not part of the .blend render).
- `scripts/`: `gen_screens.py` -> `set.py` -> `film.py` (+ `camera.py`, `char.py`, `lib.py`); `render_range.py` / `../render_range.sh`,
  `captions.py`, `endcard.py` (the credit line), `mix_sfx.py`, `assemble.sh`, `contact.py`, `rig_limb_check.py`.

## v205 changes (director final review of v204)
| Note | Fix |
|---|---|
| 1 Hook: the boy calm and smiling | New face shape keys on the boy (measured landmarks): Wince (eyes squeezed, brows down, mouth corners down) pulsing through the hook; camera looks down onto his face and pushes in; hands clutching under the blanket (pulsing bump), knees drawn up. A visible-hands clutch with a new arm rig was tried and dropped: the decimated arm tore when bent onto the belly |
| 2 Mass contents unreadable | Recognisable stylised parts: a curled spine of 15 vertebrae (body + spinous process), a tiny hand with four fingers, a thumb and a pink nail on each fingertip, three loose nails, a 70-strand hair tuft; each glows along its own outline on its word |
| 3 Distorted wide-lens close-ups of MAIN | All MAIN close-ups at 60 mm, pulled back to medium close-ups (>= 1.3 m) |
| 4 Ring borders around the monitor icons | Icons without circles; they glow along their own edges on their words |
| 5 Static ending | The boy's eyes open, he turns to MAIN and smiles; MAIN leans in and rests his hand on the boy's shoulder (small pat); camera pushing in to the last frame |
| Re-render | Film frames 1-451, 745-1289, 1403-1599, 1647-1781, 1871-2169 re-rendered; the rest reused from v204 (same scene) |

## Checks
| Check | Result |
|---|---|
| Rig limb check (v204 animation; v205 adds only MAIN's shoulder touch at the end, checked by eye) | **0 hits** (`checks/rig_limb_check_v204.json`) |
| style_check.py on the final preview | **PASS 5/5** (`checks/style_check.txt`) |
| Audio | peak **-6.0 dBFS**; 4 kHz highpass mean **-42.2 dB** (checklist: below about -40); SFX only on visible actions |
| Watched | every preview frame + the final MP4 at 4 fps |

## Known, not fixed, for the director
- The clutch is under the blanket (a visible-hands clutch tore the decimated arm mesh). The boy's face carries the pain (wince).
- The boy's smile at the end reads small at the medium framing.
- The icons are small on the monitor now that their circles are gone.
- MAIN reads dark brown (not black) under the OR lamps; near-black in the lab.
- Single whip frames at the OR whip-cuts show a wall for 1-2 frames.
