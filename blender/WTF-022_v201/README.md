# WTF-022_v201: "The Ball Spinning 138 Million Times a Minute"

**Status: built, preview watched start to finish by the build session (every preview frame, plus the assembled MP4 with
sound). NOT director/client-approved. Nothing has been sent to the client.**

## Files
- `WTF-022_v201_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames **1–2100**). See `SETTINGS.md`.
- `WTF-022_v201_preview.mp4`: 540×960, 30 fps preview (every 2nd frame) with the VO, synthesised SFX and the fixed-style captions.
- `WTF-022_v201_2K.mp4`: 1440×2560 upscale of that preview with the same captions and mix.
- `vo/WTF-022_VO.mp3` + `vo/words.json` (word timestamps). `CREDITS.md` (all CC0 / own work, no credit line needed).
- `STATUS.md` (build log), `RENDER_READY.md` (split rendering), `checks/`, `scripts/` (`build.py` rebuilds the film,
  `camera.py`, `mix_sfx.py`, `captions.py`, `render_range.sh`, `final_preview.sh`, `package.py`).
- Plan: `blender/director/plans/WTF-022_PLAN.md` (director sub-agent, audited; shots retimed to the real VO words).

## The film (one continuous camera; set-ups change on lens dives and whips)
| Time | VO | Picture |
|---|---|---|
| 0.0–2.0 s | scientists placed a magnetic ball | Hook: MAIN (lead scientist, mustard tee) slams the big green button; the camera arcs past him to the chamber slot; a tray slides in; a hologram magnifier shows the gold sphere |
| 2.0–3.9 | barely as wide as a human hair | dive into the magnifier: the sphere lies beside a hair strand, same width (highlight ring) |
| 3.9–5.9 | inside a vacuum chamber | wide: shutter seals, clamps snap, pump spins up; DA KRAS FILMS plate on the chamber stand |
| 5.9–9.8 | cooled it to nearly minus 269 °C | frost creeps up the steel, vapour, hologram counts 20 → **-269°C**, MAIN shivers and looks up |
| 9.8–12.4 | suspended it using a superconductor | dive through the viewport: the sphere lifts off the superconductor disc, the rim glows cold |
| 12.4–15.4 | rotating magnetic field … spin | coils glow in a rotating chase, field rings appear and turn, the sphere starts spinning |
| 15.4–17.8 | almost no friction slowing it down | disc-level long lens: a lit gap under the sphere, nothing touches; the stripe streaks out |
| 17.8–21.7 | 138 million rotations per minute | back in the lab: counter rolls to **138,000,000 RPM**, MAIN leans back and shakes his head |
| 21.7–26.8 | 2.3 million … every single second | low hero on MAIN (torso turn), whip to **2,300,000 / s** and a one-second sweep ring |
| 26.8–30.4 | you'd need a microscope to see it clearly | MAIN bends to the microscope, palms on the desk; profile close-up of his eye at the eyepiece |
| 30.4–33.2 | outer surface … speed of sound | top-down on the spinning sphere, marker dot on the equator, sound-wave rings, **343 m/s** |
| 33.2–35.0 | in air | back to MAIN: grin to camera, nod, hand rising toward the button (still moving at the last frame) |

## Checks (on the packed file / the preview)
| Check | Result |
|---|---|
| Watched every preview frame (contact pages, all 1050 frames, incl. both re-rendered ranges) + the assembled MP4 | done; faults fixed during the build are listed in STATUS.md |
| style_check.py (preview) | **PASS 5/5** (`checks/style_check.txt`) |
| Cast-rig limb check (arm/hand vs torso, L vs R, hands vs console/button), every 6th frame, whole film | first run flagged the button press (f19–49) and the end gesture (f2077–2095); both re-staged; re-check every 2nd frame on f1–60 and f2040–2100: **0 hits** (`checks/limb_check_*.json`) |
| Audio | VO + SFX, peak **-6.0 dBFS**, mean -26 dB; every SFX has its visible source on screen |
| Captions | client's fixed style, 30 chunks of 2–4 words, one line, lowercase |
| clip_scan / limb_check.py / body_prop_cross.py (MPFB pipeline) | not run: they look for MPFB bone names and find no character on this Mixamo rig; replaced by the cast-rig limb check above + watching every hand frame |

## Known limits (honest list for the director)
1. Freesound refused every request from this session (HTTP 403), so the SFX are synthesised in code (clean, but simpler than library SFX).
2. The director session could not be messaged from here, so no helper sessions rendered; this session rendered all ranges itself.
3. The plan's dial grip, goggles prop and hologram jet were dropped (simplify rule); the hook is a button press instead.
4. Tiny 1–2 px dark slivers near the macro horizon for ~0.5 s (f601–631), and one pale viewport frame at the dive into the chamber (f593).
5. Texture recompression for the 95 MB limit made the packed file render ~2–3 % darker than the unpacked build (the preview is from the packed file).
6. The hair in the size comparison is a stylised strand (cuticle bands); it reads as a hair next to the sphere, not as a micro-photo.
