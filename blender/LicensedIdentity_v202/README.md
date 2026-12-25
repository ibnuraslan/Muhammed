# LicensedIdentity v202

A vertical (1080×1920, 60 fps) Cycles film timed to the client's voiceover: 101.88 s, film f1–6113, last word at 101.50 s.
One continuous camera; the lead (mustard tee, off-white chinos, grey slides) loses his identity to a licensed double
(charcoal suit, slicked hair) who takes his life.

v202 = v201 plus the fixes from the director review of the v201 preview, plus one fault the Mixamo limb check found
(see "What changed").

## Files
| File | What |
|---|---|
| `LicensedIdentity_v202_preview.mp4` | 540×960, 30 fps, VO + SFX + captions, the watched preview (44 MB) |
| `LicensedIdentity_v202_2K.mp4` | 1440×2560, 30 fps, same picture and sound upscaled, 89 MB |
| `blend_parts/` + `join_blend.sh` | the packed .blend (670 MB, every texture packed) in 8 parts under GitHub's file limit; `./join_blend.sh` rebuilds and sha256-checks it |
| `render_range.sh` | renders a frame range from the packed file at preview settings into `segments/seg_START_END.mkv` |
| `SETTINGS.md` | final render settings and the measured time per frame |
| `CREDITS.md` | every third-party asset and licence; the CC-BY line is on screen in the last 2 s only |
| `LicensedIdentity_v202_VO.mp3` | the client's voiceover, in the .blend's sequencer for sync |
| `scripts/` | the full build source (`film.py` → `slim.py` → `package.py`) |

## What changed from v201
| Time | Fault (director review / check) | Fix |
|---|---|---|
| 0:36.5–37.5 | Moustache tip read as a broken yellow chunk (paint seam on the sculpted tip, seen from above) | Close-up re-shot at eye level; milder expression keys |
| 0:52.5–53.0 | Brows crushed into the forehead (stacked `regret_peak` keys) | `regret_s` / `calm` in that shot |
| 0:58.5–59.0 | Empty room corner: guards walked out of a fixed frame | Camera tracks both guards into the room |
| 1:02.5–1:03 | Eyelid crescent in the eye macro (`squint` + blink) | Eye held open, no blink in the macro |
| 1:05.2–1:05.8 | Guard's cap cut into the lead's head on his way to the pad (limb_check PROPHEAD) | Guards stand 0.7 m off his path for that shot |

Earlier v201 fixes that are also in v202:
- the arcade window's black reflection arc;
- the palm-on-glass shot (whole head in frame, bent arm);
- the picture frame that ran through the lead's head;
- the bent pleading reach in the drag;
- the passport that opens on the photo page.

## Checks
- Preview watched start to finish as 6 fps contact pages (every 5th preview frame):
  - v202 for 0–70 s, which holds every changed shot;
  - v201 for 70–101.9 s, whose frames are bit-identical in v202.
- Each fixed range was also checked frame by frame at full preview resolution.
- style_check: PASS 5/6 metrics. The share of teal sky is low because the film is mostly indoors.
- Audio: peak −6.6 dBFS, SFX about 6 dB under the VO, no constant hiss.
- Packed file vs build: mean |diff| 0.00/255 at f3169, opened with `--factory-startup`.
- `scripts/limb_check_mixamo.py` (pipeline limb_check ported to Mixamo bone names), run on v201 build 28:
  - the 12 ARMBODY hits are all off-screen or hidden behind plants;
  - the PROPHEAD hits are guard caps on their own heads (intended) and the UI waveform overlay. The one real hit (cap into the lead's head) is fixed above.
- The pipeline's clip_scan, limb_check and body_prop_cross are MPFB-only: they find no rigs here (all six characters are Mixamo).
- Seat crossings were checked earlier with `scripts/seat_cross.py`: 0.
