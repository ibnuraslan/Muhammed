# WTF-022_v202: "The Ball Spinning 138 Million Times a Minute"

**Status: v202 = v201 + the director's three notes (review of v201, Dec 24: FAIL small). Re-rendered frames and the
assembled MP4 watched start to finish by the build session. NOT director/client-approved. Nothing has been sent to the client.**

## Director notes fixed in v202
| Note on v201 | Fix in v202 |
|---|---|
| 0:06.5–8.75 ~2 s empty porthole close-up | S4 camera re-planned (f358–575): wide on MAIN at the console beside the chamber while the hologram counts down to **-269°C** and frost climbs the steel; the porthole only appears in the 0.3 s dive into it |
| MAIN's hair renders silver-grey (off-model, he has dark hair) | Main_Hair: darker warm base (82 % toward #1C120C) **and sheen 0** (the 0.35 sheen was what washed it grey under the aqua light), specular 0.25. Dark in every shot now |
| 0:27–29 over-the-head microscope close-up, hair fills frame | S10 camera lowered to eye level (f1700–1823): face in profile at the eyepiece, eye and moustache read |

Re-rendered only the frames where MAIN is in shot plus the re-planned S4 range (f1–45, 237–593, 1091–1475, 1521–1823,
1991–2100; 602 preview frames). All other frames are the v201 frames (scene, animation and camera unchanged there).

## Files
- `WTF-022_v202_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames **1–2100**). See `SETTINGS.md`.
- `WTF-022_v202_preview.mp4`: 540×960, 30 fps preview (every 2nd frame) with the VO, synthesised SFX and the fixed-style captions.
- `WTF-022_v202_2K.mp4`: 1440×2560 upscale of that preview with the same captions and mix.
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
| 5.9–9.8 | cooled it to nearly minus 269 °C | wide on MAIN at the console beside the chamber: frost creeps up the steel, hologram counts 20 → **-269°C**, MAIN looks up; push in and dive through the porthole |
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
| v202: contact sheets of the re-rendered ranges (`checks/v202_contact_*.jpg`) + the assembled v202 MP4 watched start to finish at 5 fps pages | done: hair dark everywhere, S4/S10 as above, captions in sync |
| ffprobe | preview and 2K: 1050 frames, 35.000 s |
| style_check.py (preview) | **PASS 5/5** (`checks/style_check.txt`) |
| Cast-rig limb check (arm/hand vs torso, L vs R, hands vs console/button), every 6th frame, whole film | v201 result carries over (animation unchanged in v202; only camera keys in S4/S10 and the hair material changed): button press f1–60 and end gesture f2040–2100 **0 hits** (`../WTF-022_v201/checks/limb_check_*.json`) |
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
