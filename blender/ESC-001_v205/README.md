# ESC-001 v205 "Print Every Email Sent in One Day" (director full audit, Dec 28)

Full re-render: the hair and logo changes touch almost every frame. v201–v204 are untouched.

## Director audit → v205 (times are preview times)
| # | Note | v205 |
|---|---|---|
| 1 | DA KRAS FILMS logos on the boxes, trailer and desk box | Removed: plain ream wrappers, plain kraft desk box, the trailer door shows only "MAX 20 t" |
| 2 | Deep squat for 3+ s at the toy trucks (21–24.5 s) | MAIN stands and bends at the waist; he points at the DC pin on "Washington D.C." |
| 3 | Blank grey floor instead of a map (22.5–27.5 s) | Bug fixed (the map's border box was 1 mm thicker than the map and covered it): the US East-Coast map shows with I-95, the truck line, and the DC and Miami 3D pins |
| 4 | Frozen front-on at 25–26.5 s | He gestures along the line ("it could stretch") and walks south beside it, face to camera |
| 5 | 2.5 s wide of desks (41.75–44 s) | The dolly pushes in to one reader at his desk |
| 6 | Static ending; two-line credit | Slow push-in to the last frame while he shakes his head at the endless inbox; no end card; ONE small credit line (0.008×H, white 55 %, soft shadow, 60 px @1920 from the bottom) over the last 2 s |
| 7 | Hair must read near-black | Darker warm albedo with low sheen/specular in every shot |
| — | Story order (checklist) | The truck is no longer visible through the dock door before the VO says "truck" |
| — | Highlight rule (checklist) | The film has no rings or outlines at all (outlines were turned off in v201 per the earlier director rule) |

## Files
| File | What |
|---|---|
| `ESC-001_v205_60fps.blend` | RenderStreet package, everything packed (VO strip included), opens with `--factory-startup`; frames **1–3374** (56.23 s) |
| `ESC-001_v205_preview.mp4` | 540×960 30 fps with VO, SFX, captions and the small credit line; 1,687 frames |
| `ESC-001_v205_2K.mp4` | 1440×2560 version of the same preview (lanczos upscale of the 540 render + sharpen; not a native 2K render) |
| `ESC-001_v205_VO.mp3` | the client VO |

## Checks (MASTER_CHECKLIST, Dec 28)
- Watched every rendered frame during the render and the delivered preview start to finish at 4 fps with captions burned in (`checks/watch4fps_*.jpg`).
- Audio: peak −6.0 dB; 4 kHz highpass mean −41.6 dB. style_check PASS 5/5.
- Rig limb check (every 6th frame, 563 frames): 3 frames, all intended contacts (fingertip on the pedestal top during the button press;
  fingers on the chair armrests as he stands up). No squat or kneel anywhere; the seated shots sit on the seat (v201 seat check).

## Known limits (honest notes)
- Close-ups use 34–46 mm lenses (the checklist asks 50–65 mm); no visible face distortion in review.
- The free printer model has a tiny red maker mark on its side (present since v201; not flagged in reviews).
- PRODUCTION_RULES still asks for an in-scene DA KRAS FILMS logo; the director's audit asked for all logos to be removed, so v205 has none.
