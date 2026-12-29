# WTF-014_v204: "A Second Skeleton Inside a Boy" (TRUE WTF set 2)

**Status: v204 = client rule (Dec 28) + director full audit of v203 + MASTER_CHECKLIST. Built, preview rendered and WATCHED: every preview
frame on contact pages, plus the final MP4 at 4 fps (`checks/final_mp4_4fps_page*.jpg`). NOT client-approved: director review first.
Nothing has been sent to the client.**

## Files
- `WTF-014_v204_60fps.blend`: packed RenderStreet file (1080x1920, 60 fps, **frames 1-2170**, 36.15 s). See `SETTINGS.md`.
- `WTF-014_v204_VO.mp3`: the client's VO (34.51 s). Word timings: `scripts/vo.words.json`.
- `WTF-014_v204_preview.mp4` (540x960, 30 fps, 36.17 s) / `WTF-014_v204_2K.mp4` (1440x2560): VO, SFX, captions and the ONE small credit line
  over the last 2 s (captions and the credit line are post overlays from `scripts/assemble.sh`, not part of the .blend render).
- `scripts/`: `gen_screens.py` -> `set.py` -> `film.py` (+ `camera.py`, `char.py`, `lib.py`); `render_range.py` / `../render_range.sh`,
  `captions.py`, `endcard.py` (the credit line), `mix_sfx.py`, `assemble.sh`, `contact.py`, `rig_limb_check.py`.

## v204 changes
| Note | Fix |
|---|---|
| Client: no logo card / end card / white box / DA KRAS FILMS title | Removed everywhere (gantry label, monitor bezel logo, credits box). The film ends on the final action shot |
| Client: credit = one small line (~0.008xH, white 55 %, soft shadow, ~60 px up), last 2 s | Done (34.15-36.15 s). It credits the CC0 SFX authors; the film has no CC-BY assets |
| 1 Green circle highlights | Removed. Highlight = the subject's own neon outline, fading in/out ~0.3 s on its word: screen graphics (skeleton, womb, twins, tumour, icons), 3D parts (limbs, hair, nails, spine), the OR ruler |
| 2 DA KRAS FILMS logos on the monitors and scanner | Removed |
| 3 Credits box over a static boy | Gone. Ending: MAIN (doctor, scrubs) at the boy's bedside, the boy turns to him, camera still pushing in |
| 4 Hook without pain | The boy writhes (head rolls), knees drawn up and hands clutching his stomach under the blanket, under a push-in; he settles as the scan starts |
| 5 Surgery shown as MAIN pointing at a monitor | New OR next door (whip-cut in/out): draped boy behind an anaesthesia screen, surgical lamps, MAIN in scrubs lifts the covered mass in a kidney dish with both hands on the rim and sets it on the Mayo stand by a ruler (non-graphic) |
| 6 Unreadable parts | Clear stylised parts on a deeper cut face: dark hair tuft, three pink nails, a 12-disc ivory mini spine, two small limb buds |
| 7 Full-screen graphics > 1 s | No full-screen monitor shots: the monitor stays ~70 % of the frame with the room around it; two-shots with MAIN elsewhere |
| 8 Frozen MAIN; doctor costume | Scrubs; head beats, an open-hand gesture to the tray in both reverse two-shots, a point at the womb graphic, nods |
| 9 Tray-only close-up | ~1.2 s before MAIN's reverse two-shot |
| Checklist | Close-ups at 55 mm; MAIN's hair darkened to near-black (dark brown under the OR lamps); no rings, no stray outlines |

## Checks
| Check | Result |
|---|---|
| Rig limb check every 6th frame (arm vs torso, L vs R, hands vs OR table / drape / Mayo tray / bench / console) | **0 hits** (`checks/rig_limb_check.json`) |
| style_check.py on the final preview | **PASS 5/5** (`checks/style_check.txt`) |
| Audio | peak **-6.0 dBFS**; 4 kHz highpass mean **-42.2 dB** (checklist: below about -40); SFX only on visible actions |
| Watched | every preview frame + the final MP4 at 4 fps |

## Known, not fixed, for the director
- The boy has no facial expressions (unrigged studio mesh): pain is head motion + blanket (knees up, hands clutching underneath).
- f1505-1525 (~0.3 s): MAIN's mouth opens slightly with teeth as the camera nears (his face rig at that angle).
- The covered mass in the OR has no outline glow (the inverted hull filled that shape); the ruler glows on "fourteen-centimeter".
- Single whip frames at the OR whip-cuts (~12.0 s, f511 / f729) show a wall for 1-2 frames (allowed by the checklist).
- The credit line is ~7 px tall at 540x960 (0.008xH as specified); it reads in the 2K.
